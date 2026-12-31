# ADR 0003: Strict quorums

**Status:** accepted

## Context
Sloppy quorums break read/write overlap.

## Decision
Hints never count towards W.

## Consequences
Less write availability, simpler guarantee.
