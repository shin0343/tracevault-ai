"""Build an inspectable snapshot from a CRC-verified native archive."""
import csv
import io
from pathlib import Path
import re
import subprocess


def load(binary, source):
    checked = subprocess.run([binary, 'inspect', source], capture_output=True, text=True)
    if checked.returncode:
        raise ValueError(checked.stderr.strip())
    archive = []
    for r in csv.DictReader(io.StringIO(checked.stdout)):
        raw = r['tier']=='raw'
        values = [float(r['x']),float(r['y'])]
        if raw:
            values = [int(r['latency_ns']),*values,float(r['probability'])]
        archive.append([int(r['id']),int(r['time_ns']),int(r['trigger']),r['tier'],values])
    summary = {k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',checked.stderr)}
    source_missing = summary['source_missing']
    discarded = summary['policy_discarded']
    return dict(phase='imported',session=Path(source).name,archive=archive,
                rows=[[r[0],r[4][0]] for r in archive if r[3]=='raw'],
                expected=len(archive)+source_missing+discarded,
                missing=source_missing,discarded=discarded)
