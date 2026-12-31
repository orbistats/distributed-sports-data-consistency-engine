"""At-least-once delivery of state changes, keeping per-key order."""
from __future__ import annotations

from typing import Callable

from .replica import Replica

Handler = Callable[[str, dict, str], None]


class Relay:
    def __init__(self, replica: Replica, handler: Handler, *, max_attempts: int = 5):
        self.replica, self.handler, self.max_attempts = replica, handler, max_attempts

    def run_once(self, limit: int = 100) -> int:
        delivered, blocked = 0, set()
        for seq, key, data, _ in self.replica.outbox_pending(limit):
            if key in blocked:
                continue  # never overtake an earlier failed event of the same key
            try:
                # The third argument is a stable id for consumer-side dedup.
                self.handler(key, data, f"{self.replica.name}:{seq}")
            except Exception as exc:  # a handler may raise anything
                self.replica.outbox_failed(seq, type(exc).__name__, self.max_attempts)
                blocked.add(key)
                continue
            self.replica.outbox_done(seq)
            delivered += 1
        return delivered
