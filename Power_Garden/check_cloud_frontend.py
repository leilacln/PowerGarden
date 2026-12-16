"""Exercise the cloud component against real Python calculations and a fake host."""
import json
import os
from pathlib import Path
import subprocess
import threading
from launch import LocalServer, Handler
from cloud_api import handle_packet


class CloudHandler(Handler):
    def do_POST(self):
        if self.path != '/cloud':
            return super().do_POST()
        try:
            length = int(self.headers.get('Content-Length', 0))
            if not 0 < length < 100000:
                raise ValueError('Invalid request size.')
            self.send(200, handle_packet(json.loads(self.rfile.read(length))))
        except (ValueError, TypeError, OverflowError) as exc:
            self.send(400, {'error': str(exc)})


if __name__ == '__main__':
    server = LocalServer(('127.0.0.1', 0), CloudHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        env = {**os.environ, 'FLOW_TEST_URL': f'http://127.0.0.1:{server.server_port}'}
        result = subprocess.run(['node', str(Path(__file__).with_name('cloud_frontend_checks.cjs'))], env=env)
    finally:
        server.shutdown()
        server.server_close()
    raise SystemExit(result.returncode)
