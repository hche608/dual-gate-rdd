# Dual-Gate RDD

A universal, polyglot, agent-independent methodology for result-first specification, executable acceptance, and independent verification, delivered as a portable Agent Skill.

## Current Baseline

- **Single Portable Skill:** [`skills/rdd/SKILL.md`](skills/rdd/SKILL.md) — result-first decomposition, L1/L2/L3 risk-scaled verification, test-surface protection, and lean token discipline.
- **Target Hosts:** Antigravity, Codex, and Claude Code.
- **License:** [MIT](LICENSE).

## How RDD Compares to Community Agent Skills

| Dimension | Dual-Gate RDD | Typical Community TDD Skills (`obra/superpowers` / `agent-skills`) |
| --- | --- | --- |
| **Verification scaling** | `L1`/`L2`/`L3` risk tiers + token-budget discipline | One-size-fits-all TDD |
| **Task coverage** | 6 composable task types (behavior, bug fix, refactor, architecture/security, ops/deployment, docs/config) | Single-lane coding |
| **Trust & gates** | Untrusted-by-default output, protected test surface, `pre_fix_red_evidence`, machine-checkable Run Report schema, L3 diff-only adversarial review | Single-agent self-discipline |

## How RDD Differs from BDD

- **BDD** focuses on aligning business behavior and automated tests (e.g., Given-When-Then) — it is a specification and testing technique.
- **RDD** focuses on the Agent delivery trust, authority, and verification boundary (Human authority over scope/risk/release, protected tests, no completion without executable checks, risk-scaled independence).
- **Complementary:** BDD and TDD are optional techniques used inside RDD, not mutually exclusive.

## Quick Install & Usage

Copy or symlink `skills/rdd` into your host's skills directory, then invoke the `rdd` skill:

- **Antigravity:** `~/.gemini/config/skills/rdd` (global) or `.gemini/skills/rdd` (workspace)
- **Codex:** `~/.codex/skills/rdd` (global) or `.codex/skills/rdd` (workspace)
- **Claude Code:** `~/.claude/skills/rdd` (global) or `.claude/skills/rdd` (workspace)

Example (symlink from repository root):

```sh
ln -s "$(pwd)/skills/rdd" ~/.codex/skills/rdd
```

## Local Verification

```sh
python3 -B -m unittest tests/test_docs_minimal.py -v
python3 -B tests/dogfood/verify.py
python3 -B scripts/validate_run_report.py --help
```

## Documentation & Governance

- [Decision Log](docs/decision-log.md) — accepted decisions (`D-001`–`D-013`) and proposed future ideas (`PD-002`–`PD-004`: Dual-Gate verification, 6-Skill split, status vocabulary).
- [docs/](docs/) — architecture, trust model, evidence model, skill contracts, and pilot findings.

## License

Released under the [MIT License](LICENSE).
