# Dual-Gate RDD — Skill Contracts

**Status:** Draft — Not Approved
**Date:** 2026-12-26

## 1. Purpose

This document defines preliminary contracts for the proposed Dual-Gate RDD Agent Skills.

Its purpose is to establish clear responsibility boundaries, expected inputs, outputs, constraints and acceptance expectations.

These contracts are design proposals, not approved implementation specifications.

The existence of a proposed Skill does not imply that its architecture or implementation has been approved.

## 2. General Skill Design Principles

All Skills should follow these principles:

1. Have one clearly defined primary responsibility.
2. Declare required inputs and expected outputs.
3. Avoid silently expanding their authority.
4. Preserve traceability to specifications and evidence.
5. Distinguish facts, assumptions, findings and recommendations.
6. Report incomplete or inconclusive work explicitly.
7. Avoid claiming successful verification without supporting evidence.
8. Remain portable across supported agent platforms.
9. Avoid unnecessary dependencies on specific programming languages or vendors.
10. Respect human approval boundaries.

## 3. Common Contract Requirements

Every Skill should eventually define the following contract fields.

### 3.1 Identity

- Skill name.
- Purpose.
- Scope.
- Version.

### 3.2 Inputs

- Required inputs.
- Optional inputs.
- Input validation.
- Missing or invalid input handling.

### 3.3 Outputs

- Output format.
- Required fields.
- Evidence references.
- Status and limitations.

### 3.4 Authority

- Permitted actions.
- Prohibited actions.
- Human approval requirements.
- External tool dependencies.

### 3.5 Verification

- Completion criteria.
- Output validation.
- Evidence requirements.
- Failure conditions.

## 4. Proposed Skill Contracts

## 4.1 rdd-discovery

**Primary Responsibility:**

Discover and structure requirements, business rules, constraints, assumptions and risks.

### Inputs

- Initial problem description.
- Stakeholder statements.
- Existing documentation.
- Available system context.
- Known constraints.

### Expected Outputs

- Requirement inventory.
- Business rules.
- Functional requirements.
- Non-functional requirements.
- Constraints.
- Assumptions.
- Risks.
- Open questions.
- Requirement traceability references.

### Constraints

- Must not silently invent missing requirements.
- Must distinguish confirmed facts from assumptions.
- Must identify ambiguity and conflicting requirements.
- Must not independently approve requirements.
- Must not claim that discovered requirements are complete without adequate review.

### Candidate Completion Criteria

- Identified requirements are documented.
- Ambiguities and gaps are explicitly reported.
- Assumptions are distinguishable from confirmed facts.
- Relevant risks and unresolved questions are recorded.

## 4.2 rdd-specification

**Primary Responsibility:**

Transform reviewed requirements into explicit and testable specifications.

### Inputs

- Discovery outputs.
- Approved requirements.
- Business rules.
- Architectural constraints.
- Human decisions.

### Expected Outputs

- Business contract.
- Architecture contract.
- Acceptance criteria.
- Invariants.
- Constraints.
- Requirement-to-acceptance traceability.
- Unresolved specification issues.

### Constraints

- Must not silently change approved requirements.
- Must not treat assumptions as approved requirements.
- Must identify contradictions and underspecified behavior.
- Must make acceptance criteria sufficiently explicit for independent evaluation.
- Must not approve its own specifications when human approval is required.

### Candidate Completion Criteria

- Requirements have corresponding specification statements.
- Acceptance criteria are explicit and testable.
- Constraints and invariants are documented.
- Unresolved issues are visible.
- Required approvals are identified.

## 4.3 rdd-blackbox-verify

**Primary Responsibility:**

Evaluate externally observable behavior against approved specifications.

### Inputs

- Approved specifications.
- Acceptance criteria.
- Target implementation.
- Test environment.
- Verification constraints.

### Expected Outputs

- Verification plan.
- Verification activities.
- Execution results.
- Observed behavior.
- Evidence references.
- Requirement coverage.
- Findings.
- Verification status.

### Constraints

- Must evaluate observable behavior rather than relying solely on implementation claims.
- Must not rely exclusively on Producer-generated tests or reports.
- Must distinguish actual execution results from inferred conclusions.
- Must report environment limitations.
- Must not silently classify untested requirements as PASS.

### Candidate Completion Criteria

- Required acceptance criteria have been evaluated or explicitly marked unresolved.
- Results are traceable to criteria.
- Evidence supports reported findings.
- Limitations are documented.
- Final status follows the approved gate contract.

## 4.4 rdd-architecture-audit

**Primary Responsibility:**

Evaluate structural, architectural and technical compliance against approved architecture contracts.

### Inputs

- Approved architecture contract.
- Architectural constraints.
- Source code and configuration.
- Dependency information.
- Relevant build and analysis results.

### Expected Outputs

- Architecture audit plan.
- Structural findings.
- Dependency and boundary analysis.
- Compliance assessment.
- Evidence references.
- Risks and recommendations.
- Audit status.

### Constraints

