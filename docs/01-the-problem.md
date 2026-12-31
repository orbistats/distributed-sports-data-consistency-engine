# 1. The consistency problem in sports data

A sports platform rarely has one copy of a match. It has an API node, a second API node in another zone, a trading service, a notification worker and a cache. Each learns about the world through messages, and messages misbehave.

## Five ways copies drift apart

| Failure | What happens | Visible symptom |
|---|---|---|
| Loss | A node never receives an update | One server shows 1-0, another 2-0 |
| Duplication | A retry delivers the same message twice | A goal notification is sent twice |
| Reordering | An older message arrives after a newer one | The score "goes back" |
| Partition | Nodes cannot talk for a while | Two halves of the fleet disagree |
| Crash | A process dies between two writes | Data saved, event never published |

## A worked example

Node A receives `0-0`, `1-0`, `2-0`. Node B loses the second and receives the third late, after a replayed first message. A naive "last write wins by arrival" leaves B at `0-0` while A shows `2-0`. Nothing raised an error; both look healthy.

That silence is the real danger. Uptime dashboards stay green while users see different scores.

## What "consistent" means here

The engine does **not** promise that all copies are identical at every instant. It promises:

1. **Convergence** — once replicas can exchange data, they reach the same state.
2. **No regression** — a replica never replaces newer data with older.
3. **Bounded, measurable divergence** — you can ask how many keys disagree right now.
4. **Honest failure** — when a guarantee cannot be met, the caller gets an error, not a guess.

Each later chapter explains how one of these is achieved and where it stops.
