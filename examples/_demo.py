import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from consistency_engine import Replica  # noqa: E402


def cluster(folder=None, count=3):
    folder = folder or tempfile.mkdtemp(prefix="consistency-")
    return [Replica(f"r{i}", str(Path(folder) / f"r{i}.db")) for i in range(1, count + 1)]
