"""Deterministic in-process fault injection: partitions, crashes, lossy links."""
from __future__ import annotations

import random
from typing import Iterable

from .errors import Unreachable


class Network:
    def __init__(self, *, seed: int = 0, drop: float = 0.0, ack_loss: float = 0.0):
        self._random = random.Random(seed)
        self.drop, self.ack_loss = drop, ack_loss
        self._down: set[str] = set()
        self._cut: set[frozenset] = set()

    def crash(self, node: str) -> None:
        self._down.add(node)

    def restart(self, node: str) -> None:
        self._down.discard(node)

    def partition(self, left: Iterable[str], right: Iterable[str]) -> None:
        right = list(right)
        for a in left:
            for b in right:
                self._cut.add(frozenset((a, b)))

    def heal(self) -> None:
        self._cut.clear()
        self._down.clear()

    def check(self, source: str, target: str) -> None:
        """Failure BEFORE the request arrives: nothing happened."""
        if target in self._down or source in self._down:
            raise Unreachable(f"{target} is down")
        if frozenset((source, target)) in self._cut:
            raise Unreachable(f"{source} -x- {target}")
        if self._random.random() < self.drop:
            raise Unreachable(f"request to {target} dropped")

    def check_reply(self, source: str, target: str) -> None:
        """Failure AFTER the work was done: the caller cannot know."""
        if self._random.random() < self.ack_loss:
            raise Unreachable(f"reply from {target} lost")
