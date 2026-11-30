#!/usr/bin/env python3
"""0.2.8 WP8: flags name the bars responsible, with full lists under --verbose."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
BEAR = os.path.join(BASE, "tests", "fixtures", "target", "agent",
                    "bear_agent_4-4_93bpm.abc")
EXAMPLE = os.path.join(ASSETS, "example_song.abc")


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


def inspect(path, *extra):
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), path, "--json",
             *extra])
    return json.loads(p.stdout)


class FlagLocationTests(unittest.TestCase):
    def test_rhythm_and_long_note_flags_name_bars(self):
        data = inspect(BEAR)
        deltas = {d["metric"]: d["text"] for d in data["target_compare"]}
        self.assertIn("bars", deltas["rhythm_variety"])
        self.assertTrue(any("bars" in f for f in data["craft"]["flags"]))
        self.assertTrue(any("bars=" in f for f in data["variety_flags"]))

    def test_step_and_repeat_deltas_name_bars(self):
        data = inspect(EXAMPLE)
        deltas = {d["metric"]: d["text"] for d in data["target_compare"]}
        self.assertIn("bars", deltas["step"])
        self.assertIn("bars", deltas["repeat"])
        compact = deltas["step"].split("bars=", 1)[1].split(";")[0]
        self.assertLessEqual(len(compact.split(",")), 7)

    def test_json_carries_full_locations_and_verbose_prints_them(self):
        data = inspect(BEAR)
        locs = data["flag_locations"]
        self.assertIn("rhythm_variety", locs)
        self.assertIn("long_note", locs)
        self.assertGreater(len(locs["rhythm_variety"]), 0)
        verbose = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
                       BEAR, "--verbose"]).stdout
        self.assertIn("LOCATIONS (full)", verbose)


if __name__ == "__main__":
    unittest.main()
