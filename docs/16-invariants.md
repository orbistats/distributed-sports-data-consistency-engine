# 16. Invariants: reject or report?

The rule: **a check may reject only if it looks at the record alone.**

| Check | Looks at | Action |
|---|---|---|
| Score is object or `""` | Record | Reject |
| Totals are non-negative integers | Record | Reject |
| Score decreased | Old and new | Warn |
| `live` back to `prematch` | Old and new | Warn |

## The trap

"Reject any score decrease" sounds protective. Replica A receives 2 then 1 and keeps 2. Replica B receives 1 then 2 and ends on 2. Now give both a genuine later correction to 1: the rule blocks it forever. And a replica that never saw 2 accepts 1 while another refuses it. Permanent divergence, created by a safety check.

Reviews and corrections happen in real sport. Flag, do not block.

## Adding rules

Add record-only checks to `validate`, transition checks to `observe`. Keep sport-specific logic data-driven and test it against real samples; do not assume cricket behaves like football.
