"""A durable replica backed by SQLite.

apply() is a join on a max-register: commutative, associative, idempotent.
State, journal and outbox event commit in one transaction.
"""
from __future__ import annotations

import enum
import json
import sqlite3
from contextlib import contextmanager
from typing import Iterator

from . import invariants
from .clock import HybridClock, Stamp
from .merkle import MerkleTree, bucket_of
from .record import Record, Version, canonical

SCHEMA = """
CREATE TABLE IF NOT EXISTS state (
  key TEXT PRIMARY KEY, source_time INTEGER, message_id INTEGER,
  content TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS journal (
  stamp TEXT PRIMARY KEY, key TEXT, outcome TEXT, content TEXT);
CREATE TABLE IF NOT EXISTS outbox (
  seq INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT, data TEXT,
  status TEXT NOT NULL DEFAULT 'pending', attempts INTEGER NOT NULL DEFAULT 0,
  last_error TEXT);
CREATE TABLE IF NOT EXISTS conflicts (
  key TEXT, source_time INTEGER, message_id INTEGER, winner TEXT, loser TEXT,
  UNIQUE (key, source_time, message_id, winner, loser));
CREATE TABLE IF NOT EXISTS warnings (key TEXT, content TEXT, message TEXT,
  UNIQUE (key, content, message));
CREATE TABLE IF NOT EXISTS quarantine (body TEXT, reason TEXT,
  UNIQUE (body, reason));
"""


class Outcome(enum.Enum):
    APPLIED = "applied"
    DUPLICATE = "duplicate"
    STALE = "stale"
    REJECTED = "rejected"


