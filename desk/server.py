"""Run the Approval Desk:  python -m desk.server  then open http://127.0.0.1:8000

Uses only Python's standard library, so there is nothing to install.
It listens on this computer only (127.0.0.1), so nobody else can reach it.
"""

# Lets this file run on Python 3.9 too, the version a Mac ships as python3.
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import arena, core

STATIC = Path(__file__).parent / "static"
PAGES = {"/": "desk.html", "/arena": "arena.html"}  # only these files are ever served
HOST, PORT = "127.0.0.1", 8000


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, content_type):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, payload, status=200):
        self.send(status, json.dumps(payload), "application/json")

    def read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return {}
        return body if isinstance(body, dict) else {}

    def do_GET(self):
        if self.path in PAGES:
            page = STATIC / PAGES[self.path]
            if page.exists():
                self.send(200, page.read_bytes(), "text/html; charset=utf-8")
            else:
                self.send(404, "This page is not built yet.", "text/plain; charset=utf-8")
        elif self.path == "/api/accounts":
            self.send_json(core.accounts())
        elif self.path == "/api/cases":
            self.send_json(core.all_cases())
        elif self.path == "/api/arena/questions":
            self.send_json(arena.questions())
        else:
            self.send(404, "Not found", "text/plain; charset=utf-8")

    def do_POST(self):
        body = self.read_json()
        if self.path == "/api/arena/run":
            self.send_json(arena.run(body.get("answers")))
        elif self.path == "/api/case":
            self.send_json(core.new_case(body.get("message", ""), body.get("customer_id")))
        elif self.path == "/api/decide":
            case = core.decide(body.get("case_id"), body.get("key"), body.get("approve"))
            if case is None:
                self.send_json({"error": "no such case or action"}, 404)
            else:
                self.send_json(case)
        else:
            self.send(404, "Not found", "text/plain; charset=utf-8")

    def log_message(self, format, *args):  # keep the terminal quiet
        pass


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Approval Desk running at http://{HOST}:{PORT}  (press Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
