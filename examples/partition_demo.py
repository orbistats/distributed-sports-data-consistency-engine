"""A replica is cut off, falls behind, then anti-entropy repairs it."""
from _demo import cluster

from consistency_engine import Coordinator, Network, sync_all
from consistency_engine.audit import audit
from scripts.make_samples import build
from consistency_engine.orbistats import to_record

replicas, network = cluster(), Network()
coordinator = Coordinator(replicas, w=2, r=2, network=network)
records = [to_record(m) for m in build()["messages"]]

for record in records[:3]:
    coordinator.write(record)
network.partition(["coordinator", "r1", "r2"], ["r3"])
for record in records[3:]:
    coordinator.write(record)
print("during partition:", audit(replicas)["divergent_keys"], "divergent keys")
network.heal()
report = sync_all(replicas, network=network)
print("repair: sent", report.records_sent, "records")
print("after repair:", audit(replicas)["divergent_keys"], "divergent keys")
print("warnings:", sorted({w for r in replicas for _, w in r.warnings()}))
