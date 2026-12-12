#!/usr/bin/env python3
"""0.2.6 W1/W3/W5/W6: target comparison, gates and accepted style flags."""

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
TARGET = os.path.join(BASE, "tests", "fixtures", "target")
sys.path.insert(0, os.path.join(BASE, "scripts"))
sys.path.insert(0, os.path.join(BASE, "tests"))
from abc_common import DEFAULT_TARGETS  # noqa: E402
from support.plan_from_headers import write_plan_from_path  # noqa: E402
from validate_and_inspect import format_comparison  # noqa: E402


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


PROFILE = os.path.join(ASSETS, "target_profile.json")


def inspect(abc, report=None, strict=False, profile=True):
    args = [os.path.join(SCRIPTS, "validate_and_inspect.py"), abc, "--json"]
    if profile:
        args += ["--target-profile", PROFILE]
    if report:
        args += ["--report", report]
    if strict:
        args += ["--strict"]
    p = run(args)
    return json.loads(p.stdout)


class TargetCompareTests(unittest.TestCase):
    def test_reference_is_clean_and_candidate_shows_deltas(self):
        gold = os.path.join(TARGET, "lora", "goldfish_lora_2-4_74bpm.abc")
        card = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), gold]).stdout
        self.assertNotIn("TARGET matches profile", card)
        data = inspect(gold)
        self.assertEqual(data["target_deltas"], [])
        self.assertTrue(data["target_loaded"])
        bear = os.path.join(TARGET, "agent", "bear_agent_4-4_93bpm.abc")
        card = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), bear]).stdout
        # 0.2.18: the default card has no target comparison at all.
        self.assertNotIn("TARGET ", card)
        self.assertNotIn("ins_active", card)
        self.assertNotIn("chords", card)
        data_bear = inspect(bear)
        self.assertTrue(any(d["metric"] == "ins_active"
                            for d in data_bear["target_compare"]))
        self.assertTrue(any(d["metric"] == "chords" and not d["actionable"]
                            for d in data_bear["target_compare"]))
        verbose = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
                       bear, "--reviewer", "--target-profile",
                       PROFILE]).stdout
        self.assertIn("chords", verbose)
        self.assertIn("REFERENCE", verbose)

    def test_seconds_per_line_gates_with_a_report(self):
        tmp = tempfile.mkdtemp(prefix="abc_pace_")
        report_path = os.path.join(tmp, "report.json")
        report = json.load(open(os.path.join(ASSETS, "example_report.json"),
                                encoding="utf-8")) if os.path.exists(
            os.path.join(ASSETS, "example_report.json")) else None
        if report is None:
            p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                     os.path.join(ASSETS, "example_blueprint.json"),
                     "-o", os.path.join(tmp, "song.abc"),
                     "--report", report_path,
                     "--intake", os.path.join(ASSETS, "example_intake.json")])
            self.assertEqual(p.returncode, 0, p.stdout)
            report = json.load(open(report_path, encoding="utf-8"))
        report["line_map"] = report["line_map"][:-4]
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f)
        data = inspect(os.path.join(ASSETS, "example_song.abc"), report_path)
        self.assertTrue(any("s/line" in f for f in data["pace_flags"]),
                        data["pace_flags"])

    def test_accepted_style_flag_suppresses_delta(self):
        tmp = tempfile.mkdtemp(prefix="abc_accept_")
        bp = json.load(open(os.path.join(ASSETS, "example_blueprint.json"),
                            encoding="utf-8"))
        bp["meta"]["flag_exceptions"] = [
            {"flag": "step", "reason": "declared target trait"}]
        bp_path = os.path.join(tmp, "bp.json")
        with open(bp_path, "w", encoding="utf-8") as f:
            json.dump(bp, f)
        abc = os.path.join(tmp, "song.abc")
        rep = os.path.join(tmp, "song.report.json")
        p = run([os.path.join(SCRIPTS, "compile_abc.py"), bp_path, "-o", abc,
                 "--report", rep,
                 "--intake", os.path.join(ASSETS, "example_intake.json")])
        self.assertEqual(p.returncode, 0, p.stdout)
        data = inspect(abc, rep, strict=True)
        self.assertFalse(any(d.startswith("step ")
                             for d in data["reference_deltas"]))
        self.assertEqual(data["target_deltas"], [])
        self.assertTrue(any(f.startswith("ACCEPTED") for f in data["flags"]))

    def test_profile_is_not_loaded_by_default(self):
        bear = os.path.join(TARGET, "agent", "bear_agent_4-4_93bpm.abc")
        data = inspect(bear, profile=False)
        self.assertFalse(data["target_loaded"])
        self.assertEqual(data["target_compare"], [])
        self.assertEqual(data["reference_deltas"], [])
        self.assertEqual(data["target_deltas"], [])

    def test_target_defaults_drop_the_taste_bands(self):
        self.assertNotIn("vocal_span", DEFAULT_TARGETS)
        self.assertNotIn("call_response", DEFAULT_TARGETS)
        self.assertNotIn("maqam_fit", DEFAULT_TARGETS)
        self.assertEqual(DEFAULT_TARGETS, {})


