#!/usr/bin/env python3
"""Lyric duration: the 0.2.15 window, its tempo rule, and the legacy path."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
LYRICS = os.path.join(BASE, "tests", "fixtures", "target", "lyrics_only.txt")
SHORT = os.path.join(BASE, "tests", "prompts", "short_bayati.txt")
FORM = os.path.join(BASE, "tests", "fixtures", "form", "goldfish_form.json")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(BASE, "tests"))

from intake_lyrics import (  # noqa: E402
    _section_total_bars, _skeleton_bar_count, choose_window_tempo,
    fit_sections_to_bars, instrumental_bars_for,
)
from lyric_duration import (  # noqa: E402
    CAP_COEFFS, PLACEHOLDER_TEMPO, arabic_letters, bars_for_seconds,
    beats_per_bar, cap_seconds, duration_budget, p95_seconds, window,
    window_status,
)
from test_intake_kinds import make_fill  # noqa: E402


def run(args, check=False):
    p = subprocess.run([sys.executable] + args, capture_output=True,
                       text=True, cwd=BASE)
    if check and p.returncode != 0:
        raise AssertionError(f"{args}\n{p.stdout}\n{p.stderr}")
    return p


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class DurationHelpersTests(unittest.TestCase):
    def test_arabic_letters_excludes_marks_and_other_scripts(self):
        # Three letters; the fatha, Latin, digits and punctuation do not count.
        self.assertEqual(arabic_letters("غَدَا A1،!"), 3)
        self.assertEqual(arabic_letters("— ... 123"), 0)
        with open(LYRICS, encoding="utf-8") as f:
            self.assertEqual(arabic_letters(f.read()), 571)

    def test_window_values_and_coefficients(self):
        w = window(553)
        self.assertEqual(w["raw_s"], 283.97)
        self.assertEqual(w["cap_s"], 280)
        self.assertEqual(w["max_s"], 275)
        self.assertEqual(w["min_s"], 220)
        self.assertEqual(CAP_COEFFS[0.95], (111.1, 0.3126))
        self.assertAlmostEqual(p95_seconds(553), w["raw_s"], places=2)

    def test_window_gate(self):
        for n in (400, 553, 800):
            self.assertEqual(window_status(n), "window")
        for n in (328, 399, 801, 829):
            self.assertEqual(window_status(n), "few")
        for n in (0, 327, 830):
            self.assertEqual(window_status(n), "legacy")

    def test_cap_and_p95_legacy(self):
        self.assertAlmostEqual(cap_seconds(571), 211.84, places=2)
        self.assertAlmostEqual(p95_seconds(571), 289.59, places=2)
        self.assertAlmostEqual(p95_seconds(571, 0.90), 279.77, places=2)

    def test_beats_and_bars_for_seconds(self):
        self.assertEqual(beats_per_bar("2/4"), 2)
        self.assertEqual(beats_per_bar("4/4"), 4)
        self.assertEqual(beats_per_bar("6/8"), 3)
        self.assertEqual(beats_per_bar(""), 4)
        self.assertEqual(bars_for_seconds(211.84, 74, "2/4"), 132)
        self.assertEqual(bars_for_seconds(240, 120, "4/4"), 120)

    def test_budget_fixture_is_still_the_legacy_cap(self):
        b = duration_budget(571, 74, "2/4")
        self.assertEqual(b["letters"], 571)
        self.assertEqual(b["cap_seconds"], 211.84)
        self.assertEqual(b["cap_bars"], 132)
        self.assertEqual(b["p95_seconds"], 289.59)
        self.assertEqual(b["p95_bars"], 180)
        self.assertEqual(b["seconds_per_letter"], 0.371)
        self.assertEqual(b["p95_quantile"], 0.95)


class WindowTempoTests(unittest.TestCase):
    def test_smallest_block_reaches_the_window_without_a_share_cap(self):
        win = window(553)
        # No share cap: the smallest 4-bar block that reaches the floor wins.
        for tempo in (60, 62, 66, 70, 80):
            inst = instrumental_bars_for(112, tempo, "2/4", win)
            self.assertIsNotNone(inst, tempo)
            bar_s = beats_per_bar("2/4") * 60.0 / tempo
            total = (112 + inst) * bar_s
            self.assertGreaterEqual(total, win["min_s"], tempo)
            self.assertLessEqual(total, win["max_s"], tempo)
        # When the sung bars alone already exceed the max, there is no block.
        self.assertIsNone(instrumental_bars_for(112, 40, "2/4", win))

    def test_no_auto_tempo_walk(self):
        win = window(553)
        two = choose_window_tempo(112, "2/4", win)
        self.assertEqual(two["tempo"], PLACEHOLDER_TEMPO)
        self.assertTrue(two["auto"])
        # 4/4 at the neutral placeholder is too slow for 112 sung bars; the
        # tempo is kept and a notice is returned, not silently changed.
        four = choose_window_tempo(112, "4/4", win)
        self.assertEqual(four["tempo"], PLACEHOLDER_TEMPO)
        self.assertIsNotNone(four["warning"])

    def test_brief_tempo_is_kept_without_a_cap(self):
        win = window(553)
        for tempo in (70, 77, 89):
            fits = choose_window_tempo(112, "2/4", win, tempo_hint=tempo)
            self.assertEqual(fits["tempo"], tempo)
            self.assertIsNone(fits["warning"])
            bar_s = beats_per_bar("2/4") * 60.0 / tempo
            total = (112 + fits["instrumental_bars"]) * bar_s
            self.assertGreaterEqual(total, win["min_s"])
            self.assertLessEqual(total, win["max_s"])
        # A tempo whose sung bars alone exceed the max is kept and flagged.
        warns = choose_window_tempo(112, "2/4", win, tempo_hint=40)
        self.assertEqual(warns["tempo"], 40)
        self.assertIsNotNone(warns["warning"])


class LineGridTests(unittest.TestCase):
    def test_wide_bayt_takes_five_bars(self):
        from intake_lyrics import est_bars_for
        self.assertEqual(est_bars_for(14), 4)
        self.assertEqual(est_bars_for(14, wide=True), 5)
        self.assertEqual(est_bars_for(13, wide=True), 5)
        # A very short line keeps two bars even inside a wide bayt.
        self.assertEqual(est_bars_for(8, wide=True), 2)
        self.assertEqual(est_bars_for(8), 2)


class FitTests(unittest.TestCase):
    def setUp(self):
        self.lines = {
            "intro.L1": {"id": "intro.L1", "letters": 21, "est_bars": 4},
            "intro.L2": {"id": "intro.L2", "letters": 19, "est_bars": 4},
            "verse.L1": {"id": "verse.L1", "letters": 25, "est_bars": 4},
            "verse.L2": {"id": "verse.L2", "letters": 23, "est_bars": 4},
            "chorus.L1": {"id": "chorus.L1", "letters": 19, "est_bars": 4},
            "chorus.L2": {"id": "chorus.L2", "letters": 18, "est_bars": 4},
            "reprise.L1": {"id": "reprise.L1", "letters": 19, "est_bars": 4},
            "reprise.L2": {"id": "reprise.L2", "letters": 18, "est_bars": 4},
        }

        def sec(key, name, kind, line_ids, est_bars=None):
            return {
                "key": key, "name": name, "kind": kind, "lines": line_ids,
                "est_bars": (sum(self.lines[x]["est_bars"] for x in line_ids)
                             if est_bars is None else est_bars),
                "instrumental_before": 0, "instrumental_after": 0,
            }

        self.sections = [
            sec("intro", "Intro", "intro", ["intro.L1", "intro.L2"]),
            sec("verse_1", "Verse 1", "verse", ["verse.L1", "verse.L2"]),
            sec("chorus", "Chorus", "chorus", ["chorus.L1", "chorus.L2"]),
            sec("chorus_2", "Chorus", "chorus", ["reprise.L1", "reprise.L2"]),
            sec("interlude", "Interlude", "interlude", [], 4),
            sec("end", "End", "outro", [], 4),
        ]
        self.assertEqual(sum(_section_total_bars(s) for s in self.sections), 40)

    def test_under_cap_is_untouched(self):
        fit = fit_sections_to_bars(self.sections, self.lines, 48)
        self.assertEqual(fit["trimmed"], 0)
        self.assertEqual(fit["over"], 0)
        self.assertEqual(sum(_section_total_bars(s) for s in self.sections), 40)
        self.assertTrue(all(r["est_bars"] == 4 for r in self.lines.values()))

    def test_over_cap_is_trimmed_without_breaking_rules(self):
        fit = fit_sections_to_bars(self.sections, self.lines, 32)
        self.assertEqual(fit["bars_before"], 40)
        self.assertEqual(fit["trimmed"], 8)
        self.assertEqual(fit["over"], 0)
        self.assertEqual(sum(_section_total_bars(s) for s in self.sections), 32)

        by_id = {s["key"]: s for s in self.sections}
        self.assertEqual(by_id["verse_1"]["est_bars"] % 8, 0)
        self.assertEqual(by_id["chorus"]["est_bars"],
                         by_id["chorus_2"]["est_bars"])
        self.assertEqual(by_id["interlude"]["est_bars"], 2)
        self.assertEqual(by_id["end"]["est_bars"], 2)
        for rec in self.lines.values():
            self.assertIn(rec["est_bars"], (2, 4))

    def test_small_overshoot_is_left_alone(self):
        fit = fit_sections_to_bars(self.sections, self.lines, 38)
        self.assertEqual(fit["trimmed"], 0)
        self.assertEqual(fit["over"], 0)
        self.assertEqual(sum(_section_total_bars(s) for s in self.sections), 40)


class IntakeTests(unittest.TestCase):
    def _intake(self, *extra, prompt=LYRICS):
        tmp = tempfile.mkdtemp(prefix="abc_duration_")
        out = os.path.join(tmp, "intake.json")
        skel = os.path.join(tmp, "skeleton.json")
        p = run([os.path.join(SCRIPTS, "intake_lyrics.py"), "--in", prompt,
                 "-o", out, "--skeleton", skel, *extra], check=True)
        return p, load(out), load(skel), tmp

    def _compile(self, out, skel, tmp):
        fill_path = os.path.join(tmp, "fill.json")
        with open(fill_path, "w", encoding="utf-8") as f:
            json.dump(make_fill(skel), f)
        abc = os.path.join(tmp, "score.abc")
        report = os.path.join(tmp, "report.json")
        run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", os.path.join(tmp, "skeleton.json"),
             "--fill", fill_path, "--intake", out, "-o", abc,
             "--report", report, "--strict"], check=True)
        return abc, report

    def test_auto_fit_uses_the_window(self):
        p, data, skel, _tmp = self._intake()
        self.assertIn("DURATION letters=571", p.stdout)
        self.assertIn("cap=290 s", p.stdout)
        self.assertIn("WINDOW 230-285 s", p.stdout)
        self.assertIn("[window]", p.stdout)
        d = data["duration"]
        self.assertEqual(d["fit"], "window")
        self.assertEqual(d["window_status"], "window")
        self.assertEqual(d["cap_seconds"], 290)
        self.assertEqual(d["cap_bars"], 192)
        self.assertEqual(d["max_seconds"], 285)
        self.assertEqual(d["min_seconds"], 230)
        # No brief tempo: the neutral placeholder is used for the estimate.
        self.assertEqual(d["tempo"], 80)
        self.assertTrue(d["tempo_auto"])
        self.assertEqual(d["instrumental_bars"], 16)
        self.assertEqual(d["skeleton_bars"], 160)
        self.assertEqual(d["skeleton_bars_before"], 144)
        self.assertEqual(d["bars_delta"], -32)
        self.assertEqual(d["trimmed"], 0)
        self.assertEqual(d["over"], 0)
        self.assertEqual(d["non_vocal_share"], 0.1)
        self.assertEqual(d["grow"]["placement"],
                         [{"section": "intro", "field": "instrumental_before",
                           "bars": 4},
                          {"section": "outro", "field": "instrumental_after",
                           "bars": 4},
                          {"section": "end", "field": "est_bars", "bars": 4},
                          {"section": "end", "field": "est_bars", "bars": 4}])
        self.assertGreaterEqual(d["predicted_seconds"], 230)
        self.assertLessEqual(d["predicted_seconds"], 285)
        self.assertEqual(_skeleton_bar_count(skel), 160)
        self.assertTrue(all(r["est_bars"] in (2, 4, 5) for r in data["lines"]))
        for sec in data["sections"]:
            if sec["kind"] == "verse":
                self.assertEqual(sec["est_bars"] % 10, 0)

    def test_form_plan_is_authoritative(self):
        p, data, skel, _tmp = self._intake("--form-plan", FORM)
        self.assertEqual(data["duration"]["fit"], "form_plan")
        self.assertIn("[form plan]", p.stdout)
        self.assertEqual(_skeleton_bar_count(skel), 132)
        self.assertEqual(data["duration"]["skeleton_bars"], 132)

    def test_no_fit_switch(self):
        p, data, skel, _tmp = self._intake("--no-fit-duration")
        self.assertEqual(data["duration"]["fit"], "off")
        self.assertIn("[duration cap off]", p.stdout)
        # --no-fit-duration keeps the four-bar default byte-identical.
        self.assertEqual(_skeleton_bar_count(skel), 116)

    def test_out_of_range_keeps_the_legacy_cap(self):
        p, data, _skel, _tmp = self._intake(prompt=SHORT)
        d = data["duration"]
        self.assertEqual(d["window_status"], "legacy")
        self.assertEqual(d["fit"], "auto")
        self.assertAlmostEqual(d["cap_seconds"], round(0.371 * d["letters"], 2))
        # No brief tempo: the neutral placeholder is used.
        self.assertEqual(d["tempo"], 80)
        self.assertIn("NOTICE outside the 328-829 letter window", p.stdout)
        self.assertNotIn("WINDOW ", p.stdout)

    def test_compiled_score_reports_under_cap(self):
        _p, _data, skel, tmp = self._intake()
        out = os.path.join(tmp, "intake.json")
        abc, report = self._compile(out, skel, tmp)
        rep = load(report)
        self.assertEqual(rep["duration"]["fit"], "window")
        self.assertEqual(rep["duration"]["max_seconds"], 285)
        v = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc,
                 "--report", report, "--verbose"], check=True)
        duration_lines = [x for x in v.stdout.splitlines()
                          if x.startswith("DURATION")]
        self.assertEqual(len(duration_lines), 1)
        self.assertIn("vs lyric window 230.0-285.0 s", duration_lines[0])
        self.assertNotIn("exceeds lyric window", v.stdout)
        data = json.loads(run([os.path.join(SCRIPTS,
                                           "validate_and_inspect.py"),
                               abc, "--report", report, "--json"]).stdout)
        self.assertEqual(data["pace_flags"], [])

    def test_window_flags_both_ends(self):
        _p, _data, skel, tmp = self._intake()
        out = os.path.join(tmp, "intake.json")
        abc, report = self._compile(out, skel, tmp)
        rep = load(report)
        over = os.path.join(tmp, "over.json")
        rep["duration"]["max_seconds"] = 235
        with open(over, "w", encoding="utf-8") as f:
            json.dump(rep, f)
        v = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc,
                 "--report", over], check=True)
        flags = [x for x in v.stdout.splitlines()
                 if x.startswith("DURATION note:")]
        self.assertEqual(len(flags), 1)
        self.assertIn("above the reference window 230-235 s", flags[0])
        self.assertIn("form and tempo are yours", flags[0])
        under = os.path.join(tmp, "under.json")
        rep["duration"]["min_seconds"] = 271
        rep["duration"]["max_seconds"] = 285
        with open(under, "w", encoding="utf-8") as f:
            json.dump(rep, f)
        v = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc,
                 "--report", under], check=True)
        flags = [x for x in v.stdout.splitlines()
                 if x.startswith("DURATION note:")]
        self.assertEqual(len(flags), 1)
        self.assertIn("below the reference window 271-285 s", flags[0])


class CompileReportDurationTests(unittest.TestCase):
    def test_predicted_seconds_uses_the_score_tempo(self):
        tmp = tempfile.mkdtemp(prefix="abc_score_seconds_")
        abc = os.path.join(tmp, "song.abc")
        rep = os.path.join(tmp, "song.report.json")
        intake = load(os.path.join(BASE, "assets", "example_intake.json"))
        intake["duration"] = {"predicted_seconds": 999.0, "tempo": 80}
        intake_path = os.path.join(tmp, "intake.json")
        with open(intake_path, "w", encoding="utf-8") as f:
            json.dump(intake, f)
        run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", os.path.join(BASE, "assets",
                                        "example_blueprint_skeleton.json"),
             "--fill", os.path.join(BASE, "assets", "example_fill.json"),
             "-o", abc, "--report", rep, "--intake", intake_path],
            check=True)
        report = load(rep)
        d = report["duration"]
        num, den = (int(x) for x in report["meta"]["meter"].split("/"))
        expected = round(report["bars"] * (num * 4 / den) * 60
                         / report["meta"]["tempo"], 1)
        self.assertEqual(d["predicted_seconds"], expected)
        self.assertEqual(d["tempo"], report["meta"]["tempo"])
        self.assertEqual(d["intake_predicted_seconds"], 999.0)


if __name__ == "__main__":
    unittest.main()
