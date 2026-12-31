"""Three replicas receive shuffled, duplicated, lossy streams and still agree."""
import random

from _demo import cluster

from consistency_engine import sync_all
from consistency_engine.orbistats import to_record
from scripts.make_samples import build

records = [to_record(m) for m in build()["messages"]]
replicas = cluster()
for seed, replica in enumerate(replicas):
    rng = random.Random(seed)
    stream = [r for r in records if rng.random() < 0.7] * 2
    rng.shuffle(stream)
    for record in stream:
        replica.apply(record)
    print(replica.name, "root before", replica.tree().root[:12])
sync_all(replicas)
for replica in replicas:
    print(replica.name, "root after ", replica.tree().root[:12])
