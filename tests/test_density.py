#!/usr/bin/env python3
"""0.3.2 W1: a form plan may not silently compress a lyric line.

The line already carries a lyric-driven bar budget (`est_bars`).  This test
builds a six-line verse and asks a plan for one bar per line, then for four.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTAKE = os.path.join(BASE, "scripts", "intake_lyrics.py")

LYRICS = """[Verse 1]
غَدَا طَاوِيًا يُعَارِضُ الرِّيحَ هَافِيًا
يَخُوتُ بِأَذْنَابِ الشِّعَابِ وَيُعْسِلُ...
فَلَمَّا لَوَاهُ الْقُوتُ مِنْ حَيْثُ أَمَّهُ
دَعَا فَأَجَابَتْهُ نَظَائِرُ نُحَّلُ...
مُهَلَّلَةٌ شِيبُ الْوُجُوهِ كَأَنَّهَا
قِدَاحٌ بِأَيْدِي يَاسِرٍ تَتَقَلْقَلُ...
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

    def plan_with(self, bars):
        with open(self.plan, "w", encoding="utf-8") as f:
            json.dump({"schema": "form_plan/1", "sections": [
                {"id": "verse_1", "kind": "verse", "source": "verse_1",
                 "bars": bars}]}, f)
        return self.plan

    def run_intake(self, *flags):
        return subprocess.run(
            [sys.executable, INTAKE, "--in", self.lyrics,
             "--form-plan", self.plan, "-o", self.out,
             "--skeleton", self.skeleton, *flags],
            capture_output=True, text=True, cwd=BASE)

    def load(self):
        with open(self.out, encoding="utf-8") as f:
            return json.load(f)

    def test_compressed_plan_warns_on_every_line(self):
        self.plan_with(6)
        p = self.run_intake()
        self.assertEqual(p.returncode, 0, p.stderr)
        data = self.load()
        warnings = data["density"]["warnings"]
        self.assertEqual(len(warnings), 6)
        self.assertEqual([w["bars"] for w in warnings], [1] * 6)
        self.assertEqual([w["budget"] for w in warnings], [4] * 6)
        self.assertIn("[density] verse_1.L1:", p.stdout)
        self.assertIn("budget is 4 bars", p.stdout)
        self.assertEqual(data["density"]["errors"], [])

    def test_strict_density_fails(self):
        self.plan_with(6)
        p = self.run_intake("--strict-density")
        self.assertEqual(p.returncode, 1)
        data = self.load()
        self.assertEqual(len(data["density"]["errors"]), 6)
        self.assertIsNone(data["density"]["allowed"])
        self.assertIn("below budget", p.stderr)

    def test_allow_dense_records_the_reason(self):
        self.plan_with(6)
        p = self.run_intake("--strict-density", "--allow-dense",
                            "owner asked for a short verse")
        self.assertEqual(p.returncode, 0, p.stderr)
        data = self.load()
        self.assertEqual(data["density"]["errors"], [])
        self.assertEqual(data["density"]["allowed"],
                         "owner asked for a short verse")
        self.assertIn("[density] allowed: owner asked for a short verse",
                      p.stdout)

    def test_a_budgeted_plan_is_quiet(self):
        self.plan_with(24)
        p = self.run_intake("--strict-density")
        self.assertEqual(p.returncode, 0, p.stderr)
        data = self.load()
        self.assertEqual(data["density"]["warnings"], [])
        self.assertNotIn("[density]", p.stdout)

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
