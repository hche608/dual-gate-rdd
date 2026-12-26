"""Strict stdlib-only YAML-subset contract and behavioral tests for .github/workflows/ci.yml."""

from __future__ import annotations

import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "ci.yml"

REQUIRED_ACTIVE_COMMANDS = [
    "python3 -B -m unittest tests/test_skill_contract.py -v",
    "python3 -B -m unittest tests/test_skill_rules.py -v",
    "python3 -O -B -m unittest tests/test_skill_rules.py -v",
    "python3 -B -m unittest tests/test_coordination_contract.py -v",
    "python3 -B -m unittest tests/test_decision_log.py -v",
    "python3 -O -B -m unittest tests/test_decision_log.py -v",
    "python3 -B -m unittest discover -s tests/dogfood -v",
    "python3 -B tests/dogfood/verify.py",
    "python3 -O -B tests/dogfood/verify.py",
    "python3 -O -B tests/dogfood/test_verify.py",
    "python3 -B -m unittest tests/test_ci_workflow.py -v",
    "python3 -B -m unittest tests/test_ci_workflow_strict.py -v",
    "python3 -O -B -m unittest tests/test_ci_workflow_strict.py -v",
]

ZERO_SHA = "0" * 40

_YAML_SIMPLE_ESCAPES = {
    "0": "\x00",
    "a": "\x07",
    "b": "\x08",
    "t": "\t",
    "\t": "\t",
    "n": "\n",
    "v": "\x0b",
    "f": "\x0c",
    "r": "\r",
    "e": "\x1b",
    " ": " ",
    '"': '"',
    "/": "/",
    "\\": "\\",
    "N": "\x85",
    "_": "\xa0",
    "L": "\u2028",
    "P": "\u2029",
}


class YamlSyntaxError(ValueError):
    """Raised when the workflow violates the strict YAML subset grammar."""


class WorkflowContractError(AssertionError):
    """Raised when parsed workflow structure or behavior violates CI hardening rules."""


