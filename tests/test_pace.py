#!/usr/bin/env python3
"""0.2.8 WP2: PACE forecast with a concrete fix."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(BASE, "tests"))
from abc_common import pace_fix  # noqa: E402
from support.plan_from_headers import write_plan_from_path  # noqa: E402


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


class PaceFixTests(unittest.TestCase):
    def test_default_two_four_form(self):
        fix = pace_fix(6.49, 74, (2, 4), 6.52)
        self.assertIn("add 1 bar per lyric line (2 per bayt)", fix)
        self.assertIn("tempo <= 73", fix)

    def test_no_advice_inside_the_band(self):
        self.assertIsNone(pace_fix(7.94, 74, (2, 4), 6.52))

    def test_intake_default_output_has_no_pace_forecast(self):
        tmp = tempfile.mkdtemp(prefix="abc_pace_")
        prompt = os.path.join(tmp, "prompt.txt")
        with open(prompt, "w", encoding="utf-8") as f:
            f.write("74 BPM\n[Verse 1]\n"
                    "يا ليلُ يا ليلُ يا ليلُ يا ليلُ...\n")
        plan = write_plan_from_path(prompt, os.path.join(tmp, "plan.json"))
        p = run([os.path.join(SCRIPTS, "intake_lyrics.py"), "--in", prompt,
                 "-o", os.path.join(tmp, "intake.json"),
                 "--skeleton", os.path.join(tmp, "skel.json"),
                 "--form-plan", plan])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("PACE", p.stdout)
        self.assertNotIn("s/line", p.stdout)

    def test_inspector_repeats_the_fix(self):
        tmp = tempfile.mkdtemp(prefix="abc_pace_rep_")
        rep = os.path.join(tmp, "report.json")
        p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                 os.path.join(ASSETS, "example_blueprint.json"),
                 "-o", os.path.join(tmp, "song.abc"), "--report", rep,
                 "--intake", os.path.join(ASSETS, "example_intake.json")])
        self.assertEqual(p.returncode, 0, p.stdout)
        data = json.load(open(rep, encoding="utf-8"))
        data["line_map"] = data["line_map"] * 2  # halve s/line
        with open(rep, "w", encoding="utf-8") as f:
            json.dump(data, f)
        p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
                 os.path.join(ASSETS, "example_song.abc"), "--report", rep,
                 "--json", "--target-profile",
                 os.path.join(ASSETS, "target_profile.json")])
        flags = json.loads(p.stdout)["pace_flags"]
        self.assertTrue(any("add" in f and "tempo <= " in f for f in flags),
                        flags)


if __name__ == "__main__":
    unittest.main(verbosity=2)
