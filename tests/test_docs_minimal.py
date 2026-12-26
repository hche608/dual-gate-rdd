from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
DECISION_LOG = ROOT / "docs" / "decision-log.md"
SKILL_DIR = ROOT / "skills" / "rdd"
SKILL_MD = SKILL_DIR / "SKILL.md"
REFERENCE_MDS = sorted((SKILL_DIR / "references").glob("*.md"))
TAXONOMY = (
    "User-visible behavior",
    "Bug fix",
    "Internal refactor",
    "Architecture/security",
    "Deployment/operations",
    "Documentation/configuration",
)
VALID_STATUSES = {"PROPOSED", "ACCEPTED", "REJECTED", "SUPERSEDED"}
NEUTRALITY_RE = re.compile(r"\b(?:codex|antigravity|agy|opencode)\b", re.IGNORECASE)


def _parse_decisions(text: str) -> dict[str, str]:
    matches = list(re.finditer(r"^### ((?:P?D)-\d{3}):[^\n]*\n", text, re.MULTILINE))
    blocks: dict[str, str] = {}
    for idx, m in enumerate(matches):
        did = m.group(1)
        if did in blocks:
            raise AssertionError(f"Duplicate decision ID: {did}")
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        sec = re.search(r"^## ", text[m.end() : end], re.MULTILINE)
        if sec:
            end = m.end() + sec.start()
        blocks[did] = text[m.start() : end]
    return blocks


class MinimalDocsContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.log_text = DECISION_LOG.read_text(encoding="utf-8")
        self.skill_text = SKILL_MD.read_text(encoding="utf-8")
        self.combined_skill_text = "\n".join(
            [self.skill_text] + [p.read_text(encoding="utf-8") for p in REFERENCE_MDS]
        )
        self.blocks = _parse_decisions(self.log_text)

    def test_decision_statuses_and_supersessions(self) -> None:
        for did, block in self.blocks.items():
            m = re.search(r"^\*\*Status:\*\*\s*(\S+)", block, re.MULTILINE)
            self.assertIsNotNone(m, f"{did} missing **Status:**")
            self.assertIn(m.group(1), VALID_STATUSES, f"{did} invalid status")

        for old, new in (("D-005", "D-007"), ("PD-001", "D-006")):
            self.assertIn("**Status:** SUPERSEDED", self.blocks[old])
            m = re.search(r"^\*\*Superseded By:\*\*\s*(\S+)", self.blocks[old], re.MULTILINE)
            self.assertIsNotNone(m, f"{old} missing **Superseded By:**")
            self.assertEqual(m.group(1), new)
            self.assertIn(new, self.blocks)

        for did in ("D-006", "D-007", "D-008", "D-009", "D-010", "D-011", "D-012", "D-013"):
            self.assertIn("**Status:** ACCEPTED", self.blocks[did], f"{did} must be ACCEPTED")
        for did in ("PD-002", "PD-003", "PD-004"):
            self.assertIn("**Status:** PROPOSED", self.blocks[did], f"{did} must be PROPOSED")

    def test_repo_neutrality_and_taxonomy(self) -> None:
        self.assertIsNone(NEUTRALITY_RE.search(self.skill_text), "Non-neutral tool name in SKILL.md")
        self.assertIsNone(NEUTRALITY_RE.search(self.blocks["D-007"]), "Non-neutral tool name in D-007")
        for name in TAXONOMY:
            self.assertIn(name, self.combined_skill_text, f"Missing taxonomy {name!r} in skills/rdd")
            self.assertIn(name, self.log_text, f"Missing taxonomy {name!r} in decision-log.md")
        for tier in ("L1", "L2", "L3"):
            self.assertIn(tier, self.combined_skill_text, f"Missing risk tier {tier} in skills/rdd")


if __name__ == "__main__":
    unittest.main()
