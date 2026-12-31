"""Domain checks, split by whether they may reject.

* validate(): looks only at the record itself. Every replica reaches the same
  verdict, so rejecting is safe.
* observe(): compares old and new state. The verdict depends on arrival order,
  so it may only REPORT. Rejecting here would make replicas diverge.
"""
from __future__ import annotations

from typing import Any, Mapping

SCORE_FIELDS = ("totalHomeScore", "totalAwayScore")


def validate(data: Mapping[str, Any]) -> list[str]:
    problems = []
    score = data.get("score")
    if score not in (None, "") and not isinstance(score, Mapping):
        problems.append("score must be an object or an empty string")
    if isinstance(score, Mapping):
        for name in SCORE_FIELDS:
            value = score.get(name)
            if value is None:
                continue
            if type(value) is not int or value < 0:
                problems.append(f"score.{name} must be a non-negative integer")
    return problems


def observe(old: Mapping[str, Any] | None, new: Mapping[str, Any]) -> list[str]:
    if old is None:
        return []
    warnings = []
    before, after = old.get("score"), new.get("score")
    if isinstance(before, Mapping) and isinstance(after, Mapping):
        for name in SCORE_FIELDS:
            a, b = before.get(name), after.get(name)
            if type(a) is int and type(b) is int and b < a:
                # May be a legitimate correction: flag it for a human.
                warnings.append(f"{name} decreased {a} -> {b}")
    if old.get("status") == "live" and new.get("status") == "prematch":
        warnings.append("status went from live back to prematch")
    return warnings
