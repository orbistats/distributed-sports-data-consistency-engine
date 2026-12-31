# 11. Read repair and hinted handoff

## Read repair

A coordinated read collects R answers, returns the highest version and writes it back to any replica in that set that is behind. Popular keys heal almost immediately.

Limit: only replicas contacted by that read are repaired, and cold keys are never read.

## Hinted handoff

When a replica is unreachable during a write, the coordinator keeps the record and `hand_off()` delivers it later. Only the newest version per key is kept, because older ones would be discarded on arrival anyway.

Hints are held **in memory**, capped by `max_hints`. They vanish on restart and may be dropped at the cap (`stats["hints_dropped"]`). That is acceptable only because anti-entropy exists.

## Three repair layers

| Layer | Speed | Coverage |
|---|---|---|
| Hinted handoff | Fast | Writes this coordinator saw |
| Read repair | On access | Keys being read |
| Anti-entropy | Periodic | Everything |
