# Scripts

## `validate_run_report.py`

Stdlib-only Python 3 CLI that validates a JSON RDD run report against the core requirements in `skills/rdd/SKILL.md`.

### Usage

```sh
python3 -B scripts/validate_run_report.py path/to/run_report.json
```

Exit codes:

- `0`: Valid run report.
- `1`: Validation failed (missing/invalid required fields, dangling check mapping, self-approval, missing L3 independent review, or fail-closed acceptance violation).
- `2`: Usage, file read, or JSON parse error.

### Minimal JSON Schema Fields

- `approved_outcome` (non-empty string) and `approval_provenance` (non-empty string/object; rejects self/producer/agent approval).
- `outcome_to_check_mapping`: non-empty list of `{outcome, check|checks}` referencing existing `checks[].id`.
- `artifact`: `{target, revision}` (or `content_identity`).
- `checks`: non-empty list of `{id, runner, invocation, observation, status, limitations}`; `id` must be unique, `limitations` must be a non-empty string or non-empty list of non-empty strings. On accepted decisions, `status` must be in `{"pass", "passed", "ok", "met", "verified"}` (check-level report tokens only; they do not promote `PD-004` project-wide gate statuses).
- `implementation_changes` and `test_changes` (entries with `post_implementation: true` require `reason`).
- `risk_classification` (`L1`/`L2`/`L3`), `risk_confirmed_by_human: true`, and `evidence_independence_basis` (or `unresolved_questions` when pending). Accepted `L3` decisions require `independent_review` (`reviewer`, `evidence`/`basis`/`artifact`, `verdict`).
- `human_decision`: `{decision, unmet_conditions, blockers}`; accepted decisions require `approved_by` (distinct from `producer`/self/agent), `provenance`, and empty `unmet_conditions`/`blockers`.

### Run tests

```sh
python3 -B -m unittest tests/test_validate_run_report.py -v
```
