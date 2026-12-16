"""Optional frontend/HTTP integration check. Needs Node.js 18+ and npm install (development only).
The small DOM harness checks UI behavior; it does not verify browser layout.
"""
import os
from pathlib import Path
import shutil
import subprocess
import threading
from launch import LocalServer, Handler
root=Path(__file__).resolve().parent
if not shutil.which('node'):
 raise SystemExit('Optional check requires Node.js 18 or newer.')
server=LocalServer(('127.0.0.1',0),Handler)
thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
try:
 env={**os.environ,'FLOW_TEST_URL':f'http://127.0.0.1:{server.server_port}'}
 result=subprocess.run(['node',str(root/'frontend_checks.cjs')],env=env)
finally:
 server.shutdown();server.server_close();thread.join()
raise SystemExit(result.returncode)
