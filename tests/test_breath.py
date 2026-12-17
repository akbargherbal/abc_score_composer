#!/usr/bin/env python3
"""Syllable split and the 0.2.18 breath policy (never shorten, never inject)."""

from __future__ import annotations

import contextlib
import io
import os
import re
import sys
import unittest
from fractions import Fraction

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(BASE, "tests"))
from support.plan_from_headers import write_plan_from_path  # noqa: E402
from compile_abc import breath_shortfall, compile_blueprint  # noqa: E402
from intake_lyrics import bar_syllable_ranges  # noqa: E402
from validate_and_inspect import print_auto_breath  # noqa: E402

RANGE_RE = re.compile(r"@L:(\d+)-(\d+)$")


def sizes(line_id: str, count: int, bars: int, reserve: int = 0) -> list[int]:
    out = []
    for rng in bar_syllable_ranges(line_id, count, bars, reserve):
        m = RANGE_RE.search(rng)
        assert m, rng
        lo, hi = int(m.group(1)), int(m.group(2))
        out.append(hi - lo + 1)
    return out


class SyllableSplitTests(unittest.TestCase):
    def test_eighteen_over_four_is_middle_weighted(self):
        self.assertEqual(sizes("L", 18, 4), [4, 5, 5, 4])

    def test_last_bar_never_takes_the_extra_syllable(self):
        for count in range(1, 41):
            for bars in range(1, min(count, 8) + 1):
                got = sizes("L", count, bars)
                self.assertEqual(sum(got), count, (count, bars, got))
                if bars > 1:
                    self.assertLessEqual(got[-1], max(got[:-1]),
                                         (count, bars, got))

    def test_count_smaller_than_bars_uses_one_bar_per_syllable(self):
        self.assertEqual(sizes("L", 3, 8), [1, 1, 1])


