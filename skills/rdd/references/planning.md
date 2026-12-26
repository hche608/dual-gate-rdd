# RDD Planning Playbook

Use this playbook during **Phase 1: Plan** for non-trivial, multi-part, or ambiguous tasks.

## 1. Read-only exploration

- Inspect only the files, tests, and docs needed to understand the current state and blast radius.
- Separate confirmed facts from assumptions, proposals, and open questions.
- Identify protected files, existing tests, and any write-isolation constraints on the host.

## 2. Clarify and grill

- Never guess when requirements, scope, or acceptance criteria are ambiguous.
- Ask the Human item-by-item with concrete options, marking one option `(Recommended)` and noting trade-offs.
- Surface and stress-test **one-way doors** (irreversible schema/data changes, public API breaks, security/gate edits, destructive operations).
- If `brainstorming` or `grill-me` skills are installed on the host, use them to explore alternatives and pressure-test assumptions before locking the plan.

## 3. Risk tiers (`L1` / `L2` / `L3`)

Scale verification independence and reviewer cost to risk:
- **L1 (Low risk)**: docs, comments, isolated low-impact edits — deterministic checks, CI pass, light diff sanity check; no heavy multi-agent review.
- **L2 (Medium risk)**: standard features, internal refactors — CI and key-path E2E/regression checks; targeted independent review only when risk/ambiguity warrants.
- **L3 (High risk)**: CI/gates, auth/security, data changes, architecture boundaries, protected-test changes — mandatory independent adversarial review plus explicit Human approval.

## 4. Decision-complete plan checklist

Before requesting approval, ensure the plan specifies:
- **Goal**: concrete, verifiable end state.
- **Scope**: explicit **In scope** and **Out of scope** boundaries (no silent scope expansion).
- **One-way doors**: irreversible actions flagged for explicit Human sign-off.
- **Work units**: outcome-bounded, independently verifiable units, each listing:
  - Target artifact(s) and single-writer boundary
  - Risk tier (`L1`, `L2`, or `L3`)
  - Exact executable acceptance command and pass/fail rule (plus discovery path)

## 5. Optional L2/L3 independent plan critique

- For `L2` (when ambiguity/risk warrants) or `L3` (high-risk) tasks, run an optional read-only independent critique of the plan before implementation:
  - Check direction, missing edge cases, testability, and hidden one-way doors.
  - Surface reviewer conflicts to the Human instead of resolving them silently.
- Wait for explicit Human approval before unlocking writes or starting **Phase 2: Build**.
