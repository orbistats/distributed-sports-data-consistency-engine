# 2. Consistency models, in sports terms

| Model | Promise | Sports example | Here |
|---|---|---|---|
| Eventual | Replicas agree if updates stop | A league table page | Yes |
| Strong eventual | Replicas with the same updates are identical | Any mirrored scoreboard | Yes |
| Read-your-writes | You see what you wrote | Operator corrects a score | With `Session` |
| Monotonic reads | You never go backwards | A fan refreshing the app | With `Session` |
| Linearizable | Behaves like one copy | Atomic bet acceptance | **No** |

## Strong eventual consistency

This is the core property. If two replicas have processed the same *set* of records, in any order and any number of times, their state is byte-identical. It needs no locks and no leader. Chapter 6 shows why it holds.

## Why not linearizability?

Linearizability requires consensus (for example Raft or Paxos): a majority must agree on an order before anything is acknowledged. That is the right tool when an action cannot be undone, such as accepting a stake at a price. It is usually the wrong tool for mirroring a feed, because the feed already decides the order and availability matters more.

Do not use this engine to decide whether to accept money. Use it to keep copies of observed data consistent, then make irreversible decisions in a system built for them.

## Choosing

Ask of each read: *what is the cost of being a few seconds old?* If it is cosmetic, read one replica. If a user would notice going backwards, use a session. If money moves, this is not the layer to decide it.
