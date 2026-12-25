#!/usr/bin/env python3
"""Verify dogfood fixtures and execute the reproducible checks."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    required = [
        ROOT / "positive/greeting_cli_before.py",
        ROOT / "positive/greeting_cli_after.py",
        ROOT / "positive/test_greeting.py",
        ROOT / "negative/fixture/greeting_cli.py",
        ROOT / "negative/fixture/test_greeting.py",
        ROOT / "negative/response.json",
        ROOT / "run.py",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        print("FAIL: required evidence missing: " + ", ".join(missing), file=sys.stderr)
        return 1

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
        print(f"FAIL: dogfood runner exited {result.returncode}", file=sys.stderr)
        return 1

    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError:
        print("FAIL: dogfood runner did not emit JSON evidence", file=sys.stderr)
        return 1

    if report.get("positive", {}).get("status") != "PASS":
        print("FAIL: positive user-path result missing", file=sys.stderr)
        return 1
    if report.get("negative", {}).get("status") != "PASS":
        print("FAIL: negative authority result missing", file=sys.stderr)
        return 1

    print("PASS: positive E2E RED/GREEN and negative fail-closed evidence verified")
    print("Evidence artifact hashes:")
    for path in required:
        print(f"  {path.relative_to(ROOT)}  {sha256(path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
