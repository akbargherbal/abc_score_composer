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
from abc_common import native_format_errors, parse_abc  # noqa: E402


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

    def test_runtime_abc_uses_native_section_labels_and_report_keeps_ids(self):
        bp = load(os.path.join(ASSETS, "example_blueprint_skeleton.json"))
        fill = load(os.path.join(ASSETS, "example_fill.json"))
        intake = load(os.path.join(ASSETS, "example_intake.json"))
        res = compile_bp(compile_abc.merge_fill(bp, fill), intake=intake)
        self.assertIn("% verse\n", res["abc"])
        self.assertNotIn("% verse_1", res["abc"])
        for sec in bp["sections"]:
            self.assertIn(f"% {sec['id']}", res["validation_abc"])
            self.assertIn(sec["kind"], res["abc"])
        self.assertEqual([s["id"] for s in res["report"]["sections"]],
                         [s["id"] for s in bp["sections"]])

    def test_pre_chorus_is_its_own_native_label(self):
        bp = {
            "meta": {"key": "Dm", "meter": "2/4", "tempo": 80},
            "sections": [{"id": "prechorus_1", "kind": "pre-chorus", "bars": [
                {"voc": "1:2", "ins": "rest", "syl": "a"}]}],
        }
        res = compile_bp(bp)
        self.assertIn("% pre-chorus\nV: Vocal", res["abc"])
        self.assertEqual(native_format_errors(res["abc"]), [])

    def test_silence_kind_maps_to_outro_label(self):
        bp = {
            "meta": {"key": "Dm", "meter": "2/4", "tempo": 80},
            "sections": [{"id": "silence", "kind": "silence", "bars": [
                {"voc": "rest", "ins": "rest"}]}],
        }
        res = compile_bp(bp)
        self.assertIn("% outro\nV: Vocal", res["abc"])
        self.assertNotIn("% silence", res["abc"])

    def test_unknown_section_kind_is_rejected(self):
        bp = {
            "meta": {"key": "Dm", "meter": "2/4", "tempo": 80},
            "sections": [{"id": "odd", "kind": "mystery", "bars": [
                {"voc": "1:2", "ins": "rest", "syl": "a"}]}],
        }
        with self.assertRaises(compile_abc.CompileError) as ctx:
            compile_bp(bp)
        self.assertEqual(ctx.exception.code, "bad_section")

    def test_chord_vocabulary_matches_yue2(self):
        for ok in ("Dm", "Cmaj7", "Cm(maj7)", "Cbbm7b5/Bbb", "F#7sus4",
                   "Gm6/Bb", "Dsus2"):
            self.assertEqual(compile_abc.validate_chord(ok), ok)
        for bad in ("Cmaj9", "Cm9", "C9", "C5", "C13", "C:maj"):
            with self.assertRaises(compile_abc.CompileError) as ctx:
                compile_abc.validate_chord(bad)
            self.assertEqual(ctx.exception.code, "bad_chord")
            self.assertIn("m(maj7)", ctx.exception.msg)
            self.assertIn("m7b5", ctx.exception.msg)

    def test_accidental_is_restored_explicitly_across_octaves(self):
        # In C major, ^F4 then F5 natural must not rely on native letter-wide
        # propagation; the second note needs an explicit natural mark.
        bp = {
            "meta": {"key": "C", "meter": "4/4", "tempo": 80},
            "sections": [{"id": "v", "kind": "verse", "bars": [
                {"voc": "1:1 #4:1 4:2", "ins": "rest", "syl": "a b c"}]}],
        }
        res = compile_bp(bp)
        self.assertIn("^F", res["abc"])
        self.assertIn("=F", res["abc"])
        # In G major, =f followed by F# must restore the sharp with ^f.
        bp2 = {
            "meta": {"key": "G", "meter": "4/4", "tempo": 80},
            "sections": [{"id": "v", "kind": "verse", "bars": [
                {"voc": "b7:1 7:1 7:2", "ins": "rest", "syl": "a b c"}]}],
        }
        res2 = compile_bp(bp2)
        self.assertIn("=f", res2["abc"])
        self.assertIn("^f", res2["abc"])

    def test_non_native_meter_key_and_tempo_fail_cleanly(self):
        for meta, code in (
            ({"key": "Dm", "meter": "4/3", "tempo": 80}, "bad_meter"),
            ({"key": "Dm", "meter": "2/2048", "tempo": 80}, "bad_meter"),
            ({"key": "G#", "meter": "4/4", "tempo": 80}, "bad_meta"),
            ({"key": "Fb", "meter": "4/4", "tempo": 80}, "bad_meta"),
            ({"key": "Dm", "meter": "4/4", "tempo": 0}, "bad_meta"),
            ({"key": "Dm", "meter": "4/4", "tempo": 80.5}, "bad_meta"),
        ):
            bp = {"meta": meta, "sections": [{"id": "v", "kind": "verse",
                  "bars": [{"voc": "1:4", "ins": "rest", "syl": "a"}]}]}
            with self.assertRaises(compile_abc.CompileError) as ctx:
                compile_bp(bp)
            self.assertEqual(ctx.exception.code, code, meta)

    def test_parser_applies_mid_score_key_change(self):
        text = (
            "X:1\nT:\nM:2/4\nL:1/16\nQ:1/4=60\n"
            'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
            'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
            "K:Fm\n% verse\nV: Vocal\nC8|\nV: Ins\nC8|\n"
            "% chorus\nV: Vocal\nK:Bbm\nG8|\nV: Ins\nK:Bbm\nZ|\n"
        )
        self.assertEqual(native_format_errors(text), [])
        parsed = parse_abc(text, is_text=True)
        verse = parsed["voices"]["Vocal"][0]["events"][0]
        chorus = parsed["voices"]["Vocal"][1]["events"][0]
        self.assertEqual(verse["midi"], 60)
        self.assertEqual(chorus["midi"], 66)  # G is Gb under K:Bbm

    def test_final_chord_rest_bar_gets_a_separate_stop_bar(self):
        bp = {
            "meta": {"key": "Dm", "meter": "2/4", "tempo": 80},
            "sections": [{"id": "outro", "kind": "outro", "bars": [
                {"ch": "Dm", "voc": "1:2", "ins": "1:2", "syl": "a"},
                {"ch": "Dm", "voc": "rest", "ins": "rest"},
            ]}],
        }
        res = compile_bp(bp)
        self.assertTrue(res["abc"].rstrip().endswith("V: Vocal\nZ|\nV: Ins\nZ|"))
        self.assertEqual(res["report"]["native"]["stop_bars"], 1)
        self.assertEqual(native_format_errors(res["abc"]), [])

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
