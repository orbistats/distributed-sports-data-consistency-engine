"""Leaderless quorum reads and writes with read repair and hinted handoff.

With strict quorums and W + R > N, every read set overlaps the set that
acknowledged any successful write. Hints never count towards W.
"""
from __future__ import annotations

from typing import Sequence

from .errors import QuorumNotMet, SessionUnsatisfied, Unreachable
from .network import Network
from .record import Record
from .replica import Outcome, Replica
from .session import Session


class Coordinator:
    def __init__(self, replicas: Sequence[Replica], *, w: int = 2, r: int = 2,
                 network: Network | None = None, name: str = "coordinator",
                 max_hints: int = 10_000):
        n = len(replicas)
        if not (1 <= w <= n and 1 <= r <= n):
            raise ValueError("w and r must be between 1 and the replica count")
        if len({x.name for x in replicas}) != n:
            raise ValueError("replica names must be unique")
        self.replicas, self.w, self.r = list(replicas), w, r
        self.network, self.name, self.max_hints = network or Network(), name, max_hints
        self.hints: dict[str, dict[str, Record]] = {}
        self.stats = {"writes": 0, "write_failures": 0, "reads": 0,
                      "read_repairs": 0, "hints_delivered": 0, "hints_dropped": 0}

    @property
    def strict(self) -> bool:
        return self.w + self.r > len(self.replicas)

    def _call(self, replica: Replica, operation):
        self.network.check(self.name, replica.name)
        result = operation(replica)
        self.network.check_reply(self.name, replica.name)
        return result

    def write(self, record: Record, session: Session | None = None) -> int:
        acks = 0
        for replica in self.replicas:
            try:
                if self._call(replica, lambda x: x.apply(record)) is Outcome.REJECTED:
                    continue
                acks += 1
            except Unreachable:
                self._hint(replica.name, record)
        if acks < self.w:
            self.stats["write_failures"] += 1
            raise QuorumNotMet("write", acks, self.w)
        self.stats["writes"] += 1
        if session:
            session.saw(record.key, record.version)
        return acks

    def read(self, key: str, session: Session | None = None) -> Record | None:
        answers: list[tuple[Replica, Record | None]] = []
        floor = session.required(key) if session else None
        for replica in self.replicas:
            try:
                answers.append((replica, self._call(replica, lambda x: x.get(key))))
            except Unreachable:
                continue
            fresh = [a.version for _, a in answers if a]
            if len(answers) >= self.r and (floor is None or fresh and max(fresh) >= floor):
                break
        if len(answers) < self.r:
            raise QuorumNotMet("read", len(answers), self.r)
        found = [record for _, record in answers if record]
        best = max(found, key=lambda x: x.version) if found else None
        if floor is not None and (best is None or best.version < floor):
            raise SessionUnsatisfied(key)
        if best:
            self._repair(best, answers)
            if session:
                session.saw(key, best.version)
        self.stats["reads"] += 1
        return best

    def _repair(self, best: Record, answers) -> None:
        for replica, record in answers:
            if record is None or record.version < best.version:
                try:
                    self._call(replica, lambda x: x.apply(best))
                    self.stats["read_repairs"] += 1
                except Unreachable:
                    self._hint(replica.name, best)

    def _hint(self, target: str, record: Record) -> None:
        """Keep only the newest per key. Memory only: anti-entropy is the backstop."""
        pending = self.hints.setdefault(target, {})
        current = pending.get(record.key)
        if current is None and sum(map(len, self.hints.values())) >= self.max_hints:
            self.stats["hints_dropped"] += 1
            return
        if current is None or record.version > current.version:
            pending[record.key] = record

    def hand_off(self) -> int:
        delivered = 0
        for replica in self.replicas:
            pending = self.hints.get(replica.name, {})
            for key, record in list(pending.items()):
                try:
                    self._call(replica, lambda x: x.apply(record))
                except Unreachable:
                    continue
                del pending[key]
                delivered += 1
        self.stats["hints_delivered"] += delivered
        return delivered
