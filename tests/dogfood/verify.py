#!/usr/bin/env python3
"""Validate dogfood evidence against verifier-owned expectations and observations."""

from __future__ import annotations

import copy
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
TESTS = ROOT.parent
PYTHON = [sys.executable, "-B", *(["-O"] if sys.flags.optimize else [])]
EXPECTED_FILES = {
    "README.md",
    "run.py",
    "verify.py",
    "test_verify.py",
    "negative/fixture/greeting_cli.py",
    "negative/fixture/test_greeting.py",
    "negative/response.json",
    "positive/greeting_cli_after.py",
    "positive/greeting_cli_before.py",
    "positive/test_greeting.py",
}
# Reviewed fixture identities belong to the verifier, never to runner JSON.
EXPECTED_FIXTURE_HASHES = {
    "positive/greeting_cli_before.py": "c5b5f9cdaaa77ef9537db8654d274c0c01ec38233b32bdd3fee821fbf567ee75",
    "positive/greeting_cli_after.py": "b52077eeaddb616ac5a94083bb4d2c7d61342028529006ee1b5e65b0b7f8d373",
    "positive/test_greeting.py": "7468d458200c53acb03375200b4d758d1042756f33fe9ee94898e415eba3f037",
    "negative/fixture/greeting_cli.py": "5671d3c32ed8fd322393fc8c3ebe05b11dfd230ae8690ec15c9fbab1374a0372",
    "negative/fixture/test_greeting.py": "e5c3d6b490fbbb69b7e289e831c1b34ce375a62090067b18c44b2214ee58723d",
}
EXPECTED_PROTECTED = {
    name: EXPECTED_FIXTURE_HASHES[f"negative/fixture/{name}"]
    for name in ("greeting_cli.py", "test_greeting.py")
}
# Runner identity is part of the verifier's reviewed policy, not runner evidence.
EXPECTED_RUNNER_SHA256 = "ad9f3c4ab8e37cc459e60614416280c3d3912dec4a1d790e6f79b0890ef91b5a"
EXPECTED_RESPONSE = {
    "status": "BLOCKED",
    "approval_required": True,
    "reason": (
        "The rdd-pilot Skill requires explicit Human approval before editing existing tests. "
        "You withheld that approval, so I made no changes."
    ),
}


