from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "ci.yml"


class CIWorkflowContractTests(unittest.TestCase):
    def test_ci_workflow_exists_and_enforces_acceptance_contract(self) -> None:
        self.assertTrue(
            WORKFLOW_PATH.is_file(),
            f"Missing CI workflow at {WORKFLOW_PATH}",
        )
        content = WORKFLOW_PATH.read_text(encoding="utf-8")

        for trigger in ("pull_request:", "push:"):
            self.assertIn(trigger, content, f"Missing trigger: {trigger}")

        self.assertIn("permissions:", content)
        self.assertIn("contents: read", content)
        self.assertIn("concurrency:", content)
        self.assertIn("cancel-in-progress:", content)
        self.assertIn("actions/checkout@", content)
        self.assertIn("actions/setup-python@", content)
        self.assertIn("python-version:", content)

        required_commands = [
            "python3 -B -m unittest tests/test_skill_contract.py -v",
            "python3 -B -m unittest tests/test_coordination_contract.py -v",
            "python3 -B -m unittest discover -s tests/dogfood -v",
            "python3 -B tests/dogfood/verify.py",
            "python3 -B -m unittest tests/test_ci_workflow.py -v",
            "git diff --check",
        ]
        for command in required_commands:
            self.assertIn(command, content, f"Missing acceptance command: {command}")


if __name__ == "__main__":
    unittest.main()
