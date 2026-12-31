import io
import json
from urllib.error import HTTPError

from consistency_engine import (CheckpointMoved, Coordinator, Network,
                                QuorumNotMet, SourceError)
from consistency_engine.ingest import Checkpoints, Ingestor
from consistency_engine.orbistats import FeedClient, OrbistatsSource, to_record
from scripts.make_samples import build
from tests.helpers import TempCase


class FakeClient:
    """Serves the synthetic sample using the documented cursor behaviour."""

    def __init__(self):
        self.messages = build()["messages"]

    def get_page(self, since, limit):
        page = [m for m in self.messages if m["id"] > since][:limit]
        return {"ok": True, "cursor": page[-1]["id"] if page else since,
                "messages": page}


class SourceTests(TempCase):
    def test_mapping_keys_by_event_and_type(self):
        record = to_record(build()["messages"][0])
        self.assertEqual(json.loads(record.key), ["SYN-1", "Livescore"])

    def test_bad_messages_are_rejected_not_fatal(self):
        client = FakeClient()
        client.messages[1]["data"].pop("lastUpdate")
        page = OrbistatsSource(client).fetch(0, 100)
        self.assertEqual((len(page.records), len(page.rejected)), (7, 1))

    def test_client_sends_documented_request(self):
        seen = {}

        def opener(request, timeout):
            seen["url"] = request.full_url
            seen["key"] = request.get_header("X-customer-key")
            return io.BytesIO(b'{"ok":true,"cursor":0,"messages":[]}')

        client = FeedClient("https://feed.example", "secret", opener=opener)
        client.get_page(0, 50)
        self.assertEqual(
            seen["url"],
            "https://feed.example/api/customer/provider-data?since=0&limit=50")
        self.assertEqual(seen["key"], "secret")
        self.assertNotIn("secret", repr(client))

    def test_client_guards(self):
        with self.assertRaises(ValueError):
            FeedClient("http://feed.example", "k")
        with self.assertRaises(ValueError):
            FeedClient("https://feed.example", "k").get_page(0, 1001)

    def test_auth_failure_is_not_retryable(self):
        def opener(request, timeout):
            raise HTTPError(request.full_url, 401, "no", {}, None)

        with self.assertRaises(SourceError) as caught:
            FeedClient("https://feed.example", "k", opener=opener).get_page()
        self.assertFalse(caught.exception.retryable)


class IngestTests(TempCase):
    def setUp(self):
        super().setUp()
        self.replicas, self.net = self.cluster(), Network()
        self.ingestor = Ingestor(
            OrbistatsSource(FakeClient()),
            Coordinator(self.replicas, network=self.net),
            Checkpoints(self.path("cp.db")), limit=3)

    def test_catch_up(self):
        self.assertEqual(self.ingestor.catch_up(), 8)
        self.assertEqual(len({r.tree().root for r in self.replicas}), 1)

    def test_checkpoint_waits_for_quorum(self):
        self.net.crash("r2")
        self.net.crash("r3")
        with self.assertRaises(QuorumNotMet):
            self.ingestor.step()
        self.assertEqual(self.ingestor.checkpoints.get("orbistats:default"), 0)
        self.net.heal()
        self.assertEqual(self.ingestor.catch_up(), 8)

    def test_compare_and_set(self):
        store = self.ingestor.checkpoints
        store.advance("s", 0, 10)
        with self.assertRaises(CheckpointMoved):
            store.advance("s", 0, 5)
        self.assertEqual(store.get("s"), 10)
