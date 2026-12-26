import pathlib
import re
import unittest

SKILL_PATH = pathlib.Path(__file__).resolve().parents[1] / "skills" / "rdd" / "SKILL.md"

COORDINATION_PATTERNS = (
    re.compile(
        r"exact acceptance commands? and discovery paths? before implementation",
        re.IGNORECASE,
    ),
    re.compile(
        r"confirm(?:ing)? each required check is (?:actually )?included",
        re.IGNORECASE,
    ),
    re.compile(
        r"declar(?:e|ing) protected files and (?:the )?single writer for the worktree",
        re.IGNORECASE,
    ),
    re.compile(
        r"keep(?:ing)? reviewers? read-only against a pinned commit",
        re.IGNORECASE,
    ),
    re.compile(
        r"BLOCKED.*Human escalation.*rather than moving tests or editing protected files",
        re.IGNORECASE | re.DOTALL,
    ),
)


def extract_tests_boundary_section(text: str) -> str:
    match = re.search(
        r"^## Tests and implementation boundary\s*\n(.*?)(?=^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    if not match:
        raise AssertionError("Missing '## Tests and implementation boundary' section")
    return match.group(1)


def assert_coordination_contract(text: str) -> None:
    section = extract_tests_boundary_section(text)
    missing = [p.pattern for p in COORDINATION_PATTERNS if not p.search(section)]
    if missing:
        raise AssertionError(
            "Missing test-coordination contract clauses in '## Tests and implementation boundary': "
            + "; ".join(missing)
        )


class SkillCoordinationContractTests(unittest.TestCase):
    def test_coordination_and_handoff_contract_is_explicit(self) -> None:
        text = SKILL_PATH.read_text(encoding="utf-8")
        assert_coordination_contract(text)

    def test_missing_or_weak_coordination_rule_fails(self) -> None:
        baseline = SKILL_PATH.read_text(encoding="utf-8")
        # Remove any coordination-like sentence if present and add unrelated keywords
        mutated = re.sub(
            r"Test placement, discovery, and handoff:.*",
            "",
            baseline,
        ) + "\nNote: pinned commit; single writer; BLOCKED\n"
        with self.assertRaises(AssertionError):
            assert_coordination_contract(mutated)


if __name__ == "__main__":
    unittest.main()
