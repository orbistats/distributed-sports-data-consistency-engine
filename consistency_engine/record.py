"""Records and their total order.

Convergence rests on one rule: which of two records wins must be decided by
the records themselves, never by when or where they arrived.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Mapping


def canonical(value: Any) -> str:
    """Stable JSON: equal values always produce equal text."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


@dataclass(frozen=True, order=True)
class Version:
    """Compared field by field: source time, message id, content digest."""

    source_time: int
    message_id: int
    content: str

    def as_list(self) -> list:
        return [self.source_time, self.message_id, self.content]

    @classmethod
    def from_list(cls, items) -> "Version":
        return cls(int(items[0]), int(items[1]), str(items[2]))


@dataclass(frozen=True)
class Record:
    key: str
    version: Version
    data: Mapping[str, Any] = field(hash=False)

    @classmethod
    def build(cls, key: str, source_time: int, message_id: int,
              data: Mapping[str, Any]) -> "Record":
        if not key:
            raise ValueError("key is required")
        # Round-trip so later mutation of the caller's dict cannot change us.
        copy = json.loads(canonical(dict(data)))
        return cls(key, Version(source_time, message_id, digest(copy)), copy)

    def to_wire(self) -> dict:
        return {"key": self.key, "version": self.version.as_list(),
                "data": json.loads(canonical(self.data))}

    @classmethod
    def from_wire(cls, payload: Mapping[str, Any]) -> "Record":
        record = cls(payload["key"], Version.from_list(payload["version"]),
                     dict(payload["data"]))
        if digest(record.data) != record.version.content:
            raise ValueError("content digest mismatch (corrupted record)")
        return record
