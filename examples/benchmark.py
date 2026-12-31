"""Local timing on your own machine. Not a product performance claim."""
import time

from _demo import cluster

from consistency_engine import Record, sync_pair

a, b, _ = cluster()
records = [Record.build(f"K{i}", i, i, {"n": i}) for i in range(1000)]
start = time.perf_counter()
for record in records:
    a.apply(record)
    b.apply(record)
print(f"applies/s: {2000 / (time.perf_counter() - start):.0f}")
b.apply(Record.build("K1", 9999, 9999, {"n": -1}))
start = time.perf_counter()
report = sync_pair(a, b)
print(f"repair of 1 key in 1000: {time.perf_counter() - start:.3f}s {report}")
