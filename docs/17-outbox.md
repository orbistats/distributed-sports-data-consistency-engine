# 17. Outbox and downstream delivery

## Problem

"Update database, then publish message" has a gap. Crash inside it and the two disagree.

## Solution

`apply` writes the event row in the same transaction as state. `Relay` publishes later.

## Guarantees

- At-least-once delivery.
- Per-key order: a failing event blocks later events of the same key, not other keys.
- After `max_attempts` the event becomes `dead` and later events of that key proceed. Alert on dead letters; `requeue_dead()` retries them, possibly **after** newer events, so consumers should compare before overwriting.

## Which replica relays?

Run the relay on **one** replica per consumer. Running it on all three delivers three copies with different `event_id`s. If that replica fails over to another, expect repeats and gaps in intermediate states (chapter 6); consumers should treat events as state snapshots, not increments.

Events are emitted only when content changes, not for a newer version with identical data.
