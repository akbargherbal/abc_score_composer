#!/usr/bin/env python3
"""0.2.22: the native YuE2 two-voice layout and the final stop bar."""

from __future__ import annotations

import copy
import json
import os
import re
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
sys.path.insert(0, SCRIPTS)

import compile_abc  # noqa: E402
import validate_and_inspect  # noqa: E402
from abc_common import native_format_errors  # noqa: E402


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def compile_bp(bp, intake=None, strict=True):
    res = compile_abc.compile_blueprint(copy.deepcopy(bp), intake=intake,
                                        strict=strict)
    assert res["ok"], res.get("errors")
    return res


def ending_blueprint(vocal_last="rest", ins_last="1:2"):
    return {
        "meta": {"key": "Dm", "meter": "2/4", "tempo": 80},
        "sections": [{"id": "outro", "kind": "outro", "bars": [
            {"voc": "1:2", "ins": "1:2", "syl": "a"},
            {"voc": vocal_last, "ins": ins_last, **({"syl": "b"}
                                                    if vocal_last != "rest" else {})},
        ]}],
    }


class NativeFormatTests(unittest.TestCase):
    def test_compiled_example_is_native(self):
        bp = load(os.path.join(ASSETS, "example_blueprint_skeleton.json"))
        fill = load(os.path.join(ASSETS, "example_fill.json"))
        intake = load(os.path.join(ASSETS, "example_intake.json"))
        res = compile_bp(compile_abc.merge_fill(bp, fill), intake=intake)
        self.assertEqual(native_format_errors(res["abc"]), [])
        self.assertTrue(res["abc"].rstrip().endswith("V: Vocal\nZ|\nV: Ins\nZ|"))
        self.assertEqual(res["report"]["native"]["stop_bars"], 1)

    def test_note_ending_gets_a_stop_bar(self):
        res = compile_bp(ending_blueprint())
        self.assertTrue(res["abc"].rstrip().endswith("V: Vocal\nZ|\nV: Ins\nZ|"))
        self.assertEqual(res["report"]["bars"], 2)
        self.assertEqual(res["report"]["native"]["stop_bars"], 1)
        self.assertEqual(res["report"]["native"]["file_bars"], 3)
        self.assertEqual(native_format_errors(res["abc"]), [])

    def test_both_rest_endings_get_no_stop_bar(self):
        res = compile_bp(ending_blueprint(vocal_last="rest", ins_last="rest"))
        self.assertEqual(res["report"]["bars"], 2)
        self.assertEqual(res["report"]["native"]["stop_bars"], 0)
        self.assertEqual(res["report"]["native"]["file_bars"], 2)
        self.assertEqual(native_format_errors(res["abc"]), [])

    def test_meter_change_uses_an_M_field(self):
        bp = {
            "meta": {"key": "Dm", "meter": "2/4", "tempo": 74},
            "sections": [{"id": "bridge", "kind": "bridge", "bars": [
                {"voc": "1:1 1:1", "ins": "1:2", "syl": "a b"},
                {"meter": "1/4", "voc": "1:1", "ins": "1:1", "syl": "c"},
            ]}],
        }
        res = compile_bp(bp)
        self.assertIn("M:1/4", res["abc"])
        self.assertNotIn("[M:1/4]", res["abc"])
        self.assertEqual(native_format_errors(res["abc"]), [])

    def test_main_abc_uses_only_native_durations(self):
        bp = {
            "meta": {"key": "Dm", "meter": "4/4", "tempo": 80},
            "sections": [{"id": "v", "kind": "verse", "bars": [
                {"voc": "1:1.75 2:2.25", "ins": "rest", "syl": "a b"},
                {"voc": "rest", "ins": "1:3.5 2:0.5"},
            ]}],
        }
        res = compile_bp(bp)
        body = [line for line in res["abc"].splitlines()
                if line and not re.match(r"^[A-Za-z]:", line)
                and not line.startswith("%")]
        units = []
        for line in body:
            for token in re.finditer(r"[A-Ga-gz][,']*(\d*)", line):
                units.append(int(token.group(1) or 1))
        for bad in (5, 7, 9, 10, 11, 13, 14, 15):
            self.assertNotIn(bad, units)
        self.assertEqual(native_format_errors(res["abc"]), [])

    def test_native_check_flags_the_old_multiline_shape(self):
        text = (
            "X:1\nT:\nM:2/4\nL:1/16\nQ:1/4=80\n"
            'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
            'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
            "K:Dm\n% intro\nV: Vocal\nD8|D8|\nD8|D8|\nV: Ins\nD8|D8|\n"
        )
        errors = native_format_errors(text)
        self.assertTrue(any("expected V: Ins" in e for e in errors), errors)

    def test_runtime_abc_keeps_every_exact_section_id(self):
        bp = load(os.path.join(ASSETS, "example_blueprint_skeleton.json"))
        fill = load(os.path.join(ASSETS, "example_fill.json"))
        intake = load(os.path.join(ASSETS, "example_intake.json"))
        res = compile_bp(compile_abc.merge_fill(bp, fill), intake=intake)
        for sec in bp["sections"]:
            self.assertIn(f"% {sec['id']}", res["abc"])
        self.assertIn("% verse_1", res["abc"])

    def test_inspector_trims_the_stop_bar(self):
        res = compile_bp(ending_blueprint())
        tmp = tempfile.mkdtemp(prefix="abc_native_")
        abc = os.path.join(tmp, "song.abc")
        report = os.path.join(tmp, "song.report.json")
        with open(abc, "w", encoding="utf-8") as f:
            f.write(res["abc"])
        with open(report, "w", encoding="utf-8") as f:
            json.dump(res["report"], f)
        metrics = validate_and_inspect.build_report(abc, None, report, None, None)
        self.assertTrue(metrics["native"]["stop_bar_trimmed"])
        self.assertEqual(metrics["bars"], 2)
        # Drop the stop group; the musical metrics must not move.
        text = res["abc"]
        cut = text.rstrip().removesuffix("V: Vocal\nZ|\nV: Ins\nZ|")
        plain = os.path.join(tmp, "plain.abc")
        with open(plain, "w", encoding="utf-8") as f:
            f.write(cut)
        baseline = validate_and_inspect.build_report(plain, None, None, None, None)
        for key in ("bars", "vocal_notes", "ins_notes", "rest_ratio",
                    "vocal_active_ratio"):
            self.assertEqual(metrics[key], baseline[key], key)


if __name__ == "__main__":
    unittest.main()
