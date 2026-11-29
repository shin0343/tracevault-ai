"""Compare whole-file byte ceilings on exactly the published input traces."""
import argparse
import csv
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile

parser=argparse.ArgumentParser()
parser.add_argument('archive',type=Path)
parser.add_argument('output',type=Path)
args=parser.parse_args()
root=Path(__file__).resolve().parents[1]/'benchmarks/calibrated'
m=json.loads((root/'model.json').read_text())
params=[str(m[k]) for k in ('mx','my','sx','sy','sign','limit','latency_limit_ns')]
with tempfile.TemporaryDirectory() as tmp, tarfile.open(root/'captures.tar.gz') as captures, args.output.open('x') as out:
    w=csv.writer(out)
    w.writerow(['seed','fault','policy','cap_bytes','file_bytes','raw','pc1','context_raw','context_expected'])
    for member in sorted(captures.getnames()):
        seed,fault,_=member.split('-')
        if int(seed)<40:
            continue
        data=captures.extractfile(member).read()
        for cap in (3200,12000):
            for policy in ('raw','ring','combined-ring','adaptive'):
                path=Path(tmp)/f'{member}-{cap}-{policy}.tv'
                subprocess.run([args.archive,'capture',path,str(cap),'400',policy,*params],input=data,check=True)
                read=subprocess.run([args.archive,'inspect',path],text=True,capture_output=True,check=True)
                rows=list(csv.DictReader(io.StringIO(read.stdout)))
                size=path.stat().st_size
                assert size<=cap
                recalled=sum(197<=int(r['id'])<=207 and r['tier']=='raw' for r in rows)
                w.writerow([seed,fault,policy,cap,size,sum(r['tier']=='raw' for r in rows),
                            sum(r['tier']=='pc1' for r in rows),recalled if fault!='normal' else 0,11 if fault!='normal' else 0])
