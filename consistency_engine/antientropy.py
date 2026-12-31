"""Background repair: compare Merkle trees, exchange only differing buckets."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Sequence

from .errors import Unreachable
from .network import Network
from .replica import Outcome, Replica


@dataclass
class SyncReport:
    comparisons: int = 0
    buckets_differing: int = 0
    records_sent: int = 0
    records_applied: int = 0
    skipped_pairs: int = 0

    def add(self, other: "SyncReport") -> None:
        for name in vars(self):
            setattr(self, name, getattr(self, name) + getattr(other, name))


def sync_pair(a: Replica, b: Replica, *, network: Network | None = None,
              buckets: int = 256) -> SyncReport:
    if network:
        network.check(a.name, b.name)
    # Exchange clocks so journal entries made after this contact sort after it.
    a.clock.observe(b.clock.tick())
    b.clock.observe(a.clock.tick())
    differing, comparisons = a.tree(buckets).diff(b.tree(buckets))
    report = SyncReport(comparisons=comparisons, buckets_differing=len(differing))
    if not differing:
        return report
    wanted = set(differing)
    from_a, from_b = a.records_in(wanted, buckets), b.records_in(wanted, buckets)
    have_a = {r.key: r.version for r in from_a}
    have_b = {r.key: r.version for r in from_b}
    for source, target, theirs in ((from_a, b, have_b), (from_b, a, have_a)):
        for record in source:
            if theirs.get(record.key) == record.version:
                continue
            report.records_sent += 1
            if target.apply(record) is Outcome.APPLIED:
                report.records_applied += 1
    return report


def sync_all(replicas: Sequence[Replica], *, network: Network | None = None,
             rounds: int = 2, buckets: int = 256) -> SyncReport:
    """Pairwise repair. Two rounds spread a record to every connected replica."""
    total = SyncReport()
    for _ in range(rounds):
        for a, b in combinations(replicas, 2):
            try:
                total.add(sync_pair(a, b, network=network, buckets=buckets))
            except Unreachable:
                total.skipped_pairs += 1
    return total
