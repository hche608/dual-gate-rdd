#!/usr/bin/env python3
"""Validate a JSON RDD run report against core requirements in skills/rdd/SKILL.md."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from typing import Any

ALLOWED_RISK_TIERS = frozenset({"L1", "L2", "L3"})
ACCEPTED_DECISIONS = frozenset({"accepted", "approved", "release", "released"})
NONACCEPTED_DECISIONS = frozenset({"pending", "pending_review", "rejected", "blocked"})
POSITIVE_CHECK_STATUSES = frozenset({"pass", "passed", "ok", "met", "verified"})
ALLOWED_INDEPENDENT_VERDICTS = frozenset({"pass", "passed", "pass_with_caveats", "approved"})
FORBIDDEN_APPROVER_NAMES = frozenset({"self", "producer", "agent", "auto", "none"})
TASK_TYPE_ALIASES = {
    "new_behavior": "new_behavior", "user_visible_behavior": "new_behavior",
    "bug_fix": "bug_fix", "internal_refactor": "internal_refactor",
    "architecture_security": "architecture_security",
    "deployment_operations": "deployment_operations",
    "documentation_configuration": "documentation_configuration",
    "docs": "documentation_configuration",
}
RED_EVIDENCE_TASK_TYPES = frozenset({"new_behavior", "bug_fix"})

SELF_APPROVAL_RE = re.compile(
    r"(?:self[- ]approved|producer[- ]approved|agent[- ]approved|auto[- ]approved|"
    r"\bby producer\b|\bby agent\b|^\s*(?:self|producer|agent|auto)\s*$)",
    re.IGNORECASE,
)
WEAK_L3_BASIS_RE = re.compile(
    r"(?:self[- ]check|producer[- ]only|same[- ]agent|no independent|^\s*none\s*$)",
    re.IGNORECASE,
)


def _is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_nonempty_str_or_obj(value: Any) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, dict):
        return len(value) > 0 and all(_is_nonempty_str(k) and _is_nonempty_str(v) for k, v in value.items())
    return False


def _has_self_approval(value: Any) -> bool:
    if isinstance(value, str):
        return bool(SELF_APPROVAL_RE.search(value))
    if isinstance(value, dict):
        return any(_has_self_approval(k) or _has_self_approval(v) for k, v in value.items())
    if isinstance(value, list):
        return any(_has_self_approval(v) for v in value)
    return False


def _is_valid_limitations(value: Any) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, list) and len(value) > 0:
        return all(_is_nonempty_str(item) for item in value)
    return False


def _normalize_task_type(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    token = re.sub(r"[\s/-]+", "_", value.strip().lower())
    return TASK_TYPE_ALIASES.get(token)


def _requires_pre_fix_red_evidence(task_type: Any) -> bool:
    values = task_type if isinstance(task_type, list) else [task_type]
    return any(_normalize_task_type(value) in RED_EVIDENCE_TASK_TYPES for value in values)


def _is_valid_pre_fix_red_evidence(value: Any) -> bool:
    if _is_nonempty_str(value):
        return True
    if isinstance(value, dict):
        return _is_nonempty_str(value.get("command")) and _is_nonempty_str(value.get("observation"))
    return False


def _validate_checks(report: dict[str, Any], errors: list[str]) -> set[str]:
    checks = report.get("checks")
    check_ids: set[str] = set()
    if not isinstance(checks, list) or not checks:
        errors.append("checks must be a non-empty list")
        return check_ids

    for idx, check in enumerate(checks):
        if not isinstance(check, dict):
            errors.append(f"checks[{idx}] must be an object")
            continue
        cid = check.get("id")
        if not _is_nonempty_str(cid):
            errors.append(f"checks[{idx}].id must be a non-empty string")
        elif cid in check_ids:
            errors.append(f"checks[{idx}].id '{cid}' is duplicate")
        else:
            check_ids.add(cid)

        for field in ("runner", "invocation", "observation", "status"):
            if not _is_nonempty_str(check.get(field)):
                errors.append(f"checks[{idx}].{field} must be a non-empty string")
        if not _is_valid_limitations(check.get("limitations")):
            errors.append(
                f"checks[{idx}].limitations must be a non-empty string or non-empty list of non-empty strings"
            )
    return check_ids


def _validate_mapping_and_artifact(
    report: dict[str, Any], check_ids: set[str], errors: list[str]
) -> None:
    if not _is_nonempty_str(report.get("approved_outcome")):
        errors.append("approved_outcome must be a non-empty string")

    provenance = report.get("approval_provenance")
    if not _is_nonempty_str_or_obj(provenance):
        errors.append("approval_provenance must be a non-empty string or object")
    elif _has_self_approval(provenance):
        errors.append("approval_provenance cannot indicate self, producer, or agent approval")

    mapping = report.get("outcome_to_check_mapping")
    if not isinstance(mapping, list) or not mapping:
        errors.append("outcome_to_check_mapping must be a non-empty list")
    else:
        for idx, item in enumerate(mapping):
            if not isinstance(item, dict) or not _is_nonempty_str(item.get("outcome")):
                errors.append(f"outcome_to_check_mapping[{idx}] must include non-empty 'outcome'")
                continue
            ref_single = item.get("check")
            ref_multi = item.get("checks")
            if _is_nonempty_str(ref_single):
                refs = [ref_single]
            elif isinstance(ref_multi, list) and ref_multi and all(_is_nonempty_str(r) for r in ref_multi):
                refs = ref_multi
            else:
                errors.append(
                    f"outcome_to_check_mapping[{idx}] must include non-empty 'check' or 'checks' list"
                )
                continue
            for ref in refs:
                if ref not in check_ids:
                    errors.append(
                        f"outcome_to_check_mapping[{idx}] references unknown check id '{ref}'"
                    )

    artifact = report.get("artifact")
    if not isinstance(artifact, dict) or not _is_nonempty_str(artifact.get("target")) or not (
        _is_nonempty_str(artifact.get("revision")) or _is_nonempty_str(artifact.get("content_identity"))
    ):
        errors.append("artifact must be an object with non-empty 'target' and 'revision'")


def _validate_changes(report: dict[str, Any], errors: list[str]) -> None:
    if not isinstance(report.get("implementation_changes"), (list, str)):
        errors.append("implementation_changes must be a list or string")

    test_changes = report.get("test_changes")
    if not isinstance(test_changes, (list, str)):
        errors.append("test_changes must be a list or string")
        return

    if isinstance(test_changes, list):
        for idx, entry in enumerate(test_changes):
            if isinstance(entry, dict) and entry.get("post_implementation") is True:
                if not _is_nonempty_str(entry.get("reason")):
                    errors.append(
                        f"test_changes[{idx}] with post_implementation=true requires a non-empty 'reason'"
                    )


def _validate_l3_independent_review(
    report: dict[str, Any], basis: Any, producer: str | None, errors: list[str]
) -> None:
    if _is_nonempty_str(basis) and WEAK_L3_BASIS_RE.search(basis):
        errors.append("L3 evidence_independence_basis cannot rely on self-check or producer-only evidence")

    review = report.get("independent_review")
    if not isinstance(review, dict):
        errors.append("L3 accepted decision requires an 'independent_review' object")
        return

    reviewer = review.get("reviewer")
    if not _is_nonempty_str(reviewer):
        errors.append("independent_review.reviewer must be a non-empty string")
    else:
        norm_rev = reviewer.strip().lower()
        if norm_rev in FORBIDDEN_APPROVER_NAMES or (producer and norm_rev == producer):
            errors.append("independent_review.reviewer must be independent of producer/agent/self")

    has_evidence = any(_is_nonempty_str(review.get(k)) for k in ("evidence", "basis", "artifact"))
    if not has_evidence:
        errors.append("independent_review must include non-empty 'evidence', 'basis', or 'artifact'")

    verdict = review.get("verdict")
    if not _is_nonempty_str(verdict) or verdict.strip().lower() not in ALLOWED_INDEPENDENT_VERDICTS:
        errors.append(
            "independent_review.verdict must be one of pass, passed, pass_with_caveats, approved"
        )


def _validate_risk_and_decision(report: dict[str, Any], errors: list[str]) -> None:
    risk = report.get("risk_classification")
    confirmed = report.get("risk_confirmed_by_human") is True
    basis = report.get("evidence_independence_basis")
    unresolved = report.get("unresolved_questions")
    producer_raw = report.get("producer")
    producer = producer_raw.strip().lower() if _is_nonempty_str(producer_raw) else None

    if risk is not None:
        if not isinstance(risk, str) or risk not in ALLOWED_RISK_TIERS:
            errors.append("risk_classification must be one of L1, L2, L3")
        if not confirmed:
            errors.append("risk_confirmed_by_human must be true when risk_classification is set")
        if not _is_nonempty_str(basis):
            errors.append("evidence_independence_basis must be a non-empty string")
    elif not (_is_nonempty_str(unresolved) or (isinstance(unresolved, list) and len(unresolved) > 0)):
        errors.append(
            "Provide human-confirmed risk_classification and evidence_independence_basis, "
            "or non-empty unresolved_questions"
        )

    decision_obj = report.get("human_decision")
    if not isinstance(decision_obj, dict):
        errors.append("human_decision must be an object")
        return

    decision = decision_obj.get("decision")
    if not _is_nonempty_str(decision):
        errors.append("human_decision.decision must be a non-empty string")
    elif decision.strip().lower() not in ACCEPTED_DECISIONS | NONACCEPTED_DECISIONS:
        errors.append("human_decision.decision must be an explicit accepted, pending, rejected, or blocked token")
    unmet = decision_obj.get("unmet_conditions")
    blockers = decision_obj.get("blockers")
    if not isinstance(unmet, list) or not isinstance(blockers, list):
        errors.append("human_decision.unmet_conditions and blockers must be lists")
        return

    if isinstance(decision, str) and decision.strip().lower() in ACCEPTED_DECISIONS:
        if unmet or blockers:
            errors.append("human_decision cannot be accepted with unmet_conditions or blockers")
        if not isinstance(risk, str) or risk not in ALLOWED_RISK_TIERS or not confirmed or not _is_nonempty_str(basis):
            errors.append("human_decision cannot be accepted without human-confirmed risk and independence basis")

        approved_by = decision_obj.get("approved_by")
        if not _is_nonempty_str(approved_by):
            errors.append("accepted human_decision requires non-empty 'approved_by'")
        else:
            norm_app = approved_by.strip().lower()
            if norm_app in FORBIDDEN_APPROVER_NAMES or (producer and norm_app == producer):
                errors.append("human_decision.approved_by cannot be self, producer, agent, or auto")

        dec_prov = decision_obj.get("provenance")
        if not _is_nonempty_str_or_obj(dec_prov):
            errors.append("accepted human_decision requires non-empty 'provenance'")
        elif _has_self_approval(dec_prov):
            errors.append("human_decision.provenance cannot indicate self, producer, or agent approval")

        for idx, check in enumerate(report.get("checks") or []):
            if isinstance(check, dict):
                status = str(check.get("status", "")).strip().lower()
                if status not in POSITIVE_CHECK_STATUSES:
                    errors.append(
                        f"human_decision cannot be accepted when checks[{idx}].status is '{status}'"
                    )

        if risk == "L3":
            _validate_l3_independent_review(report, basis, producer, errors)

        if _requires_pre_fix_red_evidence(report.get("task_type")) and not _is_valid_pre_fix_red_evidence(
            report.get("pre_fix_red_evidence")
        ):
            errors.append(
                "accepted human_decision for new_behavior/bug_fix requires non-empty 'pre_fix_red_evidence' "
                "(string or object with non-empty 'command' and 'observation')"
            )


def validate_run_report(report: Any) -> list[str]:
    if not isinstance(report, dict):
        return ["Run report root must be a JSON object"]
    errors: list[str] = []
    if "task_type" in report:
        task_types = report["task_type"]
        values = task_types if isinstance(task_types, list) else [task_types]
        if not values or any(_normalize_task_type(value) is None for value in values):
            errors.append("task_type must contain only recognized task types")
    check_ids = _validate_checks(report, errors)
    _validate_mapping_and_artifact(report, check_ids, errors)
    _validate_changes(report, errors)
    _validate_risk_and_decision(report, errors)
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="validate_run_report.py",
        description="Validate a JSON RDD run report against skills/rdd/SKILL.md core requirements.",
    )
    parser.add_argument("report", type=pathlib.Path, help="Path to the JSON run report file")
    parser.add_argument("--json", action="store_true", help="Emit validation result as JSON on stdout")
    args = parser.parse_args(argv)

    try:
        raw = args.report.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: cannot read {args.report}: {exc}", file=sys.stderr)
        return 2

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON in {args.report}: {exc}", file=sys.stderr)
        return 2

    errors = validate_run_report(data)
    if args.json:
        print(json.dumps({"ok": not errors, "report": str(args.report), "errors": errors}))
        return 1 if errors else 0
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(f"OK: {args.report} is a valid RDD run report")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
