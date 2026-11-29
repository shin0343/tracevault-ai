"""Replay classifier outputs from raw incident inputs and measure numeric error."""
import argparse
import json
import math
from pathlib import Path
import re
import vault

parser = argparse.ArgumentParser()
parser.add_argument('db',type=Path)
parser.add_argument('first',type=int)
parser.add_argument('last',type=int)
args=parser.parse_args()
if args.last < args.first:
    parser.error('last must be >= first')
header=(Path(__file__).resolve().parents[1]/'src/weights.hpp').read_text()
weights=list(map(float,re.search(r'\{(.*?)\}',header)[1].split(',')))
count=0
error=0.
for seq,ts,trigger,tier,values in vault.timeline(args.db):
    if args.first<=seq<=args.last and tier=='raw':
        latency,x,y,p=values
        computed=1/(1+math.exp(-(weights[0]*x+weights[1]*y+weights[2])))
        error=max(error,abs(computed-p))
        count+=1
print(json.dumps(dict(raw_replayed=count,unavailable=args.last-args.first+1-count,max_error=error if count else None)))
raise SystemExit(0 if count and error<1e-12 else 1)
