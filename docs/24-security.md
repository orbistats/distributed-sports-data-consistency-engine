# 24. Security

- Keep the customer key in `ORBISTATS_KEY` or a secret manager; never in git.
- The client requires HTTPS, refuses redirects and omits the key from `repr`.
- The documentation also allows a `key` query parameter. This client uses the header, so keys stay out of URL logs.
- The HTTP server is loopback only and unauthenticated. Put authentication and TLS in front before exposing it.
- Replica files hold feed data. Restrict file permissions and follow your licence.
- Digests detect accidental corruption, **not** tampering: anyone who can edit data can recompute them. A networked deployment needs mutual TLS between replicas.
- Do not commit real feed payloads. Samples here are synthetic.

See [Data Licensing](https://orbistats.com/data-licensing.html).
