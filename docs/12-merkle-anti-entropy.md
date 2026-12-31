# 12. Anti-entropy with Merkle trees

Comparing two replicas key by key costs a transfer proportional to total data, even when nothing differs. A Merkle tree summarises it.

## Construction

1. Hash each key into one of 256 buckets.
2. A leaf is the hash of the sorted (key, version) hashes in its bucket.
3. A parent is the hash of its two children.

Inputs are length-prefixed so different lists cannot concatenate to the same bytes.

## Comparison

Equal roots: one comparison, done. One differing key: 1 root + 2 per level × 8 levels = **17 comparisons**, then only that bucket is exchanged. The test `test_one_change_is_located_in_logarithmic_steps` asserts this.

## Costs to be honest about

The *comparison* is logarithmic, but `tree()` currently reads all versions and rebuilds the tree each call, which is O(n). A large deployment should maintain leaf hashes incrementally.

## Bucket count

More buckets mean less data exchanged per difference and more hashing. A power of two keeps the tree complete.

## Scheduling

Run `sync_all` on a timer. The interval is your upper bound on divergence for cold keys once connectivity returns. Two rounds let a record travel through an intermediate replica.
