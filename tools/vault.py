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
POLICIES = ('raw', 'sample', 'ring', 'anomaly', 'adaptive', 'combined-ring')


def read(path):
    with open(path) as f:
        yield from decode(f)


def decode(lines):
    rows = csv.DictReader(lines)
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


def checksum(seq, timestamp, trigger, tier, payload):
    header = struct.pack('<QQB', seq, timestamp, int(trigger))
    return zlib.crc32(header + tier.encode('ascii') + payload)


def retain(source, output, model, policy, budget, expected=None):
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
            db.execute('pragma user_version=2')
            db.execute('create table gaps(first_id integer, last_id integer)')
            next_id = 0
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
                           (seq,row[1],int(trigger),tier,payload,checksum(seq,row[1],trigger,tier,payload)))
            records = read(source) if isinstance(source, (str,Path)) else source
            for row in records:
                if next_id < row[0]:
                    db.execute('insert into gaps values(?,?)',(next_id,row[0]-1))
                next_id = row[0]+1
                pc, score = project(row, model)
                trigger = row[2] > model['latency_limit_ns'] or (policy in ('adaptive','anomaly','combined-ring') and score > model['limit'])
                context = policy in ('adaptive','ring','combined-ring')
                if trigger:
                    last_trigger = row[0]
                    if context:
                        for item in pending:
                            item[3] |= row[0]-item[0][0] <= 3
                protect = context and row[0]-last_trigger <= 3 or policy == 'anomaly' and trigger
                pending.append([row,pc,trigger,protect])
                if len(pending)>3:
                    save(pending.popleft())
            if expected is not None:
                if expected < next_id:
                    raise ValueError('producer count smaller than observed sequence')
                if next_id < expected:
                    db.execute('insert into gaps values(?,?)',(next_id,expected-1))
            for item in pending:
                save(item)
            db.execute('create index event_time on events(time_ns, id)')
            db.execute('create index event_trigger on events(id) where trigger = 1')
            db.execute('insert into run values(?,?,?,?)',(json.dumps(model),policy,budget,used))
        db.close()
        os.link(staging, output)
    finally:
        db.close()
        os.unlink(staging)


def incidents(path):
    with sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro', uri=True) as db:
        last_event, = db.execute('select max(id) from events').fetchone()
        first = last = None
        for trigger, in db.execute('select id from events where trigger = 1 order by id'):
            if last is not None and trigger - last > 7:
                yield max(0, first-3), min(last_event, last+3)
                first = None
            if first is None:
                first = trigger
            last = trigger
        if first is not None:
            yield max(0, first-3), min(last_event, last+3)


def timeline(path, first_id=None, last_id=None, start_ns=None, end_ns=None):
    with sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro', uri=True) as db:
        version, = db.execute('pragma user_version').fetchone()
        model = json.loads(db.execute('select model from run').fetchone()[0])
        bounds = (('id >= ?',first_id),('id <= ?',last_id),
                  ('time_ns >= ?',start_ns),('time_ns <= ?',end_ns))
        conditions = [(clause,value) for clause,value in bounds if value is not None]
        query = 'select * from events'
        if conditions:
            query += ' where ' + ' and '.join(clause for clause,_ in conditions)
        for seq,time,trigger,tier,blob,crc in db.execute(query+' order by id',
                                                        [v for _,v in conditions]):
            actual = checksum(seq,time,trigger,tier,blob) if version == 2 else zlib.crc32(blob)
            if actual != crc:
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
    store.add_argument('--expected',type=int,help='total generated event count including source drops')
    sub.add_parser('gaps').add_argument('db')
    sub.add_parser('incidents').add_argument('db')
    inspect = sub.add_parser('inspect')
    inspect.add_argument('db')
    for bound in ('first-id','last-id','start-ns','end-ns'):
        inspect.add_argument('--'+bound,type=int)
    args = parser.parse_args()
    if args.cmd == 'fit':
        print(json.dumps(fit(args.train,args.calibration),indent=2))
    elif args.cmd == 'retain':
        retain(args.capture,args.db,json.loads(Path(args.model).read_text()),args.policy,args.budget,args.expected)
    elif args.cmd == 'gaps':
        with sqlite3.connect(Path(args.db).resolve().as_uri()+'?mode=ro', uri=True) as db:
            for first,last in db.execute('select * from gaps order by first_id'):
                print(json.dumps(dict(first_id=first,last_id=last)))
    elif args.cmd == 'incidents':
        for first,last in incidents(args.db):
            print(json.dumps(dict(first_id=first,last_id=last)))
    else:
        for event in timeline(args.db,args.first_id,args.last_id,args.start_ns,args.end_ns):
            print(json.dumps(event))
