# 25. Deployment and scaling

## Today
A library plus CLI. Replicas are local files. The Docker setup runs the tests, demo load, repair and audit in one container.

## To run across hosts, add
| Need | Why |
|---|---|
| Replica RPC server and client | `Coordinator` and `sync_pair` expect local objects |
| Mutual TLS and authorization | Replicas must trust each other |
| Parallel requests with timeouts | Latency |
| Persistent hints | Survive coordinator restart |
| Membership management | Safe replacement of nodes |
| Retention and backups | Bounded storage |
| Schema versioning | Rolling upgrades |

Digest input depends on canonical JSON. Changing serialisation during a rolling upgrade makes equal data look different.

## Sharding
Partition by key hash into replica groups, each with its own N/W/R. Keep one event's data types together by hashing `orbistatsId` alone.

## Buy or build
If your database already replicates with the guarantees you need, use it. This project is most useful where independent stores must be reconciled, or for learning how such systems behave.
