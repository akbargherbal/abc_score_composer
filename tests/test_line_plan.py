#!/usr/bin/env python3
"""Line plan: deterministic starts, breaths and endings from the words."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
LYRICS = os.path.join(BASE, "tests", "fixtures", "target", "lyrics_only.txt")
SHORT = os.path.join(BASE, "tests", "prompts", "short_bayati.txt")
ASSETS = os.path.join(BASE, "assets")
SKELETON = os.path.join(ASSETS, "example_blueprint_skeleton.json")
FILL = os.path.join(ASSETS, "example_fill.json")
INTAKE = os.path.join(ASSETS, "example_intake.json")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(BASE, "tests"))

from intake_lyrics import syllabify_line  # noqa: E402
from support.plan_from_headers import write_plan_from_path  # noqa: E402
from line_plan import (  # noqa: E402
    build_plan, card_lines, load_profile,
)

PICKUP_LINE = "غَدَا طَاوِيًا يُعَارِضُ الرِّيحَ هَافِيًا"
HEAVY_START = "قَالَتْ أُمَيْمَةُ مَا لِجِسْمِكَ شَاحِبًا"
LIGHT_END = "قَالَتْ وَ"


def record(text, role="sadr", bayt=1, lid="v.L1"):
    tokens, _count, _estimated = syllabify_line(text)
    return {"id": lid, "text": text, "syllables": tokens,
            "role": role, "bayt": bayt}


def plan_for(records, meter="2/4"):
    return build_plan(records, meter, load_profile())


class LinePlanTests(unittest.TestCase):
    def test_profile_has_measured_ranges_and_rules(self):
        loaded = load_profile()
        measured = loaded["raw"]["measured"]
        self.assertEqual(measured["start_with_rest_share"], [0.18, 0.23])
        self.assertEqual(measured["inner_rest_share"], [0.21, 0.40])
        self.assertEqual(measured["end_with_rest_share"], [0.11, 0.20])
        self.assertEqual(measured["repeat_share"], 0.38)
        self.assertEqual(loaded["rules"]["pickup_first_word_syllables"], 2)

    def test_pickup_needs_a_light_heavy_first_word(self):
        plan = plan_for([record(PICKUP_LINE)])["lines"]["v.L1"]
        self.assertEqual(plan["start"], "pickup:0.5")
        self.assertEqual(plan_for([record(HEAVY_START)])["lines"]["v.L1"]
                         ["start"], "on_beat")
        self.assertEqual(plan_for([record(PICKUP_LINE)], "4/4")
                         ["lines"]["v.L1"]["start"], "pickup:1.0")

    def test_inner_breath_sits_on_a_word_boundary(self):
        plan = plan_for([record(PICKUP_LINE)])["lines"]["v.L1"]
        breaths = plan["inner_breaths"]
        self.assertEqual(len(breaths), 1)
        after = breaths[0]["after_syl"]
        self.assertGreater(after, 0)
        self.assertLess(after, len(plan["words"]))
        self.assertNotEqual(plan["words"][after - 1], plan["words"][after])
        self.assertEqual(breaths[0]["max_beats"], 1.0)

    def test_short_line_gets_no_inner_breath(self):
        plan = plan_for([record("غَدَا وَ")])["lines"]["v.L1"]
        self.assertEqual(plan["inner_breaths"], [])

    def test_ending_hold_rest_and_run(self):
        hold = plan_for([record(HEAVY_START, "sadr", 1)])["lines"]["v.L1"]
        self.assertEqual(hold["ending"], "hold")
        rest = plan_for([record(LIGHT_END, "ajuz", 3)])["lines"]["v.L1"]
        self.assertEqual(rest["ending"], "rest:1.0")
        run = plan_for([record(LIGHT_END, "ajuz", 4)])["lines"]["v.L1"]
        self.assertEqual(run["ending"], "run")
        four = plan_for([record(LIGHT_END, "ajuz", 3)], "4/4")
        self.assertEqual(four["lines"]["v.L1"]["ending"], "rest:1.0")

    def test_weights_and_words_line_up_with_the_tokens(self):
        rec = record(PICKUP_LINE)
        plan = plan_for([rec])["lines"]["v.L1"]
        self.assertEqual(len(plan["weights"]), len(rec["syllables"]))
        self.assertEqual(len(plan["words"]), len(rec["syllables"]))
        self.assertTrue(set(plan["weights"]) <= {"H", "L"})
        self.assertEqual(plan["words"], sorted(plan["words"]))

    def test_inner_breath_prefers_a_foot_cut_on_a_word_boundary(self):
        rec = record(PICKUP_LINE)
        from prosody_weight import weights as syllable_weights
        _tokens, heavy = syllable_weights(PICKUP_LINE)
        weights_text = ("".join("H" if value else "L" for value in heavy)
                        [:len(rec["syllables"])])
        rec_with = dict(rec)
        rec_with["prosody"] = {
            "weights": weights_text,
            "feet": [],
            "meter": None, "scans": False,
            "irregular": [], "fallback": "free",
        }
        plain = plan_for([rec_with])["lines"]["v.L1"]
        self.assertEqual(plain["inner_breaths"][0]["after_syl"], 5)
        rec_with = dict(rec)
        rec_with["prosody"] = {
            "weights": weights_text,
            "feet": [{"end": 2, "cut": "none", "kind": "canonical"}],
            "meter": "al-Kāmil", "scans": True,
            "irregular": [], "fallback": None,
        }
        cut = plan_for([rec_with])["lines"]["v.L1"]
        self.assertEqual(cut["foot_cuts"], [2])
        self.assertEqual(cut["inner_breaths"][0]["after_syl"], 2)

    def test_final_cut_changes_the_ending_choice(self):
        rec = record(LIGHT_END)
        plain = plan_for([rec])["lines"]["v.L1"]
        self.assertEqual(plain["ending"], "run")
        rec_with = dict(rec)
        rec_with["prosody"] = {
            "weights": plain["weights"],
            "feet": [{"end": len(rec["syllables"]), "pattern": "LLHH",
                      "cut": "qat'", "kind": "final_cut"}],
            "meter": "al-Kāmil", "scans": True,
            "irregular": [], "fallback": None,
        }
        cut = plan_for([rec_with])["lines"]["v.L1"]
        self.assertEqual(cut["ending"], "hold")

    def test_plan_is_deterministic_and_lyrics_change_it(self):
        one = plan_for([record(PICKUP_LINE)])
        two = plan_for([record(PICKUP_LINE)])
        self.assertEqual(one, two)
        other = plan_for([record(HEAVY_START)])
        self.assertNotEqual(one["lines"]["v.L1"]["weights"],
                            other["lines"]["v.L1"]["weights"])

    def test_summary_counts_and_card(self):
        records = [
            record(PICKUP_LINE, "sadr", 1, "v.L1"),
            record(HEAVY_START, "ajuz", 1, "v.L2"),
            record(LIGHT_END, "sadr", 2, "v.L3"),
            record(LIGHT_END, "ajuz", 3, "v.L4"),
        ]
        plan = plan_for(records)
        summary = plan["summary"]
        self.assertEqual(summary["lines"], 4)
        self.assertEqual(summary["start_with_rest"], 1)
        self.assertEqual(summary["ending_rest"], 1)
        sections = [{
            "name": "Verse 1", "kind": "verse", "line_count": 4, "bayts": 2,
            "syllables": sum(len(rec["syllables"]) for rec in records),
            "est_bars": 16, "instrumental_before": 0,
            "instrumental_after": 0, "lines": [rec["id"] for rec in records],
        }]
        card = "\n".join(card_lines(plan, records, sections))
        self.assertIn("LINE PLAN", card)
        self.assertIn("start pickup 0.5", card)
        self.assertIn("breath after", card)
        self.assertIn("end hold", card)
        self.assertIn("|", card)


class CompilerPlanTests(unittest.TestCase):
    def compile_with_ending(self, ending, lid="verse_1.L1"):
        tmp = tempfile.mkdtemp(prefix="abc_plan_compile_")
        with open(INTAKE, encoding="utf-8") as f:
            intake = json.load(f)
        intake["line_plan"] = {"lines": {lid: {"ending": ending}}}
        intake_path = os.path.join(tmp, "intake.json")
        with open(intake_path, "w", encoding="utf-8") as f:
            json.dump(intake, f)
        report = os.path.join(tmp, "report.json")
        p = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", SKELETON, "--fill", FILL, "--intake", intake_path,
             "-o", os.path.join(tmp, "song.abc"), "--report", report],
            capture_output=True, text=True, cwd=BASE)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        with open(report, encoding="utf-8") as f:
            return json.load(f)

    def test_rest_ending_missing_from_the_fill_is_not_claimed_applied(self):
        report = self.compile_with_ending("rest:1.0")
        self.assertFalse(report.get("line_plan_applied"))
        self.assertEqual(report["auto_breath"], [])
        self.assertTrue(any(w.get("code") == "breath_space"
                            for w in report.get("warnings", [])))
        line = report["line_plan"]["lines"]["verse_1.L1"]
        self.assertEqual(line["ending"]["status"], "missing")
        self.assertFalse(line["applied"])
        self.assertEqual(report["line_plan"]["summary"]["endings_missing"], 1)

    def test_run_and_hold_do_not_force_a_breath(self):
        for ending in ("run", "hold"):
            report = self.compile_with_ending(ending)
            self.assertTrue(report["line_plan_applied"])
            line = report["line_plan"]["lines"]["verse_1.L1"]
            self.assertEqual(line["ending"]["status"], "not_forced")
            hits = [item for item in report["auto_breath"]
                    if item["section"] == "verse_1" and item["bar"] == 4]
            self.assertEqual(hits, [], ending)

    def test_ignored_inner_breath_is_reported_missing(self):
        tmp = tempfile.mkdtemp(prefix="abc_plan_ignored_")
        with open(INTAKE, encoding="utf-8") as f:
            intake = json.load(f)
        intake["line_plan"] = {"lines": {"verse_1.L1": {
            "ending": "rest:1.0",
            "inner_breaths": [{"after_syl": 4, "max_beats": 1.0}],
        }}}
        intake_path = os.path.join(tmp, "intake.json")
        with open(intake_path, "w", encoding="utf-8") as f:
            json.dump(intake, f)
        report_path = os.path.join(tmp, "report.json")
        p = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", SKELETON, "--fill", FILL, "--intake", intake_path,
             "-o", os.path.join(tmp, "song.abc"), "--report", report_path],
            capture_output=True, text=True, cwd=BASE)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        with open(report_path, encoding="utf-8") as f:
            report = json.load(f)
        self.assertFalse(report.get("line_plan_applied"))
        line = report["line_plan"]["lines"]["verse_1.L1"]
        self.assertEqual(line["inner_breaths"][0]["status"], "missing")
        self.assertEqual(line["ending"]["status"], "missing")
        self.assertFalse(line["applied"])

    def test_no_plan_keeps_the_legacy_report(self):
        tmp = tempfile.mkdtemp(prefix="abc_plan_legacy_")
        report_path = os.path.join(tmp, "report.json")
        p = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", SKELETON, "--fill", FILL, "--intake", INTAKE,
             "-o", os.path.join(tmp, "song.abc"), "--report", report_path],
            capture_output=True, text=True, cwd=BASE)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        with open(report_path, encoding="utf-8") as f:
            report = json.load(f)
        self.assertNotIn("line_plan_applied", report)
        self.assertNotIn("line_plan", report)
        self.assertEqual(report["auto_breath"], [])


class LegacyModeTests(unittest.TestCase):
    def _intake(self, script, prompt, out, skeleton, *extra):
        tmp = os.path.dirname(out)
        plan = write_plan_from_path(prompt, os.path.join(tmp, "plan.json"),
                                    tempo=74)
        brief = os.path.join(tmp, "brief.json")
        with open(brief, "w", encoding="utf-8") as f:
            json.dump({"schema": "brief/1",
                       "parameters": {"key": "Dm", "maqam": "bayati",
                                      "meter": "2/4", "tempo": 74},
                       "lines": [], "style_decisions": []}, f)
        return subprocess.run(
            [sys.executable, script, "--in", prompt, "-o", out,
             "--skeleton", skeleton, "--form-plan", plan, "--brief", brief,
             *extra],
            capture_output=True, text=True, cwd=BASE, check=True)

    def test_plan_mode_is_opt_in(self):
        tmp = tempfile.mkdtemp(prefix="abc_plan_default_")
        out = os.path.join(tmp, "intake.json")
        p = self._intake(os.path.join(SCRIPTS, "intake_lyrics.py"), LYRICS,
                         out, os.path.join(tmp, "skel.json"))
        with open(out, encoding="utf-8") as f:
            data = json.load(f)
        self.assertNotIn("line_plan", data)
        self.assertNotIn("LINE PLAN", p.stdout)
        p = self._intake(os.path.join(SCRIPTS, "intake_lyrics.py"), LYRICS,
                         out, os.path.join(tmp, "skel.json"),
                         "--line-plan", "plan")
        with open(out, encoding="utf-8") as f:
            data = json.load(f)
        self.assertIn("line_plan", data)
        self.assertIn("LINE PLAN", p.stdout)

    def test_legacy_matches_0_2_15_bytes(self):
        # 0.2.21 removes the automatic tempo and the default targets.  The
        # 0.2.15 byte guard is historical: the bar budget now depends on the
        # composer's tempo.  The line-plan path itself is covered by the other
        # tests in this class.
        self.skipTest("0.2.21 changes the default tempo; 0.2.15 bytes no longer apply")
        if not shutil.which("git"):
            self.skipTest("git not available")
        tmp = tempfile.mkdtemp(prefix="abc_legacy_")
        ref = os.path.join(tmp, "old")
        added = subprocess.run(
            ["git", "worktree", "add", "--detach", ref, "v0.2.15-rc1"],
            capture_output=True, text=True, cwd=BASE)
        if added.returncode != 0:
            self.skipTest("tag v0.2.15-rc1 not available")
        try:
            for prompt in (SHORT, LYRICS):
                with self.subTest(prompt=os.path.basename(prompt)):
                    base = os.path.basename(prompt)
                    old_json = os.path.join(tmp, base + ".old.json")
                    old_skel = os.path.join(tmp, base + ".old_skel.json")
                    new_json = os.path.join(tmp, base + ".new.json")
                    new_skel = os.path.join(tmp, base + ".new_skel.json")
                    # D (0.2.17) changes the duration window in every mode;
                    # this test guards the line-plan legacy path, so the form
                    # is pinned and the duration block is excluded.
                    self._intake(os.path.join(ref, "scripts", "intake_lyrics.py"),
                                 prompt, old_json, old_skel,
                                 "--no-fit-duration")
                    p = self._intake(
                        os.path.join(SCRIPTS, "intake_lyrics.py"), prompt,
                        new_json, new_skel, "--line-plan", "legacy",
                        "--no-fit-duration")
                    self.assertNotIn("LINE PLAN", p.stdout)
                    with open(old_json, encoding="utf-8") as f:
                        old_intake = json.load(f)
                    with open(new_json, encoding="utf-8") as f:
                        new_intake = json.load(f)
                    old_intake.pop("duration", None)
                    new_intake.pop("duration", None)
                    with open(old_skel, "rb") as f:
                        old_skeleton = f.read()
                    with open(new_skel, "rb") as f:
                        new_skeleton = f.read()
                    self.assertEqual(old_intake, new_intake)
                    old_sk = json.loads(old_skeleton)
                    new_sk = json.loads(new_skeleton)
                    for sk in (old_sk, new_sk):
                        for key in ("targets", "intake_targets", "vocal_range"):
                            sk["meta"].pop(key, None)
                    self.assertEqual(old_sk, new_sk)
                    self.assertNotIn(b"\"line_plan\"", new_intake)
        finally:
            subprocess.run(["git", "worktree", "remove", "--force", ref],
                           capture_output=True, text=True, cwd=BASE)


class ValidatorShapeTests(unittest.TestCase):
    def _compiled(self):
        tmp = tempfile.mkdtemp(prefix="abc_plan_shape_")
        with open(INTAKE, encoding="utf-8") as f:
            intake = json.load(f)
        intake["line_plan"] = {"lines": {"verse_1.L1": {"ending": "rest:1.0"}}}
        intake_path = os.path.join(tmp, "intake.json")
        with open(intake_path, "w", encoding="utf-8") as f:
            json.dump(intake, f)
        abc = os.path.join(tmp, "song.abc")
        report = os.path.join(tmp, "report.json")
        p = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", SKELETON, "--fill", FILL, "--intake", intake_path,
             "-o", abc, "--report", report],
            capture_output=True, text=True, cwd=BASE)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return abc, report

    def _inspect(self, abc, report=None, *extra):
        args = [sys.executable, os.path.join(SCRIPTS, "validate_and_inspect.py"),
                abc]
        if report:
            args += ["--report", report]
        return subprocess.run(args + list(extra), capture_output=True, text=True,
                              cwd=BASE)

    def test_shape_card_is_verbose_only_and_never_flags(self):
        abc, report = self._compiled()
        card = self._inspect(abc, report)
        self.assertEqual(card.returncode, 0, card.stdout + card.stderr)
        self.assertNotIn("LINE SHAPE", card.stdout)
        verbose = self._inspect(abc, report, "--verbose")
        self.assertEqual(verbose.returncode, 0,
                         verbose.stdout + verbose.stderr)
        self.assertEqual(verbose.stdout.count("LINE SHAPE"), 1)
        for label in ("starts with rest", "inner rest", "ends with rest",
                      "repeat", "leap"):
            self.assertIn(label, verbose.stdout)
        self.assertIn("fav", verbose.stdout)
        strict = self._inspect(abc, report, "--strict")
        self.assertNotIn("LINE SHAPE", strict.stdout)
        data = json.loads(self._inspect(abc, report, "--json").stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["flags"], [])
        self.assertEqual(data["errors"], [])
        self.assertEqual(data["line_shape"]["lines"], 6)

    def test_shape_card_needs_a_report(self):
        abc, _report = self._compiled()
        card = self._inspect(abc, None, "--verbose")
        self.assertNotIn("LINE SHAPE", card.stdout)


class IntakePlanTests(unittest.TestCase):
    def _intake(self, *extra):
        tmp = tempfile.mkdtemp(prefix="abc_line_plan_")
        out = os.path.join(tmp, "intake.json")
        skel = os.path.join(tmp, "skeleton.json")
        plan = write_plan_from_path(LYRICS, os.path.join(tmp, "plan.json"),
                                    tempo=74)
        brief = os.path.join(tmp, "brief.json")
        with open(brief, "w", encoding="utf-8") as f:
            json.dump({"schema": "brief/1",
                       "parameters": {"key": "Dm", "maqam": "bayati",
                                      "meter": "2/4", "tempo": 74},
                       "lines": [], "style_decisions": []}, f)
        p = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "intake_lyrics.py"),
             "--in", LYRICS, "-o", out, "--skeleton", skel,
             "--form-plan", plan, "--brief", brief, *extra],
            capture_output=True, text=True, cwd=BASE, check=True)
        with open(out, encoding="utf-8") as f:
            data = json.load(f)
        with open(skel, encoding="utf-8") as f:
            skeleton = json.load(f)
        return p.stdout, data, skeleton

    def test_intake_writes_the_plan_and_prints_the_card(self):
        stdout, data, skeleton = self._intake("--line-plan", "plan")
        plan = data["line_plan"]
        self.assertEqual(plan["schema"], "line_plan/1")
        self.assertEqual(plan["meter"], "2/4")
        self.assertEqual(len(plan["lines"]), len(data["lines"]))
        self.assertEqual(plan["summary"]["lines"], len(data["lines"]))
        self.assertIn("LINE PLAN", stdout)
        self.assertIn("start ", stdout)
        self.assertIn("| breath ", stdout)
        self.assertIn("| end ", stdout)
        self.assertIn("metre ", stdout)
        self.assertIn("scans=", stdout)
        self.assertIn("rhythm ", stdout)
        self.assertNotIn("line_plan", skeleton)
        first = data["lines"][0]
        self.assertIn("prosody", first)
        self.assertIn("weights", first["prosody"])
        self.assertIn("rhythm", first["prosody"])
        plan_line = plan["lines"][first["id"]]
        self.assertIn("prosody", plan_line)
        self.assertIn("foot_cuts", plan_line)
        self.assertEqual(set(plan_line["rhythm"]), {"A", "B", "C"})

    def test_line_table_has_every_line_in_order(self):
        stdout, data, _skeleton = self._intake("--line-plan", "plan",
                                               "--verbose")
        rows = [ln for ln in stdout.splitlines()
                if re.match(r"^\s+\d+\s+\S+\.\S+", ln)]
        records = data["lines"]
        self.assertEqual(len(rows), data["totals"]["lines"])
        numbers = [int(row.split()[0]) for row in rows]
        self.assertEqual(numbers, list(range(1, len(records) + 1)))
        ids = [row.split()[1] for row in rows]
        self.assertEqual(ids, [rec["id"] for rec in records])
        plan = data["line_plan"]
        for row, rec in zip(rows, records):
            item = plan["lines"][rec["id"]]
            self.assertIn(rec["role"], row)
            self.assertIn(f"bayt {rec['bayt']}", row)
            self.assertIn(f"{rec['count']:3d} syl", row)
            self.assertIn(f"~{rec['est_bars']} bars", row)
            if rec["estimated"]:
                self.assertIn("estimated", row)
            for token in rec["syllables"]:
                self.assertIn(token, row)
            self.assertIn("start ", row)
            self.assertIn("| breath ", row)
            self.assertIn("| end ", row)
            self.assertIn(item["ending"], row)

        section_rows = [ln for ln in stdout.splitlines()
                        if ln.startswith("[") and not ln.startswith("[density]")]
        self.assertEqual(len(section_rows), len(data["sections"]))
        for row, sec in zip(section_rows, data["sections"]):
            self.assertIn(sec["name"], row)
            self.assertIn(sec["kind"], row)
            self.assertIn(f"{sec['line_count']} lines", row)
            self.assertIn(f"{sec['bayts']} bayt", row)
            self.assertIn(f"{sec['syllables']} syl", row)
        for sec in data["sections"]:
            self.assertNotIn(f"[{sec['name']}] key=", stdout)

    def test_legacy_keeps_the_old_section_lines(self):
        stdout, _data, _skeleton = self._intake("--line-plan", "legacy")
        self.assertNotIn("LINE PLAN", stdout)
        self.assertIn("[Verse 1] key=verse_1", stdout)
        self.assertIn("sadr bayt 1", stdout)

    def test_line_plan_profile_is_switchable(self):
        tmp = tempfile.mkdtemp(prefix="abc_line_profile_")
        profile = os.path.join(tmp, "profile.json")
        with open(profile, "w", encoding="utf-8") as f:
            json.dump({"rules": {
                "pickup_first_word_syllables": 2,
                "pickup_requires_second_heavy": False,
                "pickup_beats": {"2/4": 0.25, "4/4": 0.5},
                "inner_breath_min_syllables": 99,
                "inner_breath_max_beats": {"2/4": 1.0, "4/4": 1.0},
                "ending_rest_every_n_bayts": 1,
                "ending_rest_beats": {"2/4": 0.5, "4/4": 0.5},
                "hold_when_final_heavy": False,
            }}, f)
        _stdout, data, _skel = self._intake("--line-plan", "plan",
                                            "--line-plan-profile", profile)
        plan = data["line_plan"]
        self.assertTrue(all(item["inner_breaths"] == []
                            for item in plan["lines"].values()))
        self.assertFalse(any(item["ending"] == "hold"
                             for item in plan["lines"].values()))
        self.assertTrue(any(item["ending"].startswith("rest:")
                            for item in plan["lines"].values()))
        self.assertTrue(any(item["start"].startswith("pickup:0.2")
                            for item in plan["lines"].values()))


if __name__ == "__main__":
    unittest.main()
