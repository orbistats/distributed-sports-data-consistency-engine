# 6. Why replicas converge

State per key is the **maximum** version ever seen. `apply` computes `state = max(state, incoming)`.

## The three laws

| Law | Statement | Protects against |
|---|---|---|
| Commutative | max(a, b) = max(b, a) | Reordering |
| Associative | max(max(a, b), c) = max(a, max(b, c)) | Batching, relaying through peers |
| Idempotent | max(a, a) = a | Duplicates and retries |

A structure with these properties is a join-semilattice, the idea behind state-based CRDTs. A "last writer wins register" is one, provided "last" is defined by the data.

## Argument

For a key, let S be the set of records a replica has processed. Its state is max(S). Anti-entropy between A and B gives each the other's maximum, so both hold max(S_A ∪ S_B). Repeat over a connected set of replicas and each holds the global maximum.

## What would break it

- Rejecting a record because of the current state (order dependent).
- Using local clocks to choose a winner.
- Deleting a key without a tombstone: a peer would resurrect it.

The third is why there is no delete operation. Removal semantics are not documented for the feed, so none are invented.

## What does not converge

State converges; **history does not**. A replica that saw 0, 1, 2 emits three events; one that only ever saw 2 emits one. Consumers that need every intermediate step need an ordered log from one source, not merged replicas.
