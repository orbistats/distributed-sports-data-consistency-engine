# 21. Observability and objectives

Endpoints (`serve`): `/health`, `/consistency`, `/metrics`.

| Metric | Meaning | Suggested alert |
|---|---|---|
| `consistency_consistency_ratio` | Share of keys identical everywhere | Below target after a repair cycle |
| `consistency_divergent_keys` | Keys that disagree | Not falling |
| `consistency_max_version_lag_seconds` | Source-time gap | Above your freshness budget |
| `consistency_conflicts` | Contradictions | Any increase |
| `consistency_quarantined` | Invalid input | Rising |
| `consistency_outbox_events{status="dead"}` | Undeliverable | Above zero |

A key missing from a replica counts as divergent but contributes no time lag.

## Example objective
"99.9% of keys are identical across replicas within two repair intervals of connectivity returning." Measure it; the number is your choice, not a claim about any product.

Momentary divergence during active writes is normal. Alert on divergence that **persists**.

`/health` shows the process answers. It says nothing about consistency. The server binds to loopback and has no authentication.
