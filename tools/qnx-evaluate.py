"""Capture and evaluate telemetry on a QNX target reachable through an SSH alias."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
import shlex
import subprocess
import tarfile
import time

import vault


COUNT = 400
SEEDS = (41, 42, 43)
SCENARIOS = ('normal', 'delay', 'compute', 'drift')
POLICIES = ('raw', 'ring', 'combined-ring', 'adaptive')
CAPS = (3200, 12000)
FEATURES = ('mx', 'my', 'sx', 'sy', 'sign', 'limit', 'latency_limit_ns')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', help='SSH destination or alias')
    parser.add_argument('output', type=Path, help='new directory for evidence')
    parser.add_argument('--ssh-config', type=Path)
    parser.add_argument('--compiler',required=True,help='tested compiler version')
    parser.add_argument('--seed',type=int,nargs=3,default=SEEDS,help='three new holdout seeds')
    parser.add_argument('--reserve-ablation', action='store_true',
                        help='also compare adaptive with only 25 percent of bytes reserved for routine records')
    parser.add_argument('--skip-latency',action='store_true')
    parser.add_argument('--remote', default='/data/tracevault')
    args = parser.parse_args()
    if len(set(args.seed)) != 3 or {11, 22}.intersection(args.seed):
        parser.error('holdout seeds must be distinct and separate from training and calibration')
    if args.target.startswith('-'):
        parser.error('invalid SSH destination')
    ssh = ['ssh', '-o', 'BatchMode=yes']
    if args.ssh_config:
        ssh += ['-F', str(args.ssh_config)]
    ssh.append(args.target)

    def run(script, data=None):
        return subprocess.run(ssh + [f'cd {shlex.quote(args.remote)} && {script}'],
                              input=data, capture_output=True, check=True, timeout=180)

    def capture(count, seed, scenario, mode):
        started = time.monotonic()
        result = run(f'export TRACEVAULT_BENCH=1; exec ./workload {count} {seed} {scenario} {mode}')
        metrics = {k: int(v) for k,v in re.findall(
            r'(?m)\b(p99_ns|generated|dropped)=(\d+)', result.stderr.decode())}
        return result.stdout, {**metrics, 'host_elapsed_s': time.monotonic() - started}

    args.output.mkdir(exist_ok=False, parents=True)
    manifest = {
        'target': run('uname -srvmp; pidin info').stdout.decode(),
        'workload_sha256': hashlib.sha256(run('cat ./workload').stdout).hexdigest(),
        'compiler': args.compiler,
        'events': COUNT, 'train': 11, 'calibration': 22, 'holdout': args.seed,
        'scenarios': SCENARIOS, 'archive_caps_bytes': CAPS,
        'latency': 'p99 of target monotonic request generation through optional enqueue',
        'host_elapsed_s': 'SSH round trip including target operation and capture delivery',
        'truth': 'five injected samples and three context samples on either side',
    }
    (args.output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    raw = {}
    for name,seed in (('train.csv',11),('calibration.csv',22)):
        raw[name],_ = capture(COUNT, seed, 'normal','capture')
        (args.output/name).write_bytes(raw[name])
    model = vault.fit(args.output/'train.csv', args.output/'calibration.csv')
    (args.output/'model.json').write_text(json.dumps(model,indent=2)+'\n')
    params = ' '.join(str(model[key]) for key in FEATURES)

    w = re.search(r'\{(.*?)\}', (Path(__file__).resolve().parents[1]/'src/weights.hpp').read_text())
    weights = tuple(map(float,w[1].split(',')))
    results, scores = [], []
    max_prediction_error = 0.0
    policies = POLICIES + (('adaptive-25',) if args.reserve_ablation else ())
    for seed in args.seed:
        for scenario in SCENARIOS:
            capture_bytes, metrics = capture(COUNT,seed,scenario,'capture')
            if metrics['dropped'] != 0:
                raise ValueError(f'incomplete evidence source: {seed}-{scenario}')
            name = f'{seed}-{scenario}-capture.csv'
            raw[name] = capture_bytes
            events = list(vault.decode(io.StringIO(capture_bytes.decode())))
            if [r[0] for r in events] != list(range(COUNT)):
                raise ValueError(f'noncontiguous source: {name}')
            reference = [vault.project(r,model) for r in events]
            native = run('./project '+params.rsplit(' ',1)[0],capture_bytes)
            projected = list(csv.DictReader(io.StringIO(native.stdout.decode())))
            if len(projected) != COUNT:
                raise ValueError('projection count mismatch')
            for event,ref,row in zip(events,reference,projected):
                if int(row['id']) != event[0]:
                    raise ValueError('projection ID mismatch')
                actual = (float(row['pc1']), float(row['spe']),
                          float(row['reconstructed_x']), float(row['reconstructed_y']))
                expected = (*ref,*vault.reconstruct(ref[0],model))
                if not all(math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12)
                           for a,b in zip(actual,expected)):
                    raise ValueError('projection parity failed')
                _,_,_,x,y,p = event
                expected_p = 1/(1+math.exp(-(weights[0]*x+weights[1]*y+weights[2])))
                max_prediction_error = max(max_prediction_error,abs(p-expected_p))
                scores.append((seed,scenario,event[0],event[2],actual[1],
                               int(200<=event[0]<205 and scenario!='normal')))
            for cap in CAPS:
                for policy in policies:
                    command_policy = 'adaptive' if policy=='adaptive-25' else policy
                    routine = ' 25' if policy=='adaptive-25' else ''
                    script = ('set -eu; session=$(mktemp -d); archive="$session/capture.tv"; '
                              'trap \'rm -f "$archive"; rmdir "$session"\' EXIT; '
                              f'./archive capture "$archive" {cap} {COUNT} {command_policy} {params}{routine}; '
                              'echo "file_bytes=$(wc -c <"$archive")" >&2; '
                              './archive inspect "$archive"')
                    result = run(script,capture_bytes)
                    metadata = result.stderr.decode()
                    footer = re.search(r'source_missing=(\d+) policy_discarded=(\d+) bytes=(\d+)',metadata)
                    size = re.search(r'file_bytes=\s*(\d+)',metadata)
                    if not footer or not size or int(footer[1]) or int(footer[3])!=int(size[1]) or int(size[1])>cap:
                        raise ValueError('archive budget or footer invariant failed')
                    rows = list(csv.DictReader(io.StringIO(result.stdout.decode())))
                    recall = sum(197<=int(r['id'])<=207 and r['tier']=='raw' for r in rows)
                    results.append((seed,scenario,policy,cap,int(footer[3]),
                                    sum(r['tier']=='raw' for r in rows),
                                    sum(r['tier']=='pc1' for r in rows),
                                    recall if scenario!='normal' else 0,
                                    11 if scenario!='normal' else 0))
        print(f'QNX holdout seed {seed} complete',flush=True)
    if max_prediction_error > 1e-12:
        raise ValueError('classifier reference parity failed')
    manifest['max_prediction_absolute_error'] = max_prediction_error
    (args.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    with tarfile.open(args.output/'captures.tar.gz','w:gz') as bundle:
        for name,data in sorted(raw.items()):
            item = tarfile.TarInfo(name)
            item.size = len(data)
            bundle.addfile(item,io.BytesIO(data))
    for file, columns, data in (
        ('physical.csv','seed,fault,policy,cap_bytes,file_bytes,raw,pc1,context_raw,context_expected',results),
        ('scores.csv','seed,scenario,id,latency_ns,spe,true_fault',scores),
    ):
        with (args.output/file).open('w',newline='') as out:
            writer = csv.writer(out,lineterminator="\n")
            writer.writerow(columns.split(','))
            writer.writerows(data)

    if args.skip_latency:
        return
    run('./workload 500 65 normal off >/dev/null; exec ./workload 500 65 normal capture >/dev/null')
    with (args.output/'latency-10k.csv').open('w',newline='',buffering=1) as out:
        writer = csv.DictWriter(out,lineterminator='\n',fieldnames=('seed','mode','generated','dropped','p99_ns','host_elapsed_s'))
        writer.writeheader()
        for seed in range(81,86):
            for mode in (('off','capture') if seed%2 else ('capture','off')):
                _,metrics = capture(10000,seed,'normal',mode)
                writer.writerow({'seed':seed,'mode':mode,**metrics})
            print(f'QNX timing seed {seed} complete',flush=True)

    memory = run('set -eu; ./workload 4000 90 normal capture >/dev/null 2>/dev/null & '
                 'p=$!; sleep 1; pidin -p "$p" memory; wait "$p"')
    (args.output/'pidin-memory.txt').write_bytes(memory.stdout)


if __name__ == '__main__':
    main()
