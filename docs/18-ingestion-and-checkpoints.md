# 18. Ingestion and checkpoints

The documented pull pattern: persist the response `cursor` and pass it as `since`, after the batch is durably processed.

```text
read checkpoint -> fetch page -> quorum-write each record -> advance checkpoint
```

| Crash point | Result on restart |
|---|---|
| Before writes | Page re-read |
| Mid-page | Page re-read, earlier records are duplicates |
| After writes, before checkpoint | Same |
| After checkpoint | Continue |

No ordering of these steps loses data.

## Compare-and-set

`advance` updates only if the stored cursor still equals what this ingestor read. Two ingestors are safe without leases: writes are idempotent and commutative, and the slower one gets `CheckpointMoved`.

## Poison messages

A message that cannot be mapped is stored in `rejected` and the cursor advances. Blocking the whole stream on one bad row would be worse. Monitor `rejected_count()`.

## Cost

Each record is a separate transaction on each replica. Batch apply is the first optimisation to make for high volume.
