"""Tiny read-only HTTP endpoint. Binds to loopback; no authentication."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Sequence

from .audit import audit
from .metrics import render
from .replica import Replica


def make_server(replicas: Sequence[Replica], port: int = 8080) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/health":
                self._send(200, '{"status":"ok"}', "application/json")
            elif self.path == "/consistency":
                self._send(200, json.dumps(audit(replicas)), "application/json")
            elif self.path == "/metrics":
                self._send(200, render(replicas), "text/plain; version=0.0.4")
            else:
                self._send(404, "not found", "text/plain")

        def _send(self, code: int, body: str, kind: str):
            payload = body.encode()
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
