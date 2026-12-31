# 10. Failed writes are not rolled back

`QuorumNotMet` means "fewer than W replicas confirmed". It does **not** mean "nothing was written".

```text
write X: r1 ok, r2 down, r3 down  ->  QuorumNotMet
later:   anti-entropy             ->  X reaches r2 and r3
```

Rolling back would need a second distributed operation that can itself fail halfway. Because records are facts from a source (not client commands), spreading them is safe: X really was published.

## Rules for callers

1. Treat the outcome as unknown.
2. Retry the identical record; it is idempotent.
3. Never issue a "compensating" record with invented data.

For operator-entered data where an unconfirmed write must not appear, this design is unsuitable; use a consensus-backed database.
