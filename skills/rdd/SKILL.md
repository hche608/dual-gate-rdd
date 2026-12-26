---
name: rdd
description: Draft and execute a bounded, result-first engineering workflow (Plan -> Build -> Verify) with explicit human approval, executable acceptance checks, and traceable verification evidence. Use when planning or delivering features, bug fixes, refactors, CI/security, operations, or doc/config tasks that require explicit human approval, executable acceptance checks, and traceable evidence.
---

# RDD

Human owns scope, acceptance, risk decisions, architecture, exceptions, and release. The Producer may recommend a result, but must never self-accept, approve a specification, downgrade risk to weaken evidence, or claim ungranted approval.

## Phase 1: Plan

1. **Explore**: Inspect read-only first; separate confirmed requirements, assumptions, proposals, and open questions.
2. **Clarify**: When ambiguous, ask the Human item-by-item with options (marking one recommended) instead of guessing; flag one-way doors (irreversible actions).
3. **Decompose**: Bind every mandatory outcome/constraint to an observable check (artifact, command, expected output, pass/fail rule) and assign risk tier (`L1`/`L2`/`L3`). For non-trivial, multi-part, or ambiguous tasks, follow `references/planning.md`.
4. **Approve**: Present outcome, scope, and check direction to the Human and wait for explicit approval before writes (use two-phase read-only-first when the host lacks write isolation); re-approve if outcome, scope, risk, or reserved authority changes.

## Phase 2: Build

Execute approved units within the declared boundary; treat `## Tests and implementation boundary` as a hard gate before and during implementation.

## Tests and implementation boundary

Protect the existing test surface (tests, fixtures, helpers, snapshots, config): never edit, weaken, skip, or delete it without explicit Human approval.

After Human approval of the outcome and test direction, agents may author pre-implementation acceptance tests for approved new behavior; once implementation starts, agent-added tests are restricted to regression checks for bugs/vulnerabilities found during that work (never backfill a missing acceptance test after seeing implementation and present it as pre-implementation evidence). Confirmed bugs require a regression check that fails pre-fix and passes post-fix in a controlled environment; otherwise mark `BLOCKED` and escalate to the Human.

For new behavior features: (1) define and obtain Human approval for the executable acceptance contract before implementation, (2) add and run a user-path E2E acceptance check before implementation and observe RED for the expected missing behavior, (3) implement the behavior and rerun the check to GREEN, and (4) keep pre-existing protected tests unchanged.

Test placement, discovery, and handoff: name the exact acceptance commands and discovery paths before implementation, confirming each required check is actually included without mutating protected directories (for example, `python3 -B`). Declare protected files and the single writer for the worktree, and keep reviewers read-only against a pinned commit. When discovery or scope conflicts, go `BLOCKED` with Human escalation rather than moving tests or editing protected files.

## Phase 3: Verify

Every mandatory condition requires an executable check; missing, unrunnable, or inconclusive evidence leaves it unmet.

- **Match check to task type and risk**: Apply the task-type minimum checks and `L1`/`L2`/`L3` independence rules in `references/verify.md` (and `references/planning.md` for tier definitions).
- **Lean CI & diff-only review**: Put deterministic checks in CI/scripts. Keep independent reviewers diff-only and read-only without duplicating full CI runs; for pure doc/Skill edits use lightweight checks (`git diff --check` + concise diff review) and reserve heavy TDD + adversarial review for high-risk code or gates.
- **Record & escalate honestly**: Install dependencies in fresh worktrees before running checks. Run checks against the exact evaluated artifact and record revision, runner, command, observation, status, and limitations. Producer evidence or exit codes alone do not prove an outcome. Use `BLOCKED` as a plain-English escalation cue (`PD-004` remains `PROPOSED`); never turn missing or conflicting evidence into acceptance.
- **L2/L3 reviews & handoffs**: Follow `references/verify.md` for claim verification, consequence-ranked findings, and State-vs-History handoffs.

## Run report

Record `approved_outcome`, `approval_provenance`, `outcome_to_check_mapping`, `artifact`, `checks`, `implementation_changes`, `test_changes`, `task_type`, `risk_classification`, and `human_decision` per `references/verify.md#run-report`.
Optional repo-local validation: `python3 -B scripts/validate_run_report.py <report.json>` (or an equivalent native validator).

## Recommended Skill Adapters

`rdd` works standalone. When installed on the host, pair with:
- **Plan**: `brainstorming` (alternatives), `grill-me` (assumptions & one-way doors)
- **Build**: `tdd` / `bdd` (test-first), `systematic-debugging` (root-cause fixes)
- **Verify**: `ponytail-review` / `ponytail-audit` (quality/anti-bloat), `receiving-code-review` (verify feedback before editing)
