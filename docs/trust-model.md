# Dual-Gate RDD — Trust Model

**Status:** Draft — Not Approved
**Date:** 2026-12-26

## 1. Purpose

This document proposes a trust model for Dual-Gate RDD.

Its purpose is to define how agent-produced artifacts are
evaluated, how verification evidence is established, and
which authorities are permitted to accept or reject results.

This document is a design proposal, not an approved
architecture or implementation specification.

## 2. Core Trust Assumption

Agent-generated outputs are untrusted by default.

This includes, but is not limited to:

- Source code and configuration.
- Tests and test fixtures.
- Specifications and documentation.
- Verification scripts and tools.
- Test reports and evidence summaries.
- Agent self-assessments and claims of completion.

An agent's claim that its own work is correct is not
sufficient evidence of correctness.

## 3. Threat Model

The methodology should consider at least the following
failure and threat categories:

### 3.1 Producer Errors

An agent may misunderstand requirements, omit constraints,
introduce defects, or implement unintended behavior.

### 3.2 Verification Weakness

Tests may be incomplete, incorrectly designed, or incapable
of detecting violations of the specification.

### 3.3 Evidence Integrity Failure

Evidence may be incomplete, selectively presented,
inaccurately reported, modified, or impossible to reproduce.

### 3.4 Shared Failure Modes

Producer and verifier may rely on the same incorrect
assumptions, specifications, tools, test data, or reasoning.

Using different agents does not automatically establish
independence.

### 3.5 Authority Confusion

An agent may claim approval, acceptance, or release authority
that has not explicitly been granted.

## 4. Proposed Trust Principles

The following principles are proposed for review:

1. Producer output is untrusted until independently verified.
2. Verification must be based on explicit acceptance criteria.
3. Producer-generated tests are not sufficient as the sole
   evidence of correctness.
4. Verification evidence should be independently collected
   where practical.
5. Evidence should be reproducible and auditable.
6. Verification independence must be demonstrated, not assumed.
7. Missing or insufficient evidence must not be interpreted
   as a successful result.
8. Agents must not grant themselves approval authority.
9. Human approval boundaries must be explicit.

## 5. Producer and Verifier Separation

The architecture should distinguish at least:

- Producer: creates or modifies project artifacts.
- Verifier: evaluates artifacts against approved criteria.
- Authority: makes decisions requiring explicit approval.

These are logical responsibilities, not necessarily
separate agents or separate software processes.

The required degree of separation remains unresolved.

## 6. Evidence Integrity

The design should define:

- Evidence provenance.
- Evidence ownership and collection.
- Artifact and evidence version identification.
- Evidence completeness.
- Tamper detection.
- Reproducibility.
- Independent review.

The specific mechanisms remain unresolved.

## 7. Fail-Closed Acceptance

The proposed default is that acceptance must not be granted
when required verification is incomplete or inconclusive.

The relationship between PASS, FAIL, BLOCKED and N/A,
including their transition rules, remains unresolved.

## 8. Human Authority

Human approval is required for architectural decisions
and other explicitly reserved decisions.

The architecture must not allow an orchestrator or agent
to silently expand its own authority.

The exact approval and release authority model remains
unresolved.

## 9. Open Questions

1. What constitutes sufficient verifier independence?
2. Can a verifier use producer-generated tests, and under
   what conditions?
3. Which evidence must be collected independently?
4. How should shared tools and shared assumptions be handled?
5. How can evidence provenance and integrity be established?
6. What should happen when evidence is missing or conflicting?
7. Which decisions require human approval?
8. Can any acceptance decision be delegated to an agent?
9. How should verification be repeated after remediation?

## 10. Design Status

All principles in this document are proposals.

No threat model, trust mechanism, evidence format, gate
contract, or authority model has been formally approved.
