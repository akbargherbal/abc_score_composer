#!/usr/bin/env python3
"""0.3.14 W4: the model writes ins/2; write_ins.py expands and checks it."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
WRITE_INS = os.path.join(SCRIPTS, "write_ins.py")


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def make_song(tmp):
    song = os.path.join(tmp, "song")
    os.makedirs(song)
    bars_intro = [{"meter": "4/4"}, {"meter": "4/4"}]
    bars_verse = [{"syl": "@verse_1.L1:1-2", "meter": "4/4"},
                  {"syl": "@verse_1.L1:3-4", "meter": "4/4"}]
    bars_outro = [{"syl": "@outro.L1:1-2", "meter": "4/4"},
                  {"syl": "@outro.L1:3-4", "meter": "4/4"}]
    skeleton = {
        "schema": "blueprint/1",
        "meta": {"meter": "4/4"},
        "sections": [
            {"id": "intro", "kind": "intro", "bars": bars_intro},
            {"id": "verse_1", "kind": "verse", "bars": bars_verse},
            {"id": "outro", "kind": "outro", "bars": bars_outro},
        ],
    }
    fill = {"schema": "fill/1", "fill": {
        "intro": [["rest", "rest", None, ""],
                  ["rest", "rest", None, ""]],
        "verse_1": [["1:1 1:1", "rest", None, "@verse_1.L1:1-2"],
                    ["1:1 1:1", "rest", None, "@verse_1.L1:3-4"]],
        "outro": [["1:1 1:1", "rest", None, "@outro.L1:1-2"],
                  ["1:1 1:1", "rest", None, "@outro.L1:3-4"]],
    }}
    brief = {"schema": "brief/1",
             "parameters": {"key": "Dm", "maqam": "kurd",
                            "meter": "4/4", "tempo": 100}}
    dump(os.path.join(song, "blueprint_skeleton.json"), skeleton)
    dump(os.path.join(song, "fill.json"), fill)
    dump(os.path.join(song, "brief.json"), brief)
    return song


MOTIF = [
    "1:.5 b2:.5 b3:.5 4:.5 5:.5 b6:.5 b7:.5 1+:.5",
    "1+:.5 b7:.5 b6:.5 5:.5 4:.5 b3:.5 b2:.5 1-:.5",
]
ANSWER = ["b3:1 4:.5 5:.5 b3:1 1:1"]
TURN = ["5:1 b6:1 5:.5 4:.5 4:1"]
SECTIONS = {
    "intro": [{"cell": "motif", "on": "all", "density": 4}],
    "verse_1": [{"cell": "answer", "on": "line_ends", "density": 1}],
    "outro": [{"cell": "motif", "on": "all", "density": 4,
               "rest_bars": [2]}],
}


def write_spec(song, **overrides):
    spec = {"schema": "ins/2",
            "cells": {"motif": MOTIF, "answer": ANSWER, "turn": TURN},
            "sections": json.loads(json.dumps(SECTIONS))}
    spec.update(overrides)
    dump(os.path.join(song, "ins.json"), spec)
    return spec


class SecondVoiceTests(unittest.TestCase):
    def test_missing_ins_leaves_fill_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            before = open(os.path.join(song, "fill.json"),
                          encoding="utf-8").read()
            p = run([WRITE_INS, "--song-dir", song])
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("missing", p.stderr)
            self.assertIn("ins.json", p.stderr)
            after = open(os.path.join(song, "fill.json"),
                         encoding="utf-8").read()
            self.assertEqual(before, after)

    def test_ins1_is_refused_with_migration_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            dump(os.path.join(song, "ins.json"), {
                "schema": "ins/1", "motif": MOTIF, "answer": ANSWER,
                "sections": SECTIONS})
            before = open(os.path.join(song, "fill.json"),
                          encoding="utf-8").read()
            p = run([WRITE_INS, "--song-dir", song])
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("ins/2", p.stderr)
            self.assertIn("cells", p.stderr)
            self.assertEqual(open(os.path.join(song, "fill.json"),
                                  encoding="utf-8").read(), before)

    def test_valid_spec_expands_cells_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            write_spec(song)
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            fill = load(os.path.join(song, "fill.json"))
            self.assertEqual(fill["fill"]["intro"][0][1],
                             "1:.5 b2:.5 b3:.5 4:.5 5:.5 b6:.5 b7:.5 1+:.5")
            self.assertEqual(fill["fill"]["intro"][1][1],
                             "1+:.5 b7:.5 b6:.5 5:.5 4:.5 b3:.5 b2:.5 1-:.5")
            # verse has no instrumental bars; only the line-end answer plays.
            self.assertEqual(fill["fill"]["verse_1"][0][1], "rest")
            self.assertEqual(fill["fill"]["verse_1"][1][1],
                             ANSWER[0])
            self.assertEqual(fill["fill"]["outro"][-1][1], "rest")
            hist = os.path.join(song, "16_work", "history",
                                "fill.before_ins.json")
            self.assertTrue(os.path.isfile(hist))
            first = open(os.path.join(song, "fill.json"),
                         encoding="utf-8").read()
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            second = open(os.path.join(song, "fill.json"),
                          encoding="utf-8").read()
            self.assertEqual(first, second)

    def test_three_cells_and_rules_vary_interludes(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            sk = load(os.path.join(song, "blueprint_skeleton.json"))
            sk["sections"].insert(1, {
                "id": "interlude_1", "kind": "interlude",
                "bars": [{"meter": "4/4"}, {"meter": "4/4"},
                         {"meter": "4/4"}, {"meter": "4/4"}]})
            sk["sections"].insert(2, {
                "id": "interlude_2", "kind": "interlude",
                "bars": [{"meter": "4/4"}, {"meter": "4/4"},
                         {"meter": "4/4"}, {"meter": "4/4"}]})
            dump(os.path.join(song, "blueprint_skeleton.json"), sk)
            fill = load(os.path.join(song, "fill.json"))
            fill["fill"]["interlude_1"] = [["rest", "rest", None, ""]] * 4
            fill["fill"]["interlude_2"] = [["rest", "rest", None, ""]] * 4
            dump(os.path.join(song, "fill.json"), fill)
            sections = {
                "intro": [{"cell": "motif", "on": "all", "density": 4}],
                "interlude_1": [{"cell": "motif", "on": "all", "density": 4}],
                "interlude_2": [{"cell": "answer", "on": "all", "density": 4}],
                "verse_1": [{"cell": "turn", "on": "line_ends", "density": 1}],
                "outro": [{"cell": "turn", "on": "all", "density": 4,
                           "rest_bars": [2]}],
            }
            write_spec(song, sections=sections)
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            got = load(os.path.join(song, "fill.json"))["fill"]
            self.assertNotEqual(got["interlude_1"], got["interlude_2"])
            self.assertEqual(got["verse_1"][1][1], TURN[0])
            self.assertEqual(got["outro"][1][1], "rest")
            before = open(os.path.join(song, "fill.json"),
                          encoding="utf-8").read()
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertEqual(before, open(os.path.join(song, "fill.json"),
                                          encoding="utf-8").read())

    def test_vocal_gaps_answer_only_inside_a_real_rest(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            fill = load(os.path.join(song, "fill.json"))
            fill["fill"]["verse_1"] = [
                ["1:1 1:1 r:2", "rest", None, "@verse_1.L1:1-2"],
                ["1:1 1:1", "rest", None, "@verse_1.L1:3-4"],
            ]
            dump(os.path.join(song, "fill.json"), fill)
            short = ["5:.5 b6:.5"]
            sections = {
                "intro": [{"cell": "motif", "on": "all", "density": 4}],
                "verse_1": [{"cell": "turn", "on": "vocal_gaps", "density": 2}],
                "outro": [{"cell": "motif", "on": "all", "density": 4,
                           "rest_bars": [2]}],
            }
            write_spec(song, cells={"motif": MOTIF, "turn": short},
                       sections=sections)
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            bar = load(os.path.join(song, "fill.json"))["fill"]["verse_1"][0][1]
            self.assertEqual(bar, "r:2 5:.5 b6:.5 r:1")
            # The second bar has no rest span and stays silent.
            self.assertEqual(
                load(os.path.join(song, "fill.json"))["fill"]["verse_1"][1][1],
                "rest")

    def test_vocal_gaps_failures_name_section_line_bar_and_do_not_write(self):
        cases = [
            ("too long", ["1:1 1:1 1:1 1:1"], "verse_1", "verse_1.L1",
             "bar 1", "gap is 2", "4 beat"),
            ("missing gap", TURN, "verse_1", "no explicit vocal rest spans",
             "r:<beats>"),
        ]
        for label, cell, sid, line_text, *rest in cases:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as tmp:
                song = make_song(tmp)
                fill = load(os.path.join(song, "fill.json"))
                fill["fill"]["verse_1"] = [
                    ["1:1 1:1 r:2", "rest", None, "@verse_1.L1:1-2"],
                    ["1:1 1:1", "rest", None, "@verse_1.L1:3-4"],
                ]
                if label == "missing gap":
                    fill["fill"]["verse_1"][0][0] = "1:1 1:1 1:1 1:1"
                dump(os.path.join(song, "fill.json"), fill)
                sections = {
                    "intro": [{"cell": "motif", "on": "all", "density": 4}],
                    "verse_1": [{"cell": "turn", "on": "vocal_gaps",
                                 "density": 2}],
                    "outro": [{"cell": "motif", "on": "all", "density": 4,
                               "rest_bars": [2]}],
                }
                write_spec(song, cells={"motif": MOTIF, "turn": cell},
                           sections=sections)
                before = open(os.path.join(song, "fill.json"),
                              encoding="utf-8").read()
                p = run([WRITE_INS, "--song-dir", song])
                self.assertNotEqual(p.returncode, 0, label)
                self.assertIn(sid, p.stderr)
                if label == "too long":
                    self.assertIn(line_text, p.stderr)
                    for needle in rest:
                        self.assertIn(needle, p.stderr)
                else:
                    self.assertIn(line_text, p.stderr)
                    for needle in rest:
                        self.assertIn(needle, p.stderr)
                self.assertEqual(
                    open(os.path.join(song, "fill.json"),
                         encoding="utf-8").read(), before, label)

    def test_shapes_and_selection_are_validated_without_partial_writes(self):
        cases = [
            ("missing section", lambda s: s["sections"].pop("verse_1"),
             "missing a choice for section 'verse_1'"),
            ("unknown section", lambda s: s["sections"].update(
                {"nowhere": {"cell": "motif", "on": "all", "density": 4}}),
             "unknown section(s): nowhere"),
            ("unknown cell", lambda s: s["sections"].update(
                {"intro": {"cell": "riff", "on": "all", "density": 4}}),
             "cell 'riff' is unknown"),
            ("unknown on", lambda s: s["sections"].update(
                {"intro": {"cell": "motif", "on": "sometimes",
                           "density": 4}}),
             "unknown 'on' 'sometimes'"),
            ("unknown key", lambda s: s.update({"extra": 1}),
             "unknown top-level key"),
            ("bad degree", lambda s: s["cells"].update(
                {"motif": ["1:1 b2:1 9:1 4:1"]}),
             "degree '9' is outside maqam kurd"),
            ("bad sum", lambda s: s["cells"].update(
                {"answer": ["b3:1 4:1 1:1 1:1 1:1"]}),
             "sums to 5 beats"),
            ("short full bar", lambda s: s["cells"].update(
                {"answer": ["b3:1 4:1 1:1"]}),
             "for full-bar placement"),
            ("non-rest outro", lambda s: s["sections"].update(
                {"outro": {"cell": "motif", "on": "all", "density": 4}}),
             "final bar 2 must be a rest"),
            ("missing density", lambda s: s["sections"].update(
                {"intro": {"cell": "motif", "on": "all"}}),
             "section 'intro' rule is missing 'density'"),
        ]
        for label, mutate, needle in cases:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as tmp:
                song = make_song(tmp)
                spec = write_spec(song)
                mutate(spec)
                dump(os.path.join(song, "ins.json"), spec)
                before = open(os.path.join(song, "fill.json"),
                              encoding="utf-8").read()
                p = run([WRITE_INS, "--song-dir", song])
                self.assertNotEqual(p.returncode, 0, label)
                self.assertIn(needle, p.stderr, label)
                after = open(os.path.join(song, "fill.json"),
                             encoding="utf-8").read()
                self.assertEqual(before, after, label)


    def test_eight_bar_cell_fills_an_interlude_and_nine_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            sk = load(os.path.join(song, "blueprint_skeleton.json"))
            sk["sections"].insert(1, {
                "id": "interlude_1", "kind": "interlude",
                "bars": [{"meter": "4/4"} for _ in range(8)]})
            dump(os.path.join(song, "blueprint_skeleton.json"), sk)
            fill = load(os.path.join(song, "fill.json"))
            fill["fill"]["interlude_1"] = [
                ["rest", "rest", None, ""] for _ in range(8)]
            dump(os.path.join(song, "fill.json"), fill)
            long_cell = [
                "1:1 b2:1 b3:1 4:1", "5:1 4:1 b3:1 b2:1",
                "1:1 b2:1 b3:1 4:1", "5:1 4:1 b3:1 b2:1",
                "b3:1 4:1 5:1 b6:1", "b7:1 b6:1 5:1 4:1",
                "b3:1 b2:1 1:1 b2:1", "1:1 b2:1 b3:1 1:1",
            ]
            sections = {
                "intro": [{"cell": "motif", "on": "all", "density": 4}],
                "interlude_1": [{"cell": "long", "on": "all", "density": 4}],
                "verse_1": [{"cell": "answer", "on": "line_ends", "density": 1}],
                "outro": [{"cell": "motif", "on": "all", "density": 4,
                           "rest_bars": [2]}],
            }
            write_spec(song, cells={"motif": MOTIF, "answer": ANSWER,
                                    "long": long_cell},
                       sections=sections)
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            got = load(os.path.join(song, "fill.json"))["fill"]["interlude_1"]
            self.assertEqual([row[1] for row in got], long_cell)
            # A ninth bar is refused with a named limit and writes nothing.
            spec = write_spec(song, cells={"motif": MOTIF, "answer": ANSWER,
                                           "long": long_cell + [long_cell[0]]},
                              sections=sections)
            before = open(os.path.join(song, "fill.json"),
                          encoding="utf-8").read()
            p = run([WRITE_INS, "--song-dir", song])
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("at most eight", p.stderr)
            self.assertIn("long", p.stderr)
            self.assertEqual(open(os.path.join(song, "fill.json"),
                                  encoding="utf-8").read(), before)

    def test_vocal_gaps_gap_min_and_gap_max_choose_by_length(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            fill = load(os.path.join(song, "fill.json"))
            # bar 1: one-beat note then a 3-beat gap; bar 2: 3-beat note,
            # then a 1-beat gap.
            fill["fill"]["verse_1"] = [
                ["1:1 r:3", "rest", None, "@verse_1.L1:1-2"],
                ["1:3 r:1", "rest", None, "@verse_1.L1:3-4"],
            ]
            dump(os.path.join(song, "fill.json"), fill)
            two_beat = ["5:1 b6:.5 5:.5"]
            sections = {
                "intro": [{"cell": "motif", "on": "all", "density": 4}],
                "verse_1": [{"cell": "two", "on": "vocal_gaps", "density": 2,
                             "gap_min": 2}],
                "outro": [{"cell": "motif", "on": "all", "density": 4,
                           "rest_bars": [2]}],
            }
            write_spec(song, cells={"motif": MOTIF, "turn": TURN,
                                    "two": two_beat},
                       sections=sections)
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            got = load(os.path.join(song, "fill.json"))["fill"]["verse_1"]
            self.assertEqual(got[0][1], "r:1 " + two_beat[0] + " r:1")
            self.assertEqual(got[1][1], "rest")
            # gap_max keeps only the one-beat gap and the one-beat cell fits.
            sections["verse_1"] = [{"cell": "short", "on": "vocal_gaps",
                                    "density": 2, "gap_max": 1}]
            write_spec(song, cells={"motif": MOTIF, "turn": TURN,
                                    "two": two_beat,
                                    "short": ["5:.5 b6:.5"]},
                       sections=sections)
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            got = load(os.path.join(song, "fill.json"))["fill"]["verse_1"]
            self.assertEqual(got[0][1], "rest")
            self.assertEqual(got[1][1], "r:3 5:.5 b6:.5")
            # No gap in range is a named error and writes nothing.
            sections["verse_1"] = [{"cell": "short", "on": "vocal_gaps",
                                    "density": 2, "gap_min": 4}]
            write_spec(song, cells={"motif": MOTIF, "turn": TURN,
                                    "two": two_beat,
                                    "short": ["5:.5 b6:.5"]},
                       sections=sections)
            before = open(os.path.join(song, "fill.json"),
                          encoding="utf-8").read()
            p = run([WRITE_INS, "--song-dir", song])
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("verse_1", p.stderr)
            self.assertIn("gap_min 4", p.stderr)
            self.assertEqual(open(os.path.join(song, "fill.json"),
                                  encoding="utf-8").read(), before)
            # gap_min/gap_max are only for vocal_gaps.
            sections["verse_1"] = [{"cell": "short", "on": "all",
                                    "density": 1, "gap_min": 1}]
            write_spec(song, cells={"motif": MOTIF, "turn": TURN,
                                    "short": ["5:.5 b6:.5"]},
                       sections=sections)
            p = run([WRITE_INS, "--song-dir", song])
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("only accepted with on 'vocal_gaps'", p.stderr)

    def test_write_ins_prints_an_instrument_repetition_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            write_spec(song)
            p = run([WRITE_INS, "--song-dir", song, "--dry-run"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("[dry-run] instrument summary: 4 active bar(s), "
                          "3 distinct bar string(s)", p.stdout)
            self.assertIn("longest active run 2 bar(s)", p.stdout)
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("[ins] instrument summary: 4 active bar(s), "
                          "3 distinct bar string(s)", p.stdout)
            self.assertIn("most repeated 2 (50%)", p.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
