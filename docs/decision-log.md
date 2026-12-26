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

### D-006: Agent Output Is Untrusted by Default

**Status:** ACCEPTED
**Date:** 2026-12-26
**Decision Authority:** Explicit human approval

**Context:**

An agent must not establish the correctness of its own work solely through evidence it generated and controls. `PD-001` originally proposed treating agent-produced artifacts as untrusted by default until independently verified.

**Decision:**

Promote `PD-001` to accepted policy: treat agent-generated code, tests, documentation, verification scripts, reports and self-assessments as untrusted by default until appropriately verified.

**Rationale:**

Default distrust of unverified agent output is foundational to independent, reproducible and auditable acceptance.

**Alternatives Considered:**

- Keeping trust assumptions implicit or optional per task: rejected because it allows self-reported completion without independent evidence.

**Consequences:**

- Specific trust-boundary thresholds, producer/verifier separation mechanics and evidence integrity standards remain open for further refinement.
- Related documentation (`docs/trust-model.md`) and future verification contracts must align with this default-untrusted baseline.

**Related Decisions:**

`PD-001`, `D-008`, `D-009`

### D-007: Repository-Neutral Multi-Model Collaboration

**Status:** ACCEPTED
**Date:** 2026-12-26
**Decision Authority:** Explicit human approval

**Context:**

Earlier project direction (`D-005`) bound development to a single tool. Dual-Gate RDD is intended to remain universal and agent-independent across diverse tooling environments.

**Decision:**

Do not bind the repository or methodology to a single CLI, model, or vendor. Specific model, host, or effort preferences belong in local operator or environment configuration rather than repository decisions. All agent outputs remain subject to trust and independent verification principles (`D-006`, `D-008`).

**Rationale:**

Repository-neutrality preserves portability across agents and avoids encoding transient operator preferences into methodology governance.

**Alternatives Considered:**

- Retaining a single-tool mandate (`D-005`): rejected because it conflicts with universal applicability (`D-001`) and multi-agent portability.

**Consequences:**

- `D-005` is superseded and moved to Section 7.
- Repository documentation, contracts and tests must remain tool- and vendor-neutral.

**Related Decisions:**

`D-001`, `D-005`, `D-006`, `D-008`

### D-008: Result-First Positioning and Executable Acceptance

**Status:** ACCEPTED
**Date:** 2026-12-26
**Decision Authority:** Explicit human approval

**Context:**

Agent workflows risk drifting into implementation-first work or claiming completion based on unverified self-reports, `exit 0`, or build success alone.

**Decision:**

- Define the intended outcome and executable acceptance conditions before implementation, then decompose work by outcome and verifiability.
- Every mandatory acceptance requirement must have an executable check runnable by both Humans and Agents that does not rely on Agent memory; missing executable checks mean the requirement remains unmet and cannot be marked complete.
- Establish the main test direction before implementation starts.
- Acceptance evidence must relate to the actual outcome and exact artifact/revision identity; verification independence scales with risk.
- An Agent self-report, `exit 0`, or compile/build success alone cannot establish completion.

**Rationale:**

Result-first decomposition and executable acceptance ensure that completion claims are grounded in reproducible evidence rather than agent assertions.

**Alternatives Considered:**

- Allowing narrative checklists or build-only checks for mandatory requirements: rejected because they do not prove behavioral or contractual acceptance.

**Consequences:**

- Implementation cannot be marked complete when mandatory executable checks are absent or unrun.
- Acceptance evidence must bind to exact artifact and revision identity.

**Related Decisions:**

`D-006`, `D-007`, `D-009`, `D-010`

### D-009: Human Authority and Test Integrity

**Status:** ACCEPTED
**Date:** 2026-12-26
**Decision Authority:** Explicit human approval

**Context:**

Without explicit boundaries, agents could alter acceptance criteria, weaken existing tests to pass, or leave discovered defects only in conversational memory.

**Decision:**

- Agents may draft acceptance conditions.
- Humans explicitly approve changes to the intended outcome, risk acceptance, final release decisions, and any edits to existing tests.
- Agents must not edit, delete, weaken, skip, or rewrite existing tests without explicit Human approval.
- After Human approval of the outcome and test direction, Agents may author pre-implementation E2E acceptance tests for approved new behavior and must observe RED before implementation. Once implementation starts, Agent-added tests are restricted to regression checks for bugs or vulnerabilities discovered during that work; those findings must not remain only in Agent memory.
- Owner-approved amendment (2026-12-26): align this test-authoring boundary with the portable Skill; acceptance tests must not be backfilled after implementation and presented as pre-implementation evidence.

**Rationale:**

Protecting existing tests and reserving outcome, risk and release approvals for humans prevents silent regression masking and unauthorized scope changes.

**Alternatives Considered:**

- Allowing agents to autonomously refactor or relax failing tests during implementation: rejected because it compromises verification integrity.

**Consequences:**

- Any modification to existing tests requires explicit human approval.
- Newly discovered bugs or vulnerabilities must be captured as executable tests rather than left in agent memory.

**Related Decisions:**

`D-006`, `D-008`, `D-010`

### D-010: Composable Task Taxonomy and Verification Guidance

**Status:** ACCEPTED
**Date:** 2026-12-26
**Decision Authority:** Explicit human approval

**Context:**

Real-world tasks often span multiple concerns (for example, user-visible behavior alongside a bug fix or configuration change) and require clear minimum verification expectations per concern.

