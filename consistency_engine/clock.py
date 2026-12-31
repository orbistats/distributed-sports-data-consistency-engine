"""Hybrid Logical Clock (HLC).

Used for the replica journal so histories from several nodes can be merged in
an order that respects causality, even when wall clocks disagree. It does not
decide which data wins; record.Version does that.
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True, order=True)
class Stamp:
    wall_ms: int
    counter: int
    node: str

    def encode(self) -> str:
        return f"{self.wall_ms:015d}-{self.counter:06d}-{self.node}"

    @classmethod
    def decode(cls, text: str) -> "Stamp":
        wall, counter, node = text.split("-", 2)
        return cls(int(wall), int(counter), node)


class HybridClock:
    def __init__(self, node: str, now: Callable[[], float] = time.time):
        self.node, self._now = node, now
        self._wall, self._counter = 0, 0
        self._lock = threading.Lock()

    def tick(self) -> Stamp:
        """Stamp a local event. Strictly increasing even if time goes back."""
        with self._lock:
            physical = int(self._now() * 1000)
            if physical > self._wall:
                self._wall, self._counter = physical, 0
            else:
                self._counter += 1
            return Stamp(self._wall, self._counter, self.node)

    def observe(self, remote: Stamp) -> Stamp:
        """Merge a peer's stamp so our next events sort after it."""
        with self._lock:
            physical = int(self._now() * 1000)
            top = max(physical, self._wall, remote.wall_ms)
            if top == self._wall == remote.wall_ms:
                self._counter = max(self._counter, remote.counter) + 1
            elif top == self._wall:
                self._counter += 1
            elif top == remote.wall_ms:
                self._counter = remote.counter + 1
            else:
                self._counter = 0
            self._wall = top
            return Stamp(self._wall, self._counter, self.node)