class BreathShortfallTests(unittest.TestCase):
    def test_reports_the_shortfall_without_editing(self):
        events = [{"type": "note", "dur": Fraction(1, 4), "midi": 60}
                  for _ in range(8)]
        before = [ev["dur"] for ev in events]
        self.assertEqual(breath_shortfall(events, 1.0), Fraction(1))
        self.assertEqual([ev["dur"] for ev in events], before)

    def test_zero_when_the_rest_is_already_long_enough(self):
        events = [{"type": "note", "dur": Fraction(2), "midi": 60},
                  {"type": "rest", "dur": Fraction(1)}]
        self.assertEqual(breath_shortfall(events, 1.0), Fraction(0))

    def test_partial_rest_reports_only_the_gap(self):
        events = [{"type": "note", "dur": Fraction(2), "midi": 60},
                  {"type": "rest", "dur": Fraction(1, 2)}]
        self.assertEqual(breath_shortfall(events, 1.0), Fraction(1, 2))

    def test_printer_is_silent_without_auto_breath_or_override(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print_auto_breath({"auto_breath": []})
        self.assertEqual(buf.getvalue(), "")


def old_bar_syllable_ranges(line_id: str, count: int, bars: int) -> list[str]:
    """Frozen 0.2.8 splitter, for the reserve=0 property test."""
    bars = max(1, min(bars, count))
    base, rem = divmod(count, bars)
    sizes = [base] * bars
    if rem:
        order = (list(range(bars - 1)) if bars > 1 else [0])
        center = (bars - 1) / 2
        order.sort(key=lambda i: (abs(i - center), i))
        for i in order[:rem]:
            sizes[i] += 1
    out, start = [], 1
    for n in sizes:
        if n:
            out.append(f"@{line_id}:{start}-{start + n - 1}")
            start += n
    return out


def tiny_blueprint(breath=None, meter="2/4", voc="1:1 1:1",
                   syl1="@L1:1-2", syl2="@L2:1-2"):
    meta = {"key": "Dm", "meter": meter, "tempo": 74}
    if breath is not None:
        meta["breath_beats"] = breath
    return {"meta": meta, "sections": [{"id": "break", "kind": "interlude",
            "bars": [{"ch": "Dm", "syl": syl1, "voc": voc, "ins": "rest"},
                     {"ch": "Dm", "syl": syl2, "voc": voc,
                      "ins": "rest"}]}]}


TINY_INTAKE = {"lines": [
    {"id": "L1", "role": "sadr", "syllables": ["a", "b"], "text": "a b"},
    {"id": "L2", "role": "ajuz", "syllables": ["c", "d"], "text": "c d"},
]}


class BreathPolicyTests(unittest.TestCase):
    def compile(self, bp):
        return compile_blueprint(bp, TINY_INTAKE)

    def test_a_fill_with_no_rest_is_left_alone(self):
        bp = tiny_blueprint(voc="1:1 1:1")
        result = self.compile(bp)
        self.assertTrue(result["ok"], result.get("errors"))
        self.assertEqual(result["report"]["auto_breath"], [])
        ends = [x["end_rest"] for x in result["report"]["line_map"]]
        self.assertEqual(ends, [0.0, 0.0])
        self.assertFalse(any(w.get("code") == "breath_space"
                             for w in result["report"]["warnings"]))

    def test_explicit_breath_with_no_room_is_a_note_not_an_error(self):
        bp = tiny_blueprint(breath=0.75, voc="1:1 1:1")
        result = self.compile(bp)
        self.assertTrue(result["ok"], result.get("errors"))
        self.assertEqual(result["report"]["auto_breath"], [])
        self.assertTrue(any(w.get("code") == "breath_space"
                            for w in result["report"]["warnings"]))
        ends = [x["end_rest"] for x in result["report"]["line_map"]]
        self.assertEqual(ends, [0.0, 0.0])

    def test_written_rest_is_honoured(self):
        bp = tiny_blueprint(breath=0.75, voc="1:.5 1:.5 r:1",
                           syl1="@L1:1-2", syl2="@L2:1-2")
        result = self.compile(bp)
        self.assertTrue(result["ok"], result.get("errors"))
        self.assertEqual(result["report"]["meta"]["breath_beats"], 0.75)
        self.assertFalse(any(w.get("code") == "breath_space"
                             for w in result["report"]["warnings"]))
        ends = [x["end_rest"] for x in result["report"]["line_map"]]
        self.assertEqual(ends, [1.0, 1.0])

    def test_short_override_is_not_clamped(self):
        bp = tiny_blueprint(breath=0.25, meter="4/4", voc="1:1 1:1 r:2",
                           syl1="@L1:1-2", syl2="@L2:1-2")
        result = self.compile(bp)
        self.assertTrue(result["ok"], result.get("errors"))
        self.assertEqual(result["report"]["meta"]["breath_beats"], 0.25)
        self.assertFalse(any(w.get("code") == "breath_space"
                             for w in result["report"]["warnings"]))

    def test_four_four_written_rest_holds_both_roles(self):
        bp = tiny_blueprint(breath=1.0, meter="4/4", voc="1:1 1:1 r:2",
                           syl1="@L1:1-2", syl2="@L2:1-2")
        result = self.compile(bp)
        self.assertTrue(result["ok"], result.get("errors"))
        ends = [x["end_rest"] for x in result["report"]["line_map"]]
        self.assertEqual(ends, [2.0, 2.0])

    def test_an_answer_bar_provides_the_breath(self):
        """0.3.6 W3c: a 3+1 line does not warn; the answer bar is the rest."""
        bp = {"meta": {"key": "Dm", "meter": "2/4", "tempo": 74,
                       "breath_beats": 0.75},
              "sections": [{"id": "v", "kind": "verse", "bars": [
                  {"ch": "Dm", "syl": "@L1:1-2", "voc": "1:1 1:1",
                   "ins": "rest"},
                  {"ch": "Dm", "syl": "", "voc": "rest", "ins": "rest"}]}]}
        intake = {"lines": [{"id": "L1", "role": "sadr",
                             "syllables": ["a", "b"], "text": "a b"}]}
        result = compile_blueprint(bp, intake)
        self.assertTrue(result["ok"], result.get("errors"))
        self.assertFalse(any(w.get("code") == "breath_space"
                             for w in result["report"]["warnings"]))

    def test_a_next_vocal_bar_still_warns(self):
        bp = {"meta": {"key": "Dm", "meter": "2/4", "tempo": 74,
                       "breath_beats": 0.75},
              "sections": [{"id": "v", "kind": "verse", "bars": [
                  {"ch": "Dm", "syl": "@L1:1-2", "voc": "1:1 1:1",
                   "ins": "rest"},
                  {"ch": "Dm", "syl": "@L2:1-2", "voc": "5:1 4:1",
                   "ins": "rest"}]}]}
        intake = {"lines": [
            {"id": "L1", "role": "sadr", "syllables": ["a", "b"],
             "text": "a b"},
            {"id": "L2", "role": "ajuz", "syllables": ["c", "d"],
             "text": "c d"}]}
        result = compile_blueprint(bp, intake)
        self.assertTrue(result["ok"], result.get("errors"))
        self.assertTrue(any(w.get("code") == "breath_space"
                            for w in result["report"]["warnings"]))

    def test_printer_names_the_active_breath_only_when_set(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print_auto_breath({"breath_beats": 0.75, "auto_breath": []})
        self.assertIn("INFO breath 0.75 beats (meta.breath_beats)",
                      buf.getvalue())
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print_auto_breath({"auto_breath": []})
        self.assertNotIn("INFO breath", buf.getvalue())


class CadenceReserveTests(unittest.TestCase):
    def test_zero_matches_the_frozen_0_2_8_split(self):
        for count in range(1, 31):
            for bars in range(1, min(count, 8) + 1):
                self.assertEqual(
                    bar_syllable_ranges("L", count, bars, 0),
                    old_bar_syllable_ranges("L", count, bars),
                    (count, bars))

    def test_reserve_keeps_contiguous_ranges(self):
        for count in range(3, 31):
            for bars in range(2, min(count, 8) + 1):
                for reserve in (1, 2):
                    got = bar_syllable_ranges("L", count, bars, reserve)
                    nums = [tuple(map(int, (r.split(":")[1]).split("-")))
                            for r in got]
                    self.assertEqual(nums[0][0], 1, (count, bars, reserve))
                    self.assertEqual(nums[-1][1], count, (count, bars, reserve))
                    self.assertEqual([cur for prev, cur in zip(nums, nums[1:])
                                      if prev[1] + 1 != cur[0]], [],
                                     (count, bars, reserve))

    def test_reserve_one_shrinks_only_a_multi_syllable_last_bar(self):
        self.assertEqual(sizes("L", 4, 2, 1), [3, 1])
        self.assertEqual(sizes("L", 2, 2, 1), [1, 1])

    def test_skeleton_with_reserve_two_compiles(self):
        import json
        import subprocess
        import tempfile
        tmp = tempfile.mkdtemp(prefix="abc_reserve_")
        prompt = os.path.join(BASE, "assets", "example_prompt.txt")
        skel = os.path.join(tmp, "skel.json")
        plan = write_plan_from_path(prompt, os.path.join(tmp, "plan.json"))
        p = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "intake_lyrics.py"),
             "--in", prompt, "-o", os.path.join(tmp, "intake.json"),
             "--skeleton", skel, "--cadence-reserve", "2",
             "--form-plan", plan],
            capture_output=True, text=True, cwd=BASE)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("CADENCE", p.stdout)
        skeleton = json.load(open(skel, encoding="utf-8"))
        m = re.match(r"(\d+)/(\d+)", skeleton["meta"]["meter"])
        beats = int(m.group(1)) * 4 // int(m.group(2))

        def row(bar):
            n = 0
            for rng in re.findall(r"@[^:]+:(\d+)-(\d+)", str(bar.get("syl") or "")):
                n += int(rng[1]) - int(rng[0]) + 1
            notes = ["1:.25"] * n
            rest = beats - n * 0.25
            if rest > 0:
                notes.append(f"r:{rest:g}")
            return [" ".join(notes), "rest"]

        fill = {"meta": {}, "motifs": {}, "fill": {
            sec["id"]: [row(bar) for bar in sec["bars"]]
            for sec in skeleton["sections"] if not sec.get("same_as")}}
        fpath = os.path.join(tmp, "fill.json")
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(fill, f)
        p = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "compile_abc.py"),
             "--check", "--skeleton", skel, "--fill", fpath,
             "--intake", os.path.join(tmp, "intake.json")],
            capture_output=True, text=True, cwd=BASE)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn("syl_mismatch", p.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
