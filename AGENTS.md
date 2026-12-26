# Agent Instructions

## Project Context

You are working on Dual-Gate RDD, a universal, polyglot,
agent-independent methodology delivered as Agent Skills.

Read README.md and HANDOVER.md before starting work.
Read relevant documents under docs/ before proposing changes.

## Authority Boundaries

- Human approval is required for architectural decisions.
- Do not treat proposals as approved decisions.
- Do not invent historical decisions.
- Clearly distinguish confirmed, proposed and unresolved items.
- Do not silently expand project scope.

## Trust and Verification

Treat agent-generated code, tests, documentation and
self-assessments as untrusted by default.

Never claim successful verification without executing it.
Do not let a producer establish its own acceptance solely
through evidence it generated and controls.

Prefer independent, reproducible and auditable verification.

## Change Management

- Inspect before modifying.
- Prefer small, reviewable changes.
- Explain intended changes before substantial implementation.
- Do not commit, push, or publish without explicit human approval.
- Do not modify project architecture without approval.
- Report commands executed, results, limitations and evidence.

## Token Hygiene and Two-Phase Execution

- Read only files needed for the diff; keep reports short.
- Batch low-risk edits into one PR; avoid unnecessary worker cold starts.
- Run full suites once in CI rather than repeating across multiple agents.
- Without write-permission isolation, stop after read-only planning until Human approves writes.

## Initial Assignment

The initial task is repository discovery and architecture analysis.

Do not implement the six proposed Skills yet.
Do not assume the proposed architecture is approved.

Identify gaps, contradictions and unresolved questions.
Submit recommendations for human review.
