# 13. Session guarantees

A fan sees 2-1, refreshes, and sees 1-1 from a lagging node. Every replica is "eventually consistent", yet the experience is broken.

## The token

`Session` stores the highest version seen per key. A coordinated read with a session keeps asking replicas until it finds one at least that fresh, and raises `SessionUnsatisfied` if none is reachable.

```python
session = Session()
coordinator.write(record, session)
coordinator.read(record.key, session)   # never older than record
```

`session.token()` serialises to JSON so it can travel with a client between requests. A token from an untrusted client can only make reads stricter or fail; still, sign it if denial of service matters.

## Handling failure

Show the last known value the client already has, or a "refreshing" state. Do not quietly return the older value.

## Size

The token grows with keys touched. For broad sessions, keep tokens per screen or per event.
