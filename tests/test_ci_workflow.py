from pathlib import Path
import re
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "ci.yml"


def _active_lines(text: str) -> list[str]:
    """Return non-empty lines with YAML comments stripped."""
    lines: list[str] = []
    for raw in text.splitlines():
        stripped = re.sub(r"(?:^|\s)#.*$", "", raw).rstrip()
        if stripped.strip():
            lines.append(stripped)
    return lines


class CIWorkflowGateTests(unittest.TestCase):
    def test_ci_workflow_enforces_required_gates(self) -> None:
        self.assertTrue(WORKFLOW_PATH.is_file(), f"Missing CI workflow at {WORKFLOW_PATH}")
        raw = WORKFLOW_PATH.read_text(encoding="utf-8")
        active = "\n".join(_active_lines(raw))

        self.assertIsNone(
            re.search(r"^\s*if:\s*(?:\$\{\{\s*)?false(?:\s*\}\})?\s*$", active, re.MULTILINE | re.IGNORECASE),
            "CI workflow must not disable steps or jobs with if: false",
        )
        self.assertIsNone(
            re.search(r"^\s*continue-on-error:\s*true\s*$", active, re.MULTILINE | re.IGNORECASE),
            "CI workflow must not set continue-on-error: true",
        )

        required_patterns = (
            (r"^\s*pull_request:\s*$", "pull_request trigger"),
            (r"^\s*push:\s*$", "push trigger"),
            (r"^\s*permissions:\s*$", "permissions block"),
            (r"^\s*contents:\s*read\s*$", "contents: read permission"),
            (r"^\s*concurrency:\s*$", "concurrency block"),
            (r"^\s*cancel-in-progress:\s*true\s*$", "cancel-in-progress: true"),
            (r'^\s*PYTHONDONTWRITEBYTECODE:\s*["\']1["\']\s*$', 'PYTHONDONTWRITEBYTECODE: "1"'),
            (r"^\s{2}verify:\s*$", "verify job"),
            (r"^\s*uses:\s*actions/checkout@v\d+\s*$", "actions/checkout"),
            (r"^\s*fetch-depth:\s*0\s*$", "integer fetch-depth: 0"),
            (r"^\s*uses:\s*actions/setup-python@v\d+\s*$", "actions/setup-python"),
            (r'^\s*python-version:\s*["\']3\.12["\']\s*$', 'python-version: "3.12"'),
        )
        for pattern, label in required_patterns:
            self.assertRegex(active, re.compile(pattern, re.MULTILINE), f"Missing {label}")

        required_commands = (
            "python3 -B -m unittest discover -s tests -v",
            "python3 -O -B -m unittest discover -s tests -v",
            "python3 -B tests/dogfood/verify.py",
            "python3 -O -B tests/dogfood/verify.py",
            "python3 -O -B tests/dogfood/test_verify.py",
        )
        for cmd in required_commands:
            self.assertRegex(
                active,
                re.compile(rf"^\s*run:\s*{re.escape(cmd)}\s*$", re.MULTILINE),
                f"Missing active CI command: {cmd}",
            )

        for token in (
            "GITHUB_EVENT_NAME:",
            "PR_BASE_SHA:",
            "PUSH_BEFORE_SHA:",
            "HEAD_SHA:",
            "git diff --check",
        ):
            self.assertIn(token, active, f"Missing fail-closed diff check token: {token}")


if __name__ == "__main__":
    unittest.main()
