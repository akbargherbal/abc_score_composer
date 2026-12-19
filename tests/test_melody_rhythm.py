#!/usr/bin/env python3
"""0.3.13 W3: melody/2 named rhythm cells and explicit rests."""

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
SKETCH = os.path.join(SCRIPTS, "sketch_melody.py")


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
    skeleton = {
        "schema": "blueprint/1",
        "meta": {"key": "Dm", "meter": "2/4", "tempo": 80},
        "sections": [{"id": "v", "kind": "verse", "bars": [
            {"ch": "Dm", "syl": "@v.L1:1-4"},
            {"ch": "Dm", "syl": "@v.L1:5-8"},
        ]}],
    }
    intake = {"schema": "intake/1", "lines": [{
        "id": "v.L1", "section": "v", "role": "sadr", "bayt": 1,
        "text": "a b c d e f g h",
        "syllables": ["a", "b", "c", "d", "e", "f", "g", "h"],
    }]}
    brief = {"schema": "brief/1",
             "parameters": {"key": "Dm", "maqam": "kurd",
                            "meter": "2/4", "tempo": 80}}
    scan = {"schema": "lyrics_scan/1",
            "lines": [{"id": "v.L1", "section": "v", "role": "sadr",
                       "text": "a b c d e f g h",
                       "syllables": intake["lines"][0]["syllables"]}]}
    form = {"schema": "form_plan/1", "sections": [
        {"id": "v", "kind": "verse", "bars": 2}],
        "line_bars": {"v.L1": 2}}
    dump(os.path.join(song, "blueprint_skeleton.json"), skeleton)
    dump(os.path.join(song, "intake.json"), intake)
    dump(os.path.join(song, "brief.json"), brief)
    dump(os.path.join(song, "lyrics_scan.json"), scan)
    dump(os.path.join(song, "form_plan.json"), form)
    dump(os.path.join(song, "fill.json"), {"fill": {}})
    return song


def payload(cell="1/2 1/2 1/2 1/2 | 1/2 1/2 1/2 1/2",
            pitches=None, rhythm="cell", name="cell"):
    return {"schema": "melody/2",
            "rhythm_cells": {name: cell},
            "lines": {"v.L1": {"rhythm": rhythm,
                               "pitches": pitches or ["1"] * 8}}}


