#!/usr/bin/env python3
"""Contract test for the 0.3.13 short SKILL.md.

The sheet is the default reading path: one selected loop, melody input, a short
prosody/gate note and links.  Schemas and package rules live in references.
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

    def test_length_is_capped_at_12000_chars(self):
        self.assertLessEqual(len(self.text), 12_000)

    def test_no_taste_thresholds(self):
        banned = [
            "66", "110", "20%", "non-vocal bars stay", "walks down",
            "1–1.3", "1-1.3", "target edited",
            "duration window until", "lyric duration window passes",
            "tempo_defaults", "tempo_floors", "share_max",
            "do not copy", "not original", "plagiarism",
            "too close", "your own setting", "avoid copying",
            "variation_bars", "climax_margin",
        ]
        for phrase in banned:
            self.assertNotIn(phrase, self.lower, phrase)

    def test_no_install_commands_in_the_skill(self):
        for word in ("apt-get", "brew install", "pip install"):
            self.assertNotIn(word, self.lower, word)
        self.assertIn("NOTATION not checked (abc2midi missing)", self.text)

    def test_names_the_default_loop_in_order(self):
        steps = (
            "save_lyrics.py", "intake_lyrics.py --scan", "song_budget.py",
            "arrange.py options", "arrangement_options.json",
            "arrangement.json", "arrange.py apply", "--default-form",
            "sketch_melody.py", "melody.json", "author_fill.py",
            "ins.json", "write_ins.py", "compile_abc.py",
            "validate_and_inspect.py", "package_out.py",
        )
        positions = [self.text.find(step) for step in steps]
        for step, at in zip(steps, positions):
            self.assertGreaterEqual(at, 0, step)
        self.assertEqual(positions, sorted(positions))
        self.assertIn("--strict", self.text)
        self.assertIn("report.json", self.text)

    def test_default_melody_and_prosody_are_named(self):
        for phrase in ("melody/2", "verse_1.l1", "rhythm_cells", "ins/2",
                       "prosody", "free fallback", "heavy syllables",
                       "melisma number"):
            self.assertIn(phrase, self.lower, phrase)

    def test_single_gate_pointer_and_links(self):
        self.assertEqual(self.text.count("references/gates.md"), 1)
        self.assertIn("references/vocal_craft.md", self.text)
        self.assertIn("references/package.md", self.text)
        for word in ("mechanical", "reports", "never blocks"):
            self.assertIn(word, self.lower, word)

    def test_full_review_is_opt_in(self):
        self.assertIn("full_review", self.text)
        self.assertIn("--full-review", self.text)
        self.assertIn("paper.py check", self.text)

    def test_no_old_shape_first_loop_or_slot_list(self):
        for phrase in ("Natural length", "## 2. Shape", "## 3. Form plan",
                       "**Shape.**", "required:", "optional in the package"):
            self.assertNotIn(phrase, self.text, phrase)
        self.assertIn("Every song lives in one folder", self.text)
        self.assertIn("arrangement_options.json", self.text)
        self.assertNotIn("shape.json", self.text.split("## Full review")[0])

    def test_review_questions_replace_the_revision_file(self):
        text = self.text
        low = text.lower()
        self.assertIn("review_questions", text)
        self.assertIn("no report row blocks packaging", low)
        self.assertNotIn("16_work/revision.md", text)
        self.assertNotIn("craft_decisions.json", text)
        self.assertNotIn("audit_score.py", text)
        self.assertNotIn("references/judge.md", text)
        for bad in ("required repair", "must raise"):
            self.assertNotIn(bad, low)

    def test_corpus_is_visible_and_reusable(self):
        self.assertIn("corpus", self.lower)
        self.assertIn("source", self.lower)
        self.assertIn("provenance", self.lower)
        self.assertIn("references/corpus.md", self.text)

    def test_required_sections(self):
        for heading in (
            "# ABC Score Writer",
            "## Default loop",
            "## Worked half-line",
            "## Gates",
            "## Full review",
            "## Ground rules",
        ):
            self.assertIn(heading, self.text, heading)

    def test_no_docs_pointer(self):
        self.assertNotIn("docs/", self.text)

    def test_every_pointer_exists(self):
        sys.path.insert(0, os.path.join(BASE, "tests"))
        from support.skill_links import pointers
        for token in pointers(self.text):
            self.assertTrue(
                os.path.exists(os.path.join(BASE, token.rstrip("/"))), token)

    def test_no_false_fill_rules(self):
        for phrase in ("3, 4, or 2", "255/64", "Do NOT write scripts"):
            self.assertNotIn(phrase, self.text, phrase)

    def test_no_ceiling_cut_flags_or_recipes(self):
        for phrase in ("--keep-bars", "--allow-dense", "3 sung bars",
                       "3-plus-1", "change the bar count"):
            self.assertNotIn(phrase, self.text, phrase)


    def test_step_local_contract_keys_are_named(self):
        for phrase in ("min_seconds", "bar_budget", "style_terms", "where",
                       "assumptions", "line_bars", "shorter_line",
                       "beats_per_syllable", "rhythm_cells", "pitches",
                       "sections", "density", "rest_bars", "vocal_gaps"):
            self.assertIn(phrase, self.text, phrase)

    def test_step_local_contracts_are_not_only_at_the_end(self):
        loop = self.text.split("## Worked half-line", 1)[0]
        for phrase in ("style_terms` rows", "shorter_line", "rhythm_cells",
                       "rest_bars"):
            self.assertIn(phrase, loop, phrase)

    def test_role_line_and_craft_cards_are_named(self):
        for phrase in ("Roles:", "the model chooses", "counts, budgets",
                       "Craft cards",
                       "craft_cards.py show meter_tempo_choice",
                       "craft_cards.py show second_voice_character"):
            self.assertIn(phrase, self.text, phrase)
        for gone in ("independent judge", "craft_decisions.json",
                     "references/judge.md", "audit_score.py"):
            self.assertNotIn(gone, self.text, gone)

    def test_definition_of_done_is_current(self):
        for phrase in ("Passing mechanics is not acceptance",
                       "no report row blocks packaging"):
            self.assertIn(phrase, self.text, phrase)

    def test_frontmatter_matches_VERSION(self):
        with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
            version = f.read().strip()
        front = re.match(r"---\n(.*?)\n---", self.text, re.S).group(1)
        got = re.search(r'^\s+version:\s*"?([^"\n]+)"?\s*$', front,
                        re.M).group(1)
        self.assertEqual(got.strip(), version)
        self.assertNotRegex(front, r'(?m)^version:')


if __name__ == "__main__":
    unittest.main()
