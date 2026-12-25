# Dual-Gate RDD — Decision Log

**Status:** Active
**Created:** 2026-12-26

## 1. Purpose

This document records important project decisions, their rationale, approval status and historical changes.

Its purpose is to:

- Preserve confirmed decisions.
- Distinguish decisions from proposals and assumptions.
- Prevent unapproved proposals from becoming de facto architecture.
- Track why decisions were made.
- Provide a reliable reference for humans and AI agents.
- Maintain decision history as the project evolves.

This document is the authoritative record of project decisions.

A proposal appearing in another project document does not make it an approved decision.

## 2. Decision Status Definitions

| Status | Meaning |
|---|---|
| PROPOSED | Suggested but not approved. |
| ACCEPTED | Explicitly approved by the authorized human decision-maker. |
| REJECTED | Explicitly considered and rejected. |
| SUPERSEDED | Previously accepted but replaced by a later decision. |

Only ACCEPTED decisions represent approved project direction.

REJECTED and SUPERSEDED decisions must remain in the historical record.

## 3. Decision Authority

### 3.1 Human Authority

Humans retain authority over:

- Project scope.
- Core methodology.
- Architectural decisions.
- Trust and verification policies.
- Skill contracts.
- Release and publication authorization.

### 3.2 Agent Recommendations

AI agents may:

- Identify architectural problems.
- Propose alternatives.
- Analyze trade-offs.
- Recommend decisions.
- Identify conflicts with existing decisions.

AI agents must not independently approve architectural decisions or modify the status of decisions.

### 3.3 Decision Recording

Every significant decision should record:

- Decision ID.
- Title.
- Status.
- Date.
- Context.
- Decision statement.
- Rationale.
- Consequences.
- Related decisions.

A decision should only be marked ACCEPTED after explicit human approval.

## 4. Accepted Decisions

### D-001: Universal Applicability

**Status:** ACCEPTED
**Date:** 2026-12-25

**Decision:**

Dual-Gate RDD is intended to be universally applicable rather than restricted to a specific programming language, framework, technology stack or development environment.

**Rationale:**

The methodology should provide reusable engineering and verification principles across different development contexts.

### D-002: Skills-Only Deliverable

**Status:** ACCEPTED
**Date:** 2026-12-25

**Decision:**

The initial project deliverable will consist of Agent Skills.

A standalone application, orchestration platform or proprietary execution framework is not part of the initially approved deliverable.

**Rationale:**

Skills provide a portable and composable way to express the methodology.

This decision does not prevent future reconsideration of additional deliverables through an explicit scope change.

### D-003: Polyglot Strategy

**Status:** ACCEPTED
**Date:** 2026-12-25

**Decision:**

The methodology must support multiple programming languages and technology stacks.

**Rationale:**

The core methodology should remain independent of implementation language.

Language-specific verification mechanisms may be required, provided they do not undermine the universal principles.

### D-004: GitHub Repository

**Status:** ACCEPTED
**Date:** 2026-12-25

**Decision:**

The project repository is:

https://github.com/hche608/dual-gate-rdd

**Rationale:**

GitHub serves as the project's version-controlled source of truth.

### D-005: Development with Codex CLI

**Status:** ACCEPTED
**Date:** 2026-12-25

**Decision:**

Continue project development using Codex CLI.

**Rationale:**

Codex CLI will assist with repository analysis, documentation, design exploration and implementation.

Its output remains subject to the project's trust and verification principles.

## 5. Proposed Decisions

The following items have been proposed but have not received formal approval.

### PD-001: Agent Output Is Untrusted by Default

**Status:** PROPOSED

**Proposal:**

Treat agent-generated code, tests, documentation, verification scripts, reports and self-assessments as untrusted until appropriately verified.

**Reason for proposal:**

An agent must not establish the correctness of its own work solely through evidence it generated and controls.

**Open considerations:**

- Trust boundaries.
- Producer and verifier separation.
- Evidence integrity.
- Independent reproducibility.
- Human approval authority.

Related document: `docs/trust-model.md`.

### PD-002: Dual-Gate Verification Model

**Status:** PROPOSED

**Proposal:**

Use two complementary verification gates:

1. Black-box Verification Gate.
2. Architecture Audit Gate.

**Reason for proposal:**

Behavioral correctness and structural compliance represent different verification concerns.

**Open considerations:**

- Gate independence.
- Gate responsibilities.
- Execution models.
- Shared failure modes.
- Conflict resolution.

Related document: `docs/architecture.md`.

### PD-003: Initial Six Skills

**Status:** PROPOSED

**Proposal:**

The initial MVP may consist of:

1. rdd-discovery
2. rdd-specification
3. rdd-blackbox-verify
4. rdd-architecture-audit
5. rdd-remediation
6. rdd-orchestrator

**Open considerations:**

- Whether all six Skills are necessary.
- Whether responsibilities overlap.
- Whether additional Skills are required.
- Whether some responsibilities should be combined.

### PD-004: Standard Verification Status Vocabulary

**Status:** PROPOSED

**Proposal:**

Use the following verification statuses:

- PASS
- FAIL
- BLOCKED
- N/A

**Open considerations:**

- Exact semantics.
- State transitions.
- Gate aggregation.
- Release conditions.
- Treatment of conflicting results.

These statuses describe verification outcomes, not project decision approval.

## 6. Rejected Decisions

No formal decisions have been recorded as REJECTED yet.

## 7. Superseded Decisions

No formal decisions have been recorded as SUPERSEDED yet.

## 8. Decision Change Process

Changes to accepted decisions should follow this process:

1. Identify the existing decision.
2. Explain why reconsideration is necessary.
3. Present alternatives and their consequences.
4. Obtain explicit human approval.
5. Record the new decision.
6. Mark the previous decision SUPERSEDED if replaced.
7. Update affected project documents.
8. Preserve historical traceability.

An agent must not silently change an accepted decision.

## 9. Relationship with Other Documents

| Document | Responsibility |
|---|---|
| README.md | Project overview and current direction |
| AGENTS.md | Agent working rules and authority boundaries |
| HANDOVER.md | Historical project context and migration notes |
| docs/trust-model.md | Trust assumptions and threat model |
| docs/architecture.md | Candidate architecture and design alternatives |
| docs/decision-log.md | Authoritative decision history |

If another document conflicts with an ACCEPTED decision, the conflict must be reported and reviewed.

The decision log takes precedence for determining approval status.

## 10. Future Decision Records

New decisions should use the following template:

### D-XXX: Decision Title

**Status:** PROPOSED / ACCEPTED / REJECTED / SUPERSEDED
**Date:** YYYY-MM-DD
**Decision Authority:** Human approval required

**Context:**

Describe the problem or situation requiring a decision.

**Decision:**

State the proposed or approved decision.

**Rationale:**

Explain why this decision was made.

**Alternatives Considered:**

List relevant alternatives and why they were accepted or rejected.

**Consequences:**

Describe technical, operational and architectural implications.

**Related Decisions:**

List related decision IDs.

---

## 11. Governance Principle

No proposal becomes an approved project decision merely because:

- It appears in documentation.
- An AI agent recommends it.
- An implementation already exists.
- Tests pass.
- A previous agent assumes it was approved.

Explicit human approval is required.

The project must preserve the distinction between what has been decided, what is being considered and what remains unknown.
