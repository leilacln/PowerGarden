"""Dependency-free local UI. Run: python launch.py; open http://127.0.0.1:8501.

Python owns all thermodynamic calculations; the browser renders the results.
The server binds to loopback only and reads no arbitrary filesystem paths.
"""
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import json
import argparse
import socket
import sys
import threading
import traceback
import urllib.request
import webbrowser
from model import Inputs, solve
from missions import MISSIONS, evaluate, observations


class Handler(BaseHTTPRequestHandler):
    def send(self,code,payload,kind='application/json'):
        raw=payload if isinstance(payload,bytes) else payload.encode('utf-8') if isinstance(payload,str) else json.dumps(payload,allow_nan=False).encode('utf-8')
        self.send_response(code)
        content_type=kind+'; charset=utf-8' if kind.startswith('text/') or kind=='application/json' else kind
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        route=self.path.split('?',1)[0]
        font_files={
            '/assets/fonts/VCR_OSD_MONO_1.001.ttf': 'VCR_OSD_MONO_1.001.ttf',
            '/assets/fonts/FlowSans.woff': 'FlowSans.woff',
            '/assets/fonts/FlowDisplay.woff': 'FlowDisplay.woff',
            '/assets/fonts/FlowMono.woff': 'FlowMono.woff',
        }
        if route in font_files:
            try:
                raw=(Path(__file__).parent/'assets'/'fonts'/font_files[route]).read_bytes()
            except OSError:
                self.send(404,{'error':'Font unavailable. Extract the full project folder.'})
                return
            self.send(200,raw,'font/ttf' if font_files[route].endswith('.ttf') else 'font/woff')
        elif route in ['/assets/pixel_landscape.svg', '/assets/hero_plant.svg', '/assets/flowers/sunflower.svg', '/assets/flowers/clover.svg', '/assets/flowers/snowdrop.svg', '/assets/flowers/daisy.svg', '/assets/flowers/poppy.svg', '/assets/flowers/iris.svg']:
            # Explicit asset allowlist; replacement SVGs use the same filenames.
            try:
                raw=(Path(__file__).parent/route.lstrip('/')).read_bytes()
            except OSError:
                self.send(404,{'error':'Visual asset unavailable. Extract the entire project.'})
                return
            self.send(200,raw,'image/svg+xml')
        elif route in ['/', '/index.html']:
            try:
                # Send original UTF-8 bytes; never depend on the Windows locale.
                raw=Path(__file__).with_name('index.html').read_bytes()
            except OSError as exc:
                traceback.print_exc()
                self.send(500,'Cannot read index.html. Extract the entire ZIP into a regular folder.\n'+str(exc),'text/plain')
                return
            self.send(200,raw,'text/html')
        else:
            self.send(404,{'error':'Not found'})

    def do_POST(self):
        if self.path != '/solve':
            self.send(404,{'error':'Not found'})
            return
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=10000:
                raise ValueError('Invalid request size.')
            supplied=json.loads(self.rfile.read(n))
            if not isinstance(supplied,dict):
                raise ValueError('Expected an input object.')
            x=Inputs(**{key:float(value) for key,value in supplied.items()})
            r=solve(x)
            self.send(200,{'inputs':asdict(x),'result':r,
                           'missions':{name:{'description':desc,'checks':evaluate(name,r),'observations':observations(name,r)} for name,desc in MISSIONS.items()}})
        except (ValueError,TypeError,OverflowError) as exc:
            self.send(400,{'error':str(exc)})


class LocalServer(HTTPServer):
    # Windows otherwise permits multiple listeners to bind the same port in
    # some reuse configurations. Use an exclusive socket and a fresh port.
    allow_reuse_address=False

    def server_bind(self):
        if sys.platform=='win32':
            self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()


def check_server(url):
    """Check both real HTTP endpoints, bypassing proxy environment settings."""
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(url,timeout=8) as response:
        if b'Steady Flow Lab' not in response.read():
            raise RuntimeError('The address returned an unexpected page.')
    request=urllib.request.Request(url+'solve',b'{}',{'Content-Type':'application/json'})
    with opener.open(request,timeout=8) as response:
        result=json.load(response)['result']
    if abs(result['net_kw']-176.381685462983)>1e-6:
        raise RuntimeError('The Python model returned an unexpected baseline result.')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8501,help='Default 8501 keeps browser saves at the same address; use 0 for a free port.')
    parser.add_argument('--no-browser',action='store_true')
    args=parser.parse_args()
    print('Steady Flow Lab - Power Garden v4',flush=True)
    print('Project: '+str(Path(__file__).resolve().parent),flush=True)
    try:
        page=Path(__file__).with_name('index.html').read_bytes()
        page.decode('utf-8')
        solve(Inputs())
        try:
            server=LocalServer(('127.0.0.1',args.port),Handler)
        except OSError:
            if args.port != 8501:
                raise
            server=LocalServer(('127.0.0.1',0),Handler)
            print('Port 8501 is busy. Using another address; browser saves are specific to each address. Restore a garden backup to move your progress.',flush=True)
    except Exception:
        traceback.print_exc()
        return 1
    url=f'http://127.0.0.1:{server.server_port}/'
    print('Open: '+url,flush=True)
    print('Keep this terminal open. Press Ctrl+C to stop.',flush=True)

    def verify_and_open():
        try:
            check_server(url)
            print('STARTUP CHECK PASSED: page and Python calculations both respond.',flush=True)
            if not args.no_browser:
                webbrowser.open(url)
        except Exception:
            print('STARTUP CHECK FAILED. Please share the following error:',flush=True)
            traceback.print_exc()

    threading.Thread(target=verify_and_open,daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nServer stopped.',flush=True)
    finally:
        server.server_close()
    return 0


if __name__=='__main__':
    raise SystemExit(main())
