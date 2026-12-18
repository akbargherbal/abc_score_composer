#!/usr/bin/env python3
"""0.3.13 W1: the model writes ins/1; write_ins.py expands and checks it."""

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
SECTIONS = {
    "intro": [{"cell": "motif", "on": "all", "density": 4}],
    "verse_1": [{"cell": "answer", "on": "line_ends", "density": 1}],
    "outro": [{"cell": "motif", "on": "all", "density": 4,
               "rest_bars": [2]}],
}


def write_spec(song, **overrides):
    spec = {"schema": "ins/1", "motif": MOTIF, "answer": ANSWER,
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
            first = open(os.path.join(song, "fill.json"),
                         encoding="utf-8").read()
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            second = open(os.path.join(song, "fill.json"),
                          encoding="utf-8").read()
            self.assertEqual(first, second)

    def test_two_motifs_produce_different_second_voice_bars(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            write_spec(song)
            run([WRITE_INS, "--song-dir", song])
            first = load(os.path.join(song, "fill.json"))["fill"]["intro"]
            other = [
                "5:1 b6:.5 5:.5 4:1 b3:1",
                "4:.5 b3:.5 b2:1 1:2",
            ]
            write_spec(song, motif=other)
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            second = load(os.path.join(song, "fill.json"))["fill"]["intro"]
            self.assertNotEqual([r[1] for r in first],
                                [r[1] for r in second])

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
            ("bad degree", lambda s: s.update(
                {"motif": ["1:1 b2:1 9:1 4:1"]}),
             "degree '9' is outside maqam kurd"),
            ("bad sum", lambda s: s.update(
                {"answer": ["b3:1 4:1 1:1"]}),
             "cell 'answer' bar 1 sums to 3 beats, meter needs 4"),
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
