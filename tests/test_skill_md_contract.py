#!/usr/bin/env python3
"""Contract test for SKILL.md after the 0.2.21 charter fix.

The file is the agent-facing contract, not a patch log.  It must stay short,
contain no taste thresholds, and keep a single home for each rule.  0.2.22 adds the compiler-owned output-format section; 0.2.23 adds the visible
corpus/source pointer and provenance line.
"""

from __future__ import annotations

import os
import re
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(BASE, "SKILL.md")
MAX_WORDS = 1180


class SkillMdContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(SKILL, encoding="utf-8") as f:
            cls.text = f.read()
        cls.lower = cls.text.lower()

    def test_word_budget(self):
        self.assertLessEqual(len(self.text.split()), MAX_WORDS)

    def test_no_taste_thresholds(self):
        banned = [
            "66", "110", "20%", "non-vocal bars stay", "walks down",
            "1–1.3", "1-1.3", "target edited",
            "duration window until", "lyric duration window passes",
            "tempo_defaults", "tempo_floors", "share_max",
            "do not copy", "not original", "novelty", "plagiarism",
            "too close", "your own setting", "avoid copying",
        ]
        for phrase in banned:
            self.assertNotIn(phrase, self.lower, phrase)

    def test_corpus_is_visible_and_reusable(self):
        self.assertIn("corpus", self.lower)
        self.assertIn("source", self.lower)
        self.assertIn("provenance", self.lower)
        self.assertIn("references/corpus.md", self.text)

    def test_required_sections(self):
        for heading in (
            "# ABC Score Writer",
            "## 1. Intake",
            "## 2. Write",
            "## 3. Compile",
            "## 5. Deliver",
            "## Ground rules",
        ):
            self.assertIn(heading, self.text, heading)

    def test_no_duplicate_craft_rules_section(self):
        self.assertNotIn("## Four rules", self.text)
        self.assertNotIn("Four rules", self.text)

    def test_craft_pointer_exists(self):
        self.assertIn("references/vocal_craft.md", self.text)

    def test_frontmatter_matches_VERSION(self):
        with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
            version = f.read().strip()
        front = re.match(r"---\n(.*?)\n---", self.text, re.S).group(1)
        got = re.search(r'^version:\s*"?([^"\n]+)"?\s*$', front, re.M).group(1)
        self.assertEqual(got.strip(), version)


if __name__ == "__main__":
    unittest.main()
