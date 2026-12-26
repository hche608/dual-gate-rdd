import pathlib
import re
import unittest

SKILL_PATH = pathlib.Path(__file__).resolve().parents[1] / "skills" / "rdd" / "SKILL.md"

NEW_BEHAVIOR_PATTERN = re.compile(
    r"For new behavior features:\s*"
    r"\(1\)\s*define and obtain Human approval for the executable acceptance contract before implementation,\s*"
    r"\(2\)\s*add and run a user-path E2E acceptance check before implementation and observe RED for the expected missing behavior,\s*"
    r"\(3\)\s*implement the behavior and rerun the check to GREEN,\s*"
    r"and \(4\)\s*keep pre-existing protected tests unchanged\.",
    re.MULTILINE,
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


def assert_new_behavior_contract(text: str) -> None:
    section = extract_tests_boundary_section(text)
    if not NEW_BEHAVIOR_PATTERN.search(section):
        raise AssertionError(
            "Missing coherent ordered new-behavior feature contract in '## Tests and implementation boundary'"
        )


class SkillNewBehaviorContractTests(unittest.TestCase):
    def test_new_behavior_feature_contract_is_explicit(self) -> None:
        text = SKILL_PATH.read_text(encoding="utf-8")
        assert_new_behavior_contract(text)

    def test_unrelated_substring_mutation_fails(self) -> None:
        baseline = SKILL_PATH.read_text(encoding="utf-8")
        without_contract = NEW_BEHAVIOR_PATTERN.sub("", baseline)
        mutated = without_contract + "\nPalette: green; user-path; protected\n"
        with self.assertRaises(AssertionError):
            assert_new_behavior_contract(mutated)


if __name__ == "__main__":
    unittest.main()
