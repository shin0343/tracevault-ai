"""Archive round trip, real process interruption and byte budget edge cases."""
import csv
import io
from pathlib import Path
import subprocess
import sys
import tempfile

exe=sys.argv[1]
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'trace.tv'
    lines=['id,time_ns,latency_ns,x,y,probability']+[f'{i},{i},20,0.5,0.5,0.8' for i in range(100)]
    data=('\n'.join(lines)+'\n').encode()
    args=[exe,'capture',path,'600','103','raw','0','0','1','1','1','1','5000']
    subprocess.run(args,input=data,check=True)
    size=path.stat().st_size
    assert size<=600
    result=subprocess.run([exe,'inspect',path],capture_output=True,text=True,check=True)
    rows=list(csv.DictReader(io.StringIO(result.stdout)))
    assert len(rows)==9 and 'source_missing=3 policy_discarded=91' in result.stderr
    assert float(rows[-1]['probability'])==0.8
    assert subprocess.run(args,input=data,capture_output=True).returncode
    damaged=bytearray(path.read_bytes());damaged[78]^=1
    bad=path.with_suffix('.damaged');bad.write_bytes(damaged)
    result=subprocess.run([exe,'inspect',bad],capture_output=True)
    assert result.returncode and b'corrupt' in result.stderr
    interrupted=path.with_suffix('.partial');args[2:5]=[interrupted,'500000','100000']
    proc=subprocess.Popen(args,stdin=subprocess.PIPE)
    proc.stdin.write((lines[0]+'\n').encode())
    for i in range(10000):
        proc.stdin.write(f'{i},{i},20,.5,.5,.8\n'.encode())
    proc.stdin.flush()
    proc.kill();proc.wait();proc.stdin.close()
    result=subprocess.run([exe,'inspect',interrupted],capture_output=True,text=True)
    assert result.returncode and len(result.stdout.splitlines())>1
    assert 'footer' in result.stderr or 'truncated' in result.stderr

    # Two separated incidents must protect their own raw context under a fixed
    # budget. A zero routine allocation trades reduced samples for raw slots.
    observations = [lines[0]] + [
        f'{i},{i},{6000 if i in (25,75) else 20},0.5,0.5,0.8' for i in range(100)
    ]
    observations = ('\n'.join(observations)+'\n').encode()
    guarded = path.with_suffix('.guarded')
    subprocess.run([exe,'capture',guarded,'880','100','adaptive',
                    '0','0','1','1','1','1','5000','0'],input=observations,check=True)
    checked = subprocess.run([exe,'inspect',guarded],capture_output=True,text=True,check=True)
    retained = list(csv.DictReader(io.StringIO(checked.stdout)))
    assert {int(row['id']) for row in retained} == set(range(22,29)) | set(range(72,79))
    assert all(row['tier']=='raw' for row in retained)
    assert guarded.stat().st_size <= 880
