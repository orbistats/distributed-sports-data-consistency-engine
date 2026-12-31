# 22. Testing strategy

```bash
python -m unittest discover -s tests -t .
```

## Layers
1. **Unit** — versions, clock, Merkle shape.
2. **Component** — replica transactions, outbox, checkpoint.
3. **Fault injection** — crash, partition, ack loss through `Network`.
4. **Property** — random histories with loss, duplication and shuffling must converge.

## Why seeded randomness
A failure reports its seed through `subTest`, so it reproduces exactly.

## Writing a new property
State it for *all* inputs: "no replica's version exceeds the maximum delivered", not "r2 equals 2-0".

## Gaps
No multi-process concurrency stress, no real network, no live feed test, no load test. All data is synthetic. Passing tests show the logic behaves under the modelled faults, not that a deployment is production ready.