def _decode_double_quoted(inner: str, lineno: int) -> str:
    out: list[str] = []
    idx = 0
    length = len(inner)
    while idx < length:
        ch = inner[idx]
        if ch != "\\":
            out.append(ch)
            idx += 1
            continue
        idx += 1
        if idx >= length:
            raise YamlSyntaxError(f"Line {lineno}: trailing backslash in double-quoted string")
        esc = inner[idx]
        idx += 1
        if esc in _YAML_SIMPLE_ESCAPES:
            out.append(_YAML_SIMPLE_ESCAPES[esc])
        elif esc in ("x", "u", "U"):
            width = {"x": 2, "u": 4, "U": 8}[esc]
            hex_digits = inner[idx : idx + width]
            if len(hex_digits) != width or not re.fullmatch(r"[0-9a-fA-F]+", hex_digits):
                raise YamlSyntaxError(
                    f"Line {lineno}: invalid \\{esc} escape in double-quoted string"
                )
            out.append(chr(int(hex_digits, 16)))
            idx += width
        else:
            raise YamlSyntaxError(f"Line {lineno}: unsupported escape '\\{esc}' in double-quoted string")
    return "".join(out)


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
        return _decode_double_quoted(raw[1:-1], lineno)
    if len(raw) >= 2 and raw[0] == "'" and raw[-1] == "'":
        return raw[1:-1].replace("''", "'")
    if raw[0] in ('"', "'"):
        raise YamlSyntaxError(f"Line {lineno}: unterminated quote in {raw!r}")
    if raw[0] in ("{", "[", "&", "*", "!", "%", "@", "`"):
        raise YamlSyntaxError(f"Line {lineno}: unsupported YAML construct in scalar {raw!r}")
    if raw in ("---", "..."):
        raise YamlSyntaxError(f"Line {lineno}: unsupported document marker {raw!r}")
    if raw == "true":
        return True
    if raw == "false":
        return False
    if re.fullmatch(r"-?[0-9]+", raw):
        return int(raw)
    if re.fullmatch(r"-?[0-9]+\.[0-9]+", raw):
        return float(raw)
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
        _, indent, content = peek
        if indent != 0:
            raise YamlSyntaxError(f"Top-level content must start at column 0, got indent {indent}")
        if content in ("---", "..."):
            raise YamlSyntaxError(f"Unsupported YAML document marker {content!r}")
        node = self._parse_node(0)
        trailing = self._peek_meaningful()
        if trailing is not None:
            idx, bad_indent, bad_content = trailing
            raise YamlSyntaxError(
                f"Line {idx + 1}: unexpected trailing content at indent {bad_indent}: {bad_content!r}"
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


def _check_unconditional_execution(obj: dict[str, object], label: str) -> None:
    _require("if" not in obj, f"{label} must not define conditional 'if'")
    if "continue-on-error" in obj:
        _require(
            obj["continue-on-error"] is False,
            f"{label} must not set continue-on-error to non-false",
        )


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
    _check_unconditional_execution(verify, "Job 'verify'")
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
    fetch_depth = checkout_with.get("fetch-depth")
    _require(
        type(fetch_depth) is int and fetch_depth == 0,
        "Checkout step must set with.fetch-depth to integer 0",
    )

    setup_python_steps = [
        s for s in steps
        if isinstance(s, dict) and isinstance(s.get("uses"), str)
        and s["uses"].startswith("actions/setup-python@")
    ]
    _require(len(setup_python_steps) == 1, "Expected exactly one actions/setup-python@ step")
    setup_with = setup_python_steps[0].get("with")
    _require(isinstance(setup_with, dict), "setup-python step must define 'with'")
    py_ver = setup_with.get("python-version")
    _require(
        type(py_ver) is str and py_ver == "3.12",
        "setup-python with.python-version must be string '3.12'",
    )

    run_commands: list[str] = []
    for idx, step in enumerate(steps):
        _require(isinstance(step, dict), "Each step must be a mapping")
        _check_unconditional_execution(step, f"Step {idx + 1}")
        run_val = step.get("run")
        if run_val is not None:
            _require(isinstance(run_val, str), "Step 'run' must be a string")
            _require("${{" not in run_val, f"Direct expression interpolation forbidden in run: {run_val!r}")
            run_commands.append(run_val)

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
    _require(
        diff_env.get("GITHUB_EVENT_NAME") == "${{ github.event_name }}",
        "Diff-check env.GITHUB_EVENT_NAME must be '${{ github.event_name }}'",
    )
    _require(
        diff_env.get("PR_BASE_SHA") == "${{ github.event.pull_request.base.sha }}",
        "Diff-check env.PR_BASE_SHA must be '${{ github.event.pull_request.base.sha }}'",
    )
    _require(
        diff_env.get("PUSH_BEFORE_SHA") == "${{ github.event.before }}",
        "Diff-check env.PUSH_BEFORE_SHA must be '${{ github.event.before }}'",
    )
    _require(
        diff_env.get("HEAD_SHA") == "${{ github.sha }}",
        "Diff-check env.HEAD_SHA must be '${{ github.sha }}'",
    )

    diff_run = diff_step["run"]
    _require("|| true" not in diff_run, "Diff-check step must never mask failures with '|| true'")
    return doc


def _git(repo: Path, *args: str) -> str:
    res = subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    )
    return res.stdout.strip()


def _run_diff_script(script: str, repo: Path, env_vars: dict[str, str]) -> subprocess.CompletedProcess[str]:
    isolated_env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
        **env_vars,
    }
    return subprocess.run(
        ["bash", "-c", script],
        cwd=repo,
        env=isolated_env,
        capture_output=True,
        text=True,
        check=False,
    )


