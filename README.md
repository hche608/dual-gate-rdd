# Dual-Gate RDD

A universal, polyglot, agent-independent methodology for result-first specification, executable acceptance, and independent verification, delivered as a portable Agent Skill ([`skills/rdd/SKILL.md`](skills/rdd/SKILL.md)) for Antigravity, Codex, and Claude Code. Unlike BDD/TDD—which are optional specification and testing techniques used inside RDD—Dual-Gate RDD governs the delivery trust, authority, and verification boundary.

## How RDD Compares to Community Agent Skills

| Dimension | Dual-Gate RDD | Typical Community TDD Skills (`obra/superpowers` / `agent-skills`) |
| --- | --- | --- |
| **Verification scaling** | `L1`/`L2`/`L3` risk tiers + token-budget discipline | One-size-fits-all TDD |
| **Task coverage** | 6 composable task types (behavior, bug fix, refactor, architecture/security, ops/deployment, docs/config) | Single-lane coding |
| **Trust & gates** | Untrusted-by-default output, protected test surface, `pre_fix_red_evidence`, Run Report schema, L3 diff-only adversarial review | Single-agent self-discipline |

## Install

```sh
npx skills add hche608/dual-gate-rdd --skill rdd
```

Or symlink/copy `skills/rdd` into your host's skills directory (`~/.claude/skills/rdd`, `~/.codex/skills/rdd`, or `~/.gemini/config/skills/rdd`):

```sh
ln -s "$(pwd)/skills/rdd" ~/.codex/skills/rdd
```

## Quick Start (3 minutes)

1. **Frame & Map** — Invoke `rdd`; it classifies the task (`L1`/`L2`/`L3`) and proposes a minimal acceptance plan.
2. **Human Approval** — Confirm scope, risk tier, and protected tests before implementation.
3. **E2E RED/GREEN** — Run executable checks before and after the change without weakening protected tests.
4. **Run Report** — Review the Run Report (and diff-only adversarial review for `L3`).

Example prompt: `Use rdd to fix the empty-input crash. Propose scope, risk, and a failing CLI regression check; wait for my approval before implementation.`

Save as `run_report.json` using the [Run Report fields](skills/rdd/references/verify.md#5-run-report); validate locally with `python3 -B scripts/validate_run_report.py run_report.json` ([schema details](scripts/README.md#minimal-json-schema-fields)).

## Recommended Optional Skills

`rdd` works standalone; you can optionally pair it with:
- [`ponytail`](https://github.com/DietrichGebert/ponytail) — Verify-phase quality and anti-bloat review.
- [`Backlog.md`](https://github.com/MrLesk/Backlog.md) — Git-native task tracking without Orca.
- [`brainstorming`](https://github.com/obra/superpowers/tree/main/skills/brainstorming) / [`grill-me`](https://github.com/mattpocock/skills/tree/main/skills/productivity) — Plan-phase exploration and assumption stress-testing.
- [`systematic-debugging`](https://github.com/obra/superpowers/tree/main/skills/systematic-debugging) — Build-phase root-cause debugging.
- [`receiving-code-review`](https://github.com/obra/superpowers/tree/main/skills/receiving-code-review) — Verify review feedback before changing code.
- [`writing-skills`](https://github.com/obra/superpowers/tree/main/skills/writing-skills) — Authoring and testing `SKILL.md` skills.

## Documentation & Feedback

- **Docs**: [Decision Log](docs/decision-log.md) (`D-001`–`D-013`, `PD-002`–`PD-004`) and [docs/](docs/) (architecture, trust/evidence models, skill contracts, pilot findings).
- **Local checks**: `python3 -B -m unittest discover -s tests -v` and `python3 -B tests/dogfood/verify.py`.
- **Feedback**: Share pilot reports or false-PASS findings via [GitHub Issues](https://github.com/hche608/dual-gate-rdd/issues/new/choose).
- **License**: [MIT](LICENSE).
