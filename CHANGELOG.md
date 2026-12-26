# Changelog

All notable changes to this project will be documented in this file.

## [0.1.0] - 2026-12-26

Initial open-source baseline for Dual-Gate RDD.

- **Single-Skill Baseline:** Portable [`skills/rdd/SKILL.md`](skills/rdd/SKILL.md) covering result-first framing, human approval gates, and test-surface protection.
- **Risk-Scaled Verification:** `L1` / `L2` / `L3` verification tiers with lean token discipline and `L3` diff-only adversarial review.
- **Run Report Validator:** [`scripts/validate_run_report.py`](scripts/validate_run_report.py) enforcing machine-checkable Run Report schemas and `pre_fix_red_evidence`.
- **Dogfood & CI Gates:** [`tests/dogfood/verify.py`](tests/dogfood/verify.py), contract unit tests, and GitHub Actions CI workflow.
