# 28. Alternatives

| Approach | Good at | Trade-off |
|---|---|---|
| Single database | Simplicity, strong consistency | One failure domain |
| Database replication | Mature, operated for you | Followers may lag; failover rules |
| Consensus store (Raft) | Linearizable decisions | Needs a majority to write |
| Ordered log (e.g. Kafka) | Full history, replay | Consumers still need idempotency |
| Dynamo-style quorum + Merkle | Availability, repair | No global order |
| This project | Readable reference of the last row | Not a production datastore |

## How they combine
An ordered log can feed replicas, while anti-entropy audits that they really match. Verification is useful even when replication is someone else's job: `audit` answers "are they the same?" rather than "should they be?".
