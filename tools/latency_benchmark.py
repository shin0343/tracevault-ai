"""Five paired 10k-event normal runs. Time spans generation through enqueue."""
import csv
import os
from pathlib import Path
import re
import subprocess
import sys
import time
binary=Path(sys.argv[1]).resolve()
writer=csv.writer(sys.stdout)
writer.writerow(('seed','mode','generated','dropped','p99_ns','elapsed_s'))
for mode in ('off','capture'):
    subprocess.run([binary,'500','65','normal',mode],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
for seed in range(81,86):
    for mode in (('off','capture') if seed%2 else ('capture','off')):
        start=time.perf_counter()
        run=subprocess.run([binary,'10000',str(seed),'normal',mode],stdout=subprocess.DEVNULL,
                           stderr=subprocess.PIPE,text=True,env=dict(os.environ,TRACEVAULT_BENCH='1'),check=True)
        metrics=dict(re.findall(r'(\w+)=(\d+)',run.stderr))
        writer.writerow((seed,mode,metrics['generated'],metrics['dropped'],metrics['p99_ns'],time.perf_counter()-start))
