# ChatGPT to Codex Project Handover

Date: 2026-12-26
Project: Dual-Gate RDD

## 1. Confirmed Decisions

The following project directions were confirmed in the
2026-12-25 discussions:

- Universal applicability.
- Skills-only deliverable.
- Polyglot strategy.
- GitHub repository: hche608/dual-gate-rdd.
- Continue development with Codex CLI.

## 2. Proposed Initial Six Skills

These are the proposed MVP components, not yet a fully
approved implementation architecture.

### rdd-discovery
Discover requirements, business rules, constraints and risks.

### rdd-specification
Establish explicit business and architecture contracts.

### rdd-blackbox-verify
Independently verify externally observable behavior and
collect evidence against specifications.

### rdd-architecture-audit
Examine structural and architectural compliance and risks.

### rdd-remediation
Perform evidence-driven corrections and regression verification.

### rdd-orchestrator
Coordinate workflow, gate results and release decisions.

## 3. Proposed Lifecycle

Discovery
→ Specification
→ Implementation
→ Black-box Gate
→ Architecture Audit Gate
→ Remediation
→ Release

The relationship, ordering, independence and failure semantics
of the two gates require further design.

## 4. Important Trust Hypothesis

A key question raised on 2026-12-25:

Should the methodology explicitly assume that agent-produced
code and other agent outputs are untrusted?

Proposed principle:

Agent-generated code, tests, documentation and self-assessments
are untrusted by default until independently verified.

This should be formalized into a threat model, including:
- Producer and verifier separation.
- Independent evidence collection.
- Reproducibility.
- Evidence integrity.
- Fail-closed acceptance.
- Human authority and approval boundaries.

Do not assume that the detailed security model has already
been approved.

## 5. Acceptance Statuses

Proposed standard statuses:

- PASS
- FAIL
- BLOCKED
- N/A

Their exact semantics and transition rules need specification.

## 6. Important Unresolved Questions

1. What exactly constitutes independence between the two gates?
2. How can verification evidence be protected against manipulation?
3. What authority does the orchestrator have?
4. How should conflicting gate results be handled?
5. How can the Skills remain portable across different agents?
6. What are the minimum acceptance criteria for each Skill?
7. How should remediation be prevented from bypassing verification?

## 7. Codex's First Task

Inspect the repository and produce an architecture proposal.

Do not implement the Skills yet.

Separate:
- Confirmed decisions.
- Design proposals.
- Unresolved questions.
- Risks and assumptions.

Wait for human approval before substantial implementation.
