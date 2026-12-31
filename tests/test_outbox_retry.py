from consistency_engine import SourceError
from consistency_engine.outbox import Relay
from consistency_engine.retry import Breaker, retry
from tests.helpers import TempCase, rec


class OutboxTests(TempCase):
    def test_failure_blocks_only_that_key_then_dead_letters(self):
        replica = self.cluster(1)[0]
        for record in (rec("A", t=1), rec("B", t=1), rec("A", t=2, home=1)):
            replica.apply(record)
        seen = []

        def handler(key, data, event_id):
            if key == "A":
                raise RuntimeError("boom")
            seen.append(event_id)

        relay = Relay(replica, handler, max_attempts=2)
        self.assertEqual(relay.run_once(), 1)
        self.assertEqual(seen, ["r1:2"])
        relay.run_once()                       # first A event dies
        self.assertEqual(replica.outbox_counts()["dead"], 1)
        self.assertEqual(replica.requeue_dead(), 1)
        self.assertEqual(replica.outbox_counts()["pending"], 2)


class RetryTests(TempCase):
    def test_retries_then_succeeds(self):
        calls, sleeps = [], []

        def flaky():
            calls.append(1)
            if len(calls) < 3:
                raise SourceError("x")
            return "ok"

        self.assertEqual(retry(flaky, sleep=sleeps.append), "ok")
        self.assertEqual(len(sleeps), 2)

    def test_non_retryable_raises_at_once(self):
        def denied():
            raise SourceError("HTTP 401", retryable=False)

        with self.assertRaises(SourceError):
            retry(denied, sleep=lambda _: self.fail("must not sleep"))

    def test_breaker_opens_and_cools_down(self):
        now = [0.0]
        breaker = Breaker(threshold=2, cooldown=10, clock=lambda: now[0])
        breaker.failure()
        breaker.failure()
        self.assertFalse(breaker.allow())
        now[0] = 11
        self.assertTrue(breaker.allow())
        breaker.success()
        self.assertIsNone(breaker.opened_at)
