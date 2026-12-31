# Contributing
1. Open an issue describing the failure or behaviour.
2. Add a test that fails without your change.
3. Keep runtime dependencies at zero.
4. Run `python -m unittest discover -s tests -t .`

A change to the merge rule needs an argument for why replicas still converge. Use synthetic data only.
