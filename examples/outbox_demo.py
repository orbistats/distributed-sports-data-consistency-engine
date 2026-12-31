"""Deliver state changes to a flaky consumer."""
from _demo import cluster

from consistency_engine.orbistats import to_record
from consistency_engine.outbox import Relay
from scripts.make_samples import build

replica = cluster(count=1)[0]
for message in build()["messages"]:
    replica.apply(to_record(message))
failures = {"left": 2}


def consumer(key, data, event_id):
    if failures["left"]:
        failures["left"] -= 1
        raise ConnectionError
    print(event_id, key, data["score"])


relay = Relay(replica, consumer)
while replica.outbox_counts()["pending"]:
    relay.run_once()
print(replica.outbox_counts())
