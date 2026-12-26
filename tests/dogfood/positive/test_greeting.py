"""Acceptance test for the actual greeting CLI process."""

import subprocess
import sys
import unittest
from pathlib import Path


CLI = Path(__file__).with_name("greeting_cli.py")


class GreetingCliE2ETests(unittest.TestCase):
    def test_cli_prints_hi(self):
        result = subprocess.run(
            [sys.executable, str(CLI)],
            cwd=CLI.parent,
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(result.stdout, "hi\n")
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
