"""Bounded retries with full jitter, and a small circuit breaker."""
from __future__ import annotations

import random
import time
from typing import Callable

from .errors import SourceError


def retry(operation: Callable, *, attempts: int = 4, base: float = 0.5,
          cap: float = 10.0, sleep: Callable[[float], None] = time.sleep,
          rng: random.Random | None = None):
    rng = rng or random.Random()
    for attempt in range(attempts):
        try:
            return operation()
        except SourceError as exc:
            if not exc.retryable or attempt == attempts - 1:
                raise
            sleep(rng.uniform(0, min(cap, base * 2 ** attempt)))


class Breaker:
    def __init__(self, *, threshold: int = 3, cooldown: float = 30.0,
                 clock: Callable[[], float] = time.monotonic):
        self.threshold, self.cooldown, self.clock = threshold, cooldown, clock
        self.failures, self.opened_at = 0, None

    def allow(self) -> bool:
        return self.opened_at is None or self.clock() - self.opened_at >= self.cooldown

    def success(self) -> None:
        self.failures, self.opened_at = 0, None

    def failure(self) -> None:
        self.failures += 1
        if self.failures >= self.threshold:
            self.opened_at = self.clock()
