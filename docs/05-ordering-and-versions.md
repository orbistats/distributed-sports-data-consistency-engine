# 5. Ordering and versions

Every record carries `Version(source_time, message_id, content)`, compared left to right.

1. **source_time** — from the documented `data.lastUpdate`.
2. **message_id** — the envelope `id`, for updates within the same second.
3. **content** — SHA-256 of canonical JSON, so the order is total even for contradictory input.

## Why not arrival time?

Arrival time differs per replica. If it decides the winner, two replicas receiving the same messages in different orders end in different states, permanently.

## Why not a sequence assigned by each replica?

Same problem: the number depends on the node.

## Assumptions you must check

The documentation shows `lastUpdate` as a day-first string such as `07.12.2026, 21:28:57` with no time zone, and describes `id` as a message record id. This project assumes one consistent time zone and that a larger id is newer within one second. If your feed's time zone observes daylight saving, the repeated hour would be misordered; confirm with Orbistats.

## Keys

The key is the pair `(orbistatsId, dataType)`. The documentation gives `orbistatsId` as the join key across `Livescore`, `InPlay` and `PreMatch`. Keeping the types separate stops an odds message with `score: ""` from overwriting a score.

## Corrections

A correction is just a newer record. A lower score with a later `lastUpdate` wins, and a warning is logged.
