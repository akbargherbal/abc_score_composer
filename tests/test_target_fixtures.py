#!/usr/bin/env python3
"""0.2.5: the LoRA target fixtures define the pace, density and variety bands."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
TARGET = os.path.join(BASE, "tests", "fixtures", "target")
ASSETS = os.path.join(BASE, "assets")
sys.path.insert(0, SCRIPTS)

LORA = (
    "goldfish_lora_2-4_74bpm.abc",
    "hog_lora_2-4_75bpm.abc",
    "shellfish_lora_4-4_77bpm.abc",
    "vulture_lora_2-4_70bpm.abc",
)
BEAR = "bear_agent_4-4_93bpm.abc"


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


def inspect(path):
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), path, "--json"])
    assert p.returncode == 0, p.stdout + p.stderr
    return json.loads(p.stdout), p.stdout


class TargetFixtureTests(unittest.TestCase):
    def test_lora_fixtures_raise_no_target_flag(self):
        for name in LORA:
            with self.subTest(name=name):
                path = os.path.join(TARGET, "lora", name)
                data, _ = inspect(path)
                self.assertTrue(data["ok"])
                self.assertFalse([f for f in data["craft"]["flags"]
                                  if "of vocal notes are held for" in f])
                self.assertEqual(data["pace_flags"], [])
                self.assertFalse([f for f in data["variety_flags"]
                                  if "whole-song" in f])
                # W3: corpus-band notes are informational, never on the card.
                card = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
                            path]).stdout
                self.assertNotIn("corpus p10-p90", card)
                self.assertNotIn("PACE", card)

    def test_agent_fixture_raises_variety_only(self):
        # 0.2.13 measures long notes in seconds and treats an estimated
        # syllable count as advisory, so the bear's only remaining style
        # defect is whole-song rhythm variety.
        data, card = inspect(os.path.join(TARGET, "agent", BEAR))
        self.assertFalse(any("of vocal notes are held for" in f
                             for f in data["craft"]["flags"]), card)
        self.assertEqual(data["pace_flags"], [], card)
        self.assertTrue(any("whole-song" in f
                            for f in data["variety_flags"]), card)

    def test_profile_regenerates_from_fixtures_except_step_band(self):
        p = run([os.path.join(SCRIPTS, "measure_targets.py"),
                 "--abc-dir", os.path.join(TARGET, "lora"),
                 "--lyrics", os.path.join(TARGET, "lyrics_only.txt"),
                 "--sectioned", os.path.join(TARGET, "sectioned",
                                             "goldfish_sectioned.abc"),
                 "--json"])
        self.assertEqual(p.returncode, 0, p.stderr)
        with open(os.path.join(ASSETS, "target_profile.json"),
                  encoding="utf-8") as f:
            shipped = json.load(f)
        regenerated = json.loads(p.stdout)
        # 0.2.13 S2.1: step_ratio_max is set from the 22 rated fixtures (the
        # midpoint of the measured good/weak gap), not from the four LoRA
        # takes, so measure_targets.py cannot reproduce that one band.
        # 0.2.18: prose `why` fields are documentation, and the range gate comes
        # from the 177 liked reference, so neither is regenerated from four
        # fixture files.  Compare the numeric shape.
        for profile in (shipped, regenerated):
            profile["bands"].pop("step_ratio_max")
            profile["bands"].pop("contour_overlap_max", None)
            for band in profile["bands"].values():
                band.pop("why", None)
            for key in ("vocal_range", "vocal_range_default", "vocal_range_why",
                        "progression_why"):
                profile["defaults"].pop(key, None)
            for entry in profile["progression_by_maqam"].values():
                entry.pop("why", None)
            profile.pop("why", None)
            profile["duration_window"].pop("why", None)
        self.assertEqual(regenerated, shipped)

    def test_profile_is_provisional_with_named_sources(self):
        with open(os.path.join(ASSETS, "target_profile.json"),
                  encoding="utf-8") as f:
            profile = json.load(f)
        self.assertEqual(profile["status"], "provisional")
        self.assertEqual(profile["schema"], "target_profile/2")
        self.assertEqual(profile["version"], "0.2.6")
        self.assertEqual(set(profile["source"]), set(LORA))
        self.assertIn("why", profile)
        for band in profile["bands"].values():
            self.assertIn("why", band)
        self.assertEqual(profile["defaults"]["meter"], "2/4")
        self.assertEqual(profile["defaults"]["tempo"], 74)
        self.assertEqual(profile["defaults"]["vocal_range"], [51, 91])
        self.assertEqual(profile["defaults"]["vocal_span_max"], 24)
        self.assertLessEqual(profile["bands"]["long_note_share_max"]["max"], 0.15)
        self.assertGreaterEqual(profile["bands"]["rhythm_variety_min"]["min"], 0.25)
        for key in ("step_ratio_max", "leap_ratio_max", "repeat_ratio_min",
                    "rest_ratio_min", "ins_active_max", "chord_distinct_min"):
            self.assertIn(key, profile["bands"])
        self.assertNotIn("ins_under_vocal_max", profile["bands"])
        self.assertNotIn("call_response_min", profile["bands"])
        self.assertEqual(profile["metrics"]["section_lengths"]["status"], "measured")
        self.assertEqual(profile["metrics"]["verse_median"]["n"], 1)
        self.assertEqual(profile["metrics"]["verse_median"]["evidence"], "one_file")
        self.assertAlmostEqual(profile["metrics"]["chorus_peak"]["max"], 86)


if __name__ == "__main__":
    unittest.main(verbosity=2)
