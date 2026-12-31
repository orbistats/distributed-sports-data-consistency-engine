# 29. Production readiness checklist

- [ ] Feed assumptions in chapter 19 confirmed in writing
- [ ] Data licence covers storage and replication
- [ ] N, W, R chosen and documented
- [ ] Repair scheduled and monitored
- [ ] Freshness and consistency objectives defined
- [ ] Alerts for conflicts, dead letters, quarantine
- [ ] Retention for journal and outbox
- [ ] Backups restored in a drill
- [ ] Partition and disk-loss drills performed
- [ ] Load tested with realistic traffic
- [ ] Secrets in a manager, rotation tested
- [ ] Transport security between nodes (if networked)
- [ ] Consumers proven idempotent
- [ ] Owner named for this service

Until every box is ticked, call it a reference implementation.