class ComparisonDisplayTests(unittest.TestCase):
    def test_equal_two_decimal_strings_gain_decimals(self):
        value_txt, edge_txt = format_comparison(0.2296, 0.23)
        self.assertNotEqual(value_txt, edge_txt)
        self.assertEqual((value_txt, edge_txt), ("0.2296", "0.2300"))

    def test_normal_values_keep_two_decimals(self):
        self.assertEqual(format_comparison(0.21, 0.23), ("0.21", "0.23"))
        self.assertEqual(format_comparison(3, 4), ("3", "4"))


class RestRatioTests(unittest.TestCase):
    def test_sung_ratio_excludes_instrumental_bars(self):
        data = inspect(os.path.join(ASSETS, "example_song.abc"), profile=False)
        self.assertAlmostEqual(data["rest_ratio"], 0.287, places=2)
        self.assertAlmostEqual(data["rest_ratio_sung"], 0.109, places=2)


class CraftTargetTests(unittest.TestCase):
    def test_reference_has_no_register_or_chorus_flag(self):
        path = os.path.join(TARGET, "sectioned", "goldfish_sectioned.abc")
        data = inspect(path)
        self.assertEqual(data["craft"]["flags"], [])
        self.assertFalse(any("chorus is not above" in d
                             for d in data["diagnostics"]))


class IntakeStopTests(unittest.TestCase):
    def test_trailing_score_is_not_lyrics(self):
        tmp = tempfile.mkdtemp(prefix="abc_stop_")
        out = os.path.join(tmp, "intake.json")
        prompt = os.path.join(TARGET, "lyrics_only.txt")
        plan = write_plan_from_path(prompt, os.path.join(tmp, "plan.json"))
        p = run([os.path.join(SCRIPTS, "intake_lyrics.py"),
                 "--in", prompt, "-o", out, "--form-plan", plan])
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.load(open(out, encoding="utf-8"))
        self.assertEqual(data["totals"]["lines"], 28)
        self.assertEqual(data["totals"]["syllables"], 399)


class InfoCardTests(unittest.TestCase):
    def setUp(self):
        self.bear = os.path.join(TARGET, "agent", "bear_agent_4-4_93bpm.abc")

    def test_style_flags_are_printed_as_info(self):
        card = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
                    self.bear]).stdout
        # 0.2.18: the default card has no style measurement line at all.
        self.assertNotIn("CRAFT (info)", card)
        self.assertNotIn("PACE (info)", card)
        self.assertNotIn("VARIETY (info)", card)
        self.assertNotIn("CRAFT FLAGS", card)
        self.assertNotIn("VARIETY FLAGS", card)
        verbose = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
                       self.bear, "--verbose"]).stdout
        self.assertNotIn("VARIETY rhythm", verbose)
        reviewed = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
                        self.bear, "--reviewer"]).stdout
        self.assertIn("VARIETY", reviewed)
        data = inspect(self.bear)
        self.assertEqual(data["craft"]["flags"], [])
        self.assertTrue(any(d["metric"] == "syl/s" and not d["actionable"]
                            for d in data["target_compare"]))

    def test_measured_numbers_stay_in_json(self):
        data = inspect(self.bear)
        self.assertIn("step_ratio", data["bands"])
        self.assertGreater(len(data["target_compare"]), 0)
        self.assertTrue(data["variety_flags"])  # unchanged measurements

    def test_exit_codes_match_with_and_without_strict(self):
        for path in (self.bear, os.path.join(ASSETS, "example_song.abc"),
                     os.path.join(TARGET, "lora",
                                  "goldfish_lora_2-4_74bpm.abc")):
            plain = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), path])
            strict = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
                          path, "--strict"])
            self.assertEqual(plain.returncode, strict.returncode, path)

    def test_target_edited_is_still_a_fix_me_flag(self):
        tmp = tempfile.mkdtemp(prefix="abc_edited_card_")
        path = os.path.join(tmp, "song.abc")
        with open(os.path.join(ASSETS, "example_song.abc"), encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        # Report with a hand-edited target, which must remain visible.
        import json
        rep = json.load(open(os.path.join(
            BASE, "tests", "fixtures", "golden_0_2_8", "example",
            "song.report.json"), encoding="utf-8"))
        rep["meta"]["targets"]["max_phrase_seconds"] = 14
        rep_path = os.path.join(tmp, "report.json")
        with open(rep_path, "w", encoding="utf-8") as f:
            json.dump(rep, f)
        card = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), path,
                    "--report", rep_path]).stdout
        self.assertIn("TARGET edited", card)
        self.assertNotIn("OK ", card)


if __name__ == "__main__":
    unittest.main(verbosity=2)
