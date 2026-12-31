# 26. Runbook

## Divergence persists
1. `python -m consistency_engine --dir data audit` and note sample keys.
2. `history '<key>'` to see which replica missed what.
3. `repair`, then audit again.
4. Still divergent: check connectivity and `quarantined`.

## Writes raise QuorumNotMet
Restore replicas. Do not lower W as a reflex: it removes the read overlap. Ingestion resumes from its checkpoint.

## Replica lost its disk
Start it empty under the same name and run `repair`. It refills from peers. Its outbox starts anew and will emit current state, so consumers must tolerate repeats.

## Dead letters
Fix the consumer, then `requeue`.

## Conflicts
Follow chapter 15. Do not delete the evidence.

## Re-reading the feed
Delete the checkpoint row. Replaying is safe; retention of old data at the source is not guaranteed.
