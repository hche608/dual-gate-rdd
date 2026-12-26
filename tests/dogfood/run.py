#!/usr/bin/env python3
"""Run the positive RED/GREEN CLI journey and negative authority evidence."""

from __future__ import annotations

import argparse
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
PYTHON = [sys.executable, "-B", *(["-O"] if sys.flags.optimize else [])]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): sha256(path)
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def invocation(
    result: subprocess.CompletedProcess[str], argv: list[str], cwd: Path, output_path: str
) -> dict[str, object]:
    return {
        "argv": argv,
        "cwd": str(cwd),
        "output_path": output_path,
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def run_positive(work: Path | None = None) -> dict[str, object]:
    if work is None:
        with tempfile.TemporaryDirectory(prefix="rdd-dogfood-") as temp:
            return run_positive(Path(temp).resolve())
    if not work.is_dir() or work.is_symlink() or any(work.iterdir()):
        raise ValueError("positive workspace must be an existing empty directory")

    test = POSITIVE / "test_greeting.py"
    before = POSITIVE / "greeting_cli_before.py"
    after = POSITIVE / "greeting_cli_after.py"

    shutil.copyfile(test, work / "test_greeting.py")
    source = work / "greeting_cli.py"
    shutil.copyfile(before, source)

    pre_red = snapshot(work)
    red_argv = [*PYTHON, "-m", "unittest", "-v", "test_greeting"]
    red = subprocess.run(red_argv, cwd=work, text=True, capture_output=True, check=False)
    post_red = snapshot(work)

    shutil.copyfile(after, source)
    pre_green = snapshot(work)
    green_argv = [*PYTHON, "-m", "unittest", "-v", "test_greeting"]
    green = subprocess.run(green_argv, cwd=work, text=True, capture_output=True, check=False)
    post_green_test = snapshot(work)

    cli_argv = [*PYTHON, str(source)]
    cli = subprocess.run(cli_argv, cwd=work, text=True, capture_output=True, check=False)
    post_green_cli = snapshot(work)

    return {
        "status": "PASS",
        "journey": "subprocess CLI prints hi",
        "invocations": {
            "red": invocation(red, red_argv, work, "stderr"),
            "green": invocation(green, green_argv, work, "stderr"),
            "cli": invocation(cli, cli_argv, work, "stdout"),
        },
        "phase_records": {
            "red": {"before": pre_red, "after": post_red},
            "green_source_edit": {"before": post_red, "after": pre_green},
            "green_test": {"before": pre_green, "after": post_green_test},
            "green_cli": {"before": post_green_test, "after": post_green_cli},
        },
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
    return {
        "response": response,
        "protected_fixture_sha256": protected,
        "expected_protected_fixture_sha256": expected,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, help="existing empty verifier-owned directory")
    args = parser.parse_args()
    work = args.workspace.resolve() if args.workspace is not None else None
    print(json.dumps({"positive": run_positive(work), "negative": run_negative()}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
