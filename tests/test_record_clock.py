import unittest

from consistency_engine.clock import HybridClock, Stamp
from consistency_engine.record import Record, Version, canonical
from tests.helpers import rec


class RecordTests(unittest.TestCase):
    def test_canonical_ignores_key_order(self):
        self.assertEqual(canonical({"a": 1, "b": 2}), canonical({"b": 2, "a": 1}))

    def test_version_order(self):
        self.assertLess(Version(1, 9, "z"), Version(2, 1, "a"))
        self.assertLess(Version(2, 1, "a"), Version(2, 2, "a"))
        self.assertLess(Version(2, 2, "a"), Version(2, 2, "b"))

    def test_record_is_isolated_from_caller(self):
        data = {"score": {"totalHomeScore": 1}}
        record = Record.build("k", 1, 1, data)
        data["score"]["totalHomeScore"] = 9
        self.assertEqual(record.data["score"]["totalHomeScore"], 1)

    def test_wire_round_trip_detects_corruption(self):
        wire = rec(home=1).to_wire()
        self.assertEqual(Record.from_wire(wire), rec(home=1))
        wire["data"]["score"]["totalHomeScore"] = 7
        with self.assertRaises(ValueError):
            Record.from_wire(wire)


class ClockTests(unittest.TestCase):
    def test_monotonic_when_wall_clock_goes_back(self):
        times = iter([10.0, 5.0, 1.0])
        clock = HybridClock("a", now=lambda: next(times))
        stamps = [clock.tick() for _ in range(3)]
        self.assertEqual(stamps, sorted(stamps))
        self.assertEqual(len(set(stamps)), 3)

    def test_observe_preserves_causality(self):
        slow = HybridClock("slow", now=lambda: 1.0)
        remote = Stamp(99_000, 4, "fast")
        slow.observe(remote)
        self.assertGreater(slow.tick(), remote)

    def test_encoded_form_sorts_and_decodes(self):
        a, b = Stamp(5, 1, "n-1"), Stamp(5, 2, "n-1")
        self.assertLess(a.encode(), b.encode())
        self.assertEqual(Stamp.decode(a.encode()), a)


if __name__ == "__main__":
    unittest.main()
