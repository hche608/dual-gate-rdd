---
name: rdd
description: Draft and execute a bounded, result-first engineering workflow with explicit human approval, executable acceptance checks, and traceable verification evidence.
---

# RDD — review draft

> **Repository proposal for review.** This initial Skill records pilot fixes. It does not approve the proposed Dual-Gate architecture, a six-Skill decomposition, BDD/TDD as project-wide policy, or host-specific installation and discovery.

## Authority and approval

The Human retains authority over scope, acceptance, risk decisions, architecture, exceptions, and release. The Producer may recommend a result but must not accept its own work, approve a specification, classify risk to weaken evidence, or decide release. An agent or orchestrator must not claim approval that the Human did not explicitly give.

For a bounded task:

1. Restate the intended outcome and separate confirmed requirements, assumptions, proposals, and unresolved questions.
2. Map each mandatory outcome and constraint to an observable acceptance check. Include the target artifact, setup, invocation, expected observation, and pass/fail interpretation.
3. Present the outcome and check direction to the Human. Do not begin implementation until the Human explicitly approves them. Record approval provenance in the run report.
4. Pause for Human approval if the outcome, acceptance direction, scope, risk decision, or reserved authority changes.

## Tests and implementation boundary

Protect the full existing test surface: tests, fixtures, helpers, snapshots, and test configuration. Do not edit, delete, weaken, skip, or rewrite it without explicit Human approval for that test-surface change.

Set the initial test direction before implementation. After the Human approves the outcome and test direction, an agent may author acceptance tests for the approved new behavior before implementation. Once implementation starts, agent-added tests are limited to executable regression checks for bugs or vulnerabilities discovered during that work. Do not add a missing acceptance test after seeing the implementation and present it as pre-implementation evidence.

For every confirmed bug, the regression check must demonstrate failure against the pre-fix behavior and pass against the fixed behavior. If either state cannot be reproduced and verified in a controlled environment, mark the condition BLOCKED/unmet and escalate it to the Human. Do not waive this evidence requirement or infer a pass from a fix, report, or self-assessment.

For new behavior features: (1) define and obtain Human approval for the executable acceptance contract before implementation, (2) add and run a user-path E2E acceptance check before implementation and observe RED for the expected missing behavior, (3) implement the behavior and rerun the check to GREEN, and (4) keep pre-existing protected tests unchanged.

Test placement, discovery, and handoff: name the exact acceptance commands and discovery paths before implementation, confirming each required check is actually included without mutating protected directories (for example, `python3 -B`). Declare protected files and the single writer for the worktree, and keep reviewers read-only against a pinned commit. When discovery or scope conflicts, go `BLOCKED` with Human escalation rather than moving tests or editing protected files.

## Verification and evidence

Map every mandatory condition to an executable check. Missing, unrunnable, inconclusive, or absent evidence means the condition is unmet. For user-facing behavior, include at least one E2E journey through the actual user path; unit and API tests may supplement it but do not replace it. If no runnable E2E path exists, report the condition as unmet or BLOCKED for Human decision.

Run checks against the exact artifact being evaluated. Record its revision or content identity, the runner, command, actual observation, status, and limitations. Keep the procedure runnable by a Human. Producer-generated tests or reports may contribute evidence but must not be the sole basis for acceptance. An exit code, compile/build success, test report, or agent statement alone does not prove the outcome. Explain the evidence-independence basis and any shared assumptions; different agents, tools, or gates do not establish independence by name alone.

Do not introduce `PASS`, `FAIL`, `BLOCKED`, or `N/A` as project-wide gate statuses unless their meanings have been approved. Whatever labels are used for individual checks, never turn missing, conflicting, incomplete, or inconclusive evidence into acceptance. Present evidence and unresolved risks to the Human for acceptance and release decisions.

## Run report

Record:

- The approved outcome, approval provenance, and outcome-to-check mapping.
- The exact artifact/revision evaluated and each check's runner, invocation, observation, status, and limitations.
- Implementation changes and test changes, including why a post-implementation regression check was added.
- Human-confirmed risk classification and the evidence-independence basis, or the unresolved question.
- Human acceptance/release decisions and all unmet conditions or blockers.

RDD is result-first and task-type guidance composes. Choose and record suitable techniques for the task; BDD and TDD remain options, not project-wide requirements.
