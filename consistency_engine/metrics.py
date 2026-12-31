"""Prometheus text exposition of audit results."""
from __future__ import annotations

from typing import Sequence

from .audit import audit
from .replica import Replica

GAUGES = ("keys", "divergent_keys", "consistency_ratio",
          "max_version_lag_seconds", "conflicts", "warnings", "quarantined")


def render(replicas: Sequence[Replica]) -> str:
    report = audit(replicas)
    lines = []
    for name in GAUGES:
        lines += [f"# TYPE consistency_{name} gauge",
                  f"consistency_{name} {report[name]}"]
    lines.append("# TYPE consistency_outbox_events gauge")
    for replica in replicas:
        for status, count in sorted(replica.outbox_counts().items()):
            lines.append(f'consistency_outbox_events{{replica="{replica.name}",'
                         f'status="{status}"}} {count}')
    return "\n".join(lines) + "\n"
