import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT_PATH = REPO_ROOT / "scripts" / "validate_run_report.py"


def make_valid_report() -> dict:
    return {
        "producer": "agent-worker",
        "approved_outcome": "Deliver stdlib-only run report validator CLI",
        "approval_provenance": "Human owner approved task_6b74d93aab32 in Orca dispatch",
        "outcome_to_check_mapping": [
            {
                "outcome": "Validate required run report fields",
                "check": "chk-1",
            }
        ],
        "artifact": {
            "target": "scripts/validate_run_report.py",
            "revision": "working-tree",
        },
        "checks": [
            {
                "id": "chk-1",
                "runner": "python3 -B -m unittest",
                "invocation": "python3 -B -m unittest tests/test_validate_run_report.py -v",
                "observation": "All tests passed",
                "status": "passed",
                "limitations": "None",
            }
        ],
        "implementation_changes": ["Added scripts/validate_run_report.py"],
        "test_changes": [
            {
                "target": "tests/test_validate_run_report.py",
                "post_implementation": False,
                "description": "Added acceptance and validation tests",
            }
        ],
        "task_type": "internal_refactor",
        "risk_classification": "L2",
        "risk_confirmed_by_human": True,
        "evidence_independence_basis": "Independent CLI subprocess execution against temp JSON fixtures",
        "human_decision": {
            "decision": "accepted",
            "approved_by": "hche608",
            "provenance": "Owner review in Orca dispatch ctx_972a24472b39",
            "unmet_conditions": [],
            "blockers": [],
        },
    }


