import os
import tempfile
import unittest

from consistency_engine import Record, Replica


def rec(key="SYN-1", t=100, mid=1, home=0, away=0, status="live"):
    return Record.build(key, t, mid, {
        "status": status,
        "score": {"totalHomeScore": home, "totalAwayScore": away}})


class TempCase(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)

    def path(self, name):
        return os.path.join(self._dir.name, name)

    def cluster(self, count=3):
        return [Replica(f"r{i}", self.path(f"r{i}.db")) for i in range(1, count + 1)]
