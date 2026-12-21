#!/usr/bin/env python3
"""The claude.ai upload keeps the upload rules and one workflow.

The OpenCode `.skill` names its top folder `abc-score-writer-<version>`, which
claude.ai rejects. This test guards the separate upload artifact: the folder
equals the frontmatter name, the description fits, and no agent cards remain.
"""

from __future__ import annotations

import os
import re
import unittest
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
    VERSION = f.read().strip()
SKILL = os.path.join(BASE, "dist",
                     f"abc-score-writer-{VERSION}-claude.skill")
NAME = "abc-score-writer"
ALLOWED = {"name", "description", "license", "allowed-tools", "metadata",
           "compatibility"}


@unittest.skipUnless(os.path.isfile(SKILL), "claude.ai artifact not built")
class ClaudeSkillTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with zipfile.ZipFile(SKILL) as z:
            cls.names = z.namelist()
            cls.skill = z.read(f"{NAME}/SKILL.md").decode("utf-8")

    def test_top_folder_is_the_skill_name(self):
        tops = {name.split("/", 1)[0] for name in self.names}
        self.assertEqual(tops, {NAME})

    def test_frontmatter_is_uploadable(self):
        front = re.match(r"---\n(.*?)\n---", self.skill, re.S).group(1)
        keys = {line.split(":", 1)[0] for line in front.splitlines()
                if line and not line.startswith((" ", "\t"))}
        self.assertTrue(keys <= ALLOWED, keys)
        self.assertIn("name", keys)
        self.assertIn("description", keys)
        self.assertNotIn("version", keys)
        name = re.search(r"^name:\s*(.+)$", front, re.M).group(1).strip()
        self.assertEqual(name, NAME)
        desc = re.search(r"^description:\s*(.+)$", front, re.M).group(1).strip()
        self.assertLessEqual(len(desc), 200)
        self.assertNotIn("<", desc)
        self.assertNotIn(">", desc)
        self.assertRegex(front, r'(?m)^metadata:\s*$')
        self.assertRegex(front, r'(?m)^\s+version:\s*"' + re.escape(VERSION)
                         + r'"\s*$')

    def test_no_agent_cards_or_opencode_state(self):
        self.assertFalse(any("/references/agents/" in n for n in self.names))
        self.assertFalse(any(n.startswith(f"{NAME}/.opencode/")
                             for n in self.names))
        self.assertIn(f"{NAME}/scripts/paper.py", self.names)

    def test_paths_use_the_skill_variable(self):
        self.assertNotIn("<skill>/", self.skill)
        self.assertNotIn(".opencode/", self.skill)
        self.assertIn("$SKILL/scripts/", self.skill)

    def test_phase_headings_match_the_repo(self):
        with open(os.path.join(BASE, "SKILL.md"), encoding="utf-8") as f:
            repo = f.read()
        pattern = r"^##\s+(\d+\.\s+[^\n]+)$"
        self.assertEqual(re.findall(pattern, self.skill, re.M),
                         re.findall(pattern, repo, re.M))

    def test_upload_does_not_ship_a_second_brief_schema(self):
        self.assertNotIn(f"{NAME}/references/brief_guide.md", self.names)
        self.assertIn("references/paper.md", self.skill)

    def test_upload_has_no_judge_or_audit_leftover(self):
        self.assertNotIn(f"{NAME}/references/judge.md", self.names)
        self.assertNotIn(f"{NAME}/scripts/audit_score.py", self.names)
        self.assertNotIn("references/judge.md", self.skill)
        self.assertNotIn("audit_score.py", self.skill)


if __name__ == "__main__":
    unittest.main()
