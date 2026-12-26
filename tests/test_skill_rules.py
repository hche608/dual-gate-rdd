import pathlib
import re
import unittest

SKILL_PATH = pathlib.Path(__file__).resolve().parents[1] / "skills" / "rdd" / "SKILL.md"

REQUIRED_SECTIONS = (
    "Authority and approval",
    "Tests and implementation boundary",
    "Verification and evidence",
    "Run report",
)

D010_TAXONOMY_ROWS = {
    "User-visible behavior": re.compile(
        r"at least one executable E2E user journey.*real user use.*"
        r"API and unit tests may supplement E2E but cannot replace it",
        re.IGNORECASE,
    ),
    "Bug fix": re.compile(
        r"regression test for each confirmed bug.*"
        r"reproduces the failure before the fix and passes after",
        re.IGNORECASE,
    ),
    "Internal refactor": re.compile(
        r"Preserve external behavior.*"
        r"existing acceptance/E2E tests must pass unchanged",
        re.IGNORECASE,
    ),
    "Architecture/security": re.compile(
        r"Every mandatory acceptance condition has an executable check.*"
        r"Human review and risk approval may supplement but not replace checks",
        re.IGNORECASE,
    ),
    "Deployment/operations": re.compile(
        r"Executably validate configuration/deployment plan.*"
        r"post-deployment health.*recovery/rollback checks",
        re.IGNORECASE,
    ),
    "Documentation/configuration": re.compile(
        r"Configuration needs executable validation.*"
        r"Documentation acceptance includes runnable examples or automated checks",
        re.IGNORECASE,
    ),
}

FORBIDDEN_TOOL_PATTERN = re.compile(
    r"\b(?:Codex|Antigravity|agy|opencode)\b",
    re.IGNORECASE,
)


def parse_sections(text: str) -> dict[str, str]:
    matches = list(re.finditer(r"^## (.+?)\s*$", text, re.MULTILINE))
    sections: dict[str, str] = {}
    for idx, match in enumerate(matches):
        name = match.group(1)
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        sections[name] = text[start:end].strip()
    for required in REQUIRED_SECTIONS:
        if required not in sections:
            raise AssertionError(f"Missing required section: '## {required}'")
    return sections


def parse_markdown_table_rows(section_text: str) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    for line in section_text.splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if len(cells) < 2:
            continue
        first, second = cells[0], cells[1]
        if not first or set(first) <= {"-", ":"}:
            continue
        if first.lower() == "task type":
            continue
        rows.append((first, second))
    return rows


def assert_decomposition_rule(sections: dict[str, str]) -> None:
    authority = sections["Authority and approval"]
    pattern = re.compile(
        r"before implementation starts.*decompose work into outcome-bounded,\s*"
        r"independently verifiable units.*target artifact.*executable acceptance check.*risk tier",
        re.IGNORECASE | re.DOTALL,
    )
    if not pattern.search(authority):
        raise AssertionError(
            "Missing outcome and verifiability decomposition rule in '## Authority and approval'"
        )


def assert_task_taxonomy_table(sections: dict[str, str]) -> None:
    verification = sections["Verification and evidence"]
    rows = parse_markdown_table_rows(verification)
    row_map = {task_type: guidance for task_type, guidance in rows}
    for task_type, guidance_pattern in D010_TAXONOMY_ROWS.items():
        if task_type not in row_map:
            raise AssertionError(
                f"Missing D-010 task taxonomy row '{task_type}' in '## Verification and evidence'"
            )
        guidance = row_map[task_type]
        if not guidance_pattern.search(guidance):
            raise AssertionError(
                f"Task taxonomy row '{task_type}' does not match D-010 verification guidance"
            )
        if "BLOCKED" in guidance:
            raise AssertionError(
                f"New task taxonomy row '{task_type}' must not introduce 'BLOCKED'"
            )


def assert_risk_tiers_and_efficiency(sections: dict[str, str]) -> None:
    verification = sections["Verification and evidence"]
    tier_patterns = {
        "L1": re.compile(
            r"\*\*L1\s*\(Low risk\)\*\*.*deterministic checks.*CI.*diff sanity check.*"
            r"heavy independent multi-agent review is not required",
            re.IGNORECASE,
        ),
        "L2": re.compile(
            r"\*\*L2\s*\(Medium risk\)\*\*.*CI.*key-path E2E/regression checks.*"
            r"targeted independent review",
            re.IGNORECASE,
        ),
        "L3": re.compile(
            r"\*\*L3\s*\(High risk\)\*\*.*mandatory independent adversarial review.*"
            r"explicit Human approval",
            re.IGNORECASE,
        ),
    }
    tier_lines = []
    for tier, pattern in tier_patterns.items():
        match = pattern.search(verification)
        if not match:
            raise AssertionError(
                f"Missing or incomplete {tier} risk-tier rule in '## Verification and evidence'"
            )
        tier_lines.append(match.group(0))

    for line in tier_lines:
        if "BLOCKED" in line:
            raise AssertionError("New L1/L2/L3 risk-tier bullets must not introduce 'BLOCKED'")

    efficiency_patterns = (
        re.compile(r"deterministic checks into CI/scripts", re.IGNORECASE),
        re.compile(r"diff-only and incremental", re.IGNORECASE),
    )
    for pattern in efficiency_patterns:
        if not pattern.search(verification):
            raise AssertionError(
                f"Missing verification efficiency guardrail ({pattern.pattern}) in '## Verification and evidence'"
            )


