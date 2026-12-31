"""Read-only consistency measurement across replicas."""
from __future__ import annotations

from typing import Sequence

from .replica import Replica


def audit(replicas: Sequence[Replica]) -> dict:
    views = {r.name: r.versions() for r in replicas}
    keys = sorted(set().union(*views.values())) if views else []
    divergent, max_lag = [], 0
    for key in keys:
        seen = [view.get(key) for view in views.values()]
        if len(set(seen)) > 1:
            divergent.append(key)
            times = [v.source_time for v in seen if v]
            max_lag = max(max_lag, max(times) - min(times))
    total = len(keys)
    return {
        "replicas": len(replicas), "keys": total,
        "divergent_keys": len(divergent),
        "consistency_ratio": 1.0 if not total else round(1 - len(divergent) / total, 6),
        "max_version_lag_seconds": max_lag,
        "sample": divergent[:10],
        "roots": {r.name: r.tree().root[:16] for r in replicas},
        "conflicts": sum(len(r.conflicts()) for r in replicas),
        "warnings": sum(len(r.warnings()) for r in replicas),
        "quarantined": sum(r.quarantined() for r in replicas),
    }


def timeline(replicas: Sequence[Replica], key: str) -> list[dict]:
    """Merged journal for one key, ordered by hybrid logical clock."""
    rows = [{"stamp": s, "replica": r.name, "outcome": o, "content": c[:12]}
            for r in replicas for s, k, o, c in r.journal() if k == key]
    return sorted(rows, key=lambda x: x["stamp"])
