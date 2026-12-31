# 9. Quorum arithmetic

With N replicas, a successful write reached at least W and a read asks at least R. If **W + R > N**, the two sets share at least one member, so a read sees the newest *successful* write.

## N=3, W=2, R=2

Write lands on {r1, r2}. Possible read sets: {r1,r2}, {r1,r3}, {r2,r3}. Every one contains r1 or r2.

## Failure tolerance

Writes survive `N - W` unavailable replicas, reads `N - R`.

## What overlap does not give you

- A read concurrent with a write may see either value.
- A write that failed may still surface later (chapter 10).
- It is not linearizability.

## Why hints do not count

A "sloppy quorum" counts a hint held elsewhere as an acknowledgement. Availability improves but the overlap argument collapses, because a read set may contain none of the real copies. This engine uses strict quorums only.
