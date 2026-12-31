from consistency_engine import Network, sync_all, sync_pair
from consistency_engine.merkle import MerkleTree
from tests.helpers import TempCase, rec


class MerkleTests(TempCase):
    def test_equal_state_equal_root(self):
        a, b, _ = self.cluster()
        for replica in (a, b):
            replica.apply(rec())
        self.assertEqual(a.tree().root, b.tree().root)
        self.assertEqual(a.tree().diff(b.tree()), ([], 1))

    def test_one_change_is_located_in_logarithmic_steps(self):
        a, b, _ = self.cluster()
        for i in range(200):
            a.apply(rec(f"K{i}"))
            b.apply(rec(f"K{i}"))
        b.apply(rec("K7", t=200, home=1))
        buckets, comparisons = a.tree().diff(b.tree())
        self.assertEqual(len(buckets), 1)
        self.assertEqual(comparisons, 17)  # 1 + 2 * 8 levels

    def test_shape_validation(self):
        with self.assertRaises(ValueError):
            MerkleTree([], 100)
        with self.assertRaises(ValueError):
            MerkleTree([], 4).diff(MerkleTree([], 8))


class AntiEntropyTests(TempCase):
    def test_both_directions_are_repaired(self):
        a, b, _ = self.cluster()
        a.apply(rec("A"))
        b.apply(rec("B"))
        report = sync_pair(a, b)
        self.assertEqual(report.records_applied, 2)
        self.assertEqual(a.versions(), b.versions())
        self.assertEqual(sync_pair(a, b).records_sent, 0)

    def test_partition_skips_then_heals(self):
        replicas = self.cluster()
        net = Network()
        net.partition(["r1"], ["r2", "r3"])
        replicas[0].apply(rec())
        self.assertEqual(sync_all(replicas, network=net).skipped_pairs, 4)
        self.assertIsNone(replicas[1].get("SYN-1"))
        net.heal()
        sync_all(replicas, network=net)
        self.assertEqual(len({r.tree().root for r in replicas}), 1)
