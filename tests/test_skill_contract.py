import pathlib
import unittest

SKILL_PATH = pathlib.Path(__file__).resolve().parents[1] / "skills" / "rdd" / "SKILL.md"


class SkillNewBehaviorContractTests(unittest.TestCase):
    def test_new_behavior_feature_contract_is_explicit(self) -> None:
        text = SKILL_PATH.read_text(encoding="utf-8")
        lowered = text.lower()

        self.assertIn("new behavior", lowered)
        self.assertIn("before implementation", lowered)
        self.assertIn("red", lowered)
        self.assertIn("green", lowered)
        self.assertIn("user-path", lowered)
        self.assertIn("protected", lowered)


if __name__ == "__main__":
    unittest.main()
