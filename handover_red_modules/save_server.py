"""Tiny local helper so the plan page can save its feedback export into the project.

Listens on 127.0.0.1:8001 only. Accepts exactly one thing: POST /save with the markdown
body, written to handover_red_modules/red_modules_feedback.md (a timestamped copy goes
to handover_red_modules/feedback/). Nothing else is read or written.

Run: .venv/bin/python handover_red_modules/save_server.py
"""
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "red_modules_feedback.md"
ARCHIVE = HERE / "feedback"
MAX = 2 * 1024 * 1024
ALLOWED_ORIGINS = {"http://127.0.0.1:8000", "http://localhost:8000", "null"}  # null = page opened from disk


class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        origin = self.headers.get("Origin", "")
        if origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):
        if self.path != "/save":
            self.send_response(404); self._cors(); self.end_headers(); return
        n = int(self.headers.get("Content-Length", 0))
        if n <= 0 or n > MAX:
            self.send_response(413); self._cors(); self.end_headers(); return
        body = self.rfile.read(n).decode("utf-8")
        OUT.write_text(body, encoding="utf-8")
        ARCHIVE.mkdir(exist_ok=True)
        (ARCHIVE / f"red_modules_feedback_{datetime.now():%Y-%m-%d_%H-%M-%S}.md").write_text(body, encoding="utf-8")
        msg = f"saved {OUT.relative_to(HERE.parent)}".encode()
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(msg)))
        self.end_headers()
        self.wfile.write(msg)
        print(f"saved {len(body)} chars to {OUT}", flush=True)


if __name__ == "__main__":
    print("feedback save helper on http://127.0.0.1:8001 (POST /save)", flush=True)
    HTTPServer(("127.0.0.1", 8001), Handler).serve_forever()
