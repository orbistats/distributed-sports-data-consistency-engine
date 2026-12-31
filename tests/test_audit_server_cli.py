import contextlib
import io
import json
import threading
import urllib.request

from consistency_engine.__main__ import main
from consistency_engine.audit import audit, timeline
from consistency_engine.server import make_server
from tests.helpers import TempCase, rec


class AuditTests(TempCase):
    def test_reports_divergence_and_lag(self):
        a, b, c = self.cluster()
        for replica in (a, b, c):
            replica.apply(rec(t=10))
        a.apply(rec(t=40, home=1))
        report = audit([a, b, c])
        self.assertEqual(report["divergent_keys"], 1)
        self.assertEqual(report["max_version_lag_seconds"], 30)
        self.assertEqual(report["consistency_ratio"], 0.0)
        self.assertEqual(len(timeline([a, b, c], "SYN-1")), 4)

    def test_http_endpoints(self):
        cluster = self.cluster()
        server = make_server(cluster, port=0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f"http://127.0.0.1:{server.server_address[1]}"
        for path, expected in (("/health", "ok"), ("/consistency", "divergent_keys"),
                               ("/metrics", "consistency_ratio")):
            with urllib.request.urlopen(base + path, timeout=5) as response:
                self.assertIn(expected, response.read().decode())

    def test_cli_load_repair_audit(self):
        def run(*args):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                main(["--dir", self.path("cli"), *args])
            return out.getvalue()

        run("load", "samples/synthetic_messages.json")
        self.assertGreater(json.loads(run("audit"))["divergent_keys"], 0)
        run("repair")
        self.assertEqual(json.loads(run("audit"))["divergent_keys"], 0)
