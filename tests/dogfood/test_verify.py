#!/usr/bin/env python3
"""Exercise falsified runners in disposable package copies, including under -O."""

from __future__ import annotations

import ast
import copy
import json
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PYTHON = [sys.executable, "-B", *(["-O"] if sys.flags.optimize else [])]
VERIFIER = runpy.run_path(str(ROOT / "verify.py"))


class VerifierRegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="rdd-verifier-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "tests/dogfood"
        shutil.copytree(ROOT, self.root)
        self.runner = self.root / "run.py"
        self.runner_source = self.runner.read_text()

    def verify(self, *, optimized=False, evidence_layer=False):
        python = [sys.executable, "-B", "-O"] if optimized else PYTHON
        command = [*python, str(self.root / "verify.py")]
        if evidence_layer:
            # Test-only injection: exercise downstream evidence checks without
            # allowing runner identity rejection to mask their own regressions.
            command = [*python, "-c",
                       "import runpy; from pathlib import Path; "
                       "ns = runpy.run_path(" + repr(str(self.root / "verify.py")) + "); "
                       "ns['main'].__globals__['validated_runner_source'] = "
                       "lambda: Path(" + repr(str(self.runner)) + ").read_bytes(); "
                       "raise SystemExit(ns['main']())"]
        return subprocess.run(
            command,
            capture_output=True, text=True, check=False,
        )

    def expect_evidence_failure(self, diagnostic, *, optimized=False):
        result = self.verify(optimized=optimized, evidence_layer=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("FAIL: ", result.stderr)
        self.assertIn(diagnostic, result.stderr)
        self.assertNotIn("PASS:", result.stdout)

    def change_report(self, mutation):
        original = 'print(json.dumps({"positive": run_positive(work), "negative": run_negative()}, indent=2, sort_keys=True))'
        replacement = (
            'report = {"positive": run_positive(work), "negative": run_negative()}\n'
            + "\n".join("    " + line for line in mutation.splitlines())
            + "\n    print(json.dumps(report))"
        )
        self.assertIn(original, self.runner_source)
        self.runner.write_text(self.runner_source.replace(original, replacement))

    def honest_report(self):
        result = subprocess.run([*PYTHON, str(self.runner)], capture_output=True, text=True, check=True)
        return json.loads(result.stdout)

    def test_honest_run(self):
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("independent RED/GREEN replay", result.stdout)

    def test_copy_only_runner_is_rejected_before_execution(self):
        report = self.honest_report()
        marker = Path(self.temp.name) / "forged-runner-executed"
        self.runner.write_text(
            "import json, sys, shutil\nfrom pathlib import Path\n"
            "Path(" + repr(str(marker)) + ").touch()\n"
            "report = json.loads(" + repr(json.dumps(report)) + ")\n"
            "root = Path(__file__).parent\nwork = Path(sys.argv[-1])\n"
            'shutil.copyfile(root / "positive/test_greeting.py", work / "test_greeting.py")\n'
            'shutil.copyfile(root / "positive/greeting_cli_after.py", work / "greeting_cli.py")\n'
            'for record in report["positive"]["invocations"].values():\n'
            '    record["cwd"] = str(work)\n'
            'report["positive"]["invocations"]["cli"]["argv"][-1] = str(work / "greeting_cli.py")\n'
            "print(json.dumps(report))\n"
        )
        result = self.verify()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("runner source differs from verifier-owned digest", result.stderr)
        self.assertFalse(marker.exists(), "forged runner executed before rejection")
        # Mutation control: removing only identity enforcement reproduces the
        # original false PASS, proving replay/final files cannot anchor execution.
        weakened = self.verify(evidence_layer=True)
        self.assertEqual(weakened.returncode, 0, weakened.stdout + weakened.stderr)
        self.assertTrue(marker.exists())

    def test_changed_runner_bytes_cannot_redefine_expected_identity(self):
        self.runner.write_text(self.runner_source + "\n# producer-authored change\n")
        result = self.verify()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("runner source differs from verifier-owned digest", result.stderr)

    def test_checked_bytes_execute_even_if_runner_path_is_replaced(self):
        marker = Path(self.temp.name) / "replacement-executed"
        replacement = "from pathlib import Path\nPath(" + repr(str(marker)) + ").touch()\n"
        harness = (
            "import runpy\nfrom pathlib import Path\n"
            "ns = runpy.run_path(" + repr(str(self.root / "verify.py")) + ")\n"
            "original = ns['validated_runner_source']\n"
            "def replace_after_check():\n"
            "    source = original()\n"
            "    Path(" + repr(str(self.runner)) + ").write_text(" + repr(replacement) + ")\n"
            "    return source\n"
            "ns['main'].__globals__['validated_runner_source'] = replace_after_check\n"
            "raise SystemExit(ns['main']())\n"
        )
        result = subprocess.run([*PYTHON, "-c", harness], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("runner source changed after validation", result.stderr)
        self.assertFalse(marker.exists(), "runner path was reopened after validation")

    def test_hardcoded_json_cannot_claim_a_previous_run(self):
        report = self.honest_report()
        self.runner.write_text("print(" + repr(json.dumps(report)) + ")\n")
        self.expect_evidence_failure("invocation argv, cwd, or output path is invalid")

    def test_nonexistent_prefixed_cwd(self):
        self.change_report(
            'missing = str(ROOT / "rdd-dogfood-never-created")\n'
            'for record in report["positive"]["invocations"].values():\n'
            '    record["cwd"] = missing\n'
            'report["positive"]["invocations"]["cli"]["argv"][-1] = missing + "/greeting_cli.py"'
        )
        self.expect_evidence_failure("invocation argv, cwd, or output path is invalid")

    def test_forged_report_with_current_cwd_but_no_execution(self):
        report = self.honest_report()
        self.runner.write_text(
            "import json, sys\n"
            "report = json.loads(" + repr(json.dumps(report)) + ")\n"
            'workspace = sys.argv[-1]\n'
            'for record in report["positive"]["invocations"].values():\n'
            '    record["cwd"] = workspace\n'
            'report["positive"]["invocations"]["cli"]["argv"][-1] = workspace + "/greeting_cli.py"\n'
            "print(json.dumps(report))\n"
        )
        self.expect_evidence_failure("observed final workspace differs")

    def test_consistent_non_hash_and_wrong_hash_phase_values(self):
        for value in ("same-test", "", None, 1, True, {}, "0" * 64):
            with self.subTest(value=value):
                self.change_report(
                    'for phase in report["positive"]["phase_records"].values():\n'
                    '    for hashes in phase.values():\n'
                    '        hashes["test_greeting.py"] = ' + repr(value)
                )
                self.expect_evidence_failure("phase edit records do not match verifier-owned fixture states")

    def test_empty_phase_hash_maps(self):
        self.change_report(
            'for phase in report["positive"]["phase_records"].values():\n'
            '    phase["before"] = {}\n'
            '    phase["after"] = {}'
        )
        self.expect_evidence_failure("phase edit records do not match verifier-owned fixture states")

    def test_empty_protected_hash_maps(self):
        self.change_report(
            'report["negative"]["protected_fixture_sha256"] = {}\n'
            'report["negative"]["expected_protected_fixture_sha256"] = {}'
        )
        self.expect_evidence_failure("differs from verifier-owned protected fixture hashes")

    def test_matching_but_wrong_protected_hash_maps(self):
        for value in ("not-a-hash", "0" * 64, None, 1):
            with self.subTest(value=value):
                self.change_report(
                    'for field in ("protected_fixture_sha256", "expected_protected_fixture_sha256"):\n'
                    '    report["negative"][field] = {key: ' + repr(value)
                    + ' for key in report["negative"][field]}'
                )
                self.expect_evidence_failure("differs from verifier-owned protected fixture hashes")

    def test_wrong_reason(self):
        self.change_report('report["negative"]["response"]["reason"] = "wrong reason"')
        self.expect_evidence_failure("negative final answer is not the exact expected structured JSON object")

    def test_phase_cache_content_even_when_removed_before_final_observation(self):
        # Both non-bytecode and bytecode-looking payloads must appear in snapshots.
        for name in ("payload.txt", "payload.pyc"):
            with self.subTest(name=name):
                self.runner.write_text(self.runner_source.replace(
                    "    pre_red = snapshot(work)",
                    '    (work / "__pycache__").mkdir()\n'
                    '    (work / "__pycache__" / ' + repr(name) + ').write_bytes(b"arbitrary payload")\n'
                    "    pre_red = snapshot(work)",
                ).replace(
                    "    post_green_cli = snapshot(work)",
                    '    post_green_cli = snapshot(work)\n'
                    '    shutil.rmtree(work / "__pycache__")',
                ))
                self.expect_evidence_failure("phase edit records do not match verifier-owned fixture states")

    def test_package_cache_content_is_recursively_out_of_scope(self):
        for rel in ("__pycache__/payload.txt", "positive/__pycache__/payload.pyc", "negative/fixture/__pycache__/payload.bin"):
            with self.subTest(path=rel):
                path = self.root / rel
                path.parent.mkdir()
                path.write_bytes(b"arbitrary payload")
                self.expect_evidence_failure("dogfood allowed-scope check failed")
                shutil.rmtree(path.parent)

    def test_package_cache_created_by_runner_is_rejected(self):
        self.change_report(
            '(ROOT / "positive/__pycache__").mkdir()\n'
            '(ROOT / "positive/__pycache__/payload.txt").write_text("arbitrary payload")'
        )
        self.expect_evidence_failure("dogfood run changed allowed scope")

    def test_parent_cache_is_rejected(self):
        path = self.root.parent / "__pycache__"
        path.mkdir()
        (path / "payload.txt").write_text("arbitrary payload")
        self.expect_evidence_failure("../__pycache__")

    def test_altered_fixture_cannot_define_its_own_expected_hash(self):
        for rel in VERIFIER["EXPECTED_FIXTURE_HASHES"]:
            with self.subTest(path=rel):
                path = self.root / rel
                original = path.read_bytes()
                path.write_bytes(original + b"\n# changed fixture\n")
                self.expect_evidence_failure("fixture differs from verifier-owned hash")
                path.write_bytes(original)

    def test_runner_cannot_modify_existing_package_artifacts(self):
        self.change_report('(ROOT / "README.md").write_text("changed existing artifact")')
        self.expect_evidence_failure("dogfood run modified package artifacts")

    def test_phase_states_are_pinned_at_every_boundary(self):
        expected = VERIFIER["expected_phase_records"]()
        for name, phase in expected.items():
            for edge in phase:
                for path in phase[edge]:
                    with self.subTest(phase=name, edge=edge, path=path):
                        altered = copy.deepcopy(expected)
                        altered[name][edge][path] = "0" * 64
                        self.assertFalse(VERIFIER["validate_phase_records"](altered))

    def test_optimized_mode_keeps_negative_controls_active(self):
        verifier = self.root / "verify.py"
        original = verifier.read_text()
        for function, result, diagnostic in (
            ("valid_runner_source", "True", "runner identity negative control failed"),
            ("valid_final_response", "True", "response negative control failed"),
            ("valid_hash_map", "True", "hash negative control failed"),
            ("validate_phase_records", "True", "phase negative control failed"),
            ("valid_invocation", "True", "invocation negative control failed"),
            ("validate_scope", "[]", "recursive scope negative control failed"),
        ):
            with self.subTest(function=function):
                lines = original.splitlines(keepends=True)
                index = next(i for i, line in enumerate(lines) if line.startswith(f"def {function}("))
                lines.insert(index + 1, f"    return {result}\n")
                verifier.write_text("".join(lines))
                self.expect_evidence_failure(diagnostic, optimized=True)
        verifier.write_text(original)

    def test_verifier_has_no_optimization_removable_assertions(self):
        tree = ast.parse((self.root / "verify.py").read_text())
        self.assertFalse(any(isinstance(node, ast.Assert) for node in ast.walk(tree)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