**Decision:**

Tasks may combine multiple types. Each applicable task type carries its minimum verification guidance:

| Task Type | Minimum Verification Guidance |
|---|---|
| User-visible behavior | Require at least one executable E2E user journey that follows real user use. API and unit tests may supplement E2E but cannot replace it. |
| Bug fix | Add a regression test for each confirmed bug; it reproduces the failure before the fix and passes after. |
| Internal refactor | Preserve external behavior; existing acceptance/E2E tests must pass unchanged. |
| Architecture/security | Every mandatory acceptance condition has an executable check. Human review and risk approval may supplement but not replace checks. |
| Deployment/operations | Executably validate configuration/deployment plan and relevant post-deployment health in the target or a representative environment. High-risk changes add recovery/rollback checks. |
| Documentation/configuration | Configuration needs executable validation. Documentation acceptance includes runnable examples or automated checks. |

**Rationale:**

A composable taxonomy avoids rigid single-category classification while ensuring each concern receives appropriate executable verification.

**Alternatives Considered:**

- Enforcing mutually exclusive task categories: rejected because real engineering tasks frequently combine multiple verification needs.

**Consequences:**

- Multi-type tasks must satisfy the union of minimum verification guidance for all applicable types.
- Detailed task-type risk levels and effectiveness evaluation metrics remain open.

**Related Decisions:**

`D-008`, `D-009`

### D-011: Lean Execution and Token Budget

**Status:** ACCEPTED
**Date:** 2026-12-26
**Decision Authority:** Explicit human approval

**Context:**

Heavy regex test suites on documentation, repeated full-suite runs across multiple agents, and fragmented PRs inflated token and latency costs without adding proportional verification value.

**Decision:**

Match verification and orchestration weight to risk: use lightweight checks (`git diff --check` and concise diff review) for pure doc or Skill text edits, batch related low-risk edits into fewer PRs and workers, run full suites once in CI, reserve heavy TDD and adversarial review for high-risk executable code or gates, and enforce two-phase read-only planning before unlocking writes when the host lacks write-permission isolation.

**Rationale:**

Proportional verification preserves trust and gate rigor where risk is high while eliminating redundant token and CI overhead on low-risk changes.

**Alternatives Considered:**

- Keeping exhaustive regex-based doc tests and multi-agent full-suite reruns for all edits: rejected due to high token cost and brittle coupling to phrasing.

**Consequences:**

- Pure documentation checks stay minimal (`tests/test_docs_minimal.py`) and CI runs the full suite once per PR/push.
- Hosts without write-permission isolation must separate read-only planning from write-enabled execution via explicit Human approval.

**Related Decisions:**

`D-007`, `D-008`, `D-010`

### D-012: Single-Skill Baseline

**Status:** ACCEPTED
**Date:** 2026-12-26
**Decision Authority:** Explicit human approval

**Context:**

The project needs a shippable initial release without premature multi-skill fragmentation or mandatory heavyweight gate overhead.

**Decision:**

Keep a single portable Skill at `skills/rdd/SKILL.md` for the initial release. Defer the 6-Skill split (`PD-003` remains `PROPOSED`) and mandatory Dual-Gate enforcement (`PD-002` remains `PROPOSED`, using L1/L2/L3 risk-scaled verification instead). `PD-004` remains `PROPOSED`.

**Rationale:**

A single portable Skill minimizes maintenance and token overhead while delivering result-first, risk-scaled verification immediately.

**Consequences:**

- Initial release ships `skills/rdd/SKILL.md` as the sole Skill entry point.
- `PD-002`, `PD-003`, and `PD-004` remain `PROPOSED` until explicitly promoted.

**Related Decisions:**

`D-002`, `D-011`, `PD-002`, `PD-003`, `PD-004`

### D-013: Open-Source Release Baseline

**Status:** ACCEPTED
**Date:** 2026-12-26
**Decision Authority:** Explicit human approval

**Context:**

Preparing the repository for public open-source release requires an explicit license and clear initial host compatibility targets.

**Decision:**

Release the repository under the MIT License, targeting Antigravity, Codex, and Claude Code as initial hosts via the portable `skills/rdd/SKILL.md` Skill.

**Rationale:**

MIT licensing enables broad adoption, and targeting standard Skill directories across these three hosts validates portability without binding the methodology (`D-007`).

**Consequences:**

- `LICENSE` (MIT) and `README.md` install instructions support Antigravity, Codex, and Claude Code.
- Core Skill and governance remain vendor-neutral per `D-007`.

**Related Decisions:**

`D-001`, `D-002`, `D-007`, `D-012`

## 5. Proposed Decisions

The following items have been proposed but have not received formal approval.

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
- Aligning `BLOCKED` usage in `skills/rdd/SKILL.md` is deferred to a follow-up Skill update.

These statuses describe verification outcomes, not project decision approval.

## 6. Rejected Decisions

No formal decisions have been recorded as REJECTED yet.

## 7. Superseded Decisions

### D-005: Development with Codex CLI

**Status:** SUPERSEDED
**Date:** 2026-12-25
**Superseded By:** D-007

**Decision:**

Continue project development using Codex CLI.

**Rationale:**

Codex CLI will assist with repository analysis, documentation, design exploration and implementation.

Its output remains subject to the project's trust and verification principles.

### PD-001: Agent Output Is Untrusted by Default

**Status:** SUPERSEDED
**Superseded By:** D-006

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
