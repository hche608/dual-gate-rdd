# Dual-Gate RDD — Evidence Model

**Status:** Draft — Not Approved
**Date:** 2026-12-26

## 1. Purpose

This document proposes a common evidence model for Dual-Gate RDD.

Its purpose is to define how verification evidence is identified, collected, evaluated, preserved and associated with acceptance decisions.

The evidence model should support:

- Independent verification.
- Reproducibility.
- Auditability.
- Traceability.
- Evidence integrity.
- Explicit acceptance decisions.

This document is a design proposal, not an approved evidence specification.

## 2. Core Principles

The following principles are proposed:

1. Evidence must support a specific claim or acceptance criterion.
2. Evidence provenance must be identifiable.
3. Evidence must be associated with the artifact version being evaluated.
4. Evidence collection methods must be documented.
5. Evidence limitations must be disclosed.
6. Evidence must be independently evaluated where required.
7. Producer-generated evidence must not automatically be trusted.
8. Missing evidence must not be interpreted as successful verification.
9. Evidence must remain traceable throughout remediation and re-verification.
10. A verification conclusion must not claim more than its evidence supports.

## 3. Claims and Evidence

Verification should distinguish three concepts:

### 3.1 Claim

A statement that something is true and requires evaluation.

Examples:

- An API returns the specified response.
- A module does not depend on a prohibited component.
- A security constraint is satisfied.
- A business rule is correctly implemented.

### 3.2 Evidence

An observable record or artifact that supports or contradicts a claim.

Examples:

- Test execution output.
- Runtime observations.
- Build logs.
- Static analysis results.
- Dependency analysis.
- Configuration inspection.
- Reproducible execution records.

### 3.3 Conclusion

An evaluation of whether the available evidence sufficiently supports a claim.

Evidence does not automatically establish a conclusion.

The evaluator must consider evidence quality, relevance, completeness and limitations.

## 4. Evidence Categories

The following categories are proposed.

### 4.1 Behavioral Evidence

Evidence about externally observable behavior.

Examples:

- API responses.
- User-visible outcomes.
- Integration behavior.
- Runtime state transitions.
- Acceptance test observations.

Primarily relevant to the Black-box Verification Gate.

### 4.2 Structural Evidence

Evidence about implementation structure and architectural compliance.

Examples:

- Dependency graphs.
- Module boundaries.
- Static analysis results.
- Configuration inspection.
- Architecture rule checks.

Primarily relevant to the Architecture Audit Gate.

### 4.3 Execution Evidence

Records showing what verification activities actually executed.

Examples:

- Commands executed.
- Tool versions.
- Execution environment.
- Exit codes.
- Logs.
- Test reports.

Execution evidence proves that an activity occurred, not necessarily that the implementation is correct.

### 4.4 Provenance Evidence

Information identifying where evidence originated and how it was produced.

Examples:

- Artifact identifiers.
- Source revision.
- Collection tool.
- Collection method.
- Execution context.
- Evidence timestamps.

### 4.5 Approval Evidence

Records showing that an authorized person approved a required decision.

Examples:

- Specification approval.
- Architecture approval.
- Exception approval.
- Release authorization.

An agent's statement that approval was granted is not sufficient proof of human approval.

## 5. Evidence Lifecycle

The proposed evidence lifecycle is:

Claim Definition
→ Evidence Planning
→ Evidence Collection
→ Evidence Validation
→ Evidence Evaluation
→ Gate Decision
→ Evidence Preservation

### 5.1 Claim Definition

Every mandatory acceptance criterion should be expressed as an identifiable claim or verification target.

### 5.2 Evidence Planning

Define:

- Required evidence.
- Collection method.
- Expected observations.
- Required independence.
- Known limitations.

### 5.3 Evidence Collection

Collect evidence from the relevant artifact and execution environment.

Where practical, the verifier should independently perform or control evidence collection.

### 5.4 Evidence Validation

Evaluate whether evidence is:

- Relevant.
- Complete.
- Authentic to the extent established.
- Associated with the correct artifact version.
- Reproducible where required.
- Sufficient for the intended claim.

### 5.5 Evidence Evaluation

Evaluate the evidence against approved acceptance criteria.

Conflicting, incomplete or inconclusive evidence must be explicitly reported.

### 5.6 Gate Decision

A gate decision should reference the evidence and criteria supporting it.

### 5.7 Evidence Preservation

Preserve enough information to support later review, reproduction and audit.

The retention and storage mechanisms remain unresolved.

