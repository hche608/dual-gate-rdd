import pathlib
import re
import unittest

DECISION_LOG_PATH = pathlib.Path(__file__).resolve().parents[1] / "docs" / "decision-log.md"

ALLOWED_STATUSES = {"PROPOSED", "ACCEPTED", "REJECTED", "SUPERSEDED"}

SECTION_EXPECTED_STATUS = {
    4: ("Accepted Decisions", "ACCEPTED"),
    5: ("Proposed Decisions", "PROPOSED"),
    6: ("Rejected Decisions", "REJECTED"),
    7: ("Superseded Decisions", "SUPERSEDED"),
}

FORBIDDEN_D007_PATTERNS = [
    re.compile(r"\bcodex\s+cli\b", re.IGNORECASE),
    re.compile(r"\bagy\b", re.IGNORECASE),
    re.compile(r"\bantigravity\b", re.IGNORECASE),
    re.compile(r"\bopencode\b", re.IGNORECASE),
]

EXPECTED_D010_TAXONOMY = [
    "User-visible behavior",
    "Bug fix",
    "Internal refactor",
    "Architecture/security",
    "Deployment/operations",
    "Documentation/configuration",
]


def extract_section(text: str, number: int, title: str) -> str:
    pattern = re.compile(
        rf"^## {number}\.\s+{re.escape(title)}\s*\n(.*?)(?=^## |\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(text)
    if not match:
        raise AssertionError(f"Missing section '## {number}. {title}'")
    return match.group(1)


def parse_decisions_in_section(section_body: str) -> list[dict[str, str]]:
    heading_re = re.compile(r"^### ((?:P?D)-\d+):\s*(.+?)\s*$", re.MULTILINE)
    matches = list(heading_re.finditer(section_body))
    entries = []
    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(section_body)
        body = section_body[start:end]
        entries.append(
            {
                "id": match.group(1),
                "title": match.group(2),
                "body": body,
            }
        )
    return entries


def extract_field(body: str, field_name: str) -> str | None:
    match = re.search(
        rf"^\*\*{re.escape(field_name)}:\*\*\s*(.+?)\s*$",
        body,
        re.MULTILINE,
    )
    return match.group(1).strip() if match else None


def validate_decision_log(text: str) -> dict[str, dict[str, str]]:
    decisions: dict[str, dict[str, str]] = {}

    for sec_num, (sec_title, expected_status) in SECTION_EXPECTED_STATUS.items():
        sec_body = extract_section(text, sec_num, sec_title)
        for entry in parse_decisions_in_section(sec_body):
            dec_id = entry["id"]
            if dec_id in decisions:
                raise AssertionError(f"Duplicate decision ID: {dec_id}")

            status = extract_field(entry["body"], "Status")
            if status not in ALLOWED_STATUSES:
                raise AssertionError(
                    f"Decision {dec_id} has invalid or missing Status: {status!r}"
                )
            if status != expected_status:
                raise AssertionError(
                    f"Decision {dec_id} in Section {sec_num} has status {status}, "
                    f"expected {expected_status}"
                )

            entry["section"] = str(sec_num)
            entry["status"] = status
            entry["date"] = extract_field(entry["body"], "Date") or ""
            entry["superseded_by"] = extract_field(entry["body"], "Superseded By") or ""
            decisions[dec_id] = entry

    for dec_id, entry in decisions.items():
        if entry["status"] == "SUPERSEDED":
            target = entry["superseded_by"]
            if not target:
                raise AssertionError(f"SUPERSEDED decision {dec_id} missing Superseded By")
            if target not in decisions:
                raise AssertionError(
                    f"SUPERSEDED decision {dec_id} references unknown ID {target}"
                )
            if decisions[target]["status"] != "ACCEPTED":
                raise AssertionError(
                    f"SUPERSEDED decision {dec_id} references {target} "
                    f"which has status {decisions[target]['status']}, expected ACCEPTED"
                )

    for dec_id, expected_target in (("D-005", "D-007"), ("PD-001", "D-006")):
        if dec_id not in decisions:
            raise AssertionError(f"Missing expected superseded decision {dec_id}")
        if decisions[dec_id]["status"] != "SUPERSEDED":
            raise AssertionError(f"{dec_id} must be SUPERSEDED")
        if decisions[dec_id]["superseded_by"] != expected_target:
            raise AssertionError(
                f"{dec_id} must be superseded by {expected_target}, "
                f"got {decisions[dec_id]['superseded_by']!r}"
            )

    for dec_id in ("D-006", "D-007", "D-008", "D-009", "D-010"):
        if dec_id not in decisions:
            raise AssertionError(f"Missing required accepted decision {dec_id}")
        if decisions[dec_id]["status"] != "ACCEPTED":
            raise AssertionError(f"{dec_id} must be ACCEPTED")
        if decisions[dec_id]["date"] != "2026-12-26":
            raise AssertionError(
                f"{dec_id} must have Date 2026-12-26, got {decisions[dec_id]['date']!r}"
            )

    d007_text = f"{decisions['D-007']['title']}\n{decisions['D-007']['body']}"
    for pattern in FORBIDDEN_D007_PATTERNS:
        if pattern.search(d007_text):
            raise AssertionError(
                f"D-007 must stay repository-neutral; matched forbidden pattern {pattern.pattern}"
            )

    d010_body = decisions["D-010"]["body"]
    table_lines = [
        line.strip()
        for line in d010_body.splitlines()
        if line.strip().startswith("|")
    ]
    if len(table_lines) < 8:
        raise AssertionError("D-010 must contain a markdown table with all 6 task types")
    table_text = "\n".join(table_lines)
    for task_type in EXPECTED_D010_TAXONOMY:
        if not re.search(rf"^\|\s*{re.escape(task_type)}\s*\|", table_text, re.MULTILINE):
            raise AssertionError(f"D-010 taxonomy table missing row for {task_type!r}")

    for pd_id in ("PD-002", "PD-003", "PD-004"):
        if pd_id not in decisions:
            raise AssertionError(f"Missing proposed decision {pd_id}")
        if decisions[pd_id]["status"] != "PROPOSED":
            raise AssertionError(f"{pd_id} must remain PROPOSED")
        if decisions[pd_id]["section"] != "5":
            raise AssertionError(f"{pd_id} must remain in Section 5")

    return decisions


class DecisionLogContractTests(unittest.TestCase):
    def test_decision_log_matches_owner_approvals(self) -> None:
        text = DECISION_LOG_PATH.read_text(encoding="utf-8")
        validate_decision_log(text)

    def test_rejects_duplicate_id(self) -> None:
        text = DECISION_LOG_PATH.read_text(encoding="utf-8")
        mutated = text.replace("### D-002:", "### D-001:", 1)
        with self.assertRaises(AssertionError):
            validate_decision_log(mutated)

    def test_rejects_invalid_status(self) -> None:
        text = DECISION_LOG_PATH.read_text(encoding="utf-8")
        mutated = text.replace("**Status:** ACCEPTED", "**Status:** APPROVED", 1)
        with self.assertRaises(AssertionError):
            validate_decision_log(mutated)

    def test_rejects_accepted_in_section_5(self) -> None:
        text = DECISION_LOG_PATH.read_text(encoding="utf-8")
        mutated = re.sub(
            r"(### PD-002:.*?\*\*Status:\*\*\s*)PROPOSED",
            r"\1ACCEPTED",
            text,
            count=1,
            flags=re.DOTALL,
        )
        with self.assertRaises(AssertionError):
            validate_decision_log(mutated)

    def test_rejects_missing_superseded_by(self) -> None:
        text = DECISION_LOG_PATH.read_text(encoding="utf-8")
        mutated = text.replace("**Superseded By:** D-007\n", "", 1)
        with self.assertRaises(AssertionError):
            validate_decision_log(mutated)

    def test_rejects_dangling_superseded_by(self) -> None:
        text = DECISION_LOG_PATH.read_text(encoding="utf-8")
        mutated = text.replace("**Superseded By:** D-007", "**Superseded By:** D-999", 1)
        with self.assertRaises(AssertionError):
            validate_decision_log(mutated)

    def test_rejects_pd002_silently_promoted(self) -> None:
        text = DECISION_LOG_PATH.read_text(encoding="utf-8")
        # Move PD-002 into Section 4 as ACCEPTED
        pd002_match = re.search(
            r"### PD-002:.*?(?=### PD-003:)", text, flags=re.DOTALL
        )
        if not pd002_match:
            self.fail("PD-002 block not found in baseline")
        pd002_accepted = pd002_match.group(0).replace(
            "**Status:** PROPOSED", "**Status:** ACCEPTED", 1
        )
        mutated = text.replace(pd002_match.group(0), "", 1).replace(
            "## 5. Proposed Decisions",
            f"{pd002_accepted}\n## 5. Proposed Decisions",
            1,
        )
        with self.assertRaises(AssertionError):
            validate_decision_log(mutated)

    def test_rejects_tool_specific_binding_in_d007(self) -> None:
        text = DECISION_LOG_PATH.read_text(encoding="utf-8")
        mutated = re.sub(
            r"(### D-007:.*?\*\*Decision:\*\*\s*\n)",
            r"\1\nPrefer Codex CLI and agy for all tasks.\n",
            text,
            count=1,
            flags=re.DOTALL,
        )
        with self.assertRaises(AssertionError):
            validate_decision_log(mutated)


if __name__ == "__main__":
    unittest.main()
