from consistency_engine import (Coordinator, Network, QuorumNotMet, Session,
                                SessionUnsatisfied)
from tests.helpers import TempCase, rec


class QuorumTests(TempCase):
    def setUp(self):
        super().setUp()
        self.replicas, self.net = self.cluster(), Network()
        self.c = Coordinator(self.replicas, network=self.net)

    def test_one_replica_down_is_tolerated_and_handed_off(self):
        self.net.crash("r3")
        self.assertEqual(self.c.write(rec(home=1)), 2)
        self.assertIsNone(self.replicas[2].get("SYN-1"))
        self.net.restart("r3")
        self.assertEqual(self.c.hand_off(), 1)
        self.assertIsNotNone(self.replicas[2].get("SYN-1"))

    def test_failed_write_is_not_rolled_back(self):
        self.net.crash("r2")
        self.net.crash("r3")
        with self.assertRaises(QuorumNotMet):
            self.c.write(rec(home=1))
        self.assertIsNotNone(self.replicas[0].get("SYN-1"))

    def test_read_repairs_stale_replica(self):
        self.replicas[0].apply(rec(t=1))
        self.replicas[1].apply(rec(t=2, home=1))
        self.assertEqual(self.c.read("SYN-1").version.source_time, 2)
        self.assertEqual(self.replicas[0].get("SYN-1").version.source_time, 2)
        self.assertEqual(self.c.stats["read_repairs"], 1)

    def test_read_overlaps_write(self):
        self.net.crash("r3")
        self.c.write(rec(home=2))
        self.net.restart("r3")
        self.net.crash("r1")
        self.assertEqual(self.c.read("SYN-1").data["score"]["totalHomeScore"], 2)

    def test_ack_loss_then_retry_is_safe(self):
        self.net.ack_loss = 1.0
        with self.assertRaises(QuorumNotMet):
            self.c.write(rec(home=1))
        self.net.ack_loss = 0.0
        self.assertEqual(self.c.write(rec(home=1)), 3)
        self.assertEqual(self.replicas[0].outbox_counts()["pending"], 1)

    def test_configuration_checks(self):
        with self.assertRaises(ValueError):
            Coordinator(self.replicas, w=4)
        self.assertTrue(self.c.strict)
        self.assertFalse(Coordinator(self.replicas, w=1, r=1).strict)

    def test_hint_limit(self):
        c = Coordinator(self.replicas, network=self.net, max_hints=1)
        self.net.crash("r3")
        c.write(rec("A"))
        c.write(rec("B"))
        self.assertEqual(c.stats["hints_dropped"], 1)


class SessionTests(TempCase):
    def test_weak_quorum_session_refuses_stale_answer(self):
        replicas, net = self.cluster(), Network()
        c = Coordinator(replicas, w=1, r=1, network=net)
        session = Session()
        net.crash("r1")
        net.crash("r2")
        c.write(rec(t=5, home=1), session)
        net.heal()
        net.crash("r3")
        replicas[0].apply(rec(t=1))
        with self.assertRaises(SessionUnsatisfied):
            c.read("SYN-1", session)
        net.heal()
        self.assertEqual(c.read("SYN-1", session).version.source_time, 5)

    def test_token_round_trip(self):
        session = Session()
        session.saw("k", rec(t=3).version)
        session.saw("k", rec(t=1).version)
        again = Session.from_token(session.token())
        self.assertEqual(again.required("k").source_time, 3)
