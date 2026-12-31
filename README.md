[![Distributed Sports Data Consistency Engine by Orbistats](assets/banner.png)](https://orbistats.com)

# Distributed Sports Data Consistency Engine

**Many replicas. Lossy networks. One answer.** A dependency-free Python reference implementation that keeps several copies of fast-moving sports data convergent through duplicates, reordering, message loss, crashes and network partitions.

![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-00D97E) ![License MIT](https://img.shields.io/badge/license-MIT-blue) ![Runtime dependencies none](https://img.shields.io/badge/runtime%20deps-none-0B1F17)

> Educational reference implementation, not an official Orbistats SDK and not a description of Orbistats internals. All sample data is **synthetic**. Replicas are SQLite files and the network is simulated in one process.

## Table of contents

- [The topic](#the-topic)
- [About Orbistats](#about-orbistats)
- [Features](#features)
- [Architecture](#architecture)
- [How consistency works](#how-consistency-works)
- [Getting started](#getting-started)
- [Usage](#usage)
- [Command line](#command-line)
- [HTTP and metrics](#http-and-metrics)
- [Connecting to the Orbistats feed](#connecting-to-the-orbistats-feed)
- [Sample data, schema and Postman](#sample-data-schema-and-postman)
- [Guarantees and limits](#guarantees-and-limits)
- [Project layout](#project-layout)
- [Documentation](#documentation)
- [Testing](#testing)
- [FAQ](#faq)
- [Contributing and support](#contributing-and-support)

## The topic

A match changes every few seconds. Your platform holds many copies of it: API nodes in different zones, a trading view, a notification worker, a mobile cache. Those copies learn about changes through messages, and messages are lost, repeated, delayed and reordered.

The result is **silent divergence**. One user sees 2-1 while another sees 1-1. A goal alert fires twice. A score appears to go backwards after a refresh. No exception is raised and every health check is green.

A **consistency engine** answers six questions:

| Question | Answer used here |
|---|---|
| Which of two versions wins? | A total order derived from the data itself |
| How many copies must agree before success? | Tunable N / W / R quorums |
| How are missed updates repaired? | Hinted handoff, read repair, Merkle anti-entropy |
| Can one user be shown older data? | Session tokens refuse it |
| How does downstream code learn of changes? | Transactional outbox |
| How do you know copies agree? | Audit, metrics and HLC timelines |

## About Orbistats

[Orbistats](https://orbistats.com/) is a sports data and odds API provider for teams building sportsbooks, trading tools, fantasy games, live score apps, media products and analytics.

### Products

| Product | What it is for |
|---|---|
| [Sports Data API](https://orbistats.com/api/sports-data-api.html) | Fixtures, results and team data |
| [Live Scores API](https://orbistats.com/api/live-scores-api.html) | Scores and match events |
| [Sports Statistics API](https://orbistats.com/api/sports-statistics-api.html) | Team and player statistics |
| [Odds API](https://orbistats.com/api/odds-api.html) | Pre-match and live odds |
| [Historical Sports Data API](https://orbistats.com/api/historical-sports-data-api.html) | Archives for research and backtesting |
| [WebSocket API](https://orbistats.com/api/websocket-api.html) | Streaming delivery |
| [Webhooks API](https://orbistats.com/api/webhooks-api.html) | Forwarding feed events to your endpoint |
| [Widgets](https://orbistats.com/widgets.html) | Embeddable live score and odds components |

### Coverage

The website lists 13 sports: [football](https://orbistats.com/sports/football.html), [basketball](https://orbistats.com/sports/basketball.html), [American football](https://orbistats.com/sports/american-football.html), [cricket](https://orbistats.com/sports/cricket.html), [tennis](https://orbistats.com/sports/tennis.html), [baseball](https://orbistats.com/sports/baseball.html), [esports](https://orbistats.com/sports/esports.html), [combat sports](https://orbistats.com/sports/combat-sports.html), [volleyball](https://orbistats.com/sports/volleyball.html), [handball](https://orbistats.com/sports/handball.html), [ice hockey](https://orbistats.com/sports/ice-hockey.html), [golf](https://orbistats.com/sports/golf.html) and [horse racing](https://orbistats.com/sports/horse-racing.html). Actual feed availability varies by sport, competition, data type and account.

### Who it serves

[Sportsbooks](https://orbistats.com/solutions/sportsbooks.html), [trading desks](https://orbistats.com/solutions/trading.html), [media publishers](https://orbistats.com/solutions/media.html), [fantasy platforms](https://orbistats.com/solutions/fantasy.html) and [analytics teams](https://orbistats.com/solutions/analytics.html). See [all use cases](https://orbistats.com/use-cases/).

### For developers

[Developer hub](https://orbistats.com/developers.html) · [Documentation](https://docs.orbistats.com/) · [Quickstart](https://docs.orbistats.com/getting-started/quickstart.html) · [API reference](https://docs.orbistats.com/api-reference/) · [Sandbox](https://sandbox.orbistats.com/) · [Status](https://status.orbistats.com/) · [Pricing](https://orbistats.com/pricing.html) · [Request access](https://orbistats.com/request-access.html)

## Features

| Capability | Module |
|---|---|
| Order-independent merge (max register) | `record.py`, `replica.py` |
| Atomic state, journal and outbox commit | `replica.py` |
| Contradiction detection and quarantine | `replica.py` |
| Safe invariants: reject or warn | `invariants.py` |
| Quorum reads and writes | `quorum.py` |
| Read repair and hinted handoff | `quorum.py` |
| Merkle tree anti-entropy | `merkle.py`, `antientropy.py` |
| Read-your-writes and monotonic reads | `session.py` |
| Hybrid Logical Clock timelines | `clock.py`, `audit.py` |
| Outbox relay with dead letters | `outbox.py` |
| Cursor ingestion with compare-and-set | `ingest.py` |
| Retry with jitter and circuit breaker | `retry.py` |
| Fault injection | `network.py` |
| Audit, Prometheus metrics, HTTP | `audit.py`, `metrics.py`, `server.py` |
| Orbistats feed adapter | `orbistats/` |

## Architecture

```mermaid
flowchart TB
  F[Feed or synthetic sample] --> I[Ingestor and checkpoint]
  I --> C[Coordinator N/W/R]
  C --> R1[(r1)]
  C --> R2[(r2)]
  C --> R3[(r3)]
  R1 <-. Merkle repair .-> R2
  R2 <-. Merkle repair .-> R3
  R1 <-. Merkle repair .-> R3
  R1 --> O[Outbox relay] --> D[Consumers]
  R1 --> M[Audit and metrics]
```

### One write

```mermaid
sequenceDiagram
  participant I as Ingestor
  participant C as Coordinator
  participant A as r1
  participant B as r2
  participant X as r3 (down)
  I->>C: record
  C->>A: apply
  A-->>C: applied
  C->>B: apply
  B-->>C: applied
  C--xX: unreachable, keep hint
  C-->>I: success (W=2)
  I->>I: advance cursor after the whole page
```

## How consistency works

**1. A total order from the data.** `Version(lastUpdate, message id, SHA-256 of content)`. Arrival time never matters.

**2. Merge is a maximum.** It is commutative, associative and idempotent, so any delivery order with any repetition gives the same state.

**3. Checks never break convergence.** A record may be rejected only for what is wrong with the record itself. A score going down compared with history is logged as a warning, because corrections happen.

**4. Quorums bound staleness.** With `W + R > N`, a read set overlaps every successful write.

**5. Repair closes the gaps.** Equal Merkle roots cost one comparison. One differing key among 256 buckets is located in 17.

**6. Honest failure.** A write that misses quorum raises and is *not* rolled back. Retrying is safe.

Read [why it converges](docs/06-why-it-converges.md) for the argument.

## Getting started

Python 3.10 or newer. No packages required to run.

```bash
git clone https://github.com/orbistats/distributed-sports-data-consistency-engine.git
cd distributed-sports-data-consistency-engine
python -m unittest discover -s tests -t .
python examples/partition_demo.py
```

Expected output:

```text
during partition: 3 divergent keys
repair: sent 5 records
after repair: 0 divergent keys
warnings: ['totalHomeScore decreased 2 -> 1']
```

| Example | Shows |
|---|---|
| `partition_demo.py` | A replica cut off, then repaired |
| `convergence_demo.py` | Different lossy streams, identical roots |
| `quorum_demo.py` | A weak quorum serving stale data, and a session refusing it |
| `outbox_demo.py` | Flaky consumer and redelivery |
| `benchmark.py` | Local timing on your machine |
| `orbistats_ingest.py` | Live ingest with your own key |

With Docker: `docker compose up --build`.

## Usage

### Replicas and a quorum

```python
from consistency_engine import Coordinator, Record, Replica, Session, sync_all

replicas = [Replica(n, f"{n}.db") for n in ("r1", "r2", "r3")]
coordinator = Coordinator(replicas, w=2, r=2)
session = Session()

record = Record.build(
    key="SYN-1", source_time=100, message_id=1,
    data={"score": {"totalHomeScore": 1, "totalAwayScore": 0}})

coordinator.write(record, session)
print(coordinator.read("SYN-1", session).data)
sync_all(replicas)
```

### Delivering changes

```python
from consistency_engine.outbox import Relay

def notify(key, data, event_id):
    print(event_id, key, data.get("score"))

Relay(replicas[0], notify).run_once()
```

### Measuring

```python
from consistency_engine.audit import audit
print(audit(replicas)["consistency_ratio"])
```

## Command line

```bash
python -m consistency_engine --dir data load samples/synthetic_messages.json --replica 1
python -m consistency_engine --dir data audit          # shows divergence
python -m consistency_engine --dir data repair
python -m consistency_engine --dir data audit          # now 0 divergent
python -m consistency_engine --dir data get '["SYN-1","Livescore"]'
python -m consistency_engine --dir data history '["SYN-1","Livescore"]'
python -m consistency_engine --dir data requeue
python -m consistency_engine --dir data serve --port 8080
```

## HTTP and metrics

| Path | Returns |
|---|---|
| `/health` | Process liveness only |
| `/consistency` | Full audit as JSON |
| `/metrics` | Prometheus text |

The server binds to `127.0.0.1` and has no authentication.

## Connecting to the Orbistats feed

The [Events reference](https://docs.orbistats.com/api-reference/events.html) documents `GET /api/customer/provider-data` with the `X-Customer-Key` header, `since`, `limit` (1-1000, default 50), optional `sourceName`, and a response `cursor`.

```bash
export ORBISTATS_BASE_URL="https://<host issued to you>"
export ORBISTATS_KEY="<your key>"
python examples/orbistats_ingest.py
```

```bash
curl -sS "$ORBISTATS_BASE_URL/api/customer/provider-data?limit=50&since=0" \
  -H "X-Customer-Key: $ORBISTATS_KEY"
```

**Not live tested.** The adapter is tested against synthetic data only. Before production, confirm the assumptions in [integration notes](docs/19-orbistats-integration.md): full-state messages, timestamp time zone and message id ordering. SSE, WebSocket and settlement channels are documented by Orbistats but not implemented here.

## Sample data, schema and Postman

- [`samples/synthetic_messages.json`](samples/synthetic_messages.json): invented values in the documented envelope, including a score correction. Regenerate with `python scripts/make_samples.py`.
- [`schemas/feed-envelope.schema.json`](schemas/feed-envelope.schema.json): covers only the fields this project reads. It is not an official or complete contract.
- [`postman/`](postman): collection for the ping and pull endpoints, with placeholder variables.

## Guarantees and limits

| You get | You do not get |
|---|---|
| Same records, same state | Linearizability or consensus |
| Older data never replaces newer | Identical event history on every replica |
| Read/write overlap when `W+R>N` | Rollback of partial writes |
| Atomic state and outbox | Exactly-once external effects |
| Divergence you can measure | Delete propagation (no tombstones) |
| Reproducible fault tests | Networked replicas, TLS or membership |

Also: hints are in memory; journal and outbox are not pruned; Merkle trees are rebuilt per call; Byzantine faults are out of scope.

## Project layout

```text
consistency_engine/   engine, CLI, HTTP, Orbistats adapter
tests/                unit, fault-injection and property tests
examples/             runnable demos
docs/                 30 guides and decision records
samples/ schemas/     synthetic data and partial schema
postman/              collection
scripts/              sample and image generators
assets/               banner and social preview
.github/              CI, templates, Dependabot
```

## Documentation

| Foundations | Mechanisms | Operations |
|---|---|---|
| [1. The problem](docs/01-the-problem.md) | [11. Read repair and hints](docs/11-read-repair-and-hints.md) | [21. Observability](docs/21-observability.md) |
| [2. Consistency models](docs/02-consistency-models.md) | [12. Merkle anti-entropy](docs/12-merkle-anti-entropy.md) | [22. Testing](docs/22-testing.md) |
| [3. CAP and PACELC](docs/03-cap-and-pacelc.md) | [13. Session guarantees](docs/13-session-guarantees.md) | [23. Performance](docs/23-performance.md) |
| [4. Architecture](docs/04-architecture.md) | [14. Clocks](docs/14-clocks.md) | [24. Security](docs/24-security.md) |
| [5. Ordering](docs/05-ordering-and-versions.md) | [15. Conflicts](docs/15-conflicts.md) | [25. Deployment](docs/25-deployment-and-scaling.md) |
| [6. Convergence](docs/06-why-it-converges.md) | [16. Invariants](docs/16-invariants.md) | [26. Runbook](docs/26-runbook.md) |
| [7. Idempotency](docs/07-idempotency.md) | [17. Outbox](docs/17-outbox.md) | [27. Troubleshooting](docs/27-troubleshooting.md) |
| [8. Storage](docs/08-storage-and-transactions.md) | [18. Ingestion](docs/18-ingestion-and-checkpoints.md) | [28. Alternatives](docs/28-alternatives.md) |
| [9. Quorum math](docs/09-quorum-math.md) | [19. Orbistats integration](docs/19-orbistats-integration.md) | [29. Readiness](docs/29-production-readiness.md) |
| [10. Failed writes](docs/10-failed-and-ambiguous-writes.md) | [20. Failure catalogue](docs/20-failure-catalogue.md) | [30. Glossary](docs/30-glossary.md) |

Also: [decision records](docs/adr), [backlink plan](docs/backlink-plan.md), [image prompts](docs/image-prompts.md), [publication checklist](docs/publication-checklist.md).

## Testing

```bash
python -m unittest discover -s tests -t .
```

45 tests, no live service calls. CI runs them on Python 3.10 to 3.13.

## FAQ

**Is this a database?** No. It is a readable implementation of the patterns a distributed store uses.

**Why can a lower score win?** It has a newer version. Sports results get corrected. You receive a warning.

**Why did my write fail but the data appeared later?** Failed quorum writes are not rolled back. See [chapter 10](docs/10-failed-and-ambiguous-writes.md).

**Can I use it for bet acceptance?** No. Irreversible decisions need a consensus-backed system.

**Does it work with other feeds?** Yes, if you can build a `Record` with a stable key and a source-derived version.

## Contributing and support

See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md) and [SUPPORT.md](SUPPORT.md). For account and API help use [Orbistats support](https://support.orbistats.com/).

## License

MIT for the code. Orbistats names and marks belong to their owner. Feed data is governed by [Data Licensing](https://orbistats.com/data-licensing.html).

---

Built around [Orbistats sports data](https://orbistats.com/).
