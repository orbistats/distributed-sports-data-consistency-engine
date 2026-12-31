# ADR 0002: Invariants never reject on history

**Status:** accepted

## Context
History-based rejection is order dependent.

## Decision
Reject on record-only checks; warn on transitions.

## Consequences
Suspicious values are stored and visible.
