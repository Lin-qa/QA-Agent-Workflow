"""Fictional service. Two revisions share a PUT and GET contract."""
import json
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread


def save(value, fixed):
    # The first revision only trims during validation.
    clean = value.strip()
    if not clean:
        return 422, None
    return 200, clean if fixed else value


@contextmanager
def service(fixed):
    profiles = {}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, code, obj):
            self.send_response(code)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(obj).encode())

        def do_PUT(self):
            obj = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            status, value = save(obj['name'], fixed)
            if value is not None:
                profiles[self.path] = value
            self.reply(status, {'saved': status == 200})

        def do_GET(self):
            self.reply(200, {'name': profiles.get(self.path, '初始值')})

    with HTTPServer(('127.0.0.1', 0), Handler) as server:
        thread = Thread(target=server.serve_forever, kwargs={'poll_interval': .02})
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            thread.join()
