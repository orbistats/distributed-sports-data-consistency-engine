# 19. Orbistats integration

Read on 2026-12-31: [API reference](https://docs.orbistats.com/api-reference/) and [Events](https://docs.orbistats.com/api-reference/events.html). This is not an official SDK.

## Documented and used

| Item | Value |
|---|---|
| Pull | `GET /api/customer/provider-data` |
| Auth | `X-Customer-Key` header |
| `since` | Previous response `cursor`, default 0 |
| `limit` | 1-1000, default 50 |
| `sourceName` | Optional |
| Envelope | `ok`, `cursor`, `messages[]` |
| Identity | `data.orbistatsId`, `data.dataType` |
| Time | `data.lastUpdate`, `DD.MM.YYYY, HH:mm:ss` |
| Errors | 401 bad key, 403 source not allowed, 500 retry with backoff |

## Documented but not implemented here
SSE (`/api/customer/provider-data/stream`), WebSocket (`/api/customer/ws`), settlement replay and the market catalogue.

## Confirm before production
1. Is each message the full state for its key? If partial, replacing state loses fields.
2. What time zone is `lastUpdate`?
3. Are message ids increasing within one second?
4. How far back can `since` read?
5. What polling frequency is appropriate for your plan?
6. Which sports and leagues does your key include?

Try the [sandbox](https://sandbox.orbistats.com/) first. Keys belong in environment variables.
