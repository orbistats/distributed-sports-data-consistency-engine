# 23. Performance and capacity

```bash
python examples/benchmark.py
```

Results depend on your disk. Durable commits (`synchronous=FULL`) dominate, and each `apply` opens a connection and commits once.

## Cost model
| Operation | Cost |
|---|---|
| `apply` | 1 transaction |
| Quorum write | N transactions, sequential here |
| `tree()` | O(keys) |
| `diff` | O(differences × log buckets) |
| `audit` | O(keys × replicas) |

## Improvements in order of value
1. Batch many records per transaction.
2. Reuse connections.
3. Send to replicas in parallel.
4. Maintain Merkle leaves incrementally.
5. Partition keys across replica groups.

## Sizing
Estimate keys = events × data types retained. Plan retention for journal and outbox, which grow with update rate, not key count. Measure with your own traffic before quoting any figure.