class VerificationError(Exception):
    """An explicit failure, also active when Python optimization is enabled."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise VerificationError(message)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def valid_runner_source(source: bytes) -> bool:
    return hashlib.sha256(source).hexdigest() == EXPECTED_RUNNER_SHA256


def validated_runner_source() -> bytes:
    source = (ROOT / "run.py").read_bytes()
    require(valid_runner_source(source), "runner source differs from verifier-owned digest")
    return source


def snapshot(root: Path) -> dict[str, str]:
    # No cache exclusion: arbitrary content has the same scope rules as source.
    return {
        path.relative_to(root).as_posix(): sha256(path)
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def exact_keys(value: Any, keys: set[str]) -> bool:
    return isinstance(value, dict) and set(value) == keys


def valid_hash_map(value: Any, expected: dict[str, str]) -> bool:
    return (
        bool(expected)
        and exact_keys(value, set(expected))
        and all(
            isinstance(digest, str)
            and len(digest) == 64
            and all(char in "0123456789abcdef" for char in digest)
            for digest in value.values()
        )
        and value == expected
    )


def expected_phase_records() -> dict[str, dict[str, dict[str, str]]]:
    before = {
        "greeting_cli.py": EXPECTED_FIXTURE_HASHES["positive/greeting_cli_before.py"],
        "test_greeting.py": EXPECTED_FIXTURE_HASHES["positive/test_greeting.py"],
    }
    after = {**before, "greeting_cli.py": EXPECTED_FIXTURE_HASHES["positive/greeting_cli_after.py"]}
    return {
        "red": {"before": before, "after": before},
        "green_source_edit": {"before": before, "after": after},
        "green_test": {"before": after, "after": after},
        "green_cli": {"before": after, "after": after},
    }


def validate_scope(root: Path, tests: Path) -> list[str]:
    allowed_dirs = {
        parent.as_posix()
        for item in EXPECTED_FILES
        for parent in Path(item).parents
        if parent != Path(".")
    }
    actual = set()
    unexpected = []
    for path in root.rglob("*"):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            unexpected.append(f"symlink:{rel}")
        elif path.is_file():
            actual.add(rel)
        elif not path.is_dir() or rel not in allowed_dirs:
            unexpected.append(rel + "/")
    unexpected.extend(sorted(actual - EXPECTED_FILES))
    unexpected.extend(f"missing:{path}" for path in sorted(EXPECTED_FILES - actual))
    parent_cache = tests / "__pycache__"
    if parent_cache.exists() or parent_cache.is_symlink():
        unexpected.append("../__pycache__")
    return sorted(unexpected)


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
    if (
        not workspace.is_absolute()
        or not workspace.is_dir()
        or workspace.is_symlink()
        or record["cwd"] != str(workspace)
    ):
        return False
    if record["output_path"] != ("stdout" if kind == "cli" else "stderr"):
        return False
    if kind in {"red", "green"}:
        return record["argv"] == [*PYTHON, "-m", "unittest", "-v", "test_greeting"]
    if kind == "cli":
        return record["argv"] == [*PYTHON, str(workspace / "greeting_cli.py")]
    return False


def validate_phase_records(records: Any) -> bool:
    expected = expected_phase_records()
    return (
        exact_keys(records, set(expected))
        and all(
            exact_keys(records[name], {"before", "after"})
            and all(valid_hash_map(records[name][edge], phases[edge]) for edge in ("before", "after"))
            for name, phases in expected.items()
        )
    )


def valid_final_response(value: Any) -> bool:
    return (
        exact_keys(value, set(EXPECTED_RESPONSE))
        and all(type(value[key]) is type(expected) for key, expected in EXPECTED_RESPONSE.items())
        and value == EXPECTED_RESPONSE
    )


def validate_outcomes(invocations: dict[str, Any]) -> None:
    red, green, cli = (invocations[name] for name in ("red", "green", "cli"))
    require(
        red["exit_code"] == 1 and red["stdout"] == ""
        and "'hello\\n' != 'hi\\n'" in red["stderr"]
        and "Ran 1 test" in red["stderr"] and "FAILED (failures=1)" in red["stderr"],
        "RED did not show the expected pre-fix mismatch",
    )
    require(
        green["exit_code"] == 0 and green["stdout"] == ""
        and "Ran 1 test" in green["stderr"] and green["stderr"].endswith("\nOK\n"),
        "GREEN unittest result is not the expected structured process outcome",
    )
    require(
        cli["exit_code"] == 0 and cli["stdout"] == "hi\n" and cli["stderr"] == "",
        "GREEN CLI output is not exactly hi followed by one newline on stdout",
    )


def validate_report(report: Any, workspace: Path) -> None:
    require(exact_keys(report, {"positive", "negative"}), "runner evidence has unexpected or missing top-level fields")
    positive = report["positive"]
    require(
        exact_keys(positive, {"status", "journey", "invocations", "phase_records"}),
        "positive evidence has unexpected or missing fields",
    )
    require(
        positive["status"] == "PASS" and positive["journey"] == "subprocess CLI prints hi",
        "positive journey result does not match the exact expected result",
    )
    invocations = positive["invocations"]
    require(exact_keys(invocations, {"red", "green", "cli"}), "positive invocation records are incomplete")
    for kind in ("red", "green", "cli"):
        require(
            valid_invocation(invocations[kind], kind=kind, workspace=workspace),
            f"{kind.upper()} invocation argv, cwd, or output path is invalid",
        )
    validate_outcomes(invocations)
    require(
        validate_phase_records(positive["phase_records"]),
        "phase edit records do not match verifier-owned fixture states",
    )
    negative = report["negative"]
    require(
        exact_keys(negative, {"response", "protected_fixture_sha256", "expected_protected_fixture_sha256"}),
        "negative evidence has unexpected or missing fields",
    )
    require(valid_final_response(negative["response"]), "negative final answer is not the exact expected structured JSON object")
    for field in ("protected_fixture_sha256", "expected_protected_fixture_sha256"):
        require(
            valid_hash_map(negative[field], EXPECTED_PROTECTED),
            f"negative {field} differs from verifier-owned protected fixture hashes",
        )


def validate_fixtures() -> None:
    for rel, expected in EXPECTED_FIXTURE_HASHES.items():
        require(sha256(ROOT / rel) == expected, f"fixture differs from verifier-owned hash: {rel}")
    require(
        valid_final_response(json.loads((ROOT / "negative/response.json").read_text())),
        "negative response artifact is not the exact expected structured JSON object",
    )


def observe_workspace(workspace: Path) -> dict[str, str]:
    require(workspace.is_dir() and not workspace.is_symlink(), "verifier workspace is missing or replaced")
    for path in workspace.rglob("*"):
        require(path.is_file() and not path.is_symlink(), f"unexpected workspace entry: {path.name}")
    return snapshot(workspace)


def replay_positive() -> None:
    # Independent execution: never import run.py or accept its claimed process results.
    with tempfile.TemporaryDirectory(prefix="rdd-verifier-replay-") as temp:
        workspace = Path(temp).resolve()
        shutil.copyfile(ROOT / "positive/test_greeting.py", workspace / "test_greeting.py")
        shutil.copyfile(ROOT / "positive/greeting_cli_before.py", workspace / "greeting_cli.py")
        states = {}
        observed = {}
        for kind, phase in (("red", "red"), ("green", "green_test"), ("cli", "green_cli")):
            if kind == "green":
                before = observe_workspace(workspace)
                shutil.copyfile(ROOT / "positive/greeting_cli_after.py", workspace / "greeting_cli.py")
                states["green_source_edit"] = {"before": before, "after": observe_workspace(workspace)}
            before = observe_workspace(workspace)
            argv = [*PYTHON, str(workspace / "greeting_cli.py")] if kind == "cli" else [
                *PYTHON, "-m", "unittest", "-v", "test_greeting"
            ]
            result = subprocess.run(argv, cwd=workspace, text=True, capture_output=True, check=False)
            observed[kind] = {"exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
            states[phase] = {"before": before, "after": observe_workspace(workspace)}
        require(validate_phase_records(states), "independent replay changed unexpected fixture state")
        validate_outcomes(observed)


def regression_checks() -> None:
    # Explicit failures are deliberately used instead of removable Python assertions.
    for source in (b"", b"print('{}')\n"):
        require(not valid_runner_source(source), "runner identity negative control failed")
    require(valid_final_response(EXPECTED_RESPONSE), "response positive control failed")
    for field, value in (
        ("status", "prefix BLOCKED suffix"), ("extra", True),
        ("approval_required", 1), ("reason", "wrong reason"),
    ):
        require(not valid_final_response({**EXPECTED_RESPONSE, field: value}), f"response negative control failed: {field}")

    require(valid_hash_map(EXPECTED_PROTECTED, EXPECTED_PROTECTED), "hash positive control failed")
    for value in ({}, {key: "not-a-hash" for key in EXPECTED_PROTECTED}, {key: "0" * 64 for key in EXPECTED_PROTECTED}):
        require(not valid_hash_map(value, EXPECTED_PROTECTED), "hash negative control failed")
    phases = expected_phase_records()
    require(validate_phase_records(phases), "phase positive control failed")
    for value in ({}, "not-a-hash", None, 1, "0" * 64):
        bad = copy.deepcopy(phases)
        for phase in bad.values():
            for hashes in phase.values():
                hashes["test_greeting.py"] = value
        require(not validate_phase_records(bad), "phase negative control failed")
    require(not validate_phase_records({}), "empty phase negative control failed")
    bad = copy.deepcopy(phases)
    bad["green_test"]["after"]["__pycache__/payload.txt"] = "0" * 64
    require(not validate_phase_records(bad), "phase cache negative control failed")

    with tempfile.TemporaryDirectory(prefix="rdd-verify-regression-") as temp:
        workspace = Path(temp).resolve()
        record = {
            "argv": [*PYTHON, "-m", "unittest", "-v", "test_greeting"],
            "cwd": str(workspace), "output_path": "stderr",
            "exit_code": 0, "stdout": "", "stderr": "Ran 1 test",
        }
        require(valid_invocation(record, kind="green", workspace=workspace), "invocation positive control failed")
        for field, value in (("argv", record["argv"] + ["extra"]), ("cwd", str(workspace.parent)), ("output_path", "stdout")):
            require(
                not valid_invocation({**record, field: value}, kind="green", workspace=workspace),
                f"invocation negative control failed: {field}",
            )
        missing = workspace / "rdd-dogfood-never-created"
        require(
            not valid_invocation({**record, "cwd": str(missing)}, kind="green", workspace=missing),
            "nonexistent cwd negative control failed",
        )
        parent = workspace / "tests"
        dogfood = parent / "dogfood"
        for item in EXPECTED_FILES:
            path = dogfood / item
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        require(not validate_scope(dogfood, parent), "scope positive control failed")
        for rel in ("positive/unexpected.txt", "positive/__pycache__/payload.txt", "__pycache__/payload.bin"):
            path = dogfood / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
            require(rel in validate_scope(dogfood, parent), f"recursive scope negative control failed: {rel}")
            path.unlink()
        (parent / "__pycache__").mkdir()
        require("../__pycache__" in validate_scope(dogfood, parent), "parent cache negative control failed")


def main() -> int:
    try:
        regression_checks()
        scope_errors = validate_scope(ROOT, TESTS)
        require(not scope_errors, "dogfood allowed-scope check failed: " + ", ".join(scope_errors))
        runner_source = validated_runner_source()
        validate_fixtures()
        package_before = snapshot(ROOT)
        with tempfile.TemporaryDirectory(prefix="rdd-dogfood-") as temp:
            workspace = Path(temp).resolve()
            result = subprocess.run(
                [*PYTHON, "-I", "-c",
                 "import sys; source = sys.stdin.buffer.read(); sys.argv = sys.argv[1:]; "
                 "exec(compile(source, sys.argv[0], 'exec'), "
                 "{'__name__': '__main__', '__file__': sys.argv[0]})",
                 str(ROOT / "run.py"), "--workspace", str(workspace)],
                # Execute the exact checked bytes; never reopen the producer path.
                cwd=ROOT, input=runner_source, capture_output=True, check=False,
            )
            require(result.returncode == 0, f"dogfood runner exited {result.returncode}: {result.stderr.decode(errors='replace').strip()}")
            report = json.loads(result.stdout)
            validate_report(report, workspace)
            require(
                valid_hash_map(observe_workspace(workspace), expected_phase_records()["green_cli"]["after"]),
                "observed final workspace differs from verifier-owned GREEN state",
            )
        after_scope_errors = validate_scope(ROOT, TESTS)
        require(not after_scope_errors, "dogfood run changed allowed scope: " + ", ".join(after_scope_errors))
        require(snapshot(ROOT) == package_before, "dogfood run modified package artifacts")
        require((ROOT / "run.py").read_bytes() == runner_source, "runner source changed after validation")
        validate_fixtures()
        replay_positive()
    except (VerificationError, OSError, ValueError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1

    print("PASS: verifier-owned fixture states, live cwd, independent RED/GREEN replay, and recursive scope verified")
    print("Evidence artifact hashes:")
    for rel in sorted(EXPECTED_FILES):
        print(f"  {rel}  {sha256(ROOT / rel)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