class MelodyRhythmTests(unittest.TestCase):
    def test_old_schema_and_missing_choices_are_refused(self):
        cases = [
            ("old schema", {"schema": "melody/1", "lines": {}},
             "melody/1 is no longer accepted"),
            ("missing cells", {"schema": "melody/2", "lines": {}},
             "non-empty 'rhythm_cells'"),
            ("missing line rhythm", {
                "schema": "melody/2",
                "rhythm_cells": {"c": "1/2 1/2 1/2 1/2 | "
                                      "1/2 1/2 1/2 1/2"},
                "lines": {"v.L1": {"pitches": ["1"] * 8}}},
             "missing 'rhythm' cell name"),
            ("unknown cell", {
                "schema": "melody/2",
                "rhythm_cells": {"c": "1/2 1/2 1/2 1/2 | "
                                      "1/2 1/2 1/2 1/2"},
                "lines": {"v.L1": {"rhythm": "nope",
                                   "pitches": ["1"] * 8}}},
             "rhythm cell 'nope' is not in rhythm_cells"),
            ("deg in cell", payload(cell="1:1 | 1:1"),
             "pitches belong in the line's pitches list"),
        ]
        for label, data, needle in cases:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as tmp:
                song = make_song(tmp)
                dump(os.path.join(song, "melody.json"), data)
                p = run([AUTHOR, "--skeleton",
                         os.path.join(song, "blueprint_skeleton.json"),
                         "--melody", os.path.join(song, "melody.json"),
                         "--intake", os.path.join(song, "intake.json"),
                         "--out", os.path.join(song, "fill.json")])
                self.assertEqual(p.returncode, 2, label)
                self.assertIn(needle, p.stderr, label)

    def test_wrong_unit_count_names_line_bar_and_required_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            dump(os.path.join(song, "melody.json"), payload(
                cell="1/2 1/2 1/2 | 1/2 1/2 1/2 1/2"))
            p = run([AUTHOR, "--skeleton",
                     os.path.join(song, "blueprint_skeleton.json"),
                     "--melody", os.path.join(song, "melody.json"),
                     "--intake", os.path.join(song, "intake.json"),
                     "--out", os.path.join(song, "fill-out.json")])
            self.assertEqual(p.returncode, 2)
            self.assertIn("v.L1", p.stderr)
            self.assertIn("v bar 1", p.stderr)
            self.assertIn("has 3 duration unit(s) for 4 syllable group(s)",
                          p.stderr)
            self.assertFalse(os.path.exists(
                os.path.join(song, "fill-out.json")))

    def test_bar_sum_and_rest_room_are_checked(self):
        for cell, needle in (
            ("1/2 1/2 1/2 1 | 1/2 1/2 1/2 1/2",
             "sums to 5/2 beats, bar needs 2"),
            ("1/4 1/4 1/4 1/4 r:2 | 1/2 1/2 1/2 1/2",
             "sums to 3 beats, bar needs 2"),
        ):
            with tempfile.TemporaryDirectory() as tmp:
                song = make_song(tmp)
                dump(os.path.join(song, "melody.json"), payload(cell=cell))
                p = run([AUTHOR, "--skeleton",
                         os.path.join(song, "blueprint_skeleton.json"),
                         "--melody", os.path.join(song, "melody.json"),
                         "--intake", os.path.join(song, "intake.json"),
                         "--out", os.path.join(song, "fill-out.json")])
                self.assertEqual(p.returncode, 2)
                self.assertIn("v bar 1", p.stderr)
                self.assertIn(needle, p.stderr)

    def test_explicit_rests_are_honored_and_no_rest_is_inserted(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            intake = load(os.path.join(song, "intake.json"))
            intake["line_plan"] = {"lines": {"v.L1": {
                "inner_breaths": [{"after_syl": 4, "max_beats": 0.5}],
                "ending": "rest:0.5"}}}
            dump(os.path.join(song, "intake.json"), intake)
            cell = "1/2 1/2 1/4 1/4 r:1/2 | 1/4 1/4 1/4 1/4 r:1"
            dump(os.path.join(song, "melody.json"), payload(cell=cell))
            out = os.path.join(song, "fill.json")
            p = run([AUTHOR, "--skeleton",
                     os.path.join(song, "blueprint_skeleton.json"),
                     "--melody", os.path.join(song, "melody.json"),
                     "--intake", os.path.join(song, "intake.json"),
                     "--out", out])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            rows = load(out)["fill"]["v"]
            self.assertIn("r:1/2", rows[0][0])
            self.assertIn("r:1", rows[1][0])
            # Without a written rest the same line_plan is not applied.
            dump(os.path.join(song, "melody.json"), payload())
            out2 = os.path.join(song, "fill2.json")
            p = run([AUTHOR, "--skeleton",
                     os.path.join(song, "blueprint_skeleton.json"),
                     "--melody", os.path.join(song, "melody.json"),
                     "--intake", os.path.join(song, "intake.json"),
                     "--out", out2])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertFalse(any("r:" in row[0]
                                 for row in load(out2)["fill"]["v"]))

    def test_two_cells_make_different_fills(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            fills = []
            for name, cell in (
                ("even", "1/2 1/2 1/2 1/2 | 1/2 1/2 1/2 1/2"),
                ("long", "1/4 1/4 1/2 1 | 1/4 1/4 1/2 1"),
            ):
                dump(os.path.join(song, "melody.json"), payload(cell=cell))
                out = os.path.join(song, f"fill-{name}.json")
                p = run([AUTHOR, "--skeleton",
                         os.path.join(song, "blueprint_skeleton.json"),
                         "--melody", os.path.join(song, "melody.json"),
                         "--intake", os.path.join(song, "intake.json"),
                         "--out", out])
                self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                fills.append([r[0] for r in load(out)["fill"]["v"]])
            self.assertNotEqual(fills[0], fills[1])

    def test_sketch_prints_options_and_writes_no_melody(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            p = run([SKETCH, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("no melody.json written", p.stdout)
            self.assertIn("melody/2", p.stdout)
            self.assertIn("maqam kurd", p.stdout)
            self.assertIn("v.L1", p.stdout)
            self.assertIn("boxes: 4 | 4", p.stdout)
            self.assertIn("r:", p.stdout)
            self.assertIn("cell example", p.stdout)
            self.assertIn("returned line", p.stdout)
            self.assertFalse(os.path.exists(
                os.path.join(song, "melody.json")))

    def test_sketch_shows_breath_words_and_beats_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            intake = load(os.path.join(song, "intake.json"))
            intake["lines"][0]["text"] = "one two three four five six seven eight"
            intake["line_plan"] = {"lines": {"v.L1": {
                "words": [0, 0, 1, 1, 2, 2, 3, 3],
                "inner_breaths": [{"after_syl": 4, "max_beats": 1.0}],
                "ending": "run"}}}
            dump(os.path.join(song, "intake.json"), intake)
            scan = load(os.path.join(song, "lyrics_scan.json"))
            scan["lines"][0]["text"] = "one two three four five six seven eight"
            dump(os.path.join(song, "lyrics_scan.json"), scan)
            p = run([SKETCH, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn('after word "two" / before "three"', p.stdout)
            self.assertIn("bar 1", p.stdout)
            self.assertIn("up to 1.0 beat(s) fit", p.stdout)
            self.assertFalse(os.path.exists(os.path.join(song, "melody.json")))

    def test_bad_rest_names_line_bar_and_leaves_existing_fill(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            out = os.path.join(song, "fill.json")
            sentinel = {"keep": True}
            dump(out, sentinel)
            dump(os.path.join(song, "melody.json"), payload(
                cell="1/4 1/4 1/4 1/4 r:2 | 1/2 1/2 1/2 1/2"))
            p = run([AUTHOR, "--skeleton",
                     os.path.join(song, "blueprint_skeleton.json"),
                     "--melody", os.path.join(song, "melody.json"),
                     "--intake", os.path.join(song, "intake.json"),
                     "--out", out])
            self.assertEqual(p.returncode, 2)
            self.assertIn("v.L1", p.stderr)
            self.assertIn("v bar 1", p.stderr)
            self.assertIn("rest does not fit", p.stderr)
            self.assertEqual(load(out), sentinel)

    def test_breath_flag_is_legacy_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            dump(os.path.join(song, "melody.json"), payload())
            p = run([AUTHOR, "--skeleton",
                     os.path.join(song, "blueprint_skeleton.json"),
                     "--melody", os.path.join(song, "melody.json"),
                     "--intake", os.path.join(song, "intake.json"),
                     "--out", os.path.join(song, "fill.json"), "--breath"])
            self.assertEqual(p.returncode, 2)
            self.assertIn("legacy for --legacy-lines only", p.stderr)
            self.assertEqual(load(os.path.join(song, "fill.json")),
                             {"fill": {}})


if __name__ == "__main__":
    unittest.main(verbosity=2)
