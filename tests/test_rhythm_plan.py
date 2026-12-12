#!/usr/bin/env python3
"""0.3.4 W1: rhythm_plan.py writes one cell of durations per sung bar."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
SKELETON = os.path.join(ASSETS, "example_blueprint_skeleton.json")
INTAKE = os.path.join(ASSETS, "example_intake.json")
CELLS = os.path.join(ASSETS, "rhythm_cells.json")
sys.path.insert(0, SCRIPTS)

from rhythm_plan import PlanError, build_plan, load_json, summarise  # noqa: E402


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


def four_four_skeleton() -> dict:
    return {
        "meta": {"meter": "4/4", "key": "Dm", "tempo": 69},
        "sections": [{
            "id": "verse_1", "kind": "verse",
            "bars": [
                {"syl": "@verse_1.L1:1-3"},
                {"syl": "@verse_1.L1:4-7"},
                {"syl": "@verse_1.L1:8-11"},
                {"syl": "@verse_1.L1:12-14"},
            ],
        }],
    }


def beats(value: str) -> Fraction:
    return Fraction(str(value))


class CellsFileTest(unittest.TestCase):
    def test_every_cell_sums_to_its_meter(self):
        cells = load_json(CELLS)
        for meter, table in cells["meters"].items():
            num, den = (int(x) for x in meter.split("/"))
            want = Fraction(num * 4, den)
            for count, pool in table.items():
                for cell in pool:
                    self.assertEqual(len(cell["d"]), int(count), cell["id"])
                    total = sum((beats(d) for d in cell["d"]), Fraction(0))
                    self.assertEqual(total, want, f"{meter} {cell['id']}")

    def test_held_tag_matches_the_last_note(self):
        cells = load_json(CELLS)
        held_min = beats(cells["rules"]["held_min_beats"])
        for table in cells["meters"].values():
            for pool in table.values():
                for cell in pool:
                    self.assertEqual(
                        "held" in cell["tags"],
                        beats(cell["d"][-1]) >= held_min,
                        cell["id"])


class BuildPlanTest(unittest.TestCase):
    def test_covers_every_syllable_and_sums_each_bar(self):
        plan = build_plan(four_four_skeleton(), {"lines": []}, load_json(CELLS))
        line = plan["lines"]["verse_1.L1"]
        self.assertEqual(line["syllables"], 14)
        self.assertEqual(len(line["slots"]), 14)
        self.assertEqual(plan["totals"]["bars"], 4)
        for bar, count in zip((0, 1, 2, 3), (3, 4, 4, 3)):
            total = sum((beats(s["beats"]) for s in line["slots"]
                         if s["bar"] == bar), Fraction(0))
            self.assertEqual(total, Fraction(4), f"bar {bar}")

    def test_the_line_ends_on_a_held_note(self):
        plan = build_plan(four_four_skeleton(), {"lines": []}, load_json(CELLS))
        last = plan["lines"]["verse_1.L1"]["slots"][-1]["beats"]
        self.assertGreaterEqual(beats(last), Fraction(3, 2))

    def test_same_input_gives_the_same_plan(self):
        cells = load_json(CELLS)
        first = build_plan(four_four_skeleton(), {"lines": []}, cells)
        second = build_plan(four_four_skeleton(), {"lines": []}, cells)
        self.assertEqual(first, second)

    def test_no_adjacent_bar_repeats_the_cell(self):
        plan = build_plan(four_four_skeleton(), {"lines": []}, load_json(CELLS))
        cells = plan["lines"]["verse_1.L1"]["cells"]
        self.assertEqual(len(set(cells)), len(cells))

    def test_voc_template_has_one_hole_per_slot(self):
        plan = build_plan(four_four_skeleton(), {"lines": []}, load_json(CELLS))
        line = plan["lines"]["verse_1.L1"]
        tokens = line["voc"].split()
        self.assertEqual(len(tokens), len(line["slots"]))
        self.assertTrue(all(t.startswith("x:") for t in tokens))

    def test_unknown_meter_names_the_meter(self):
        skeleton = four_four_skeleton()
        skeleton["meta"]["meter"] = "7/8"
        with self.assertRaises(PlanError) as ctx:
            build_plan(skeleton, {"lines": []}, load_json(CELLS))
        self.assertIn("7/8", str(ctx.exception))


class CliTest(unittest.TestCase):
    def test_cli_writes_the_plan_and_prints_totals(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "rhythm_plan.json")
            got = run([os.path.join("scripts", "rhythm_plan.py"),
                       "--skeleton", SKELETON, "--intake", INTAKE,
                       "--out", out])
            self.assertEqual(got.returncode, 0, got.stderr)
            self.assertIn("[rhythm]", got.stdout)
            with open(out, encoding="utf-8") as f:
                plan = json.load(f)
            self.assertEqual(plan["schema"], "rhythm_plan/1")
            self.assertEqual(plan["totals"]["bars"], 24)

    def test_cli_reports_a_missing_cell_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            skel = os.path.join(tmp, "skel.json")
            with open(skel, "w", encoding="utf-8") as f:
                json.dump({"meta": {"meter": "7/8"}, "sections": [
                    {"id": "s", "kind": "verse",
                     "bars": [{"syl": "@s.L1:1-3"}]}]}, f)
            out = os.path.join(tmp, "plan.json")
            got = run([os.path.join("scripts", "rhythm_plan.py"),
                       "--skeleton", skel, "--intake", INTAKE, "--out", out])
            self.assertEqual(got.returncode, 2)
            self.assertIn("no cell table", got.stderr)


if __name__ == "__main__":
    unittest.main()
