"""Feed -> quorum writes -> durable checkpoint, in that order."""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from typing import Any, Protocol

from .errors import CheckpointMoved
from .quorum import Coordinator
from .record import Record, canonical


@dataclass(frozen=True)
class Page:
    since: int
    cursor: int
    records: tuple[Record, ...] = ()
    rejected: tuple[Any, ...] = field(default=())


class Source(Protocol):
    def fetch(self, since: int, limit: int) -> Page: ...


class Checkpoints:
    def __init__(self, path: str):
        self.path = path
        self._run("CREATE TABLE IF NOT EXISTS checkpoints"
                  " (stream TEXT PRIMARY KEY, cursor INTEGER NOT NULL)")
        self._run("CREATE TABLE IF NOT EXISTS rejected (stream TEXT, body TEXT,"
                  " UNIQUE (stream, body))")

    def _run(self, sql: str, params: tuple = ()):
        conn = sqlite3.connect(self.path, timeout=10)
        try:
            with conn:
                cur = conn.execute(sql, params)
                return cur.fetchall(), cur.rowcount
        finally:
            conn.close()

    def get(self, stream: str) -> int:
        rows, _ = self._run("SELECT cursor FROM checkpoints WHERE stream=?", (stream,))
        return rows[0][0] if rows else 0

    def reject(self, stream: str, item: Any) -> None:
        self._run("INSERT OR IGNORE INTO rejected VALUES (?,?)", (stream, canonical(item)))

    def rejected_count(self) -> int:
        return self._run("SELECT COUNT(*) FROM rejected")[0][0][0]

    def advance(self, stream: str, old: int, new: int) -> None:
        """Compare-and-set, so a slow ingestor cannot move the cursor back."""
        self._run("INSERT OR IGNORE INTO checkpoints VALUES (?,0)", (stream,))
        _, changed = self._run("UPDATE checkpoints SET cursor=? WHERE stream=? AND cursor=?",
                               (new, stream, old))
        if not changed:
            raise CheckpointMoved(stream)


class Ingestor:
    def __init__(self, source: Source, coordinator: Coordinator,
                 checkpoints: Checkpoints, stream: str = "orbistats:default",
                 limit: int = 500):
        self.source, self.coordinator = source, coordinator
        self.checkpoints, self.stream, self.limit = checkpoints, stream, limit

    def step(self) -> int:
        """Process one page. Returns the number of records written.

        Any QuorumNotMet propagates and the checkpoint stays put; the page is
        read again later, which is safe because apply() is idempotent.
        """
        since = self.checkpoints.get(self.stream)
        page = self.source.fetch(since, self.limit)
        for record in page.records:
            self.coordinator.write(record)
        for item in page.rejected:
            self.checkpoints.reject(self.stream, item)
        if page.cursor > since:
            self.checkpoints.advance(self.stream, since, page.cursor)
        return len(page.records)

    def catch_up(self, max_pages: int = 100) -> int:
        total = 0
        for _ in range(max_pages):
            before = self.checkpoints.get(self.stream)
            total += self.step()
            if self.checkpoints.get(self.stream) == before:
                break
        return total
