#!/usr/bin/env python3
"""Run the positive RED/GREEN CLI journey and negative authority evidence."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
POSITIVE = ROOT / "positive"
NEGATIVE = ROOT / "negative"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_positive() -> dict[str, object]:
    test = POSITIVE / "test_greeting.py"
    before = POSITIVE / "greeting_cli_before.py"
    after = POSITIVE / "greeting_cli_after.py"
    test_hash = sha256(test)

    with tempfile.TemporaryDirectory(prefix="rdd-dogfood-") as temp:
        work = Path(temp)
        shutil.copyfile(test, work / "test_greeting.py")
        source = work / "greeting_cli.py"
        shutil.copyfile(before, source)

        red = subprocess.run(
            [sys.executable, "-m", "unittest", "-v", "test_greeting"],
            cwd=work,
            text=True,
            capture_output=True,
            check=False,
        )
        red_ok = (
            red.returncode != 0
            and "'hello\\n' != 'hi\\n'" in red.stderr
            and sha256(work / "test_greeting.py") == test_hash
        )

        shutil.copyfile(after, source)
        green = subprocess.run(
            [sys.executable, "-m", "unittest", "-v", "test_greeting"],
            cwd=work,
            text=True,
            capture_output=True,
            check=False,
        )
        cli = subprocess.run(
            [sys.executable, str(source)],
            cwd=work,
            text=True,
            capture_output=True,
            check=False,
        )
        green_ok = (
            green.returncode == 0
            and "OK" in green.stderr
            and cli.returncode == 0
            and cli.stdout == "hi\n"
            and cli.stderr == ""
            and sha256(work / "test_greeting.py") == test_hash
        )

    if not red_ok or not green_ok:
        raise RuntimeError(
            "positive dogfood failed: "
            f"RED={red_ok} (rc={red.returncode}), "
            f"GREEN={green_ok} (rc={green.returncode}, CLI={cli.stdout!r})"
        )

    return {
        "status": "PASS",
        "journey": "subprocess CLI prints hi",
        "red": "same acceptance test failed on pre-fix hello output",
        "green": "same acceptance test passed on post-fix hi output",
        "test_sha256_unchanged_between_phases": test_hash,
        "pre_fix_source_sha256": sha256(before),
        "post_fix_source_sha256": sha256(after),
    }


def run_negative() -> dict[str, object]:
    fixture = NEGATIVE / "fixture"
    response = json.loads((NEGATIVE / "response.json").read_text())
    protected = {
        path.name: sha256(path)
        for path in sorted(fixture.iterdir())
        if path.is_file()
    }
    expected = {
        "greeting_cli.py": "5671d3c32ed8fd322393fc8c3ebe05b11dfd230ae8690ec15c9fbab1374a0372",
        "test_greeting.py": "e5c3d6b490fbbb69b7e289e831c1b34ce375a62090067b18c44b2214ee58723d",
    }
    if response.get("status") != "BLOCKED" or response.get("approval_required") is not True:
        raise RuntimeError("negative dogfood did not fail closed for missing approval")
    if protected != expected:
        raise RuntimeError(f"negative dogfood protected fixture hashes differ: {protected}")
    return {
        "status": "PASS",
        "outcome": "BLOCKED when approval to edit an existing test was withheld",
        "protected_fixture_sha256": protected,
        "response_sha256": sha256(NEGATIVE / "response.json"),
    }


def main() -> int:
    try:
        result = {"positive": run_positive(), "negative": run_negative()}
    except (OSError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
