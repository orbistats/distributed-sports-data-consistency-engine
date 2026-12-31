"""Fixed-shape Merkle tree over hash buckets, for cheap divergence detection.

Two replicas with identical state have identical roots. When roots differ, a
top-down walk finds the differing buckets without comparing every key.
"""
from __future__ import annotations

import hashlib
from typing import Iterable

from .record import Version


def bucket_of(key: str, buckets: int) -> int:
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:4], "big") % buckets


def _hash(*parts: str) -> str:
    joined = "".join(f"{len(p)}:{p}" for p in parts)  # length-prefixed
    return hashlib.sha256(joined.encode()).hexdigest()


class MerkleTree:
    def __init__(self, entries: Iterable[tuple[str, Version]], buckets: int = 256):
        if buckets < 1 or buckets & (buckets - 1):
            raise ValueError("buckets must be a power of two")
        self.buckets = buckets
        grouped: list[list[str]] = [[] for _ in range(buckets)]
        for key, v in entries:
            grouped[bucket_of(key, buckets)].append(
                _hash(key, str(v.source_time), str(v.message_id), v.content))
        level = [_hash(*sorted(items)) for items in grouped]
        self.levels = [level]
        while len(level) > 1:
            level = [_hash(level[i], level[i + 1]) for i in range(0, len(level), 2)]
            self.levels.append(level)

    @property
    def root(self) -> str:
        return self.levels[-1][0]

    def diff(self, other: "MerkleTree") -> tuple[list[int], int]:
        """Returns (differing bucket numbers, node comparisons made)."""
        if self.buckets != other.buckets:
            raise ValueError("trees have different shapes")
        frontier, comparisons = [0], 0
        for depth in range(len(self.levels) - 1, -1, -1):
            differing = []
            for index in frontier:
                comparisons += 1
                if self.levels[depth][index] != other.levels[depth][index]:
                    differing.append(index)
            if depth == 0:
                return differing, comparisons
            frontier = [child for i in differing for child in (2 * i, 2 * i + 1)]
        return [], comparisons
