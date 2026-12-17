#!/usr/bin/env python3
"""0.3.10 W2: a line below its scan bar floor is an error, not a warning.

The form plan carries `line_bars` from the scan's per-line `est_bars`. Intake
allocates each line at least its budget, records the result, and exits 1 if a
plan or section is short. There is no density waiver; `--strict-density` stays
as a compatible no-op.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTAKE = os.path.join(BASE, "scripts", "intake_lyrics.py")
REVIEW_LYRICS = os.path.join(BASE, "tests", "fixtures", "review_0_3_4",
                             "lyrics.txt")

LYRICS = """[Verse 1]
غَدَا طَاوِيًا يُعَارِضُ الرِّيحَ هَافِيًا
يَخُوتُ بِأَذْنَابِ الشِّعَابِ وَيُعْسِلُ...
فَلَمَّا لَوَاهُ الْقُوتُ مِنْ حَيْثُ أَمَّهُ
دَعَا فَأَجَابَتْهُ نَظَائِرُ نُحَّلُ...
مُهَلَّلَةٌ شِيبُ الْوُجُوهِ كَأَنَّهَا
قِدَاحٌ بِأَيْدِي يَاسِرٍ تَتَقَلْقَلُ...
"""

MIXED = """[Verse 1]
غَدَا طَاوِيًا
يَخُوتُ بِأَذْنَابِ الشِّعَابِ
"""


class DensityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name
        self.lyrics = os.path.join(self.dir, "lyrics.txt")
        with open(self.lyrics, "w", encoding="utf-8") as f:
            f.write(LYRICS)
        self.plan = os.path.join(self.dir, "form_plan.json")
        self.out = os.path.join(self.dir, "intake.json")
        self.skeleton = os.path.join(self.dir, "skeleton.json")

    def write_plan(self, sections, line_bars=None):
        data = {"schema": "form_plan/1", "sections": sections}
        if line_bars is not None:
            data["line_bars"] = line_bars
        with open(self.plan, "w", encoding="utf-8") as f:
            json.dump(data, f)
        return self.plan

    def plan_with(self, bars, line_bars=None):
        sec = {"id": "verse_1", "kind": "verse", "source": "verse_1",
               "bars": bars, "vocal_bars": bars}
        return self.write_plan([sec], line_bars)

    def run_intake(self, *flags):
        return subprocess.run(
            [sys.executable, INTAKE, "--in", self.lyrics,
             "--form-plan", self.plan, "-o", self.out,
             "--skeleton", self.skeleton, *flags],
            capture_output=True, text=True, cwd=BASE)

    def load(self):
        with open(self.out, encoding="utf-8") as f:
            return json.load(f)

    def test_compressed_plan_is_a_hard_error(self):
        self.plan_with(6)
        p = self.run_intake()
        self.assertEqual(p.returncode, 1)
        data = self.load()
        errors = data["density"]["errors"]
        self.assertEqual(len(errors), 6)
        self.assertEqual([e["bars"] for e in errors], [1] * 6)
        self.assertEqual([e["budget"] for e in errors], [4] * 6)
        self.assertEqual(data["density"]["warnings"], [])
        self.assertNotIn("allowed", data["density"])
        self.assertIn("[density] verse_1.L1:", p.stdout)
        self.assertIn("budget is 4 bars", p.stdout)
        self.assertIn("below budget", p.stderr)

    def test_strict_density_is_the_same_compatibility_noop(self):
        self.plan_with(6)
        p = self.run_intake("--strict-density")
        self.assertEqual(p.returncode, 1)
        data = self.load()
        self.assertEqual(len(data["density"]["errors"]), 6)
        self.assertNotIn("allowed", data["density"])
        self.assertIn("below budget", p.stderr)

    def test_allow_dense_is_gone(self):
        self.plan_with(24)
        p = self.run_intake("--allow-dense", "owner asked for a short verse")
        self.assertEqual(p.returncode, 2)
        self.assertIn("unrecognized arguments: --allow-dense",
                      p.stderr)
        self.assertFalse(os.path.exists(self.out))

    def test_a_budgeted_plan_is_quiet(self):
        self.plan_with(24)
        p = self.run_intake("--strict-density")
        self.assertEqual(p.returncode, 0, p.stderr)
        data = self.load()
        self.assertEqual(data["density"]["warnings"], [])
        self.assertEqual(data["density"]["errors"], [])
        self.assertEqual(len(data["line_bars"]), 6)
        self.assertEqual(list(data["line_bars"].values()), [4] * 6)
        self.assertNotIn("[density]", p.stdout)

    def test_plan_line_bars_below_the_scan_floor_is_an_error(self):
        ids = [f"verse_1.L{i}" for i in range(1, 7)]
        line_bars = {lid: 4 for lid in ids}
        line_bars["verse_1.L1"] = 3
        self.plan_with(24, line_bars)
        p = self.run_intake()
        self.assertEqual(p.returncode, 1)
        data = self.load()
        rows = data["density"]["errors"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["line"], "verse_1.L1")
        self.assertEqual(rows[0]["bars"], 3)
        self.assertEqual(rows[0]["budget"], 4)
        # The line still receives its scan floor in the skeleton.
        self.assertEqual(data["line_bars"]["verse_1.L1"], 4)

    def test_mixed_lines_follow_line_bars_not_syllable_share(self):
        with open(self.lyrics, "w", encoding="utf-8") as f:
            f.write(MIXED)
        self.write_plan([{
            "id": "verse_1", "kind": "verse", "source": "verse_1",
            "bars": 8, "vocal_bars": 8,
        }], {"verse_1.L1": 2, "verse_1.L2": 6})
        p = self.run_intake()
        self.assertEqual(p.returncode, 0, p.stderr)
        data = self.load()
        self.assertEqual(data["line_bars"],
                         {"verse_1.L1": 2, "verse_1.L2": 6})
        self.assertEqual(data["density"]["errors"], [])
        skel = json.load(open(self.skeleton, encoding="utf-8"))
        counts = {}
        for bar in skel["sections"][0]["bars"]:
            m = re.match(r"@([^:]+):", str(bar.get("syl") or ""))
            if m:
                counts[m.group(1)] = counts.get(m.group(1), 0) + 1
        self.assertEqual(counts, {"verse_1.L1": 2, "verse_1.L2": 6})

    def test_a_five_bar_line_keeps_five_skeleton_bars(self):
        lyrics = os.path.join(self.dir, "review.txt")
        with open(REVIEW_LYRICS, encoding="utf-8") as src, \
                open(lyrics, "w", encoding="utf-8") as dst:
            dst.write(src.read())
        self.lyrics = lyrics
        self.write_plan([
            {"id": "verse_1", "kind": "verse", "source": "verse_1",
             "bars": 40, "vocal_bars": 40},
            {"id": "chorus", "kind": "chorus", "source": "chorus",
             "bars": 10, "vocal_bars": 10},
            {"id": "verse_2", "kind": "verse", "source": "verse_2",
             "bars": 40, "vocal_bars": 40},
            {"id": "chorus_2", "kind": "chorus", "source": "chorus_2",
             "bars": 10, "vocal_bars": 10},
            {"id": "bridge", "kind": "bridge", "source": "bridge",
             "bars": 10, "vocal_bars": 10},
            {"id": "outro", "kind": "outro", "source": "outro",
             "bars": 10, "vocal_bars": 10},
        ])
        p = self.run_intake()
        self.assertEqual(p.returncode, 0, p.stderr)
        data = self.load()
        self.assertEqual(len(data["line_bars"]), 24)
        self.assertTrue(all(v == 5 for v in data["line_bars"].values()))
        skel = json.load(open(self.skeleton, encoding="utf-8"))
        counts = {}
        for sec in skel["sections"]:
            for bar in sec.get("bars") or []:
                m = re.match(r"@([^:]+):", str(bar.get("syl") or ""))
                if m:
                    counts[m.group(1)] = counts.get(m.group(1), 0) + 1
        self.assertEqual(len(counts), 24)
        self.assertTrue(all(v == 5 for v in counts.values()), counts)

    def test_scan_does_not_build_density(self):
        scan = os.path.join(self.dir, "scan.json")
        p = subprocess.run(
            [sys.executable, INTAKE, "--scan", self.lyrics, "-o", scan],
            capture_output=True, text=True, cwd=BASE)
        self.assertEqual(p.returncode, 0, p.stderr)
        with open(scan, encoding="utf-8") as f:
            data = json.load(f)
        self.assertNotIn("density", data)


if __name__ == "__main__":
    unittest.main()
