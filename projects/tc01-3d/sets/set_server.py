#!/usr/bin/env python3
"""TC01 3D set server: serves the project root and saves camera renders posted by sets/index.html.
  python3 sets/set_server.py [port]   (default 8963)
POST /save?set=<set>&cam=<cam>  body = PNG data URL  ->  references/locations/<set>/cams/<cam>.png
"""
import base64, os, re, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8963
SAFE = re.compile(r"^[A-Za-z0-9_-]+$")

class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def end_headers(self):
        self.send_header("Cache-Control", "no-store"); super().end_headers()
    def log_message(self, *a): pass
    def do_POST(self):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path != "/save" or not SAFE.match(q.get("set", "")) or not SAFE.match(q.get("cam", "")):
            self.send_response(400); self.end_headers(); return
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        data = base64.b64decode(body.split(",", 1)[1])
        d = os.path.join(ROOT, "references", "locations", q["set"], "cams"); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, q["cam"] + ".png"), "wb").write(data)
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")

ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
