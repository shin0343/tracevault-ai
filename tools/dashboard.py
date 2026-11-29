"""Single-user loopback demo. Captures each run into its own directory."""
import argparse
from collections import deque
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import signal
import subprocess
import tempfile
import threading
import vault

parser = argparse.ArgumentParser()
parser.add_argument('binary',type=Path)
parser.add_argument('model',type=Path)
parser.add_argument('out',type=Path)
parser.add_argument('--port',type=int,default=8877)
a = parser.parse_args()
model = json.loads(a.model.read_text())
a.out.mkdir(exist_ok=True,parents=True)
lock = threading.Lock()
state = dict(phase='idle',rows=[],archive=[])
proc = None

def run():
    global proc
    recent = deque(maxlen=80)
    try:
        directory = Path(tempfile.mkdtemp(dir=a.out,prefix='session-'))
        source = directory/'trace.csv'
        with subprocess.Popen([a.binary.resolve(),'1500','71','live','capture'],
                              text=True,stdout=subprocess.PIPE) as p, source.open('w') as f:
            for i,line in enumerate(p.stdout):
                f.write(line)
                if i:
                    seq,ts,lat,*_ = line.strip().split(',')
                    recent.append([int(seq),int(lat)])
                    with lock:
                        proc = p
                        state.update(phase='recording',rows=list(recent))
            if p.wait():
                raise RuntimeError('workload exited unsuccessfully')
        with lock:
            proc = None
            state.update(phase='saving')
        db = directory/'vault.db'
        vault.retain(source,db,model,'adaptive',15000)
        with lock:
            state.update(phase='complete',archive=list(vault.timeline(db)),session=directory.name)
    except Exception as error:
        with lock:
            proc = None
            state.update(phase='failed',error=str(error))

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
                state.update(phase='starting',rows=[],archive=[])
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
