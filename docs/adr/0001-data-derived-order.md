# ADR 0001: Data-derived total order

**Status:** accepted

## Context
Replicas receive messages in different orders.

## Decision
Winner is max(lastUpdate, id, digest).

## Consequences
Convergence without coordination; depends on source timestamps.
