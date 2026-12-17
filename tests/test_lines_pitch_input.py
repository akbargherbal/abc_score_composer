#!/usr/bin/env python3
"""W4: the composer writes pitches; the tool owns bars, counts and words."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
AUTHOR = os.path.join(SCRIPTS, "author_fill.py")
COMPILE = os.path.join(SCRIPTS, "compile_abc.py")
sys.path.insert(0, SCRIPTS)
from author_fill import dur_of, split_units  # noqa: E402

ARABIC = ["وَ", "لَ", "قَدْ", "ذَكَرْ", "تُ", "كِ", "وَلْ", "رِّ"]


def run(*args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


def beats_sum(cell: str):
    return sum((dur_of(unit) for unit in split_units(cell)), 0)


class LinesPitchInputTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="abc_melody_")

    def path(self, name):
        return os.path.join(self.tmp, name)

    def melody_payload(self, pitches, cell="1/2 1/2 1/2 1/2 | 1/2 1/2 1/2 1/2"):
        return {"schema": "melody/2",
                "rhythm_cells": {"line_cell": cell},
                "lines": {"v.L1": {"rhythm": "line_cell",
                                   "pitches": pitches}}}

    def write(self, name, data):
        path = self.path(name)
        dump(path, data)
        return path

    def small_inputs(self, n_syllables=8, lines=None):
        """A skeleton whose one line owns two 2/4 bars, plus its intake."""
        if lines is None:
            lines = [{
                "id": "v.L1",
                "section": "v",
                "role": "sadr",
                "bayt": 1,
                "text": " ".join(ARABIC[:n_syllables]),
                "syllables": ARABIC[:n_syllables],
            }]
        half = n_syllables // 2
        skeleton = {
            "meta": {"key": "Dm", "meter": "2/4", "tempo": 80},
            "sections": [{
                "id": "v", "kind": "verse",
                "bars": [
                    {"ch": "Dm", "syl": f"@v.L1:1-{half}"},
                    {"ch": "Dm", "syl": f"@v.L1:{half + 1}-{n_syllables}"},
                ],
            }],
        }
        intake = {"schema": "intake/1", "lines": lines}
        return (self.write("skeleton.json", skeleton),
                self.write("intake.json", intake))

    def compile_args(self, skeleton, fill, intake, *extra):
        return (COMPILE, "--skeleton", skeleton, "--fill", fill,
                "--intake", intake, "-o", self.path("song.abc"),
                "--report", self.path("report.json"),
                "--validation-out", self.path("validation.abc"), *extra)

    def test_eight_syllable_line_fills_exact_bars_and_compiles(self):
        skeleton, intake = self.small_inputs()
        melody = self.write("melody.json", self.melody_payload(
            ["1", "2", "b3", "4", "5", "4", "3", "2"]))
        fill = self.path("fill.json")
        p = run(AUTHOR, "--skeleton", skeleton, "--melody", melody,
                "--intake", intake, "--out", fill)
        self.assertEqual(p.returncode, 0, p.stderr)
        rows = load(fill)["fill"]["v"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][3], "@v.L1:1-4")
        self.assertEqual(rows[1][3], "@v.L1:5-8")
        for row in rows:
            self.assertEqual(beats_sum(row[0]), 2)
        p = run(COMPILE, "--skeleton", skeleton, "--fill", fill,
                "--intake", intake, "--check-fill")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        p = run(*self.compile_args(skeleton, fill, intake))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        report = load(self.path("report.json"))
        self.assertEqual(report["syllables"], 8)
        self.assertEqual(report["alignment"]["syllables_used"], 8)
        self.assertEqual(len(report["word_table"]), 8)
        self.assertEqual(report["word_table"][0]["bar"], 1)
        self.assertEqual(report["word_table"][0]["line"], "v.L1")
        self.assertEqual(report["word_table"][0]["syllable"], 1)
        self.assertEqual(report["word_table"][0]["text"], ARABIC[0])
        self.assertEqual(report["word_table"][0]["notes"], 1)
        with open(self.path("validation.abc"), encoding="utf-8") as f:
            w_lines = [line for line in f if line.startswith("w:")]
        words = " ".join(line[2:].strip() for line in w_lines).split()
        self.assertIn(ARABIC[0], words)
        self.assertIn(ARABIC[-1], words)
        self.assertNotIn("s1", words)

    def test_wrong_pitch_count_fails_before_writing_the_fill(self):
        skeleton, intake = self.small_inputs()
        for pitches, got in ((["1"] * 7, 7), (["1"] * 9, 9)):
            melody = self.write("melody.json", self.melody_payload(pitches))
            fill = self.path("missing.json")
            if os.path.exists(fill):
                os.unlink(fill)
            p = run(AUTHOR, "--skeleton", skeleton, "--melody", melody,
                    "--intake", intake, "--out", fill)
            self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
            self.assertIn("v.L1", p.stderr)
            self.assertIn("expected 8", p.stderr)
            self.assertIn(f"got {got}", p.stderr)
            self.assertFalse(os.path.exists(fill))

    def test_melisma_is_one_syllable_with_two_notes(self):
        skeleton, intake = self.small_inputs()
        pitches = ["1", "2", "b3", ["4", "3"], "5", "4", "3", "2"]
        melody = self.write("melody.json", self.melody_payload(pitches))
        fill = self.path("fill.json")
        p = run(AUTHOR, "--skeleton", skeleton, "--melody", melody,
                "--intake", intake, "--out", fill)
        self.assertEqual(p.returncode, 0, p.stderr)
        rows = load(fill)["fill"]["v"]
        self.assertIn("(", rows[0][0])
        self.assertEqual(rows[0][3], "@v.L1:1-4")
        self.assertEqual(sum(1 for row in rows if "(" in row[0]), 1)
        p = run(*self.compile_args(skeleton, fill, intake, "--strict"))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        report = load(self.path("report.json"))
        self.assertEqual(report["syllables"], 8)
        self.assertEqual(report["vocal_notes"], 9)
        melisma_rows = [r for r in report["word_table"]
                        if r["syllable"] == 4]
        self.assertEqual(len(melisma_rows), 1)
        self.assertEqual(melisma_rows[0]["notes"], 2)
        with open(self.path("validation.abc"), encoding="utf-8") as f:
            words = " ".join(line[2:].strip() for line in f
                             if line.startswith("w:")).split()
        # One syllable token followed by one continuation star.
        pos = words.index(ARABIC[3])
        self.assertEqual(words[pos + 1], "*")

    def test_melody_honors_explicit_cell_rests_and_ignores_line_plan(self):
        skeleton, intake_path = self.small_inputs()
        intake = load(intake_path)
        fill = self.path("fill.json")
        intake["line_plan"] = {"lines": {"v.L1": {
            "weights": "HLLLHHHH",
            "inner_breaths": [{"after_syl": 4, "max_beats": 0.5}],
            "ending": "rest:0.5",
        }}}
        dump(intake_path, intake)
        cell = "1/2 1/2 1/4 1/4 r:1/2 | 1/4 1/4 1/4 1/4 r:1"
        melody = self.write("melody.json", self.melody_payload(
            ["1"] * 8, cell=cell))
        p = run(AUTHOR, "--skeleton", skeleton, "--melody", melody,
                "--intake", intake_path, "--out", fill)
        self.assertEqual(p.returncode, 0, p.stderr)
        rows = load(fill)["fill"]["v"]
        self.assertIn("r:1/2", rows[0][0])
        self.assertIn("r:1", rows[1][0])
        self.assertEqual(beats_sum(rows[0][0]), 2)
        self.assertEqual(beats_sum(rows[1][0]), 2)
        # A line_plan is a report, not a hidden default: no rest is inserted
        # when the model's cell writes none.
        no_rest = self.write("melody-norest.json", self.melody_payload(
            ["1"] * 8))
        out2 = self.path("fill-norest.json")
        p = run(AUTHOR, "--skeleton", skeleton, "--melody", no_rest,
                "--intake", intake_path, "--out", out2)
        self.assertEqual(p.returncode, 0, p.stderr)
        rows2 = load(out2)["fill"]["v"]
        self.assertFalse(any("r:" in row[0] for row in rows2))

    def test_melody_rejects_missing_unknown_and_literal_skeleton(self):
        skeleton, intake = self.small_inputs()
        known = self.melody_payload(["1"] * 8)
        bad = self.write("bad.json", {
            "schema": "melody/2",
            "rhythm_cells": {"line_cell": "1/2 1/2 1/2 1/2 | 1/2 1/2 1/2 1/2"},
            "lines": {"other.L1": {"rhythm": "line_cell",
                                   "pitches": ["1"] * 8}}})
        p = run(AUTHOR, "--skeleton", skeleton, "--melody", bad,
                "--intake", intake, "--out", self.path("out.json"))
        self.assertEqual(p.returncode, 2)
        self.assertIn("unknown line", p.stderr)
        empty = self.write("empty.json", {
            "schema": "melody/2", "rhythm_cells": {"c": "1 | 1 | 1 | 1"},
            "lines": {}})
        p = run(AUTHOR, "--skeleton", skeleton, "--melody", empty,
                "--intake", intake, "--out", self.path("out.json"))
        self.assertEqual(p.returncode, 2)
        self.assertIn("non-empty 'lines'", p.stderr)
        old = self.write("old.json", {"schema": "melody/1", "lines": {}})
        p = run(AUTHOR, "--skeleton", skeleton, "--melody", old,
                "--intake", intake, "--out", self.path("out.json"))
        self.assertEqual(p.returncode, 2)
        self.assertIn("melody/1 is no longer accepted", p.stderr)
        skel = load(skeleton)
        skel["sections"][0]["bars"][0]["syl"] = "1 2 3 4"
        literal_skel = self.write("literal.json", skel)
        good = self.write("good.json", known)
        p = run(AUTHOR, "--skeleton", literal_skel, "--melody", good,
                "--intake", intake, "--out", self.path("out.json"))
        self.assertEqual(p.returncode, 2)
        self.assertIn("literal syl", p.stderr)

    def test_two_named_cells_produce_different_note_lengths(self):
        skeleton, intake_path = self.small_inputs()
        intake = load(intake_path)
        dump(intake_path, intake)
        cells = {
            "even": "1/2 1/2 1/2 1/2 | 1/2 1/2 1/2 1/2",
            "long": "1/4 1/4 1/2 1 | 1/4 1/4 1/2 1",
        }
        fills = {}
        for name, cell in cells.items():
            melody = self.write(f"melody-{name}.json", {
                "schema": "melody/2",
                "rhythm_cells": {name: cell, "unused": "1 | 1"},
                "lines": {"v.L1": {"rhythm": name, "pitches": ["1"] * 8}}})
            out = self.path(f"fill-{name}.json")
            p = run(AUTHOR, "--skeleton", skeleton, "--melody", melody,
                    "--intake", intake_path, "--out", out)
            self.assertEqual(p.returncode, 0, p.stderr)
            rows = load(out)["fill"]["v"]
            for row in rows:
                self.assertEqual(beats_sum(row[0]), 2)
            fills[name] = [row[0] for row in rows]
        self.assertNotEqual(fills["even"], fills["long"])

    def test_missing_rhythm_cell_name_is_refused_without_default(self):
        skeleton, intake_path = self.small_inputs()
        for payload, needle in (
            ({"schema": "melody/2",
              "rhythm_cells": {"c": "1/2 1/2 1/2 1/2 | 1/2 1/2 1/2 1/2"},
              "lines": {"v.L1": {"pitches": ["1"] * 8}}},
             "missing 'rhythm' cell name"),
            ({"schema": "melody/2",
              "rhythm_cells": {"c": "1/2 1/2 1/2 1/2 | 1/2 1/2 1/2 1/2"},
              "lines": {"v.L1": {"rhythm": "nope", "pitches": ["1"] * 8}}},
             "rhythm cell 'nope' is not in rhythm_cells"),
        ):
            melody = self.write("melody.json", payload)
            p = run(AUTHOR, "--skeleton", skeleton, "--melody", melody,
                    "--intake", intake_path, "--out", self.path("out.json"))
            self.assertEqual(p.returncode, 2)
            self.assertIn(needle, p.stderr)

    def test_legacy_lines_still_accepts_the_old_degree_string(self):
        skeleton, intake = self.small_inputs()
        legacy = self.write("lines.json", {
            "v.L1": "1:.5 2:.5 3:.5 4:.5 | 5:.5 6:.5 7:.5 1:.5",
        })
        fill = self.path("fill.json")
        p = run(AUTHOR, "--skeleton", self.path("skeleton.json"),
                "--legacy-lines", legacy, "--out", fill)
        self.assertEqual(p.returncode, 0, p.stderr)
        rows = load(fill)["fill"]["v"]
        self.assertEqual(rows[0][0], "1:.5 2:.5 3:.5 4:.5")
        self.assertEqual(rows[1][0], "5:.5 6:.5 7:.5 1:.5")
        p = run(*self.compile_args(self.path("skeleton.json"), fill,
                                   intake))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_literal_syl_fails_with_intake_and_passes_only_as_override(self):
        intake = {"lines": [{
            "id": "v.L1", "section": "v", "role": "sadr", "bayt": 1,
            "text": "a b", "syllables": ["a", "b"],
        }]}
        intake_path = self.write("intake.json", intake)
        bp = {
            "meta": {"key": "Dm", "meter": "2/4", "tempo": 80},
            "sections": [{"id": "v", "kind": "verse", "bars": [
                {"voc": "1:1 2:1", "ins": "rest", "syl": "a b"},
            ]}],
        }
        bp_path = self.write("bp.json", bp)
        p = run(COMPILE, bp_path, "--intake", intake_path,
                "-o", self.path("song.abc"),
                "--report", self.path("report.json"))
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("literal_syl", p.stdout)
        self.assertIn("v.L1", p.stdout)
        self.assertIn('"bar": 0', p.stdout)
        self.assertFalse(os.path.exists(self.path("song.abc")))
        p = run(COMPILE, bp_path, "--intake", intake_path,
                "--allow-literal-syl", "-o", self.path("song.abc"),
                "--report", self.path("report.json"),
                "--validation-out", self.path("validation.abc"))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        report = load(self.path("report.json"))
        self.assertIs(report["line_map"], False)
        self.assertEqual(report["alignment"]["syllables_used"], 2)
        self.assertEqual([r["text"] for r in report["word_table"]], ["a", "b"])
        with open(self.path("validation.abc"), encoding="utf-8") as f:
            words = " ".join(line[2:].strip() for line in f
                             if line.startswith("w:")).split()
        self.assertEqual(words, ["a", "b"])

    def test_missing_or_partial_line_fails_and_complete_line_passes(self):
        lines = [
            {"id": "v.L1", "section": "v", "role": "sadr", "bayt": 1,
             "text": "", "syllables": ["a", "b", "c", "d"]},
            {"id": "v.L2", "section": "v", "role": "ajuz", "bayt": 1,
             "text": "", "syllables": ["e", "f", "g", "h"]},
        ]
        intake_path = self.write("intake.json", {"lines": lines})

        bars_for = {
            "@v.L1:1-2": "1:2 2:2",
            "@v.L1:3-4": "3:2 4:2",
            "@v.L1:1-4": "1:1 2:1 3:1 4:1",
            "@v.L2:1-2": "5:2 6:2",
            "@v.L2:1-4": "5:1 6:1 7:1 1:1",
        }

        def bp(syl_bars):
            return {
                "meta": {"key": "Dm", "meter": "4/4", "tempo": 80},
                "sections": [{"id": "v", "kind": "verse", "bars": [
                    {"voc": bars_for[s], "ins": "rest", "syl": s}
                    for s in syl_bars
                ]}],
            }

        # Missing the whole second line.
        p = run(COMPILE, self.write("missing.json", bp(
            ["@v.L1:1-2", "@v.L1:3-4"])), "--intake", intake_path,
            "-o", self.path("song.abc"))
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("lyrics_unused", p.stdout)
        self.assertIn("v.L2", p.stdout)
        self.assertIn("lyrics_total", p.stdout)

        # Partial first line.
        p = run(COMPILE, self.write("partial.json", bp(
            ["@v.L1:1-2", "@v.L2:1-2"])), "--intake", intake_path,
            "-o", self.path("song.abc"))
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("lyrics_partial", p.stdout)

        # All lines present.
        p = run(COMPILE, self.write("full.json", bp(
            ["@v.L1:1-4", "@v.L2:1-4"])), "--intake", intake_path,
            "-o", self.path("song.abc"), "--report", self.path("report.json"))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        report = load(self.path("report.json"))
        self.assertEqual(report["alignment"]["syllables_used"], 8)
        self.assertEqual(report["alignment"]["lines_total"], 2)
        self.assertEqual(report["alignment"]["missing_lines"], [])
        self.assertEqual(report["alignment"]["partial_lines"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
