#!/usr/bin/env python3
"""0.3.2 hotfix: a form plan may never under-budget the words.

The failing 0.3.2 session wrote a shape that allocated too few bars for a
section.  ``intake_lyrics.py`` compressed the lines, ``author_fill.py`` could
never satisfy the impossible ``syl`` ranges, and the agent retried until the
token budget ran out.  These tests pin the three guards:

* ``scan-lyrics`` measures the words first;
* ``form-plan`` re-scans, grows an under-budgeted section, and mirrors the
  correction into ``shape.json``;
* strict intake still fails if a plan is shrunk by hand afterwards.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(BASE, "scripts", "paper.py")
INTAKE = os.path.join(BASE, "scripts", "intake_lyrics.py")

# Three bayts, six lines, 14-15 syllables.  The scanner budgets four bars per
# line, so a full verse needs 24 bars.
VERSE = """[Verse 1]
غَدَا طَاوِيًا يُعَارِضُ الرِّيحَ هَافِيًا
يَخُوتُ بِأَذْنَابِ الشِّعَابِ وَيُعْسِلُ...
فَلَمَّا لَوَاهُ الْقُوتُ مِنْ حَيْثُ أَمَّهُ
دَعَا فَأَجَابَتْهُ نَظَائِرُ نُحَّلُ...
مُهَلَّلَةٌ شِيبُ الْوُجُوهِ كَأَنَّهَا
قِدَاحٌ بِأَيْدِي يَاسِرٍ تَتَقَلْقَلُ...
"""

SHORT = """[Verse 1]
غَدَا طَاوِيًا يُعَارِضُ الرِّيحَ هَافِيًا
يَخُوتُ بِأَذْنَابِ الشِّعَابِ وَيُعْسِلُ...
"""


def run(args, cwd=BASE):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=cwd)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class LyricBudgetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name
        self.lyrics = os.path.join(self.dir, "lyrics.txt")
        with open(self.lyrics, "w", encoding="utf-8") as f:
            f.write(VERSE)

    def shape(self, sections):
        save(os.path.join(self.dir, "shape.json"),
             {"schema": "shape/1", "sections": sections})

    def form_plan(self):
        return run([PAPER, "form-plan", self.dir, "--apply"])

    def test_scan_lyrics_writes_a_real_budget(self):
        p = run([PAPER, "scan-lyrics", self.dir])
        self.assertEqual(p.returncode, 0, p.stderr)
        scan = load(os.path.join(self.dir, "lyrics_scan.json"))
        self.assertEqual(scan["schema"], "lyrics_scan/1")
        self.assertEqual(len(scan["lines"]), 6)
        self.assertTrue(all(line["est_bars"] == 4 for line in scan["lines"]))

    def test_form_plan_grows_an_under_budgeted_section(self):
        self.shape([{"id": "verse1", "name": "Verse 1", "kind": "verse",
                    "bars": 8, "vocal_bars": 8}])
        p = self.form_plan()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("verse1: vocal_bars 8 -> 24 (+16 bars)", p.stdout)

        plan = load(os.path.join(self.dir, "form_plan.json"))
        self.assertEqual(plan["sections"][0]["vocal_bars"], 24)
        self.assertEqual(plan["sections"][0]["bars"], 24)
        # The correction is mirrored, so shape and plan agree.
        shape = load(os.path.join(self.dir, "shape.json"))
        self.assertEqual(shape["sections"][0]["vocal_bars"], 24)
        self.assertEqual(shape["sections"][0]["bars"], 24)

    def test_form_plan_is_idempotent(self):
        self.shape([{"id": "verse1", "name": "Verse 1", "kind": "verse",
                    "bars": 8, "vocal_bars": 8}])
        self.assertEqual(self.form_plan().returncode, 0)
        p = self.form_plan()
        self.assertNotIn("-> 24", p.stdout)
        self.assertIn("already fits every section", p.stdout)

    def test_name_matches_when_id_differs(self):
        self.shape([{"id": "v1", "name": "Verse 1", "kind": "verse",
                    "bars": 8, "vocal_bars": 8}])
        p = self.form_plan()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("v1: vocal_bars 8 -> 24", p.stdout)

    def test_kind_fallback_matches_a_creative_name(self):
        self.shape([{"id": "opening", "name": "Opening", "kind": "verse",
                    "bars": 8, "vocal_bars": 8}])
        p = self.form_plan()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("opening: vocal_bars 8 -> 24", p.stdout)

    def test_form_plan_prefers_laid_out_lyrics(self):
        # lyrics_working.txt is the laid-out file once it exists; its shorter
        # verse must win over the raw lyrics.txt.
        with open(os.path.join(self.dir, "lyrics_working.txt"), "w",
                  encoding="utf-8") as f:
            f.write(SHORT)
        self.shape([{"id": "verse1", "name": "Verse 1", "kind": "verse",
                    "bars": 8, "vocal_bars": 8}])
        p = self.form_plan()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("scan of lyrics_working.txt", p.stdout)
        self.assertIn("already fits every section", p.stdout)

    def test_zero_vocal_bars_warns_instead_of_compressing(self):
        self.shape([{"id": "verse1", "name": "Verse 1", "kind": "verse",
                    "bars": 8, "vocal_bars": 0}])
        p = self.form_plan()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("match lyric words but have vocal_bars=0", p.stdout)

    def test_unmatched_vocal_section_warns(self):
        self.shape([{"id": "verse1", "name": "Verse 1", "kind": "verse",
                    "bars": 24, "vocal_bars": 24},
                   {"id": "chorus", "name": "Chorus", "kind": "chorus",
                    "bars": 8, "vocal_bars": 8}])
        p = self.form_plan()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("no scan section matches chorus", p.stdout)

    def test_strict_intake_fails_after_a_plan_is_shrunk_by_hand(self):
        self.shape([{"id": "verse1", "name": "Verse 1", "kind": "verse",
                    "bars": 8, "vocal_bars": 8}])
        self.assertEqual(self.form_plan().returncode, 0)

        plan_path = os.path.join(self.dir, "form_plan.json")
        plan = load(plan_path)
        plan["sections"][0].update(bars=6, vocal_bars=6)
        save(plan_path, plan)

        p = run([INTAKE, "--in", self.lyrics,
                 "-o", os.path.join(self.dir, "intake.json"),
                 "--skeleton", os.path.join(self.dir, "skeleton.json"),
                 "--form-plan", plan_path, "--strict-density"])
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn("below budget", p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