def assert_persistence_rule(sections: dict[str, str]) -> None:
    combined = (
        sections["Verification and evidence"] + "\n" + sections["Run report"]
    )
    pattern = re.compile(
        r"executable check definitions,\s*inputs,\s*and verification observations.*"
        r"persisted in repository or reviewable artifacts.*"
        r"rather than relying on ephemeral Agent memory",
        re.IGNORECASE | re.DOTALL,
    )
    if not pattern.search(combined):
        raise AssertionError(
            "Missing check and evidence persistence rule in '## Verification and evidence' or '## Run report'"
        )


def assert_blocked_wording_clarification(sections: dict[str, str]) -> None:
    boundary = sections["Tests and implementation boundary"]
    boundary_blocked_count = len(re.findall(r"\bBLOCKED\b", boundary))
    if boundary_blocked_count > 2:
        raise AssertionError(
            f"'## Tests and implementation boundary' contains {boundary_blocked_count} 'BLOCKED' occurrences; baseline max is 2"
        )

    verification = sections["Verification and evidence"]
    clarification_pattern = re.compile(
        r"Earlier occurrences of `?BLOCKED`? in this draft are plain-English escalation cues only,\s*"
        r"not an approved project-wide gate status under `?PD-004`?",
        re.IGNORECASE,
    )
    if not clarification_pattern.search(verification):
        raise AssertionError(
            "Missing BLOCKED wording clarification referencing PD-004 in '## Verification and evidence'"
        )


def assert_repository_neutrality(text: str) -> None:
    match = FORBIDDEN_TOOL_PATTERN.search(text)
    if match:
        raise AssertionError(
            f"Repository-neutrality violation: found tool/vendor name '{match.group(0)}'"
        )


def validate_skill_rules(text: str) -> None:
    assert_repository_neutrality(text)
    sections = parse_sections(text)
    assert_decomposition_rule(sections)
    assert_task_taxonomy_table(sections)
    assert_risk_tiers_and_efficiency(sections)
    assert_persistence_rule(sections)
    assert_blocked_wording_clarification(sections)


class SkillRulesContractTests(unittest.TestCase):
    def test_skill_aligns_with_approved_decisions_and_risk_tiers(self) -> None:
        text = SKILL_PATH.read_text(encoding="utf-8")
        validate_skill_rules(text)

    def test_missing_decomposition_rule_fails(self) -> None:
        text = SKILL_PATH.read_text(encoding="utf-8")
        validate_skill_rules(text)
        mutated = re.sub(
            r"Before implementation starts on non-trivial or multi-part tasks,.*",
            "",
            text,
        )
        with self.assertRaises(AssertionError):
            validate_skill_rules(mutated)

    def test_missing_task_taxonomy_row_fails(self) -> None:
        text = SKILL_PATH.read_text(encoding="utf-8")
        validate_skill_rules(text)
        mutated = re.sub(
            r"^\|\s*Deployment/operations\s*\|.*$",
            "",
            text,
            flags=re.MULTILINE,
        )
        with self.assertRaises(AssertionError):
            validate_skill_rules(mutated)

    def test_missing_l3_tier_or_efficiency_rule_fails(self) -> None:
        text = SKILL_PATH.read_text(encoding="utf-8")
        validate_skill_rules(text)

        without_l3 = re.sub(
            r"^.*\*\*L3\s*\(High risk\)\*\*.*$",
            "",
            text,
            flags=re.MULTILINE,
        )
        with self.assertRaises(AssertionError):
            validate_skill_rules(without_l3)

        without_efficiency = re.sub(
            r"diff-only and incremental",
            "full-suite",
            text,
            flags=re.IGNORECASE,
        )
        with self.assertRaises(AssertionError):
            validate_skill_rules(without_efficiency)

    def test_missing_persistence_rule_fails(self) -> None:
        text = SKILL_PATH.read_text(encoding="utf-8")
        validate_skill_rules(text)
        mutated = re.sub(
            r"rather than relying on ephemeral Agent memory",
            "using temporary notes",
            text,
            flags=re.IGNORECASE,
        )
        with self.assertRaises(AssertionError):
            validate_skill_rules(mutated)

    def test_blocked_in_new_taxonomy_or_tiers_fails(self) -> None:
        text = SKILL_PATH.read_text(encoding="utf-8")
        validate_skill_rules(text)

        mutated_table = text.replace(
            "| User-visible behavior |",
            "| User-visible behavior | BLOCKED if missing; ",
        )
        with self.assertRaises(AssertionError):
            validate_skill_rules(mutated_table)

        mutated_tier = text.replace(
            "**L1 (Low risk)**",
            "**L1 (Low risk)** BLOCKED if unverified; ",
        )
        with self.assertRaises(AssertionError):
            validate_skill_rules(mutated_tier)

    def test_tool_specific_name_leak_fails(self) -> None:
        text = SKILL_PATH.read_text(encoding="utf-8")
        validate_skill_rules(text)
        for leaked in ("Codex", "agy"):
            mutated = text + f"\nNote: run with {leaked}.\n"
            with self.assertRaises(AssertionError):
                validate_skill_rules(mutated)


if __name__ == "__main__":
    unittest.main()
