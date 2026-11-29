"""Run paired host experiments. Keeps every input, run metric and model."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import sqlite3
import subprocess
import sys
import time
import vault

parser = argparse.ArgumentParser()
parser.add_argument('workload',type=Path)
parser.add_argument('out',type=Path)
args = parser.parse_args()
out = args.out
out.mkdir(parents=True,exist_ok=False)
n = 400
metrics = []
def record(seed, scenario, mode):
    file = out/f'{seed}-{scenario}-{mode}.csv'
    begin = time.perf_counter()
    with file.open('w') as f:
        run = subprocess.run([args.workload.resolve(),str(n),str(seed),scenario,mode],
                             stdout=f,stderr=subprocess.PIPE,text=True,check=True,
                             env=dict(os.environ,TRACEVAULT_BENCH='1'))
    elapsed = time.perf_counter()-begin
    metrics.append(dict(seed=seed,scenario=scenario,mode=mode,events_s=n/elapsed,
                        **{k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',run.stderr)}))
    return file

model = vault.fit(record(11,'normal','capture'),record(22,'normal','capture'))
(out/'model.json').write_text(json.dumps(model,indent=2))
with (out/'results.csv').open('w') as f:
    table = csv.writer(f)
    table.writerow(['seed','scenario','policy','budget','used','db_bytes','raw_recalled','incident_events','raw','pc1','lost'])
    for seed in (41,42,43):
        for scenario in ('normal','delay','compute','drift'):
            modes = ('off','capture') if seed%2 else ('capture','off')
            for mode in modes:
                path = record(seed,scenario,mode)
                if mode=='capture':
                    capture=path
            for budget in (n*4,n*8):
                for policy in vault.POLICIES:
                    dbfile = out/f'{seed}-{scenario}-{budget}-{policy}.db'
                    vault.retain(capture,dbfile,model,policy,budget)
                    rows = list(vault.timeline(dbfile))
                    tiers = [r[3] for r in rows]
                    truth = set(range(n//2-3,n//2+8)) if scenario!='normal' else set()
                    recall = sum(r[0] in truth and r[3]=='raw' for r in rows)
                    with sqlite3.connect(dbfile) as db:
                        used, = db.execute('select used from run').fetchone()
                    table.writerow((seed,scenario,policy,budget,used,dbfile.stat().st_size,recall,len(truth),
                                    *(tiers.count(t) for t in ('raw','pc1','lost'))))
(out/'metrics.json').write_text(json.dumps(metrics,indent=2))
(out/'manifest.json').write_text(json.dumps(dict(platform=platform.system(),arch=platform.machine(),
    os=platform.release(),python=sys.version,sqlite=sqlite3.sqlite_version,events=n,
    binary_sha256=hashlib.sha256(args.workload.read_bytes()).hexdigest(),
    seed_train=11,seed_calibration=22,seed_eval=[41,42,43],
    p99='nearest-rank ns from input generation through optional enqueue, excludes periodic sleep',
    throughput='end-to-end including process start, flush, and pacing',
    recall='raw events in five injected iterations and three surrounding iterations on either side'),indent=2))
