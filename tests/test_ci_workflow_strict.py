"""Strict stdlib-only YAML-subset contract tests for .github/workflows/ci.yml."""

from __future__ import annotations

from pathlib import Path
import re
import unittest


REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "ci.yml"

REQUIRED_ACTIVE_COMMANDS = [
    "python3 -B -m unittest tests/test_skill_contract.py -v",
    "python3 -B -m unittest tests/test_coordination_contract.py -v",
    "python3 -B -m unittest discover -s tests/dogfood -v",
    "python3 -B tests/dogfood/verify.py",
    "python3 -O -B tests/dogfood/verify.py",
    "python3 -O -B tests/dogfood/test_verify.py",
    "python3 -B -m unittest tests/test_ci_workflow.py -v",
    "python3 -B -m unittest tests/test_ci_workflow_strict.py -v",
    "python3 -O -B -m unittest tests/test_ci_workflow_strict.py -v",
]

ZERO_SHA = "0" * 40


class YamlSyntaxError(ValueError):
    """Raised when the workflow violates the strict YAML subset grammar."""


class WorkflowContractError(AssertionError):
    """Raised when parsed workflow structure violates CI hardening rules."""


def _strip_yaml_comment(line: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if in_double and ch == "\\":
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or line[idx - 1].isspace():
                return line[:idx].rstrip()
    if in_single or in_double:
        raise YamlSyntaxError(f"Unterminated quoted string: {line!r}")
    return line.rstrip()


def _split_mapping_entry(text: str, lineno: int) -> tuple[str, str]:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if in_double and ch == "\\":
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == ":" and not in_single and not in_double:
            next_ch = text[idx + 1] if idx + 1 < len(text) else ""
            if next_ch == "" or next_ch.isspace():
                return text[:idx].strip(), text[idx + 1 :].strip()
    raise YamlSyntaxError(f"Line {lineno}: expected 'key: value' mapping entry, got {text!r}")


def _has_mapping_colon(text: str) -> bool:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if in_double and ch == "\\":
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == ":" and not in_single and not in_double:
            next_ch = text[idx + 1] if idx + 1 < len(text) else ""
            if next_ch == "" or next_ch.isspace():
                return True
    return False


def _parse_scalar(raw: str, lineno: int) -> object:
    if raw == "":
        return None
    if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"':
        inner = raw[1:-1]
        return bytes(inner, "utf-8").decode("unicode_escape")
    if len(raw) >= 2 and raw[0] == "'" and raw[-1] == "'":
        return raw[1:-1].replace("''", "'")
    if raw[0] in ('"', "'"):
        raise YamlSyntaxError(f"Line {lineno}: unterminated quote in {raw!r}")
    if raw == "true":
        return True
    if raw == "false":
        return False
    if re.fullmatch(r"-?[0-9]+", raw):
        return int(raw)
    return raw


def _unquote_key(raw: str, lineno: int) -> str:
    val = _parse_scalar(raw, lineno)
    if not isinstance(val, str) or val == "":
        raise YamlSyntaxError(f"Line {lineno}: invalid mapping key {raw!r}")
    return val


class _StrictYamlParser:
    def __init__(self, text: str) -> None:
        self.lines = text.replace("\r\n", "\n").split("\n")
        self.pos = 0

    def _peek_meaningful(self) -> tuple[int, int, str] | None:
        idx = self.pos
        while idx < len(self.lines):
            raw = self.lines[idx]
            leading = len(raw) - len(raw.lstrip(" \t"))
            if "\t" in raw[:leading]:
                raise YamlSyntaxError(f"Line {idx + 1}: tab indentation is forbidden")
            cleaned = _strip_yaml_comment(raw)
            if cleaned.strip() == "":
                idx += 1
                continue
            indent = len(cleaned) - len(cleaned.lstrip(" "))
            return idx, indent, cleaned[indent:]
        return None

    def _consume_block_scalar(self, parent_indent: int, style: str) -> str:
        collected: list[str] = []
        block_indent: int | None = None
        while self.pos < len(self.lines):
            raw = self.lines[self.pos]
            if raw.strip() == "":
                collected.append("")
                self.pos += 1
                continue
            leading = len(raw) - len(raw.lstrip(" \t"))
            if "\t" in raw[:leading]:
                raise YamlSyntaxError(f"Line {self.pos + 1}: tab indentation in block scalar")
            if block_indent is None:
                if leading <= parent_indent:
                    break
                block_indent = leading
            elif leading < block_indent:
                break
            collected.append(raw[block_indent:])
            self.pos += 1
        while collected and collected[-1] == "":
            collected.pop()
        joined = "\n".join(collected)
        if style == "|" and joined:
            joined += "\n"
        return joined

    def parse(self) -> object:
        peek = self._peek_meaningful()
        if peek is None:
            raise YamlSyntaxError("Empty YAML document")
        _, indent, _ = peek
        if indent != 0:
            raise YamlSyntaxError(f"Top-level content must start at column 0, got indent {indent}")
        node = self._parse_node(0)
        trailing = self._peek_meaningful()
        if trailing is not None:
            idx, bad_indent, content = trailing
            raise YamlSyntaxError(
                f"Line {idx + 1}: unexpected trailing content at indent {bad_indent}: {content!r}"
            )
        return node

    def _parse_node(self, expected_indent: int) -> object:
        peek = self._peek_meaningful()
        if peek is None:
            return None
        _, indent, content = peek
        if indent != expected_indent:
            raise YamlSyntaxError(
                f"Line {peek[0] + 1}: expected indent {expected_indent}, got {indent}"
            )
        if content == "-" or content.startswith("- "):
            return self._parse_sequence(expected_indent)
        return self._parse_mapping(expected_indent)

    def _parse_mapping(
        self, expected_indent: int, initial: dict[str, object] | None = None
    ) -> dict[str, object]:
        mapping: dict[str, object] = {} if initial is None else initial
        while True:
            peek = self._peek_meaningful()
            if peek is None:
                break
            idx, indent, content = peek
            if indent < expected_indent:
                break
            if indent > expected_indent:
                raise YamlSyntaxError(
                    f"Line {idx + 1}: unexpected indent {indent} (expected {expected_indent})"
                )
            if content == "-" or content.startswith("- "):
                break
            self.pos = idx + 1
            raw_key, rest = _split_mapping_entry(content, idx + 1)
            key = _unquote_key(raw_key, idx + 1)
            if key in mapping:
                raise YamlSyntaxError(f"Line {idx + 1}: duplicate key {key!r}")
            mapping[key] = self._parse_value(rest, expected_indent, idx + 1)
        return mapping

    def _parse_value(self, rest: str, parent_indent: int, lineno: int) -> object:
        if rest in ("|", "|-"):
            return self._consume_block_scalar(parent_indent, rest)
        if rest == "":
            nxt = self._peek_meaningful()
            if nxt is None or nxt[1] <= parent_indent:
                return None
            return self._parse_node(nxt[1])
        return _parse_scalar(rest, lineno)

    def _parse_sequence(self, expected_indent: int) -> list[object]:
        items: list[object] = []
        while True:
            peek = self._peek_meaningful()
            if peek is None:
                break
            idx, indent, content = peek
            if indent < expected_indent:
                break
            if indent > expected_indent:
                raise YamlSyntaxError(
                    f"Line {idx + 1}: unexpected sequence indent {indent} (expected {expected_indent})"
                )
            if not (content == "-" or content.startswith("- ")):
                break
            self.pos = idx + 1
            after_dash_raw = content[1:]
            if after_dash_raw.strip() == "":
                nxt = self._peek_meaningful()
                if nxt is None or nxt[1] <= expected_indent:
                    items.append(None)
                else:
                    items.append(self._parse_node(nxt[1]))
                continue
            leading_after_dash = len(after_dash_raw) - len(after_dash_raw.lstrip(" "))
            item_indent = expected_indent + 1 + leading_after_dash
            item_text = after_dash_raw.lstrip(" ")
            if _has_mapping_colon(item_text):
                raw_key, rest = _split_mapping_entry(item_text, idx + 1)
                key = _unquote_key(raw_key, idx + 1)
                first_map: dict[str, object] = {
                    key: self._parse_value(rest, expected_indent, idx + 1)
                }
                items.append(self._parse_mapping(item_indent, initial=first_map))
            else:
                items.append(_parse_scalar(item_text, idx + 1))
        return items


def parse_strict_yaml(text: str) -> dict[str, object]:
    doc = _StrictYamlParser(text).parse()
    if not isinstance(doc, dict):
        raise YamlSyntaxError("Workflow root must be a YAML mapping")
    return doc


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise WorkflowContractError(message)


def validate_ci_workflow(text: str) -> dict[str, object]:
    doc = parse_strict_yaml(text)

    on_cfg = doc.get("on")
    _require(isinstance(on_cfg, dict), "Top-level 'on' must be a mapping")
    _require("pull_request" in on_cfg, "Missing 'on.pull_request' trigger")
    _require("push" in on_cfg, "Missing 'on.push' trigger")

    perms = doc.get("permissions")
    _require(isinstance(perms, dict), "Top-level 'permissions' must be a mapping")
    _require(perms.get("contents") == "read", "permissions.contents must be 'read'")

    conc = doc.get("concurrency")
    _require(isinstance(conc, dict), "Top-level 'concurrency' must be a mapping")
    _require(conc.get("cancel-in-progress") is True, "concurrency.cancel-in-progress must be true")
    _require(
        conc.get("group") == "${{ github.workflow }}-${{ github.ref }}",
        "concurrency.group must be '${{ github.workflow }}-${{ github.ref }}'",
    )

    env = doc.get("env")
    _require(isinstance(env, dict), "Top-level 'env' must be a mapping")
    _require(
        env.get("PYTHONDONTWRITEBYTECODE") == "1",
        "env.PYTHONDONTWRITEBYTECODE must be '1'",
    )

    jobs = doc.get("jobs")
    _require(isinstance(jobs, dict), "Top-level 'jobs' must be a mapping")
    verify = jobs.get("verify")
    _require(isinstance(verify, dict), "Job 'verify' must exist as a mapping")
    _require(verify.get("runs-on") == "ubuntu-latest", "jobs.verify.runs-on must be 'ubuntu-latest'")

    steps = verify.get("steps")
    _require(isinstance(steps, list) and len(steps) > 0, "jobs.verify.steps must be a non-empty list")

    checkout_steps = [
        s for s in steps
        if isinstance(s, dict) and isinstance(s.get("uses"), str)
        and s["uses"].startswith("actions/checkout@")
    ]
    _require(len(checkout_steps) == 1, "Expected exactly one actions/checkout@ step")
    checkout_with = checkout_steps[0].get("with")
    _require(isinstance(checkout_with, dict), "Checkout step must define 'with'")
    _require(checkout_with.get("fetch-depth") == 0, "Checkout step must set with.fetch-depth: 0")

    run_commands: list[str] = []
    for step in steps:
        _require(isinstance(step, dict), "Each step must be a mapping")
        run_val = step.get("run")
        if run_val is not None:
            _require(isinstance(run_val, str), "Step 'run' must be a string")
            _require("${{" not in run_val, f"Direct expression interpolation forbidden in run: {run_val!r}")
            run_commands.append(run_val)

    all_run_text = "\n".join(run_commands)
    for cmd in REQUIRED_ACTIVE_COMMANDS:
        _require(cmd in run_commands, f"Missing active step command: {cmd}")

    diff_steps = [
        s for s in steps
        if isinstance(s, dict) and isinstance(s.get("run"), str) and "git diff --check" in s["run"]
    ]
    _require(len(diff_steps) == 1, "Expected exactly one git diff --check step")
    diff_step = diff_steps[0]
    diff_env = diff_step.get("env")
    _require(isinstance(diff_env, dict), "Diff-check step must pass SHAs via 'env'")
    _require("GITHUB_EVENT_NAME" in diff_env, "Diff-check env must include GITHUB_EVENT_NAME")
    _require(
        diff_env.get("PR_BASE_SHA") == "${{ github.event.pull_request.base.sha }}",
        "Diff-check env.PR_BASE_SHA must come from github.event.pull_request.base.sha",
    )
    _require(
        diff_env.get("PUSH_BEFORE_SHA") == "${{ github.event.before }}",
        "Diff-check env.PUSH_BEFORE_SHA must come from github.event.before",
    )
    _require(
        diff_env.get("HEAD_SHA") == "${{ github.sha }}",
        "Diff-check env.HEAD_SHA must come from github.sha",
    )

    diff_run = diff_step["run"]
    _require("|| true" not in diff_run, "Diff-check step must never mask failures with '|| true'")
    _require("$PR_BASE_SHA..$HEAD_SHA" in diff_run, "Diff-check must check PR_BASE_SHA..HEAD_SHA")
    _require("$PUSH_BEFORE_SHA..$HEAD_SHA" in diff_run, "Diff-check must check PUSH_BEFORE_SHA..HEAD_SHA")
    _require(ZERO_SHA in diff_run, "Diff-check must handle all-zero PUSH_BEFORE_SHA")
    _require("git cat-file -e" in diff_run, "Diff-check must verify PUSH_BEFORE_SHA commit exists")
    _require("git show --check" in diff_run, "Diff-check must check HEAD_SHA on new branch push")
    _require("${{" not in all_run_text, "No step run script may interpolate ${{ ... }} directly")

    return doc


class StrictCIWorkflowContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workflow_text = WORKFLOW_PATH.read_text(encoding="utf-8")

    def test_real_ci_workflow_passes_strict_contract(self) -> None:
        doc = validate_ci_workflow(self.workflow_text)
        self.assertIn("verify", doc["jobs"])

    def test_rejects_commented_out_required_command(self) -> None:
        target = "python3 -B tests/dogfood/verify.py"
        self.assertIn(target, self.workflow_text)
        mutated = self.workflow_text.replace(target, f"# {target}", 1)
        with self.assertRaises(WorkflowContractError):
            validate_ci_workflow(mutated)

    def test_rejects_cancel_in_progress_false(self) -> None:
        target = "cancel-in-progress: true"
        self.assertIn(target, self.workflow_text)
        mutated = self.workflow_text.replace(target, "cancel-in-progress: false", 1)
        with self.assertRaises(WorkflowContractError):
            validate_ci_workflow(mutated)

    def test_rejects_missing_fetch_depth_zero(self) -> None:
        target = "fetch-depth: 0"
        self.assertIn(target, self.workflow_text)
        mutated = self.workflow_text.replace(target, "fetch-depth: 1", 1)
        with self.assertRaises(WorkflowContractError):
            validate_ci_workflow(mutated)

    def test_rejects_missing_optimized_dogfood_command(self) -> None:
        target = "python3 -O -B tests/dogfood/verify.py"
        self.assertIn(target, self.workflow_text)
        mutated = self.workflow_text.replace(target, "python3 -B tests/dogfood/verify.py", 1)
        with self.assertRaises(WorkflowContractError):
            validate_ci_workflow(mutated)

    def test_rejects_wrong_indentation_nesting_and_duplicate_keys(self) -> None:
        bad_indent = self.workflow_text.replace(
            "      - name: Checkout repository\n        uses: actions/checkout@v4",
            "      - name: Checkout repository\n         uses: actions/checkout@v4",
        )
        self.assertNotEqual(bad_indent, self.workflow_text)
        with self.assertRaises(YamlSyntaxError):
            validate_ci_workflow(bad_indent)

        moved_step = self.workflow_text.replace(
            "      - name: Run dogfood verifier (optimized mode)\n        run: python3 -O -B tests/dogfood/verify.py",
            "        with:\n          run: python3 -O -B tests/dogfood/verify.py",
        )
        self.assertNotEqual(moved_step, self.workflow_text)
        with self.assertRaises(WorkflowContractError):
            validate_ci_workflow(moved_step)

        dup_key = self.workflow_text.replace(
            "  contents: read",
            "  contents: read\n  contents: write",
        )
        self.assertNotEqual(dup_key, self.workflow_text)
        with self.assertRaises(YamlSyntaxError):
            validate_ci_workflow(dup_key)

    def test_rejects_direct_expression_interpolation_in_diff_check_run(self) -> None:
        target = 'git diff --check "$PR_BASE_SHA..$HEAD_SHA"'
        self.assertIn(target, self.workflow_text)
        mutated = self.workflow_text.replace(
            target,
            'git diff --check "${{ github.event.pull_request.base.sha }}..$HEAD_SHA"',
            1,
        )
        with self.assertRaises(WorkflowContractError):
            validate_ci_workflow(mutated)


if __name__ == "__main__":
    unittest.main()