def verify_diff_check_behavior(script: str) -> None:
    with tempfile.TemporaryDirectory(prefix="ci-diff-check-test-") as tmp:
        repo = Path(tmp) / "repo"
        repo.mkdir()
        _git(repo, "init", "-b", "main")
        _git(repo, "config", "user.name", "Test")
        _git(repo, "config", "user.email", "test@example.com")

        sample = repo / "sample.txt"
        sample.write_text("clean line\n", encoding="utf-8")
        _git(repo, "add", "sample.txt")
        _git(repo, "commit", "-m", "base")
        base_sha = _git(repo, "rev-parse", "HEAD")
        _git(repo, "update-ref", "refs/remotes/origin/main", base_sha)

        # Clean branch commit
        _git(repo, "checkout", "-b", "feat-clean")
        sample.write_text("clean line\nanother clean line\n", encoding="utf-8")
        _git(repo, "commit", "-am", "clean change")
        clean_head = _git(repo, "rev-parse", "HEAD")

        # Multi-commit branch where earlier (non-tip) commit adds trailing whitespace
        _git(repo, "checkout", "-b", "feat-dirty", base_sha)
        bad_file = repo / "dirty.txt"
        bad_file.write_text("trailing space   \n", encoding="utf-8")
        _git(repo, "add", "dirty.txt")
        _git(repo, "commit", "-m", "dirty earlier commit")
        (repo / "tip.txt").write_text("clean tip\n", encoding="utf-8")
        _git(repo, "add", "tip.txt")
        _git(repo, "commit", "-m", "clean tip commit")
        dirty_head = _git(repo, "rev-parse", "HEAD")

        # 1. PR event with clean diff -> exit 0
        res = _run_diff_script(script, repo, {
            "GITHUB_EVENT_NAME": "pull_request",
            "PR_BASE_SHA": base_sha,
            "PUSH_BEFORE_SHA": "",
            "HEAD_SHA": clean_head,
        })
        _require(res.returncode == 0, f"Clean PR diff failed: {res.stdout}\n{res.stderr}")

        # 2. PR event with trailing-whitespace bug -> exit non-zero
        res = _run_diff_script(script, repo, {
            "GITHUB_EVENT_NAME": "pull_request",
            "PR_BASE_SHA": base_sha,
            "PUSH_BEFORE_SHA": "",
            "HEAD_SHA": dirty_head,
        })
        _require(res.returncode != 0, "Dirty PR diff unexpectedly exited 0")

        # 3. Push event with clean valid before..head range -> exit 0
        res = _run_diff_script(script, repo, {
            "GITHUB_EVENT_NAME": "push",
            "PR_BASE_SHA": "",
            "PUSH_BEFORE_SHA": base_sha,
            "HEAD_SHA": clean_head,
        })
        _require(res.returncode == 0, f"Clean push diff failed: {res.stdout}\n{res.stderr}")

        # 4. Push event with trailing-whitespace bug in range -> exit non-zero
        res = _run_diff_script(script, repo, {
            "GITHUB_EVENT_NAME": "push",
            "PR_BASE_SHA": "",
            "PUSH_BEFORE_SHA": base_sha,
            "HEAD_SHA": dirty_head,
        })
        _require(res.returncode != 0, "Dirty push diff unexpectedly exited 0")

        # 5. Push event with empty HEAD_SHA -> exit non-zero
        res = _run_diff_script(script, repo, {
            "GITHUB_EVENT_NAME": "push",
            "PR_BASE_SHA": "",
            "PUSH_BEFORE_SHA": base_sha,
            "HEAD_SHA": "",
        })
        _require(res.returncode != 0, "Push with empty HEAD_SHA unexpectedly exited 0")

        # 6. Push event with unavailable nonzero PUSH_BEFORE_SHA -> exit non-zero
        res = _run_diff_script(script, repo, {
            "GITHUB_EVENT_NAME": "push",
            "PR_BASE_SHA": "",
            "PUSH_BEFORE_SHA": "deadbeef" * 5,
            "HEAD_SHA": clean_head,
        })
        _require(res.returncode != 0, "Push with unavailable PUSH_BEFORE_SHA unexpectedly exited 0")

        # 7. Push event with all-zero PUSH_BEFORE_SHA on multi-commit dirty branch -> exit non-zero
        res = _run_diff_script(script, repo, {
            "GITHUB_EVENT_NAME": "push",
            "PR_BASE_SHA": "",
            "PUSH_BEFORE_SHA": ZERO_SHA,
            "HEAD_SHA": dirty_head,
        })
        _require(
            res.returncode != 0,
            "New-branch push with earlier-commit whitespace bug unexpectedly exited 0",
        )


class StrictCIWorkflowContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workflow_text = WORKFLOW_PATH.read_text(encoding="utf-8")

    def test_real_ci_workflow_passes_strict_contract_and_diff_behavior(self) -> None:
        doc = validate_ci_workflow(self.workflow_text)
        self.assertIn("verify", doc["jobs"])
        diff_step = [
            s for s in doc["jobs"]["verify"]["steps"]
            if "git diff --check" in s.get("run", "")
        ][0]
        verify_diff_check_behavior(diff_step["run"])

    def test_rejects_early_exit_zero_in_diff_check_run(self) -> None:
        doc = validate_ci_workflow(self.workflow_text)
        diff_step = [
            s for s in doc["jobs"]["verify"]["steps"]
            if "git diff --check" in s.get("run", "")
        ][0]
        mutated_script = "exit 0\n" + diff_step["run"]
        with self.assertRaises(WorkflowContractError):
            verify_diff_check_behavior(mutated_script)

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

    def test_rejects_missing_or_boolean_fetch_depth(self) -> None:
        target = "fetch-depth: 0"
        self.assertIn(target, self.workflow_text)
        for bad in ("fetch-depth: 1", "fetch-depth: false"):
            with self.assertRaises(WorkflowContractError):
                validate_ci_workflow(self.workflow_text.replace(target, bad, 1))

    def test_rejects_wrong_python_version(self) -> None:
        target = 'python-version: "3.12"'
        self.assertIn(target, self.workflow_text)
        for bad in ('python-version: "2.7"', "python-version: 3.12"):
            with self.assertRaises(WorkflowContractError):
                validate_ci_workflow(self.workflow_text.replace(target, bad, 1))

    def test_rejects_missing_optimized_dogfood_command(self) -> None:
        target = "python3 -O -B tests/dogfood/verify.py"
        self.assertIn(target, self.workflow_text)
        mutated = self.workflow_text.replace(target, "python3 -B tests/dogfood/verify.py", 1)
        with self.assertRaises(WorkflowContractError):
            validate_ci_workflow(mutated)

    def test_rejects_missing_optimized_contract_command(self) -> None:
        target = "python3 -O -B -m unittest tests/test_decision_log.py -v"
        self.assertIn(target, self.workflow_text)
        mutated = self.workflow_text.replace(
            target,
            "python3 -B -m unittest tests/test_decision_log.py -v",
            1,
        )
        with self.assertRaises(WorkflowContractError):
            validate_ci_workflow(mutated)

    def test_rejects_step_if_false_and_continue_on_error_true(self) -> None:
        target = "      - name: Run dogfood verifier (optimized mode)\n        run: python3 -O -B tests/dogfood/verify.py"
        self.assertIn(target, self.workflow_text)
        for extra in ("        if: false", "        continue-on-error: true"):
            mutated = self.workflow_text.replace(target, f"{target}\n{extra}", 1)
            with self.assertRaises(WorkflowContractError):
                validate_ci_workflow(mutated)

        job_target = "  verify:\n    runs-on: ubuntu-latest"
        self.assertIn(job_target, self.workflow_text)
        for extra in ("    if: false", "    continue-on-error: true"):
            mutated = self.workflow_text.replace(job_target, f"{job_target}\n{extra}", 1)
            with self.assertRaises(WorkflowContractError):
                validate_ci_workflow(mutated)

    def test_rejects_literal_github_event_name(self) -> None:
        target = "GITHUB_EVENT_NAME: ${{ github.event_name }}"
        self.assertIn(target, self.workflow_text)
        mutated = self.workflow_text.replace(target, "GITHUB_EVENT_NAME: push", 1)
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

    def test_rejects_unsupported_yaml_syntax(self) -> None:
        for bad_yaml in (
            'name: "bad\\q"\n',
            "name: {a: 1}\n",
            "name: [a, b]\n",
            "name: &anchor val\n",
            "---\nname: CI\n",
        ):
            with self.assertRaises(YamlSyntaxError):
                parse_strict_yaml(bad_yaml)


if __name__ == "__main__":
    unittest.main()
