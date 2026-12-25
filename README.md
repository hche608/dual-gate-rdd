# Dual-Gate RDD

A universal, polyglot, agent-independent methodology for
specification-driven development and independent verification.

## Project Status

Early design and research stage. Architecture and skill contracts
are not yet approved.

## Confirmed Project Direction

- Scope: Universal
- Deliverable: Skills-only
- Strategy: Polyglot
- Repository: hche608/dual-gate-rdd

## Proposed MVP Skills

1. rdd-discovery
2. rdd-specification
3. rdd-blackbox-verify
4. rdd-architecture-audit
5. rdd-remediation
6. rdd-orchestrator

These are the proposed initial six Skills, subject to architecture review.

## Proposed Lifecycle

Discovery
→ Specification
→ Implementation
→ Black-box Gate
→ Architecture Audit Gate
→ Remediation
→ Release

## Core Principle

Agent-generated artifacts must not be trusted as proof of their
own correctness. Independent, reproducible and auditable evidence
is required for acceptance.

## Status Vocabulary

- PASS
- FAIL
- BLOCKED
- N/A

See docs/ for design rationale and unresolved decisions.
