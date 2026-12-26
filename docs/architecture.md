# Dual-Gate RDD — Architecture

**Status:** Draft — Not Approved
**Date:** 2026-12-26

## 1. Purpose

This document describes candidate architectural concepts for Dual-Gate RDD.

Its purpose is to explore how specification-driven development, independent verification, evidence management and release decisions can work together.

This document is an architectural proposal, not an approved implementation specification.

All architectural decisions remain subject to human review and approval.

## 2. Architecture Goals

The architecture should aim to provide:

1. **Specification-driven development** — implementation must be evaluated against explicit and reviewable specifications.
2. **Independent verification** — implementation correctness must not depend solely on producer claims or producer-controlled evidence.
3. **Evidence-based decisions** — acceptance decisions must be supported by traceable and reproducible evidence.
4. **Separation of responsibilities** — producing artifacts, verifying artifacts and granting approval must be distinguishable responsibilities.
5. **Failure transparency** — incomplete, conflicting or insufficient verification must be explicitly reported.
6. **Polyglot support** — the methodology should work across programming languages, frameworks and development environments.
7. **Agent independence** — the methodology should not depend on a particular AI model, agent vendor or orchestration platform.
8. **Human authority** — architectural and other reserved decisions must remain under explicit human control.

## 3. System Boundaries

Dual-Gate RDD is intended to be delivered as Agent Skills.

The methodology should distinguish between:

### 3.1 Core Methodology

Defines:

- Workflow and lifecycle.
- Roles and responsibilities.
- Gate contracts.
- Evidence requirements.
- Acceptance criteria.
- Decision and escalation rules.

### 3.2 Agent Skills

Provide reusable instructions and workflows that implement parts of the methodology.

Skills should not implicitly acquire authority beyond their defined responsibilities.

### 3.3 External Execution Environment

Includes:

- AI agents and language models.
- Source code repositories.
- Build systems.
- Test frameworks.
- Static analysis tools.
- Runtime environments.
- External verification services.

The methodology should define how Skills interact with these systems without assuming a specific vendor or technology.

### 3.4 Human Authority

Humans retain authority over explicitly reserved decisions, including architectural approval and release authorization where required.

The exact authority model remains unresolved.

## 4. Roles and Responsibilities

The following are proposed logical roles.

They do not necessarily require separate agents, processes or machines.

### 4.1 Producer

Responsible for:

- Creating and modifying implementation artifacts.
- Responding to approved specifications.
- Reporting implementation changes.
- Providing initial test results and supporting evidence.

Producer output is untrusted by default.

### 4.2 Verifier

Responsible for:

- Evaluating artifacts against approved acceptance criteria.
- Collecting or independently validating verification evidence.
- Identifying gaps, defects and inconsistencies.
- Producing verification results with traceable evidence.

A verifier must not rely exclusively on producer-controlled evidence.

### 4.3 Orchestrator

Potential responsibilities include:

- Coordinating workflow execution.
- Tracking lifecycle state.
- Collecting gate results.
- Managing remediation cycles.
- Producing release recommendations.

The orchestrator must not silently acquire verification or human approval authority.

Its exact permissions remain unresolved.

### 4.4 Human Authority

Responsible for decisions explicitly reserved for human approval.

Potential responsibilities include:

- Approving specifications.
- Approving architectural changes.
- Resolving conflicting decisions.
- Authorizing release.

The precise approval boundaries remain unresolved.

## 5. Proposed Lifecycle

The following lifecycle is a candidate model:

Discovery
→ Specification
→ Specification Review
→ Implementation
→ Black-box Verification Gate
→ Architecture Audit Gate
→ Remediation
→ Re-verification
→ Release Decision

### 5.1 Discovery

Identify:

- Requirements.
- Business rules.
- Constraints.
- Assumptions.
- Risks.
- Acceptance expectations.

### 5.2 Specification

Convert discovered requirements into explicit contracts.

Specifications should be sufficiently precise to support independent evaluation.

### 5.3 Specification Review

Review specifications for:

- Completeness.
- Consistency.
- Ambiguity.
- Testability.
- Approval status.

Whether this should be a separate mandatory stage remains unresolved.

### 5.4 Implementation

A Producer creates or modifies implementation artifacts according to approved specifications.

Implementation completion does not imply acceptance.

### 5.5 Black-box Verification Gate

Evaluate externally observable behavior against approved specifications.

The gate should focus on observable outcomes rather than trusting implementation claims.

Candidate verification methods include:

- Acceptance testing.
- Behavioral testing.
- API contract testing.
- Integration testing.
- Runtime observation.

The exact scope and acceptance contract remain unresolved.

### 5.6 Architecture Audit Gate

Evaluate structural and architectural compliance.

Potential evaluation areas include:

- Architectural constraints.
- Dependency boundaries.
- Module responsibilities.
- Security requirements.
- Prohibited implementation patterns.
- Maintainability constraints.

The precise relationship between this gate and other forms of white-box verification remains unresolved.

### 5.7 Remediation

Address identified failures and deficiencies.

Every remediation must preserve traceability to:

- Original findings.
- Modified artifacts.
- Relevant specifications.
- Required regression verification.

Remediation must not bypass the verification gates.

### 5.8 Re-verification

Affected verification activities must be repeated after remediation.

Whether all gates must always be rerun or only affected checks may be repeated remains unresolved.

### 5.9 Release Decision

Release should require satisfaction of all mandatory acceptance conditions and any explicitly required human approvals.

A successful implementation report alone is not sufficient for release.

## 6. Dual-Gate Model

The proposed architecture contains two distinct verification gates.

### 6.1 Black-box Verification Gate

Primary concern:

Does the implementation exhibit the required externally observable behavior?

### 6.2 Architecture Audit Gate

Primary concern:

Does the implementation comply with approved structural, architectural and technical constraints?

### 6.3 Gate Independence

The two gates must provide complementary verification rather than duplicate the same checks.

However, different gate names do not automatically establish independence.

The architecture must define:

- Independence requirements.
- Shared assumptions and dependencies.
- Evidence ownership.
- Verification authority.
- Conflict resolution.
- Failure propagation.

### 6.4 Candidate Execution Models

The following options require evaluation:

**Option A — Separate Agents**

Different agents perform the two gates.

Potential benefit:
- Greater separation of responsibilities.

Potential limitation:
- Different agents may still share incorrect assumptions, tools or evidence.

**Option B — Isolated Verification Contexts**

The same agent platform performs both gates using separate, controlled contexts and explicitly separated responsibilities.

Potential benefit:
- Greater portability and simpler deployment.

Potential limitation:
- Logical separation may not provide sufficient independence against shared failure modes.

**Option C — External Verification Tools**

Independent tools or services perform selected verification activities.

Potential benefit:
- Stronger evidence independence for suitable checks.

Potential limitation:
- Tool coverage and capabilities may be limited.

**Option D — Hybrid Model**

Combine agent-based verification, isolated contexts and external verification tools.

The preferred model has not been selected.

## 7. Evidence Flow

The architecture should establish a traceable relationship between:

- Approved specifications.
- Implementation artifacts.
- Verification criteria.
- Verification activities.
- Raw results.
- Evidence records.
- Gate decisions.
- Remediation changes.
- Final release decisions.

Candidate evidence properties include:

1. Provenance.
2. Artifact version identification.
3. Collection method.
4. Timestamp and execution context.
5. Completeness.
6. Reproducibility.
7. Integrity.
8. Traceability to acceptance criteria.

Evidence produced or controlled exclusively by the Producer must not be treated as sufficient proof of acceptance.
