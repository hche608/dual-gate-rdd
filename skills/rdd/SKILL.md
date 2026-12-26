---
name: rdd
description: Draft and execute a bounded, result-first engineering workflow (Plan -> Build -> Verify) with explicit human approval, executable acceptance checks, and traceable verification evidence. Use when planning or delivering features, bug fixes, refactors, CI/security, operations, or doc/config tasks that require explicit human approval, executable acceptance checks, and traceable evidence.
---

# RDD

## Phase 1: Plan

The Human owns scope, acceptance, risk decisions, architecture, exceptions, and release. The Producer may recommend a result but must never self-accept, approve a specification, downgrade risk to weaken evidence, or claim ungranted approval.

1. **Explore**: Run read-only exploration first; separate confirmed requirements, assumptions, proposals, and open questions.
2. **Clarify**: When ambiguous, ask the Human item-by-item with options (marking one recommended) rather than guessing; flag one-way doors (irreversible actions).
3. **Decompose**: Bind every mandatory outcome/constraint to an observable check (artifact, command, expected output, pass/fail rule). For non-trivial work, decompose into outcome-bounded units with target artifact, executable check, and risk tier (`L1`/`L2`/`L3`), following `references/planning.md`.
4. **Approve**: Present outcome, scope, and check direction to the Human and wait for explicit approval before writes (use two-phase read-only-first when the host lacks write isolation); pause for re-approval if outcome, scope, risk, or reserved authority changes.

## Phase 2: Build

Execute approved work units within the declared boundary; treat `## Tests and implementation boundary` as a hard gate before and during implementation.

## Tests and implementation boundary

Protect the existing test surface (tests, fixtures, helpers, snapshots, config): never edit, weaken, skip, or delete it without explicit Human approval.

After Human approval of the outcome and test direction, agents may author pre-implementation acceptance tests for approved new behavior; once implementation starts, agent-added tests are restricted to regression checks for bugs/vulnerabilities found during that work (never backfill a missing acceptance test after seeing implementation and present it as pre-implementation evidence). Confirmed bugs require a regression check that fails pre-fix and passes post-fix in a controlled environment; otherwise mark `BLOCKED` and escalate to the Human.

For new behavior features: (1) define and obtain Human approval for the executable acceptance contract before implementation, (2) add and run a user-path E2E acceptance check before implementation and observe RED for the expected missing behavior, (3) implement the behavior and rerun the check to GREEN, and (4) keep pre-existing protected tests unchanged.

Test placement, discovery, and handoff: name the exact acceptance commands and discovery paths before implementation, confirming each required check is actually included without mutating protected directories (for example, `python3 -B`). Declare protected files and the single writer for the worktree, and keep reviewers read-only against a pinned commit. When discovery or scope conflicts, go `BLOCKED` with Human escalation rather than moving tests or editing protected files.

## Phase 3: Verify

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

Put deterministic checks in CI/scripts. Keep independent reviewers diff-only and incremental without duplicating CI full-suite runs, and parallelize CI with review where practical; for L3 tasks, use an explicit diff-only adversarial review prompt checking invariants and bypasses against `git diff` to prevent accidental skips. For pure doc or Skill edits, use lightweight checks (`git diff --check` and concise diff review), batch small edits into fewer PRs, and reserve heavy TDD + adversarial review for high-risk code or gates.

Persist check definitions, inputs, and observations in repository/reviewable artifacts (including CI-uploaded test/coverage artifacts and PR checks; solo-maintained repos need not commit historical JSONs or `CODEOWNERS`). In fresh worktrees, install project dependencies (e.g., `npm ci` / `uv sync`) before running checks to avoid false failures. Run checks against the exact evaluated artifact and record revision/identity, runner, command, observation, status, and limitations so a Human can rerun them. Producer evidence or exit codes alone do not prove an outcome; state the evidence-independence basis and shared assumptions. Use `BLOCKED` as a plain-English escalation cue; never turn missing or conflicting evidence into acceptance.

For L2/L3 claim verification, consequence-ranked findings, and State-vs-History handoff checklists, follow `references/verify.md`.

## Run report

- Outcome: `approved_outcome` and `approval_provenance` (non-empty string or object of non-empty strings; no self-approval); `outcome_to_check_mapping` lists `{outcome, check|checks}` referencing check IDs.
- Artifact/checks: `artifact: {target, revision|content_identity}`; non-empty `checks` list of `{id, runner, invocation, observation, status, limitations}` with unique IDs, non-empty strings, and explicit limitations (string or non-empty string list); accepted statuses: `pass`, `passed`, `ok`, `met`, `verified`.
- Changes/task: `implementation_changes`, `test_changes` (lists or strings; post-implementation test entries require `reason`); report `task_type` as `new_behavior`, `bug_fix`, `internal_refactor`, `architecture_security`, `deployment_operations`, or `documentation_configuration` (single token or list; table labels are aliases); accepted behavior/bug tasks require `pre_fix_red_evidence` (non-empty string or `{command, observation}`).
- Risk: `risk_classification` (`L1`/`L2`/`L3`), `risk_confirmed_by_human: true`, `evidence_independence_basis`; unresolved non-accepted reports may instead supply `unresolved_questions`; accepted L3 needs `independent_review: {reviewer, evidence|basis|artifact, verdict}` with an independent reviewer and `pass`/`passed`/`pass_with_caveats`/`approved` verdict.
- Decision: `human_decision: {decision, unmet_conditions, blockers}`; tokens `accepted`/`approved`/`release`/`released` require `approved_by`, `provenance`, and empty condition/blocker lists; other tokens are `pending`/`pending_review`/`rejected`/`blocked`; optional `producer` enables identity comparisons.

The validator below is optional and repo-local; Skills CLI installations can use this embedded schema without sibling `scripts/` files. Validate JSON run reports with `python3 -B scripts/validate_run_report.py <report.json>` or an equivalent native validator in the target repository's own runtime.

## Recommended Skill Adapters

`rdd` works standalone with no external dependencies. When installed on the host, it strongly recommends pairing with:
- **Plan**: `brainstorming` (explore alternatives) and `grill-me` (stress-test assumptions & one-way doors)
- **Build**: `tdd` / `bdd` (optional specification and test-first techniques) and `systematic-debugging` (root-cause bug fixes)
- **Verify**: `ponytail-review` / `ponytail-audit` (quality and anti-bloat review) and `receiving-code-review` (verify review feedback before changing code)
