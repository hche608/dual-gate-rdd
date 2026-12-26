---
name: rdd
description: Draft and execute a bounded, result-first engineering workflow with explicit human approval, executable acceptance checks, and traceable verification evidence. Use when planning or delivering features, bug fixes, refactors, CI/security, operations, or doc/config tasks that require explicit human approval, executable acceptance checks, and traceable evidence.
---

# RDD

> Scope: `PD-002..PD-004` remain unapproved proposals; BDD and TDD are optional techniques, not project-wide policy.

## Authority and approval

The Human owns scope, acceptance, risk decisions, architecture, exceptions, and release. The Producer may recommend a result but must never self-accept, approve a specification, downgrade risk to weaken evidence, or claim ungranted approval.

1. **Frame**: Restate the outcome; separate confirmed requirements, assumptions, proposals, and open questions.
2. **Map**: Bind every mandatory outcome/constraint to an observable check (artifact, setup, command, expected output, pass/fail rule). For non-trivial/multi-part work, decompose into outcome-bounded, independently verifiable units with target artifact, check, and risk tier.
3. **Approve**: Present outcome and check direction to the Human and wait for explicit approval before implementing; record approval provenance. When the host lacks write isolation, run read-only planning first and unlock writes only after approval.
4. **Pause**: Stop for Human re-approval if outcome, acceptance direction, scope, risk, or reserved authority changes.

## Tests and implementation boundary

Protect the existing test surface (tests, fixtures, helpers, snapshots, config): never edit, weaken, skip, or delete it without explicit Human approval.

After Human approval of the outcome and test direction, agents may author pre-implementation acceptance tests for approved new behavior; once implementation starts, agent-added tests are restricted to regression checks for bugs/vulnerabilities found during that work (never backfill a missing acceptance test after seeing implementation and present it as pre-implementation evidence). Confirmed bugs require a regression check that fails pre-fix and passes post-fix in a controlled environment; otherwise mark `BLOCKED` and escalate to the Human.

For new behavior features: (1) define and obtain Human approval for the executable acceptance contract before implementation, (2) add and run a user-path E2E acceptance check before implementation and observe RED for the expected missing behavior, (3) implement the behavior and rerun the check to GREEN, and (4) keep pre-existing protected tests unchanged.

Test placement, discovery, and handoff: name the exact acceptance commands and discovery paths before implementation, confirming each required check is actually included without mutating protected directories (for example, `python3 -B`). Declare protected files and the single writer for the worktree, and keep reviewers read-only against a pinned commit. When discovery or scope conflicts, go `BLOCKED` with Human escalation rather than moving tests or editing protected files.

## Verification and evidence

Every mandatory condition requires an executable check; missing, unrunnable, or inconclusive evidence leaves it unmet. Compose applicable task-type guidance:

| Task Type | Minimum Verification Guidance |
|---|---|
| User-visible behavior | At least one executable E2E user journey through the real user path (API/unit tests supplement, never replace); if none is runnable, mark `BLOCKED`. |
| Bug fix | Regression test per confirmed bug: fails pre-fix, passes post-fix. |
| Internal refactor | Preserve external behavior; existing acceptance/E2E tests pass unchanged. |
| Architecture/security | Executable check per mandatory acceptance condition; Human review/risk approval supplements, never replaces. |
| Deployment/operations | Executably validate config/deployment plan and post-deployment health in target/representative env; high-risk adds rollback checks. |
| Documentation/configuration | Configuration needs executable validation; documentation needs runnable examples or automated checks. |

Scale verification independence and reviewer cost to risk:
- **L1 (Low risk)**: docs, comments, isolated low-impact edits — deterministic checks, CI pass, light diff sanity check; no heavy multi-agent review.
- **L2 (Medium risk)**: standard features, internal refactors — CI and key-path E2E/regression checks; targeted independent review only when risk/ambiguity warrants.
- **L3 (High risk)**: CI/gates, auth/security, data changes, architecture boundaries, protected-test changes — mandatory independent adversarial review plus explicit Human approval.

Put deterministic checks in CI/scripts. Keep independent reviewers diff-only and incremental without duplicating CI full-suite runs, and parallelize CI with review where practical. For pure doc or Skill edits, use lightweight checks (`git diff --check` and concise diff review), batch small edits into fewer PRs, and reserve heavy TDD + adversarial review for high-risk code or gates.

Persist check definitions, inputs, and observations in repository/reviewable artifacts. Run checks against the exact evaluated artifact and record revision/identity, runner, command, observation, status, and limitations so a Human can rerun them. Producer evidence or exit codes alone do not prove an outcome; state the evidence-independence basis and shared assumptions. `BLOCKED` here is a plain-English escalation cue, not an approved `PD-004` project-wide gate status (`PD-004` remains `PROPOSED`); never turn missing or conflicting evidence into acceptance.

## Run report

Record (and validate JSON reports with `python3 -B scripts/validate_run_report.py <report.json>`):
- Approved outcome, approval provenance, and outcome-to-check mapping.
- Evaluated artifact/revision and each check's runner, command, observation, status, and limitations.
- Implementation and test changes (including rationale for any post-implementation regression check).
- Human-confirmed risk tier (`L1`/`L2`/`L3`), evidence-independence basis (or open questions), acceptance/release decisions, and unmet conditions or blockers.
