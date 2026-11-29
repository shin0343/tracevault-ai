"""Single-user loopback demo. Captures each run into its own directory."""
import argparse
import csv
from collections import deque
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import signal
import subprocess
import tempfile
import threading
import vault
import import_archive

parser = argparse.ArgumentParser()
parser.add_argument('binary',type=Path)
parser.add_argument('model',type=Path)
parser.add_argument('out',type=Path)
parser.add_argument('--port',type=int,default=8877)
parser.add_argument('--archive',type=Path,help='open a native archive from the target as the initial recording')
a = parser.parse_args()
imported = import_archive.load(a.binary.resolve().with_name('archive'),a.archive) if a.archive else None
model = json.loads(a.model.read_text())
a.out.mkdir(exist_ok=True,parents=True)
lock = threading.Lock()
state = dict(phase='idle',rows=[],archive=[])
proc = None

def run():
    global proc
    recent = deque(maxlen=1500)
    try:
        directory = Path(tempfile.mkdtemp(dir=a.out,prefix='session-'))
        db = directory/'vault.db'
        with subprocess.Popen([a.binary.resolve(),'1500','71','live','capture'],
                              text=True,stdout=subprocess.PIPE) as p:
            def records():
                global proc
                peak = 0
                for row in vault.decode(p.stdout):
                    recent.append([row[0], row[2]])
                    peak = max(peak,row[2])
                    with lock:
                        proc = p
                        state.update(phase='recording',rows=list(recent),peak=peak)
                    yield row
                if p.wait():
                    raise RuntimeError('workload exited unsuccessfully')
            vault.retain(records(),db,model,'adaptive',15000,expected=1500)
        with vault.sqlite3.connect(db) as conn:
            gaps = list(conn.execute('select * from gaps order by first_id'))
        with lock:
            proc = None
            state.update(phase='complete',expected=1500,archive=list(vault.timeline(db)),session=directory.name,gaps=gaps)
    except Exception as error:
        with lock:
            proc = None
            state.update(phase='failed',error=str(error))

def comparison():
    base = Path(__file__).resolve().parents[1]/'benchmarks/calibrated'
    groups = {}
    for name in ('results.csv','combined-ring.csv'):
        with (base/name).open() as f:
            for r in csv.DictReader(f):
                if r['budget']=='3200' and r['scenario']!='normal':
                    key = r.get('policy','combined-ring')
                    values=groups.setdefault(key,dict(delay=0,compute=0,drift=0))
                    values[r['scenario']]+=int(r['raw_recalled'])
    return [[key,*values.values()] for key,values in groups.items()]


class Handler(BaseHTTPRequestHandler):
    def send(self,status,kind,data):
        self.send_response(status)
        self.send_header('Content-Type',kind)
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path=='/':
            self.send(200,'text/html; charset=utf-8',Path(__file__).with_name('viewer.html').read_bytes())
        elif self.path=='/comparison':
            self.send(200,'application/json',json.dumps(comparison()).encode())
        elif self.path=='/example':
            self.send(200,'application/json',json.dumps(imported).encode() if imported else Path(__file__).with_name('example.json').read_bytes())
        elif self.path=='/state':
            with lock:
                data=json.dumps(state).encode()
            self.send(200,'application/json',data)
        else:
            self.send_error(404)
    def do_POST(self):
        if self.headers.get('Origin') != f'http://127.0.0.1:{self.server.server_port}':
            return self.send_error(403)
        with lock:
            if self.path=='/start' and state['phase'] in ('idle','complete','failed'):
                state.clear()
                state.update(phase='starting',rows=[],archive=[],gaps=[])
                threading.Thread(target=run,daemon=True).start()
            elif self.path=='/inject' and proc and proc.poll() is None:
                proc.send_signal(signal.SIGUSR1)
            else:
                return self.send_error(409)
        self.send(200,'application/json',b'{}')
if __name__=='__main__':
    server=HTTPServer(('127.0.0.1',a.port),Handler)
    print(f'Open http://127.0.0.1:{server.server_port}',flush=True)
    server.serve_forever()
