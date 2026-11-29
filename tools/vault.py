"""Stream a workload capture through a calibrated, budgeted retention policy."""
import argparse
from collections import deque
import csv
import json
import math
import os
import tempfile
from pathlib import Path
import sqlite3
import statistics
import struct
import zlib

COLUMNS = 'id time_ns latency_ns x y probability'.split()
RAW = struct.Struct('<Qddd')  # duration, sensor channels, prediction
PC = struct.Struct('<f')
POLICIES = ('raw', 'sample', 'ring', 'anomaly', 'adaptive')


def read(path):
    with open(path) as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != COLUMNS:
            raise ValueError('unsupported event schema')
        last_id = last_time = -1
        for r in rows:
            seq, time, latency = (int(r[k]) for k in COLUMNS[:3])
            x, y, p = (float(r[k]) for k in COLUMNS[3:])
            if (seq <= last_id or time < last_time or min(time, latency) < 0
                    or not all(map(math.isfinite, (x,y,p))) or not 0 <= p <= 1):
                raise ValueError('invalid event')
            last_id, last_time = seq, time
            yield seq, time, latency, x, y, p


def fit(train, calibration):
    events = list(read(train))
    x, y = zip(*[r[3:5] for r in events])
    mx, my = statistics.mean(x), statistics.mean(y)
    sx, sy = statistics.stdev(x), statistics.stdev(y)
    # Standardized two-variable covariance has equal diagonal elements.
    # Its leading eigenvector is (1, sign(covariance)) / sqrt(2).
    sign = 1 if sum((a-mx)*(b-my) for a,b in zip(x,y)) >= 0 else -1
    model = dict(version=1, features=['x','y'], mx=mx, my=my, sx=sx, sy=sy, sign=sign)
    held_out = list(read(calibration))
    latencies = sorted(r[2] for r in held_out)
    model['latency_limit_ns'] = max(1, latencies[math.ceil(.995*len(latencies))-1])
    scores = sorted(project(r, model)[1] for r in held_out)
    model['limit'] = scores[math.ceil(.995*len(scores))-1]
    return model


def project(row, m):
    a, b = (row[3]-m['mx'])/m['sx'], (row[4]-m['my'])/m['sy']*m['sign']
    return (a+b)/math.sqrt(2), (a-b)**2/2


def reconstruct(pc, m):
    z = pc/math.sqrt(2)
    return m['mx']+z*m['sx'], m['my']+z*m['sign']*m['sy']


def retain(source, output, model, policy, budget):
    if budget < 0 or policy not in POLICIES or model['version'] != 1 or model['features'] != ['x','y']:
        raise ValueError('invalid retention configuration')
    # Exclusive creation protects existing recordings, including during retries.
    if Path(output).exists():
        raise FileExistsError(output)
    fd, staging = tempfile.mkstemp(dir=Path(output).parent, prefix='.tracevault-')
    os.close(fd)
    db = sqlite3.connect(staging)
    try:
        with db:
            db.execute('BEGIN')
            db.execute('create table run(model text, policy text, budget integer, used integer)')
            db.execute('create table events(id integer primary key, time_ns integer, trigger integer, tier text, payload blob, crc integer)')
            used = routine = 0
            pending = deque()
            last_trigger = -100
            def save(item):
                nonlocal used, routine
                row, pc, trigger, protect = item
                seq = row[0]
                raw = (policy == 'raw' or policy == 'sample' and seq % 8 == 0 or protect)
                tier, payload = 'lost', b''
                if raw:
                    tier, payload = 'raw', RAW.pack(*row[2:])
                elif policy == 'adaptive':
                    tier, payload = 'pc1', PC.pack(pc)
                if (used+len(payload) > budget or
                    policy == 'adaptive' and not protect and routine+len(payload) > budget//2):
                    tier, payload = 'lost', b''
                used += len(payload)
                if not protect:
                    routine += len(payload)
                db.execute('insert into events values(?,?,?,?,?,?)',
                           (seq,row[1],int(trigger),tier,payload,zlib.crc32(payload)))
            for row in read(source):
                pc, score = project(row, model)
                trigger = row[2] > model['latency_limit_ns'] or (policy in ('adaptive','anomaly') and score > model['limit'])
                context = policy in ('adaptive','ring')
                if trigger:
                    last_trigger = row[0]
                    if context:
                        for item in pending:
                            item[3] |= row[0]-item[0][0] <= 3
                protect = context and row[0]-last_trigger <= 3 or policy == 'anomaly' and trigger
                pending.append([row,pc,trigger,protect])
                if len(pending)>3:
                    save(pending.popleft())
            for item in pending:
                save(item)
            db.execute('insert into run values(?,?,?,?)',(json.dumps(model),policy,budget,used))
        db.close()
        os.link(staging, output)
    finally:
        db.close()
        os.unlink(staging)


def timeline(path):
    with sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro', uri=True) as db:
        model = json.loads(db.execute('select model from run').fetchone()[0])
        for seq,time,trigger,tier,blob,crc in db.execute('select * from events order by id'):
            if zlib.crc32(blob) != crc:
                raise ValueError(f'checksum mismatch at {seq}')
            values = RAW.unpack(blob) if tier == 'raw' else (
                reconstruct(PC.unpack(blob)[0],model) if tier == 'pc1' else ())
            yield seq,time,trigger,tier,values


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='cmd',required=True)
    fit_cmd = sub.add_parser('fit')
    for arg in ('train','calibration'):
        fit_cmd.add_argument(arg)
    store = sub.add_parser('retain')
    for arg in ('capture','db','model'):
        store.add_argument(arg)
    store.add_argument('policy',choices=POLICIES)
    store.add_argument('budget',type=int)
    sub.add_parser('inspect').add_argument('db')
    args = parser.parse_args()
    if args.cmd == 'fit':
        print(json.dumps(fit(args.train,args.calibration),indent=2))
    elif args.cmd == 'retain':
        retain(args.capture,args.db,json.loads(Path(args.model).read_text()),args.policy,args.budget)
    else:
        for event in timeline(args.db):
            print(json.dumps(event))
