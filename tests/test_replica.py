from consistency_engine import Outcome, Record, Replica
from tests.helpers import TempCase, rec


class ReplicaTests(TempCase):
    def setUp(self):
        super().setUp()
        self.r = Replica("r1", self.path("r1.db"))

    def test_apply_duplicate_stale(self):
        self.assertIs(self.r.apply(rec(t=2, home=1)), Outcome.APPLIED)
        self.assertIs(self.r.apply(rec(t=2, home=1)), Outcome.DUPLICATE)
        self.assertIs(self.r.apply(rec(t=1)), Outcome.STALE)
        self.assertEqual(self.r.get("SYN-1").data["score"]["totalHomeScore"], 1)

    def test_contradiction_is_recorded_in_any_order(self):
        a, b = rec(home=1), rec(home=2)
        other = Replica("r2", self.path("r2.db"))
        for x in (a, b):
            self.r.apply(x)
        for x in (b, a):
            other.apply(x)
        self.assertEqual(self.r.versions(), other.versions())
        self.assertEqual(self.r.conflicts(), other.conflicts())
        self.assertEqual(len(self.r.conflicts()), 1)

    def test_invalid_record_is_quarantined(self):
        bad = Record.build("k", 1, 1, {"score": {"totalHomeScore": -1}})
        self.assertIs(self.r.apply(bad), Outcome.REJECTED)
        self.assertEqual(self.r.quarantined(), 1)
        self.assertIsNone(self.r.get("k"))

    def test_score_decrease_warns_but_applies(self):
        self.r.apply(rec(t=1, home=2))
        self.assertIs(self.r.apply(rec(t=2, home=1)), Outcome.APPLIED)
        self.assertEqual(self.r.warnings()[0][1], "totalHomeScore decreased 2 -> 1")

    def test_state_survives_restart(self):
        self.r.apply(rec(home=3))
        again = Replica("r1", self.path("r1.db"))
        self.assertEqual(again.get("SYN-1").data["score"]["totalHomeScore"], 3)
        self.assertGreater(again.clock.tick().encode(), self.r.journal()[-1][0])

    def test_outbox_only_for_content_changes(self):
        self.r.apply(rec(t=1))
        self.r.apply(rec(t=2))          # newer version, same content
        self.r.apply(rec(t=3, home=1))
        self.assertEqual(self.r.outbox_counts()["pending"], 2)

    def test_memory_database_refused(self):
        with self.assertRaises(ValueError):
            Replica("x", ":memory:")
