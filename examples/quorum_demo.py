"""Weak quorums can serve stale data; a session token detects it."""
from _demo import cluster

from consistency_engine import Coordinator, Network, Record, Session, SessionUnsatisfied

old = Record.build("SYN-1", 1, 1, {"score": {"totalHomeScore": 0}})
new = Record.build("SYN-1", 2, 2, {"score": {"totalHomeScore": 1}})
replicas, network = cluster(), Network()
for replica in replicas:
    replica.apply(old)
fast = Coordinator(replicas, w=1, r=1, network=network)
session = Session()
network.crash("r1")
network.crash("r2")
fast.write(new, session)
network.heal()
print("no session :", fast.read("SYN-1").data["score"])
network.crash("r3")
try:
    fast.read("SYN-1", session)
except SessionUnsatisfied:
    print("session    : refused a stale answer")