def make_valid_l3_report() -> dict:
    report = make_valid_report()
    report["risk_classification"] = "L3"
    report["evidence_independence_basis"] = "Separate adversarial reviewer against pinned commit"
    report["independent_review"] = {
        "reviewer": "independent-reviewer",
        "evidence": "Adversarial bypass reproduction and diff audit",
        "verdict": "pass",
    }
    return report


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    flags = ["-O", "-B"] if sys.flags.optimize > 0 else ["-B"]
    return subprocess.run(
        [sys.executable, *flags, str(SCRIPT_PATH), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
    )


class ValidateRunReportCLITests(unittest.TestCase):
    def _run_with_report(self, report: dict) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as tmpdir:
            report_path = pathlib.Path(tmpdir) / "run_report.json"
            report_path.write_text(json.dumps(report), encoding="utf-8")
            return run_cli(str(report_path))

    def test_unknown_decision_fails_closed(self) -> None:
        report = make_valid_report()
        report["human_decision"] = {
            "decision": "accepted by human", "unmet_conditions": ["Missing E2E"],
            "blockers": ["CI red"],
        }
        report["checks"][0]["status"] = "failed"
        result = self._run_with_report(report)
        self.assertEqual(result.returncode, 1)
        self.assertIn("human_decision.decision", result.stderr)

    def test_task_type_aliases_require_red(self) -> None:
        for value in ("User-visible behavior", "Bug fix", "user_visible_behavior",
                      "bug_fix", "new_behavior", ["docs", "Bug fix"]):
            with self.subTest(task_type=value):
                report = make_valid_report()
                report["task_type"] = value
                result = self._run_with_report(report)
                self.assertEqual(result.returncode, 1)
                self.assertIn("pre_fix_red_evidence", result.stderr)
                report["pre_fix_red_evidence"] = {"command": "check", "observation": "FAIL"}
                self.assertEqual(self._run_with_report(report).returncode, 0)

    def test_omitted_or_empty_task_type_rejected(self) -> None:
        for bad_task_type in ("", "   "):
            with self.subTest(task_type=bad_task_type):
                report = make_valid_report()
                report["task_type"] = bad_task_type
                result = self._run_with_report(report)
                self.assertEqual(result.returncode, 1)
                self.assertIn("task_type", result.stderr)

        omitted = make_valid_report()
        omitted.pop("task_type", None)
        result = self._run_with_report(omitted)
        self.assertEqual(result.returncode, 1)
        self.assertIn("task_type", result.stderr)

    def test_unknown_task_types_rejected(self) -> None:
        for value in ("typo", ["docs", "typo"], [], {}, False, None, ["docs", 1]):
            with self.subTest(task_type=value):
                report = make_valid_report()
                report["task_type"] = value
                result = self._run_with_report(report)
                self.assertEqual(result.returncode, 1)
                self.assertIn("task_type", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_structured_provenance_traps_rejected(self) -> None:
        for value in ({"human_approved": False}, {"self": True}, {"self": "yes"},
                      {"reference": []}, {"reference": {}}):
            for field in ("approval_provenance", "provenance"):
                with self.subTest(value=value, field=field):
                    report = make_valid_report()
                    target = report if field == "approval_provenance" else report["human_decision"]
                    target[field] = value
                    result = self._run_with_report(report)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("provenance", result.stderr)

    def test_malformed_risk_fails_cleanly(self) -> None:
        for value in ([], {}):
            with self.subTest(risk=value):
                report = make_valid_report()
                report["risk_classification"] = value
                result = self._run_with_report(report)
                self.assertEqual(result.returncode, 1)
                self.assertIn("risk_classification", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_explicit_nonaccepted_decisions_and_structured_provenance(self) -> None:
        for decision in ("pending", "pending_review", "rejected", "blocked"):
            with self.subTest(decision=decision):
                report = make_valid_report()
                report["human_decision"]["decision"] = decision
                report["approval_provenance"] = {"reference": "Owner approval record"}
                self.assertEqual(self._run_with_report(report).returncode, 0)

    def test_valid_report_cli_passes(self) -> None:
        result = self._run_with_report(make_valid_report())
        self.assertEqual(result.returncode, 0, msg=result.stderr)

    def test_json_output_valid_and_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            report_path = pathlib.Path(tmpdir) / "run_report.json"
            report = make_valid_report()
            report_path.write_text(json.dumps(report), encoding="utf-8")

            ok_res = run_cli("--json", str(report_path))
            self.assertEqual(ok_res.returncode, 0, msg=ok_res.stderr)
            self.assertEqual(
                json.loads(ok_res.stdout),
                {"ok": True, "report": str(report_path), "errors": []},
            )

            del report["approved_outcome"]
            report_path.write_text(json.dumps(report), encoding="utf-8")
            bad_res = run_cli("--json", str(report_path))
            self.assertEqual(bad_res.returncode, 1)
            payload = json.loads(bad_res.stdout)
            self.assertFalse(payload["ok"])
            self.assertEqual(payload["report"], str(report_path))
            self.assertTrue(any("approved_outcome" in err for err in payload["errors"]))

    def test_valid_l3_report_cli_passes(self) -> None:
        result = self._run_with_report(make_valid_l3_report())
        self.assertEqual(result.returncode, 0, msg=result.stderr)

    def test_help_exits_zero(self) -> None:
        result = run_cli("--help")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("validate_run_report.py", result.stdout)

    def test_missing_file_and_invalid_json_fail(self) -> None:
        missing = run_cli("/nonexistent/path/to/report.json")
        self.assertNotEqual(missing.returncode, 0)

        with tempfile.TemporaryDirectory() as tmpdir:
            bad_json = pathlib.Path(tmpdir) / "bad.json"
            bad_json.write_text("{not valid json", encoding="utf-8")
            invalid = run_cli(str(bad_json))
            self.assertNotEqual(invalid.returncode, 0)

    def test_missing_required_top_level_fields_fail(self) -> None:
        required_keys = [
            "approved_outcome",
            "approval_provenance",
            "outcome_to_check_mapping",
            "artifact",
            "checks",
            "implementation_changes",
            "test_changes",
            "human_decision",
        ]
        for key in required_keys:
            with self.subTest(missing_key=key):
                report = make_valid_report()
                del report[key]
                result = self._run_with_report(report)
                self.assertEqual(result.returncode, 1)
                self.assertIn(key, result.stderr)

    def test_check_missing_required_fields_fails(self) -> None:
        for field in ("id", "runner", "invocation", "observation", "status", "limitations"):
            with self.subTest(missing_check_field=field):
                report = make_valid_report()
                del report["checks"][0][field]
                result = self._run_with_report(report)
                self.assertEqual(result.returncode, 1)
                self.assertIn(field, result.stderr)

    def test_duplicate_check_id_fails(self) -> None:
        report = make_valid_report()
        second = dict(report["checks"][0])
        report["checks"].append(second)
        result = self._run_with_report(report)
        self.assertEqual(result.returncode, 1)
        self.assertIn("duplicate", result.stderr.lower())

    def test_dangling_mapping_check_reference_fails(self) -> None:
        report = make_valid_report()
        report["outcome_to_check_mapping"][0]["check"] = "nonexistent-check"
        result = self._run_with_report(report)
        self.assertEqual(result.returncode, 1)
        self.assertIn("nonexistent-check", result.stderr)

    def test_post_implementation_test_change_requires_reason(self) -> None:
        report = make_valid_report()
        report["test_changes"] = [
            {
                "target": "tests/test_validate_run_report.py",
                "post_implementation": True,
            }
        ]
        result = self._run_with_report(report)
        self.assertEqual(result.returncode, 1)
        self.assertIn("reason", result.stderr)

    def test_invalid_risk_classification_fails(self) -> None:
        report = make_valid_report()
        report["risk_classification"] = "L4"
        result = self._run_with_report(report)
        self.assertEqual(result.returncode, 1)
        self.assertIn("risk_classification", result.stderr)

    def test_unresolved_question_allowed_when_not_accepted(self) -> None:
        report = make_valid_report()
        del report["risk_classification"]
        del report["risk_confirmed_by_human"]
        del report["evidence_independence_basis"]
        report["unresolved_questions"] = ["Awaiting human risk tier confirmation"]
        report["human_decision"] = {
            "decision": "pending_review",
            "unmet_conditions": ["Human risk classification pending"],
            "blockers": [],
        }
        result = self._run_with_report(report)
        self.assertEqual(result.returncode, 0, msg=result.stderr)

    def test_non_whitelist_check_statuses_rejected_on_acceptance(self) -> None:
        for bad_status in (
            "skipped",
            "maybe",
            "pending",
            "unknown",
            "n/a",
            "fail",
            "failed",
            "inconclusive",
            "missing",
            "conflicting",
        ):
            with self.subTest(bad_status=bad_status):
                report = make_valid_report()
                report["checks"][0]["status"] = bad_status
                result = self._run_with_report(report)
                self.assertEqual(result.returncode, 1, msg=f"status={bad_status} unexpectedly passed")

    def test_invalid_limitations_types_and_empties_rejected(self) -> None:
        for bad_limitations in ([], {}, False, 123, "", "   ", [""]):
            with self.subTest(bad_limitations=bad_limitations):
                report = make_valid_report()
                report["checks"][0]["limitations"] = bad_limitations
                result = self._run_with_report(report)
                self.assertEqual(
                    result.returncode,
                    1,
                    msg=f"limitations={bad_limitations!r} unexpectedly passed",
                )

    def test_self_approval_provenance_rejected(self) -> None:
        for bad_prov in (
            "self-approved by producer",
            "producer-approved",
            "agent-approved",
            "auto-approved",
            "approved by agent",
            "self",
        ):
            with self.subTest(bad_prov=bad_prov):
                report = make_valid_report()
                report["approval_provenance"] = bad_prov
                result = self._run_with_report(report)
                self.assertEqual(result.returncode, 1, msg=f"provenance={bad_prov!r} unexpectedly passed")

    def test_accepted_decision_requires_approved_by_and_provenance(self) -> None:
        report = make_valid_report()
        report["human_decision"] = {
            "decision": "accepted",
            "unmet_conditions": [],
            "blockers": [],
        }
        result = self._run_with_report(report)
        self.assertEqual(result.returncode, 1)

        report_same = make_valid_report()
        report_same["human_decision"]["approved_by"] = report_same["producer"]
        result_same = self._run_with_report(report_same)
        self.assertEqual(result_same.returncode, 1)

    def test_l3_requires_independent_review_and_valid_basis(self) -> None:
        # L3 with self-check basis and no independent_review
        report = make_valid_report()
        report["risk_classification"] = "L3"
        report["evidence_independence_basis"] = "self-check by producer"
        result = self._run_with_report(report)
        self.assertEqual(result.returncode, 1)

        # L3 with missing independent_review
        report_missing = make_valid_l3_report()
        del report_missing["independent_review"]
        result_missing = self._run_with_report(report_missing)
        self.assertEqual(result_missing.returncode, 1)

        # L3 with reviewer == producer
        report_same_rev = make_valid_l3_report()
        report_same_rev["independent_review"]["reviewer"] = report_same_rev["producer"]
        result_same_rev = self._run_with_report(report_same_rev)
        self.assertEqual(result_same_rev.returncode, 1)

    def test_fail_closed_rejects_acceptance_with_unmet_or_blockers(self) -> None:
        report = make_valid_report()
        report["human_decision"]["unmet_conditions"] = ["Missing E2E check"]
        result = self._run_with_report(report)
        self.assertEqual(result.returncode, 1)

        report2 = make_valid_report()
        report2["human_decision"]["blockers"] = ["CI red"]
        result2 = self._run_with_report(report2)
        self.assertEqual(result2.returncode, 1)

    def test_accepted_new_behavior_or_bug_fix_requires_pre_fix_red_evidence(self) -> None:
        for task_type in ("new_behavior", "bug_fix", ["docs", "new_behavior"], ["bug_fix"]):
            report = make_valid_report()
            report["task_type"] = task_type
            result = self._run_with_report(report)
            self.assertEqual(result.returncode, 1, msg=f"missing evidence passed for {task_type!r}")
            self.assertIn("pre_fix_red_evidence", result.stderr)

            for bad_evidence in (
                "",
                "   ",
                True,
                False,
                {},
                {"command": "python3 -m unittest", "observation": ""},
                {"command": "   ", "observation": "FAILED"},
                {"command": True, "observation": "FAILED"},
            ):
                bad_report = make_valid_report()
                bad_report["task_type"] = task_type
                bad_report["pre_fix_red_evidence"] = bad_evidence
                bad_result = self._run_with_report(bad_report)
                self.assertEqual(
                    bad_result.returncode,
                    1,
                    msg=f"bad evidence {bad_evidence!r} passed for {task_type!r}",
                )

            for good_evidence in (
                "python3 -B -m unittest -> 1 failed",
                {"command": "python3 -B -m unittest", "observation": "FAIL: AssertionError"},
            ):
                good_report = make_valid_report()
                good_report["task_type"] = task_type
                good_report["pre_fix_red_evidence"] = good_evidence
                good_result = self._run_with_report(good_report)
                self.assertEqual(good_result.returncode, 0, msg=good_result.stderr)

        refactor_report = make_valid_report()
        refactor_report["task_type"] = "internal_refactor"
        self.assertEqual(self._run_with_report(refactor_report).returncode, 0)

        pending_report = make_valid_report()
        pending_report["task_type"] = "new_behavior"
        pending_report["human_decision"] = {
            "decision": "pending_review",
            "unmet_conditions": ["Awaiting review"],
            "blockers": [],
        }
        self.assertEqual(self._run_with_report(pending_report).returncode, 0)


if __name__ == "__main__":
    unittest.main()
