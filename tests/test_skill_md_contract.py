#!/usr/bin/env python3
"""Contract test for the 0.3.0 SKILL.md.

The file is the agent-facing contract, not a patch log.  It must contain no
taste thresholds and keep a single home for each rule.  The seven steps are the
loop; the detailed schemas live in references.
"""

from __future__ import annotations

import os
import re
import sys
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(BASE, "SKILL.md")


class SkillMdContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(SKILL, encoding="utf-8") as f:
            cls.text = f.read()
        cls.lower = cls.text.lower()

    def test_no_taste_thresholds(self):
        banned = [
            "66", "110", "20%", "non-vocal bars stay", "walks down",
            "1–1.3", "1-1.3", "target edited",
            "duration window until", "lyric duration window passes",
            "tempo_defaults", "tempo_floors", "share_max",
            "do not copy", "not original", "plagiarism",
            "too close", "your own setting", "avoid copying",
        ]
        for phrase in banned:
            self.assertNotIn(phrase, self.lower, phrase)

    def test_no_install_commands_in_the_skill(self):
        for word in ("apt-get", "brew install", "pip install"):
            self.assertNotIn(word, self.lower, word)
        self.assertIn("NOTATION not checked (abc2midi missing)", self.text)

    def test_names_the_five_tests_and_the_style_ledger(self):
        for word in ("phrasing", "tessitura", "variation", "counterpoint",
                     "climax", "style_terms", "references/style_targets.md"):
            self.assertIn(word, self.text, word)
        # The numbers live in the style table and craft_thresholds.json; the
        # skill names the tests and leaves the thresholds to the tools.
        self.assertNotIn("variation_bars", self.text)
        self.assertNotIn("climax_margin", self.text)

    def test_corpus_is_visible_and_reusable(self):
        self.assertIn("corpus", self.lower)
        self.assertIn("source", self.lower)
        self.assertIn("provenance", self.lower)
        self.assertIn("references/corpus.md", self.text)

    def test_required_sections(self):
        for heading in (
            "# ABC Score Writer",
            "## 1. Brief",
            "## 2. Shape",
            "## 3. Form plan",
            "## 4. Words",
            "## 5. Write",
            "## 6. Inspect",
            "## 7. Read-back and record, then deliver",
            "## Ground rules",
        ):
            self.assertIn(heading, self.text, heading)

    def test_reference_pointers(self):
        for pointer in ("references/paper.md", "references/gates.md"):
            self.assertIn(pointer, self.text, pointer)

    def test_no_docs_pointer(self):
        self.assertNotIn("docs/", self.text)

    def test_every_pointer_exists(self):
        sys.path.insert(0, os.path.join(BASE, "tests"))
        from support.skill_links import pointers
        for token in pointers(self.text):
            self.assertTrue(
                os.path.exists(os.path.join(BASE, token.rstrip("/"))), token)

    def test_no_duplicate_craft_rules_section(self):
        self.assertNotIn("## Four rules", self.text)
        self.assertNotIn("Four rules", self.text)

    def test_craft_pointer_exists(self):
        self.assertIn("references/vocal_craft.md", self.text)

    def test_no_old_loop_or_form_from_headers(self):
        for phrase in ("intake -> fill -> compile",
                       "Lyric headers are the default"):
            self.assertNotIn(phrase, self.text, phrase)

    def test_fill_helpers_are_named(self):
        for name in ("author_fill.py", "scaffold_fill.py", "--check-fill",
                     "--strict-density"):
            self.assertIn(name, self.text, name)

    def test_no_false_fill_rules(self):
        for phrase in ("3, 4, or 2", "255/64", "Do NOT write scripts"):
            self.assertNotIn(phrase, self.text, phrase)

    def test_no_ceiling_cut_flags_or_recipes(self):
        for phrase in ("--keep-bars", "--allow-dense", "--bars",
                       "3 sung bars", "3-plus-1", "change the bar count"):
            self.assertNotIn(phrase, self.text, phrase)

    def test_names_the_0310_contract(self):
        for phrase in ("line_bars", "recommended_tempo", "leftover_beats",
                       "author_fill.py", "line_plan", "mirror",
                       "old range", "new range", "widen"):
            self.assertIn(phrase, self.text, phrase)

    def test_frontmatter_matches_VERSION(self):
        with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
            version = f.read().strip()
        front = re.match(r"---\n(.*?)\n---", self.text, re.S).group(1)
        got = re.search(r'^version:\s*"?([^"\n]+)"?\s*$', front, re.M).group(1)
        self.assertEqual(got.strip(), version)


if __name__ == "__main__":
    unittest.main()