## 6. Proposed Evidence Record

A future common evidence record may contain:

| Field | Description |
|---|---|
| Evidence ID | Unique evidence identifier |
| Claim ID | Related requirement or acceptance criterion |
| Evidence Type | Behavioral, structural, execution, provenance or approval |
| Artifact Reference | Artifact being evaluated |
| Artifact Version | Commit, revision or equivalent identifier |
| Collector | Person, agent or tool responsible for collection |
| Collection Method | How evidence was obtained |
| Environment | Relevant execution environment |
| Tool Information | Tool name and version |
| Timestamp | Collection time |
| Result | Observed result |
| Integrity Reference | Optional hash or other integrity metadata |
| Limitations | Known evidence limitations |
| Reproduction Instructions | How to reproduce the evidence |
| Related Evidence | Supporting or conflicting evidence |

This is a candidate schema, not an approved format.

## 7. Evidence Independence

Independence must be evaluated rather than assumed.

Different agents may still share:

- Incorrect specifications.
- The same test cases.
- The same assumptions.
- The same tools.
- The same data.
- The same incomplete evidence.

The architecture should consider independence across several dimensions:

1. Responsibility separation.
2. Evidence collection control.
3. Test design independence.
4. Execution environment independence.
5. Assumption diversity.
6. Access to producer-controlled artifacts and reports.

The required independence level depends on the risk and verification objective.

The exact independence criteria remain unresolved.

## 8. Evidence Integrity

The methodology should consider the following threats:

- Evidence omission.
- Selective reporting.
- Evidence modification.
- Incorrect artifact association.
- Stale evidence.
- Fabricated execution reports.
- Incomplete execution logs.
- Non-reproducible results.

Potential integrity mechanisms include:

- Content hashes.
- Version-controlled evidence manifests.
- Signed records.
- Append-only logs.
- Independent evidence collection.
- Controlled execution environments.

No specific mechanism has been approved.

A hash can help detect changes to recorded content, but does not by itself prove that the original evidence was truthful or correctly collected.

## 9. Reproducibility

Where practical, verification evidence should be reproducible.

A reproduction procedure should identify:

- Relevant artifact version.
- Required environment.
- Dependencies.
- Tools and versions.
- Commands or procedures.
- Expected observations.
- Known environmental limitations.

Exact reproducibility may not always be possible.

Where it is not possible, the limitation and alternative confidence measures should be documented.

## 10. Evidence and Gate Decisions

A gate decision should not be based solely on an evidence count or the existence of reports.

It should evaluate:

- Whether all mandatory claims were addressed.
- Whether evidence is relevant to each claim.
- Whether evidence is sufficient.
- Whether required independent checks were performed.
- Whether conflicting findings remain unresolved.
- Whether limitations affect the conclusion.

A PASS decision must not be issued merely because all executed tests passed.

Untested mandatory criteria and missing required evidence must remain visible.

## 11. Remediation and Evidence Versioning

Evidence must be associated with the exact artifact version evaluated.

When remediation changes an artifact:

1. Record the changed artifact version.
2. Identify affected claims.
3. Identify evidence invalidated by the change.
4. Repeat required verification.
5. Preserve previous evidence for historical traceability.
6. Record the new gate decision.

Evidence from an earlier artifact version must not silently be reused as proof of the modified version.

## 12. Evidence Status and Verification Status

Evidence quality and gate outcomes should be treated as separate concepts.

Potential evidence assessment labels:

- VALID
- INVALID
- INSUFFICIENT
- CONFLICTING
- UNVERIFIED

These labels are proposals and have not been approved.

The proposed gate status vocabulary remains:

- PASS
- FAIL
- BLOCKED
- N/A

The relationship between evidence assessment and gate status requires further specification.

## 13. Unresolved Questions

1. What is the minimum mandatory evidence for each gate?
2. Which evidence must be independently collected?
3. Who is authorized to validate evidence?
4. How should evidence provenance be established?
5. What integrity mechanisms are required?
6. When is reproducibility mandatory?
7. How should conflicting evidence be resolved?
8. How should evidence be stored and retained?
9. Should evidence records use a common machine-readable schema?
10. How should evidence requirements scale with project risk?
11. Can producer-generated evidence ever be sufficient when independently validated?
12. What evidence is required for human approval and release authorization?

## 14. Design Status

All evidence categories, fields, mechanisms and assessment labels in this document are preliminary proposals.

No evidence schema, integrity mechanism, retention policy or independence standard has been formally approved.

Human review is required before implementation.
