# Contributing

Thank you for helping improve Dual-Gate RDD!

## Proposing Changes

1. Open an issue or draft PR describing the problem, expected behavior, and minimal scope.
2. Keep changes focused and aligned with [docs/architecture.md](docs/architecture.md) and [docs/decision-log.md](docs/decision-log.md).
3. Do not weaken or bypass protected tests or verification gates (`D-009`).

## Protected Tests (`D-009`)

- Existing tests, dogfood fixtures, and validator contracts are protected.
- Never relax assertions or delete checks to make a change pass; propose contract changes explicitly for human review.

## Local Verification

Run the full test suite, dogfood verifier, and whitespace check before submitting:

```sh
python3 -B -m unittest discover -s tests -v
python3 -B tests/dogfood/verify.py
git diff --check
```