class Replica:
    def __init__(self, name: str, path: str, *, clock: HybridClock | None = None):
        if path == ":memory:":
            raise ValueError("use a file path: state must survive reconnects")
        self.name, self.path = name, path
        self.clock = clock or HybridClock(name)
        conn = self._connect()
        try:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.executescript(SCHEMA)
            row = conn.execute("SELECT MAX(stamp) FROM journal").fetchone()
        finally:
            conn.close()
        if row[0]:  # never stamp earlier than what we wrote before a restart
            self.clock.observe(Stamp.decode(row[0]))

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        conn.execute("PRAGMA synchronous=FULL")
        return conn

    @contextmanager
    def _tx(self) -> Iterator[sqlite3.Connection]:
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            try:
                yield conn
                conn.execute("COMMIT")
            except BaseException:
                if conn.in_transaction:
                    conn.execute("ROLLBACK")
                raise
        finally:
            conn.close()

    def _query(self, sql: str, params: tuple = ()) -> list:
        conn = self._connect()
        try:
            return conn.execute(sql, params).fetchall()
        finally:
            conn.close()

    # -- writes -------------------------------------------------------------

    def apply(self, record: Record) -> Outcome:
        problems = invariants.validate(record.data)
        with self._tx() as db:
            if problems:
                db.execute("INSERT OR IGNORE INTO quarantine VALUES (?,?)",
                           (canonical(record.to_wire()), "; ".join(problems)))
                return Outcome.REJECTED
            row = db.execute("SELECT source_time,message_id,content,data FROM state"
                             " WHERE key=?", (record.key,)).fetchone()
            old = Version(*row[:3]) if row else None
            old_data = json.loads(row[3]) if row else None
            if old is not None:
                if old == record.version:
                    return Outcome.DUPLICATE
                self._note_conflict(db, record.key, old, record.version)
                if record.version < old:
                    self._journal(db, record, Outcome.STALE)
                    return Outcome.STALE
            v = record.version
            db.execute("INSERT OR REPLACE INTO state VALUES (?,?,?,?,?)",
                       (record.key, v.source_time, v.message_id, v.content,
                        canonical(record.data)))
            self._journal(db, record, Outcome.APPLIED)
            for message in invariants.observe(old_data, record.data):
                db.execute("INSERT OR IGNORE INTO warnings VALUES (?,?,?)",
                           (record.key, v.content, message))
            if old is None or old.content != v.content:
                db.execute("INSERT INTO outbox(key,data) VALUES (?,?)",
                           (record.key, canonical(record.data)))
        return Outcome.APPLIED

    def _journal(self, db, record: Record, outcome: Outcome) -> None:
        db.execute("INSERT INTO journal VALUES (?,?,?,?)",
                   (self.clock.tick().encode(), record.key, outcome.value,
                    record.version.content))

    @staticmethod
    def _note_conflict(db, key: str, a: Version, b: Version) -> None:
        # Same source time AND message id, different content: a real contradiction.
        if (a.source_time, a.message_id) == (b.source_time, b.message_id):
            winner, loser = max(a, b), min(a, b)
            db.execute("INSERT OR IGNORE INTO conflicts VALUES (?,?,?,?,?)",
                       (key, a.source_time, a.message_id,
                        winner.content, loser.content))

    # -- reads --------------------------------------------------------------

    def get(self, key: str) -> Record | None:
        rows = self._query("SELECT source_time,message_id,content,data FROM state"
                           " WHERE key=?", (key,))
        if not rows:
            return None
        t, m, c, data = rows[0]
        return Record(key, Version(t, m, c), json.loads(data))

    def versions(self) -> dict[str, Version]:
        return {k: Version(t, m, c) for k, t, m, c in self._query(
            "SELECT key,source_time,message_id,content FROM state")}

    def tree(self, buckets: int = 256) -> MerkleTree:
        return MerkleTree(self.versions().items(), buckets)

    def records_in(self, wanted: set[int], buckets: int = 256) -> list[Record]:
        out = []
        for key, t, m, c, data in self._query(
                "SELECT key,source_time,message_id,content,data FROM state ORDER BY key"):
            if bucket_of(key, buckets) in wanted:
                out.append(Record(key, Version(t, m, c), json.loads(data)))
        return out

    def journal(self) -> list[tuple[str, str, str, str]]:
        return self._query("SELECT stamp,key,outcome,content FROM journal ORDER BY stamp")

    def conflicts(self) -> list[tuple]:
        return self._query("SELECT key,source_time,message_id,winner,loser"
                           " FROM conflicts ORDER BY key")

    def warnings(self) -> list[tuple[str, str]]:
        return self._query("SELECT key,message FROM warnings ORDER BY key,message")

    def quarantined(self) -> int:
        return self._query("SELECT COUNT(*) FROM quarantine")[0][0]

    # -- outbox -------------------------------------------------------------

    def outbox_pending(self, limit: int = 100) -> list[tuple[int, str, dict, int]]:
        return [(s, k, json.loads(d), a) for s, k, d, a in self._query(
            "SELECT seq,key,data,attempts FROM outbox WHERE status='pending'"
            " ORDER BY seq LIMIT ?", (limit,))]

    def outbox_done(self, seq: int) -> None:
        with self._tx() as db:
            db.execute("UPDATE outbox SET status='sent' WHERE seq=?", (seq,))

    def outbox_failed(self, seq: int, error: str, max_attempts: int) -> None:
        with self._tx() as db:
            db.execute(
                "UPDATE outbox SET attempts=attempts+1,last_error=?,"
                " status=CASE WHEN attempts+1>=? THEN 'dead' ELSE 'pending' END"
                " WHERE seq=?", (error[:300], max_attempts, seq))

    def outbox_counts(self) -> dict[str, int]:
        counts = {"pending": 0, "sent": 0, "dead": 0}
        counts.update(dict(self._query(
            "SELECT status,COUNT(*) FROM outbox GROUP BY status")))
        return counts

    def requeue_dead(self) -> int:
        with self._tx() as db:
            return db.execute("UPDATE outbox SET status='pending',attempts=0"
                              " WHERE status='dead'").rowcount
