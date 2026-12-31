# 3. CAP and PACELC without the slogans

**CAP:** during a network partition a system must choose between staying consistent (refuse some requests) and staying available (answer, maybe stale).

**PACELC** adds the everyday case: *else*, with no partition, you still trade latency against consistency.

## The dial is per deployment

| N | W | R | W+R>N | Behaviour |
|---|---|---|---|---|
| 3 | 2 | 2 | yes | Tolerates one replica down for reads and writes |
| 3 | 3 | 1 | yes | Cheap reads, any failure blocks writes |
| 3 | 1 | 3 | yes | Cheap writes, any failure blocks reads |
| 3 | 1 | 1 | no | Always fast, may be stale |

`Coordinator.strict` tells you which side of the line a configuration is on.

## Recommendation

Start with `N=3, W=2, R=2`. During a partition the minority side cannot form a quorum and raises `QuorumNotMet`. That is the system choosing consistency for coordinated reads and writes. You can still read a single `Replica` directly if a stale answer beats no answer; label it as possibly stale in your UI.

## Latency

This reference implementation contacts replicas one after another in one process. A networked version should send requests in parallel and return at the W-th or R-th reply, so tail latency depends on the quorum-th fastest node rather than the sum.
