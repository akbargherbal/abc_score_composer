#!/usr/bin/env python3
"""0.2.8 WP7: `compile_abc.py --check` is a dry run.

It reports every per-bar fill problem in one pass and the craft/variety card
without writing an ABC file or calling abc2midi.
"""

from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
SKELETON = os.path.join(ASSETS, "example_blueprint_skeleton.json")
FILL = os.path.join(ASSETS, "example_fill.json")
INTAKE = os.path.join(ASSETS, "example_intake.json")

sys.path.insert(0, SCRIPTS)
from craft_checks import analyse_craft  # noqa: E402


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


def check(*extra):
    return run([os.path.join(SCRIPTS, "compile_abc.py"),
                "--skeleton", SKELETON, "--fill", FILL,
                "--intake", INTAKE, "--check", *extra])


class CheckTests(unittest.TestCase):
    def test_check_reports_style_without_writing_abc(self):
        out = os.path.join(tempfile.mkdtemp(prefix="abc_check_"), "song.abc")
        p = check("-o", out)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("CHECK OK", p.stdout)
        self.assertIn("CRAFT", p.stdout)
        self.assertIn("VARIETY rhythm variety", p.stdout)
        self.assertFalse(os.path.exists(out), "--check must not write ABC")

    def test_check_collects_more_than_one_bar_error(self):
        fill = json.load(open(FILL, encoding="utf-8"))
        bad = copy.deepcopy(fill)
        rows = bad["fill"]["intro"]
        rows[0][0] = "1:1"                 # sums to 1 of 2 beats
        rows[1][0] = "1:1 b2:1 1:1"        # sums to 3 of 2 beats
        path = os.path.join(tempfile.mkdtemp(prefix="abc_badfill_"), "fill.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(bad, f)
        p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                 "--skeleton", SKELETON, "--fill", path,
                 "--intake", INTAKE, "--check"])
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn("CHECK FAILED", p.stdout)
        self.assertIn("bar_sum in intro bar 1", p.stdout)
        self.assertIn("bar_sum in intro bar 2", p.stdout)

    def test_check_json_has_craft_and_variety(self):
        p = check("--json")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        data = json.loads(p.stdout)
        self.assertTrue(data["ok"])
        self.assertIn("metrics", data["craft"])
        self.assertIn("rhythm_variety_whole", data["variety"]["metrics"])


class HoldBandTests(unittest.TestCase):
    def craft(self, band=None, melismatic_ceiling=None):
        events = ([{"type": "note", "dur": 1.0, "midi": 60}]
                  + [{"type": "note", "dur": 0.5, "midi": 62}
                     for _ in range(7)])
        bars = [{"events": events, "beats": 4.0}]
        meta = {} if band is None else {"hold_band": band}
        thresholds = (None if melismatic_ceiling is None else
                      {"long_note_share_max_melismatic": melismatic_ceiling})
        return analyse_craft(bars, [], {"tonic_pc": 2},
                             {"meta": meta}, thresholds)

    def test_default_ceiling_flags_twelve_percent(self):
        flags = [f for f in self.craft()["flags"] if "held" in f]
        self.assertEqual(len(flags), 1)
        self.assertIn("active ceiling is 10%", flags[0])

    def test_melismatic_band_uses_its_own_ceiling(self):
        flags = [f for f in self.craft("melismatic", 0.15)["flags"]
                 if "held" in f]
        self.assertEqual(flags, [])
        flagged = [f for f in self.craft("melismatic", 0.10)["flags"]
                   if "held" in f]
        self.assertEqual(len(flagged), 1)
        self.assertIn("melismatic", flagged[0])
        self.assertIn("active ceiling is 10%", flagged[0])

    def test_shipped_bands_are_equal(self):
        thresholds = json.load(open(
            os.path.join(ASSETS, "craft_thresholds.json"), encoding="utf-8"))
        th = thresholds["thresholds"]
        self.assertEqual(th["long_note_share_max_melismatic"],
                         th["long_note_share_max"])


if __name__ == "__main__":
    unittest.main()
