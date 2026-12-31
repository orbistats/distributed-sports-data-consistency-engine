# 14. Clocks

Wall clocks drift and can jump backwards. Two different orderings are needed, and they are deliberately separate.

| Question | Answered by |
|---|---|
| Which data wins? | `Version` from the source |
| In what order did nodes act? | Hybrid Logical Clock |

## HLC

A stamp is `(wall_ms, counter, node)`. A local event takes the larger of physical time and the last stamp, bumping the counter on ties. Receiving a peer's stamp moves the local clock past it. So if event A could have influenced event B, A's stamp is smaller, while stamps stay close to real time.

Replicas exchange clocks during anti-entropy, which is where information flows between them. On restart a replica observes its own last journal stamp.

## Use

`audit.timeline(replicas, key)` merges journals to show who applied what. Stamps between nodes that never communicated have no causal meaning; their order reflects wall clocks only.

## Operations

Still run NTP. HLC tolerates skew but a badly wrong clock makes timelines hard to read.
