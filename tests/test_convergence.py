"""Randomised property tests: any delivery order converges to the same state."""
import random

from consistency_engine import sync_all
from tests.helpers import TempCase, rec


def history(rng, n=60):
    return [rec(f"K{rng.randrange(8)}", t=rng.randrange(20), mid=rng.randrange(5),
                home=rng.randrange(4)) for _ in range(n)]


class ConvergenceTests(TempCase):
    def test_loss_duplication_and_reordering(self):
        for seed in range(8):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                records = history(rng)
                replicas = [self.replica(seed, i) for i in range(3)]
                for replica in replicas:
                    seen = [r for r in records if rng.random() < 0.7]
                    seen += rng.sample(seen, len(seen) // 3)
                    rng.shuffle(seen)
                    for record in seen:
                        replica.apply(record)
                sync_all(replicas)
                self.assertEqual(len({r.tree().root for r in replicas}), 1)
                delivered = replicas[0].versions()
                for key, version in delivered.items():
                    self.assertLessEqual(
                        version, max(r.version for r in records if r.key == key))

    def test_state_is_max_of_history(self):
        rng = random.Random(99)
        records = history(rng)
        replica = self.replica(99, 0)
        for record in records:
            replica.apply(record)
        for key, version in replica.versions().items():
            self.assertEqual(version, max(r.version for r in records if r.key == key))

    def replica(self, seed, i):
        from consistency_engine import Replica
        return Replica(f"n{i}", self.path(f"{seed}-{i}.db"))
