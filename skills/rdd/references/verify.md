# RDD Verification and Handoff Playbook

Use this playbook during **Phase 3: Verify** for `L2`/`L3` independent reviews and clean session handoffs.

## 1. Claim verification (diff-only, no duplicate CI)

- Keep independent reviewers read-only against the pinned commit or `git diff`; do not duplicate full CI suite runs.
- Re-read every cited `file:line` and read-only check observation, marking each claim:
  - `confirmed`: directly observed in the cited file or read-only command output.
  - `refuted`: contradicted by the cited file or command output.
  - `unverifiable`: missing citation, unrunnable check, or insufficient evidence.
- Treat `refuted` or `unverifiable` mandatory claims as unmet conditions (`BLOCKED` until resolved).

## 2. Consequence-based severity and no silent drops

- Rank findings by failure consequence (data loss, security/gate bypass, correctness) rather than style preference.
- Every finding must cite:
  - `file:line` location
  - Concrete failure scenario (trigger and impact)
  - Origin: `introduced` by this change vs `pre-existing`
- Never silently drop minor or out-of-scope findings: record them explicitly for Human triage.
- For bug fixes, inspect class-wide patterns (sibling callers, shared helpers, and boundary inputs) to verify the root cause is fixed everywhere it applies.

## 3. State vs History handoff

- Separate **Current state** from **Process history** in handoffs and run reports:
  - **Current state**: pinned revision, approved decisions, latest check results, and active blockers.
  - **Process history**: intermediate attempts, superseded drafts, and resolved dead ends (keep brief or omit).
- Always include a **Noticed, not done** list of deferred minor findings, pre-existing flaws, or follow-up checks for clean next-session pickup.
