# 8. Replica storage and transactions

| Table | Contents |
|---|---|
| `state` | Current winner per key |
| `journal` | Every applied or stale record, HLC stamped |
| `outbox` | Events waiting for delivery |
| `conflicts` | Contradictory inputs |
| `warnings` | Suspicious transitions |
| `quarantine` | Invalid records |

## One transaction

State, journal, warnings and outbox commit together. Without this, a crash between "save score" and "queue event" silently loses a notification. This is the **transactional outbox** pattern.

## Settings

`journal_mode=WAL` lets readers proceed during a write. `synchronous=FULL` flushes on every commit, trading throughput for durability. `BEGIN IMMEDIATE` takes the write lock up front, so two writers cannot both read the old version and then both overwrite it.

## Growth

`journal` and sent `outbox` rows are never pruned. Add a retention job before long-running use. Do not prune `state`.
