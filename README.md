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

## Install

Install via the Skills CLI:

```sh
npx skills add hche608/dual-gate-rdd --skill rdd
```

Or copy/symlink `skills/rdd` into your host's skills directory:

- **Claude Code:** `~/.claude/skills/rdd` (global) or `.claude/skills/rdd` (workspace)
- **Codex:** `~/.codex/skills/rdd` (global) or `.codex/skills/rdd` (workspace)
- **Antigravity:** `~/.gemini/config/skills/rdd` (global) or `.gemini/skills/rdd` (workspace)

```sh
ln -s "$(pwd)/skills/rdd" ~/.codex/skills/rdd
```

## Quick Start (3 minutes)

1. **Frame & Map** — Invoke `rdd` with your goal; it classifies the task (`L1`/`L2`/`L3`) and proposes a minimal acceptance plan.
2. **Human Approval** — Confirm scope, risk level, and protected tests before implementation starts.
3. **E2E RED/GREEN** — Run executable checks before and after the change without weakening protected tests.
4. **Run Report** — Review the structured Run Report (and diff-only adversarial review for `L3`).

Example prompt: `Use rdd to fix the empty-input crash. Propose scope, risk, and a failing CLI regression check; wait for my approval before implementation.`

Save the result as `run_report.json` using the [portable Run Report fields](skills/rdd/SKILL.md#run-report); repository users can validate it with `python3 -B scripts/validate_run_report.py run_report.json` ([schema details](scripts/README.md#minimal-json-schema-fields)).

## Recommended Optional Skills

`rdd` works standalone with no external dependencies; you can optionally pair it with:
- [`ponytail`](https://github.com/DietrichGebert/ponytail) — Verify-phase quality and anti-bloat review.
- [`Backlog.md`](https://github.com/MrLesk/Backlog.md) — Git-native task tracking for external users without Orca.
- `brainstorming` / `grill-me` — Plan-phase exploration ([`brainstorming`](https://github.com/obra/superpowers/tree/main/skills/brainstorming)) and assumption refinement ([`grill-me`](https://github.com/mattpocock/skills/tree/main/skills/productivity)).
- [`systematic-debugging`](https://github.com/obra/superpowers/tree/main/skills/systematic-debugging) — Build-phase root-cause debugging before proposing fixes.
- [`receiving-code-review`](https://github.com/obra/superpowers/tree/main/skills/receiving-code-review) — Verify-phase discipline to verify review feedback before changing code.
- [`writing-skills`](https://github.com/obra/superpowers/tree/main/skills/writing-skills) — Authoring and testing `SKILL.md` skills themselves.

## Feedback

Tried Dual-Gate RDD on a real project? Share pilot reports, friction, or false-PASS findings via [GitHub Issues](https://github.com/hche608/dual-gate-rdd/issues/new/choose).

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
