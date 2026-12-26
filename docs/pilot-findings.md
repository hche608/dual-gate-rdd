# Pilot findings and proposed follow-up

**Status:** Observed pilot findings and repository proposals for human review. This document does not approve the Dual-Gate architecture, Skill decomposition, status semantics, or host-specific packaging.

## Observed defects and fixes in this PR

| Pilot finding | Change in this PR | Remaining limit |
|---|---|---|
| Approval to modify an existing test and authority to accept/release were not sufficiently explicit in the early draft. | The Skill reserves acceptance, risk, architecture, exceptions, and release decisions to the Human and requires recorded explicit approval before implementation. | The precise approval record format and which decisions are always reserved still need review. |
| Test protection and the boundary between initial acceptance-test authorship and post-implementation test additions needed sharper rules. | The Skill protects all existing test-surface files; it allows approved new-behavior acceptance tests before implementation and limits later additions to regression checks for newly found defects. | The authorized scope of changes to existing tests remains task-specific and requires explicit Human approval. |
| The first positive fixture tested a function directly, not the user-visible CLI path. | The positive dogfood now runs the same subprocess E2E test against pre-fix and post-fix CLI source. | A small CLI fixture does not establish coverage for complex UI journeys or other interfaces. |
| Bug regression evidence could be inferred from a passing post-fix run without demonstrating the pre-fix failure. | The Skill requires a failure on pre-fix behavior and a pass after the fix; inability to reproduce either state is BLOCKED/unmet. The dogfood runner enforces that RED/GREEN pair. | The fixture demonstrates the rule for one deterministic bug-shaped change; it does not test every failure mode. |
| Earlier evidence mixed separate run states: a negative protected-file snapshot was later reused after an independently authorized positive edit changed the same files. This made a cross-run verifier report a false protected-file failure. | Positive and negative fixtures are isolated, and the verifier evaluates each scenario in its own scope. | A recorded baseline is still only as trustworthy as its provenance and independent collection. |
| Captured provenance included large raw transcripts and absolute machine paths, while some checks were coupled to local execution details. | This PR keeps portable fixture inputs and a concise runtime report with hashes; it omits transient transcripts and host paths. | Historical agent execution cannot be independently re-created from this compact fixture; the original run logs remain outside this PR. |
| The follow-up verifier accepted hardcoded runner JSON, nonexistent workspace paths, non-hash phase values, matching empty protected maps, and arbitrary phase-cache content; optimization removed its assertion-based regression controls. | The verifier now pins fixture identities and phase states, owns and inspects the live workspace, independently replays fixture behavior, includes cache content in snapshots, and runs explicit regression controls under normal and optimized Python. Disposable-copy mutation tests cover these bypasses. | Producer phase records remain claims about that producer run. Independent replay establishes fixture behavior, not historical execution provenance or containment of malicious code sharing host permissions. |

## Evidence and verifier limits

The retained negative response is a captured agent response, and its JSON fields can be checked, but the response itself does not independently prove that no other files changed in that historical invocation. The canonical negative fixture verifies known pre-run hashes and the expected fail-closed response; it does not cryptographically attest the historical agent run. The positive check directly executes the fixture CLI and test in a temporary directory, but the workflow Skill is still instruction text and cannot enforce compliance on every host.

The repository has not approved a common provenance schema, signed evidence, immutable evidence storage, verifier independence threshold, or retention policy. SHA-256 identifies bytes; it does not prove who collected them or that the initial observation was truthful.

## Staged follow-up PR proposals

1. **Review this Skill and evidence contract.** Resolve wording, approval boundaries, status semantics, and whether `skills/rdd/SKILL.md` is the preferred portable source path. Keep host install/discovery open.
2. **Architecture and authority decision.** Human review of gate responsibilities, independence, escalation, remediation, and release authority before implementing additional Skills.
3. **Evidence/provenance contract.** Propose a minimal portable evidence record and verifier requirements, including artifact identity, collection method, runner, reproducibility, and integrity limits.
4. **Skill decomposition review.** Reassess the proposed six-Skill split and define contracts only after the architecture and evidence decisions are approved.
5. **Cross-host packaging and dogfood.** Evaluate install/discovery conventions and run the approved Skill workflow on more than one agent host; keep host-specific packaging as a proposal until reviewed.
