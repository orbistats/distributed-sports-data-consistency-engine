"""Live ingest. Needs ORBISTATS_BASE_URL and ORBISTATS_KEY for your account."""
import os

from _demo import cluster

from consistency_engine import Coordinator
from consistency_engine.audit import audit
from consistency_engine.ingest import Checkpoints, Ingestor
from consistency_engine.orbistats import FeedClient, OrbistatsSource
from consistency_engine.retry import retry

base, key = os.environ.get("ORBISTATS_BASE_URL"), os.environ.get("ORBISTATS_KEY")
if not base or not key:
    raise SystemExit("set ORBISTATS_BASE_URL and ORBISTATS_KEY")
os.makedirs("data", exist_ok=True)
replicas = cluster("data")
ingestor = Ingestor(OrbistatsSource(FeedClient(base, key)), Coordinator(replicas),
                    Checkpoints("data/checkpoints.db"))
print("written:", retry(lambda: ingestor.catch_up(max_pages=5)))
print(audit(replicas))
