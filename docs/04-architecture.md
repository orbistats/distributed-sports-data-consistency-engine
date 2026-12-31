# 4. Architecture

```mermaid
flowchart TB
  F[Orbistats feed or synthetic sample] --> I[Ingestor]
  I -->|quorum write| C[Coordinator]
  C --> R1[(Replica 1)]
  C --> R2[(Replica 2)]
  C --> R3[(Replica 3)]
  R1 <-->|anti-entropy| R2
  R2 <-->|anti-entropy| R3
  R1 <-->|anti-entropy| R3
  R1 --> O[Outbox relay] --> D[Downstream consumers]
  R1 --> A[Audit, metrics, HTTP]
```

## Responsibilities

| Module | Owns | Must not |
|---|---|---|
| `record` | Total order of versions | Look at arrival time |
| `replica` | Durable state and atomic apply | Talk to other replicas |
| `quorum` | N/W/R, read repair, hints | Change the merge rule |
| `antientropy` | Background repair | Delete data |
| `invariants` | Domain checks | Reject based on history |
| `ingest` | Cursor checkpoint | Advance before quorum |
| `outbox` | Downstream delivery | Reorder events of one key |
| `audit` | Measurement | Modify anything |

## Two paths, on purpose

The **fast path** (quorum write) gets data to most replicas immediately. The **slow path** (anti-entropy) catches everything the fast path missed. Correctness depends only on the slow path; the fast path is an optimisation for freshness. This is why losing in-memory hints is harmless.

## Scope

Replicas are SQLite files driven from one process, and the network is simulated. That makes every failure reproducible in a test. Chapter 25 lists what a multi-host deployment would have to add.
