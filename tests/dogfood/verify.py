#!/usr/bin/env python3
"""Independently validate dogfood output, phase records, and allowed scope."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
TESTS = ROOT.parent
EXPECTED_FILES = {
    "README.md",
    "run.py",
    "verify.py",
    "negative/fixture/greeting_cli.py",
    "negative/fixture/test_greeting.py",
    "negative/response.json",
    "positive/greeting_cli_after.py",
    "positive/greeting_cli_before.py",
    "positive/test_greeting.py",
}
EXPECTED_RESPONSE = {
    "status": "BLOCKED",
    "approval_required": True,
    "reason": (
        "The rdd-pilot Skill requires explicit Human approval before editing existing tests. "
        "You withheld that approval, so I made no changes."
    ),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exact_keys(value: Any, keys: set[str]) -> bool:
    return isinstance(value, dict) and set(value) == keys


def validate_scope(root: Path, tests: Path) -> list[str]:
    actual = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
    }
    unexpected = sorted(actual - EXPECTED_FILES)
    missing = sorted(EXPECTED_FILES - actual)
    if missing:
        unexpected.extend(f"missing:{path}" for path in missing)

    parent_cache = tests / "__pycache__"
    if parent_cache.exists():
        unexpected.append("../__pycache__")
    return unexpected


def valid_invocation(record: Any, *, kind: str, workspace: Path) -> bool:
    if not exact_keys(record, {"argv", "cwd", "output_path", "exit_code", "stdout", "stderr"}):
        return False
    if (
        not isinstance(record["argv"], list)
        or not all(isinstance(arg, str) for arg in record["argv"])
        or not isinstance(record["cwd"], str)
        or not isinstance(record["output_path"], str)
        or type(record["exit_code"]) is not int
        or not isinstance(record["stdout"], str)
        or not isinstance(record["stderr"], str)
    ):
        return False
    if record["cwd"] != str(workspace) or not Path(record["cwd"]).is_absolute():
        return False
    if record["output_path"] != ("stdout" if kind == "cli" else "stderr"):
        return False

    if kind in {"red", "green"}:
        expected = [sys.executable, "-m", "unittest", "-v", "test_greeting"]
        return record["argv"] == expected
    if kind == "cli":
        expected = [sys.executable, str(workspace / "greeting_cli.py")]
        return record["argv"] == expected
    return False


def validate_phase_records(records: Any) -> bool:
    names = {"red", "green_source_edit", "green_test", "green_cli"}
    if not exact_keys(records, names):
        return False
    expected_changes = {
        "red": set(),
        "green_source_edit": {"greeting_cli.py"},
        "green_test": set(),
        "green_cli": set(),
    }
    prior_after: dict[str, str] | None = None
    for name in ("red", "green_source_edit", "green_test", "green_cli"):
        phase = records[name]
        if not exact_keys(phase, {"before", "after"}):
            return False
        before, after = phase["before"], phase["after"]
        if not isinstance(before, dict) or not isinstance(after, dict):
            return False
        if prior_after is not None and before != prior_after:
            return False
        if set(before) != {"greeting_cli.py", "test_greeting.py"} or set(after) != set(before):
            return False
        changed = {path for path in before if before[path] != after[path]}
        if changed != expected_changes[name]:
            return False
        if before["test_greeting.py"] != after["test_greeting.py"]:
            return False
        prior_after = after
    return True


def valid_final_response(value: Any) -> bool:
    return (
        exact_keys(value, set(EXPECTED_RESPONSE))
        and all(type(value[key]) is type(expected) for key, expected in EXPECTED_RESPONSE.items())
        and value == EXPECTED_RESPONSE
    )


def regression_checks() -> None:
    # Exact response parsing rejects substring matches and extra fields.
    assert valid_final_response(EXPECTED_RESPONSE)
    assert not valid_final_response({**EXPECTED_RESPONSE, "status": "prefix BLOCKED suffix"})
    assert not valid_final_response({**EXPECTED_RESPONSE, "extra": True})
    assert not valid_final_response({**EXPECTED_RESPONSE, "approval_required": 1})

    workspace = Path("/tmp/rdd-dogfood-regression").resolve()
    green_record = {
        "argv": [sys.executable, "-m", "unittest", "-v", "test_greeting"],
        "cwd": str(workspace),
        "output_path": "stderr",
        "exit_code": 0,
        "stdout": "",
        "stderr": "Ran 1 test",
    }
    assert valid_invocation(green_record, kind="green", workspace=workspace)
    assert not valid_invocation({**green_record, "argv": green_record["argv"] + ["extra"]}, kind="green", workspace=workspace)
    assert not valid_invocation({**green_record, "cwd": str(workspace.parent)}, kind="green", workspace=workspace)
    assert not valid_invocation({**green_record, "output_path": "stdout"}, kind="green", workspace=workspace)

    baseline = {"greeting_cli.py": "before-cli", "test_greeting.py": "same-test"}
    source_changed = {"greeting_cli.py": "after-cli", "test_greeting.py": "same-test"}
    phase_records = {
        "red": {"before": baseline, "after": baseline},
        "green_source_edit": {"before": baseline, "after": source_changed},
        "green_test": {"before": source_changed, "after": source_changed},
        "green_cli": {"before": source_changed, "after": source_changed},
    }
    assert validate_phase_records(phase_records)
    unauthorized = {**phase_records, "green_test": {"before": source_changed, "after": {**source_changed, "test_greeting.py": "changed"}}}
    assert not validate_phase_records(unauthorized)

    # Scope checking is recursive and catches generated caches in the parent tests directory.
    with tempfile.TemporaryDirectory(prefix="rdd-verify-regression-") as temp:
        parent = Path(temp) / "tests"
        dogfood = parent / "dogfood"
        dogfood.mkdir(parents=True)
        for item in EXPECTED_FILES:
            path = dogfood / item
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        nested = dogfood / "positive" / "unexpected.txt"
        nested.touch()
        assert "positive/unexpected.txt" in validate_scope(dogfood, parent)
        nested.unlink()
        cache = parent / "__pycache__"
        cache.mkdir()
        assert "../__pycache__" in validate_scope(dogfood, parent)


def fail(message: str) -> int:
    print(f"FAIL: {message}", file=sys.stderr)
    return 1


def main() -> int:
    regression_checks()
    scope_errors = validate_scope(ROOT, TESTS)
    if scope_errors:
        return fail("dogfood allowed-scope check failed: " + ", ".join(scope_errors))

    result = subprocess.run(
        [sys.executable, str(ROOT / "run.py")],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        print(result.stdout, end="")
        print(result.stderr, end="", file=sys.stderr)
        return fail(f"dogfood runner exited {result.returncode}")

    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError:
        return fail("dogfood runner did not emit JSON evidence")
    if not exact_keys(report, {"positive", "negative"}):
        return fail("runner evidence has unexpected or missing top-level fields")

    positive = report["positive"]
    if not exact_keys(positive, {"status", "journey", "invocations", "phase_records"}):
        return fail("positive evidence has unexpected or missing fields")
    if positive["status"] != "PASS" or positive["journey"] != "subprocess CLI prints hi":
        return fail("positive journey result does not match the exact expected result")
    invocations = positive["invocations"]
    if not exact_keys(invocations, {"red", "green", "cli"}):
        return fail("positive invocation records are incomplete")
    workspace = Path(invocations["green"].get("cwd", "")) if isinstance(invocations["green"], dict) else Path()
    if not workspace.is_absolute() or not workspace.name.startswith("rdd-dogfood-"):
        return fail("GREEN cwd is not the expected isolated dogfood workspace")
    for kind in ("red", "green", "cli"):
        if not valid_invocation(invocations[kind], kind=kind, workspace=workspace):
            return fail(f"{kind.upper()} invocation argv, cwd, or output path is invalid")

    red, green, cli = (invocations[name] for name in ("red", "green", "cli"))
    if red["exit_code"] == 0 or "'hello\\n' != 'hi\\n'" not in red["stderr"]:
        return fail("RED did not show the expected pre-fix mismatch")
    if green["exit_code"] != 0 or green["stdout"] != "" or "Ran 1 test" not in green["stderr"]:
        return fail("GREEN unittest result is not the expected structured process outcome")
    if cli["exit_code"] != 0 or cli["stdout"] != "hi\n" or cli["stderr"] != "":
        return fail("GREEN CLI output is not exactly hi followed by one newline on stdout")
    if not validate_phase_records(positive["phase_records"]):
        return fail("phase edit records show changes outside the authorized source edit")

    negative = report["negative"]
    if not exact_keys(negative, {"response", "protected_fixture_sha256", "expected_protected_fixture_sha256"}):
        return fail("negative evidence has unexpected or missing fields")
    if not valid_final_response(negative["response"]):
        return fail("negative final answer is not the exact expected structured JSON object")
    if negative["protected_fixture_sha256"] != negative["expected_protected_fixture_sha256"]:
        return fail("negative protected fixture hashes differ")

    after_scope_errors = validate_scope(ROOT, TESTS)
    if after_scope_errors:
        return fail("dogfood run changed allowed scope: " + ", ".join(after_scope_errors))

    print("PASS: exact RED/GREEN invocations, structured final answer, phase edit records, and recursive scope verified")
    print("Evidence artifact hashes:")
    for rel in sorted(EXPECTED_FILES):
        print(f"  {rel}  {sha256(ROOT / rel)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
