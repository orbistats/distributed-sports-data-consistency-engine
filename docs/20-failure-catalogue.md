# 20. Failure catalogue

| Failure | Detection | Behaviour | Test |
|---|---|---|---|
| Duplicate delivery | Equal version | No-op | `test_apply_duplicate_stale` |
| Old message | Lower version | Ignored, journaled | same |
| Lost reply | `Unreachable` | Retry safe | `test_ack_loss_then_retry_is_safe` |
| Replica down | `Unreachable` | Quorum continues, hint | `test_one_replica_down_is_tolerated_and_handed_off` |
| Two replicas down | `QuorumNotMet` | No rollback, cursor held | `test_checkpoint_waits_for_quorum` |
| Partition | Audit divergence | Repaired after heal | `test_partition_skips_then_heals` |
| Restart | n/a | State and clock resume | `test_state_survives_restart` |
| Corrupted wire record | Digest mismatch | `ValueError` | `test_wire_round_trip_detects_corruption` |
| Invalid record | `validate` | Quarantined | `test_invalid_record_is_quarantined` |
| Bad feed row | Mapping error | Stored, cursor moves | `test_bad_messages_are_rejected_not_fatal` |
| Consumer failure | Exception | Retry then dead letter | `test_failure_blocks_only_that_key_then_dead_letters` |
| Auth failure | HTTP 401 | Not retried | `test_auth_failure_is_not_retryable` |

## Not covered
Disk corruption, malicious replicas (Byzantine faults), full disk, simultaneous loss of all copies, and a source that publishes consistently wrong data. Replication copies errors faithfully.
