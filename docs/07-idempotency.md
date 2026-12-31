# 7. Idempotency at every boundary

Retries are unavoidable, so every boundary must tolerate repeats.

| Boundary | Repeat looks like | Protection |
|---|---|---|
| Feed to ingestor | Same page re-read after a crash | `apply` returns `DUPLICATE` |
| Coordinator to replica | Retry after a lost reply | Same |
| Replica to replica | Anti-entropy resends | Versions compared first |
| Outbox to consumer | Redelivery after a crash | Stable `event_id` |

## The ambiguous outcome

A lost reply means the write may have happened. `Network.ack_loss` reproduces this. The correct response is always to retry; never to assume failure and compensate.

## Consumer side

The relay calls `handler(key, data, event_id)`. A crash after your side effect but before `outbox_done` causes redelivery with the same id. Store processed ids in the same transaction as the effect, or make the effect naturally idempotent (an upsert rather than an increment).

"Exactly once" across two systems is not offered. At-least-once plus deduplication is.