- Must evaluate against approved architectural constraints.
- Must distinguish objective violations from subjective recommendations.
- Must not treat code organization alone as proof of correctness.
- Must not assume that successful compilation demonstrates architectural compliance.
- Must document limitations in static or automated analysis.

### Candidate Completion Criteria

- Mandatory architectural constraints have been evaluated.
- Findings are traceable to relevant constraints.
- Supporting evidence is available.
- Unverifiable conditions are explicitly reported.
- Recommendations are distinguishable from mandatory violations.

## 4.5 rdd-remediation

**Primary Responsibility:**

Address verified findings and perform controlled corrections.

### Inputs

- Verification findings.
- Architecture audit findings.
- Related specifications.
- Current implementation.
- Approved remediation scope.

### Expected Outputs

- Root-cause analysis.
- Proposed corrective changes.
- Modified artifacts.
- Change summary.
- Regression verification requirements.
- Remaining risks and unresolved findings.

### Constraints

- Must not silently modify approved specifications.
- Must not suppress or remove findings merely to obtain PASS.
- Must preserve traceability between findings and corrections.
- Must not declare remediation successful solely through self-assessment.
- Must not bypass mandatory verification gates.
- Must request approval when changes exceed authorized scope.

### Candidate Completion Criteria

- Each targeted finding has a documented disposition.
- Corrective changes are traceable.
- Relevant regression checks are identified.
- Remaining issues are explicitly reported.
- Independent re-verification is requested or performed by an authorized verifier.

## 4.6 rdd-orchestrator

**Primary Responsibility:**

Coordinate the Dual-Gate RDD workflow and maintain lifecycle state.

### Inputs

- Discovery outputs.
- Specification status.
- Human approval records.
- Implementation status.
- Gate results.
- Evidence references.
- Remediation results.

### Expected Outputs

- Workflow state.
- Task coordination records.
- Gate status summary.
- Unresolved issue register.
- Decision requests.
- Release recommendation.
- Audit trail.

### Constraints

- Must not silently grant itself approval authority.
- Must not override verification results.
- Must not convert BLOCKED or missing results into PASS.
- Must not suppress conflicting findings.
- Must not bypass required gates.
- Must preserve the distinction between recommendations and authorized decisions.

### Candidate Completion Criteria

- Workflow state reflects available evidence.
- Required stages and approvals are tracked.
- Gate results remain individually traceable.
- Conflicts and blockers are visible.
- Release recommendations reflect mandatory acceptance conditions.

## 5. Cross-Skill Interaction

The proposed interaction model is:

Discovery
→ Specification
→ Implementation
→ Black-box Verification
→ Architecture Audit
→ Remediation
→ Re-verification
→ Release Decision

This sequence is preliminary.

The architecture must determine:

- Which Skills can execute independently.
- Which Skills depend on approved outputs from other Skills.
- Which transitions require human approval.
- Whether the two gates can execute in parallel.
- How findings are exchanged.
- How evidence references are preserved.
- How repeated remediation cycles are managed.

## 6. Common Output and Status Model

All Skills should eventually use consistent reporting conventions.

Candidate verification statuses:

- PASS
- FAIL
- BLOCKED
- N/A

These statuses are proposed and their exact semantics remain unresolved.

Skills should also distinguish:

- Completed work.
- Incomplete work.
- Findings.
- Assumptions.
- Recommendations.
- Required human decisions.

A Skill completion status must not be confused with project acceptance or release approval.

## 7. Skill Portability Requirements

Skills should avoid unnecessary dependencies on:

- A specific AI model.
- A specific agent vendor.
- A specific orchestration framework.
- A specific programming language.
- A specific build system.

Where technology-specific capabilities are required, the methodology should define portable contracts and allow implementation-specific adapters.

The exact portability and compatibility requirements remain unresolved.

## 8. Security and Trust Requirements

All Skills must operate under the project's proposed trust model.

In particular:

1. Agent-generated outputs are untrusted by default.
2. Producer self-assessment is not sufficient proof of correctness.
3. Verification must be based on explicit criteria.
4. Evidence provenance must be preserved.
5. Evidence limitations must be disclosed.
6. Verification responsibilities must be distinguishable from production responsibilities.
7. Reserved decisions require appropriate human authority.

The detailed enforcement mechanisms remain unresolved.

## 9. Unresolved Design Questions

1. Are six Skills the correct initial decomposition?
2. Should specification approval be a separate responsibility?
3. Should the two verification gates have separate Skill contracts?
4. Should verification evidence use a common structured schema?
5. Should Skills communicate through files, structured data or another portable mechanism?
6. What constitutes a valid Skill completion report?
7. How should Skill version compatibility be managed?
8. How should a Skill report partial completion?
9. What capabilities may the orchestrator invoke?
10. What minimum tests are required to validate each Skill?

## 10. Design Status

All contracts in this document are preliminary proposals.

No Skill contract, interface, permission model, output schema or implementation requirement has been formally approved.

Human review is required before these contracts become implementation specifications.
