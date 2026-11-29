import csv
import io
import math
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import vault
import tempfile

exe, workload = sys.argv[1:]
with tempfile.TemporaryDirectory() as temp:
    files = []
    for i,scenario in enumerate(('normal','normal','drift')):
        path = Path(temp)/str(i)
        with path.open('w') as f:
            subprocess.run([workload,'100',str(i),scenario,'capture'],stdout=f,check=True)
        files.append(path)
    m = vault.fit(*files[:2])
    cmd = [exe]+[str(m[k]) for k in ('mx','my','sx','sy','sign','limit')]
    with files[2].open() as f:
        out = subprocess.run(cmd,stdin=f,check=True,capture_output=True,text=True)
    rows = list(csv.DictReader(io.StringIO(out.stdout)))
    assert len(rows)==100
    for data,row in zip(vault.read(files[2]),rows):
        pc,score = vault.project(data,m)
        x,y = vault.reconstruct(pc,m)
        for expected,key in zip((pc,score,x,y),('pc1','spe','reconstructed_x','reconstructed_y')):
            assert math.isclose(float(row[key]),expected,abs_tol=1e-13,rel_tol=1e-13)
    assert subprocess.run(cmd,input='invalid\n',text=True).returncode!=0
