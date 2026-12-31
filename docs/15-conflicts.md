# 15. Conflicts

Two kinds of "disagreement" look alike and are not.

**Ordinary supersession:** a newer version replaces an older one. Not a conflict.

**Contradiction:** same `lastUpdate` and same message `id`, different content. One message identity cannot honestly mean two things. It signals corruption, a transformation bug or a source fault.

The engine resolves it deterministically (larger content digest) so replicas still agree, and records it in `conflicts`. The winner is **arbitrary, not correct**: investigate every one.

Detection is best-effort: a replica compares only against what it currently holds, so with three or more contradictory variants different replicas may log different pairs.

## Response

1. Alert on any increase in `consistency_conflicts`.
2. Compare both content digests with the raw input.
3. Check any transformation between the feed and `to_record`.
4. Report a reproducible source contradiction to the provider.
