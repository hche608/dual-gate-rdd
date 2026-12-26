# RDD Verification and Handoff Playbook

Use this playbook during **Phase 3: Verify** for task-type checks, `L2`/`L3` independent reviews, clean session handoffs, and Run Reports.

## 1. Task-type verification guidance

Compose applicable task-type guidance:

| Task Type | Minimum Verification Guidance |
|---|---|
| User-visible behavior | At least one executable E2E user journey through the real user path (API/unit tests supplement, never replace); if none is runnable, mark `BLOCKED`. |
| Bug fix | Regression test per confirmed bug: fails pre-fix, passes post-fix. |
| Internal refactor | Preserve external behavior; existing acceptance/E2E tests pass unchanged. |
| Architecture/security | Executable check per mandatory acceptance condition; Human review/risk approval supplements, never replaces. |
| Deployment/operations | Executably validate config/deployment plan and post-deployment health in target/representative env; high-risk adds rollback checks. |
| Documentation/configuration | Configuration needs executable validation; documentation needs runnable examples or automated checks. |

## 2. Claim verification (diff-only, no duplicate CI)

- Keep independent reviewers read-only against the pinned commit or `git diff`; do not duplicate full CI suite runs.
- For `L3` tasks, use an explicit diff-only adversarial review prompt checking invariants and bypasses against `git diff` to prevent accidental skips.
  - Bare-host fallback `L3` prompt (when no reviewer skill is installed):
    ```text
    Review only `git diff <base>..HEAD` (read-only; do not run full CI).
    Hunt for gate/invariant bypasses, unhandled edge cases, and silent fallbacks.
    Verify every cited `file:line` and check observation as `confirmed`, `refuted`, or `unverifiable`.
    Report findings by failure consequence with `file:line`, trigger/impact, and `introduced` vs `pre-existing`.
    ```
- Re-read every cited `file:line` and read-only check observation, marking each claim:
  - `confirmed`: directly observed in the cited file or read-only command output.
  - `refuted`: contradicted by the cited file or command output.
  - `unverifiable`: missing citation, unrunnable check, or insufficient evidence.
- Treat `refuted` or `unverifiable` mandatory claims as unmet conditions (`BLOCKED` until resolved).

## 3. Consequence-based severity and no silent drops

- Rank findings by failure consequence (data loss, security/gate bypass, correctness) rather than style preference.
- Every finding must cite:
  - `file:line` location
  - Concrete failure scenario (trigger and impact)
  - Origin: `introduced` by this change vs `pre-existing`
- Never silently drop minor or out-of-scope findings: record them explicitly for Human triage.
- For bug fixes, inspect class-wide patterns (sibling callers, shared helpers, and boundary inputs) to verify the root cause is fixed everywhere it applies.

## 4. State vs History handoff

- Separate **Current state** from **Process history** in handoffs and run reports:
  - **Current state**: pinned revision, approved decisions, latest check results, and active blockers.
  - **Process history**: intermediate attempts, superseded drafts, and resolved dead ends (keep brief or omit).
- Always include a **Noticed, not done** list of deferred minor findings, pre-existing flaws, or follow-up checks for clean next-session pickup.

## 5. Run Report

- **Outcome**: `approved_outcome` and `approval_provenance` (non-empty string or object of non-empty strings; no self-approval); `outcome_to_check_mapping` lists `{outcome, check|checks}` referencing check IDs.
- **Artifact/checks**: `artifact: {target, revision|content_identity}`; non-empty `checks` list of `{id, runner, invocation, observation, status, limitations}` with unique IDs, non-empty strings, and explicit limitations (string or non-empty string list); accepted statuses: `pass`, `passed`, `ok`, `met`, `verified`.
- **Changes/task**: `implementation_changes`, `test_changes` (lists or strings; post-implementation test entries require `reason`); report `task_type` as `new_behavior`, `bug_fix`, `internal_refactor`, `architecture_security`, `deployment_operations`, or `documentation_configuration` (single token or list; table labels are aliases); accepted behavior/bug tasks require `pre_fix_red_evidence` (non-empty string or `{command, observation}`).
- **Risk**: `risk_classification` (`L1`/`L2`/`L3`), `risk_confirmed_by_human: true`, `evidence_independence_basis`; unresolved non-accepted reports may instead supply `unresolved_questions`; accepted `L3` needs `independent_review: {reviewer, evidence|basis|artifact, verdict}` with an independent reviewer and `pass`/`passed`/`pass_with_caveats`/`approved` verdict.
- **Decision**: `human_decision: {decision, unmet_conditions, blockers}`; tokens `accepted`/`approved`/`release`/`released` require `approved_by`, `provenance`, and empty condition/blocker lists; other tokens are `pending`/`pending_review`/`rejected`/`blocked`; optional `producer` enables identity comparisons.
