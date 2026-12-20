#!/usr/bin/env python3
"""0.2.10 T1: author_fill.py turns line strings into Fill rows."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
SKELETON = os.path.join(ASSETS, "example_blueprint_skeleton.json")
FILL = os.path.join(ASSETS, "example_fill.json")
INTAKE = os.path.join(ASSETS, "example_intake.json")
sys.path.insert(0, SCRIPTS)

from author_fill import derive_line_syl, sung_groups, _degree_token_dur, FillError  # noqa: E402
from fractions import Fraction


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def line_strings(fill, skeleton):
    """Rebuild each line's voc string from the bars its syl ranges own."""
    out = {}
    for sec in skeleton["sections"]:
        rows = fill["fill"].get(sec["id"]) or []
        current = None
        parts = []
        for bar, row in zip(sec["bars"], rows):
            syl = str(bar.get("syl") or "")
            if "@" not in syl:
                if current:
                    out[current] = " ".join(parts)
                current, parts = None, []
                continue
            line = syl.split("@", 1)[1].rsplit(":", 1)[0]
            if line != current:
                if current:
                    out[current] = " ".join(parts)
                current, parts = line, []
            parts.append(row[0])
        if current:
            out[current] = " ".join(parts)
    return out


class AuthorFillTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="abc_author_fill_")

    def path(self, name):
        return os.path.join(self.tmp, name)

    def author(self, lines, *extra):
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump(lines, f)
        return run([os.path.join(SCRIPTS, "author_fill.py"),
                    "--skeleton", SKELETON, "--lines", lines_path,
                    "--out", self.path("fill.json")] + list(extra))

    def test_verse_1_roundtrip_equals_the_original_rows(self):
        fill = load(FILL)
        skeleton = load(SKELETON)
        lines = {k: v for k, v in line_strings(fill, skeleton).items()
                 if k.startswith("verse_1.")}
        p = self.author(lines, "--merge", FILL)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        got = load(self.path("fill.json"))
        self.assertEqual(got["fill"], fill["fill"])

    def test_bar_crossing_note_names_the_bar(self):
        p = self.author({"verse_1.L1": "1:3 1:1 1:2 1:2"},
                        "--merge", FILL)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("note crosses verse_1 bar 1", p.stderr)
        self.assertIn("accepted: shorten it or split it with ~", p.stderr)

    def test_bar_delimiter_roundtrip_matches_the_original_rows(self):
        fill = load(FILL)
        skeleton = load(SKELETON)
        sec = next(s for s in skeleton["sections"] if s["id"] == "verse_1")
        cells = []
        for bar, row in zip(sec["bars"], fill["fill"]["verse_1"]):
            if "@verse_1.L1" in str(bar.get("syl") or ""):
                cells.append(row[0])
        line = " | ".join(cells)
        p = self.author({"verse_1.L1": line}, "--merge", FILL)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        got = load(self.path("fill.json"))
        got_cells = [row[0] for bar, row in zip(sec["bars"], got["fill"]["verse_1"])
                     if "@verse_1.L1" in str(bar.get("syl") or "")]
        self.assertEqual(got_cells, cells)

    def test_bar_delimiter_count_mismatch_names_the_groups(self):
        p = self.author({"verse_1.L1": "1:2 | 2:2 | 1:2"},
                        "--merge", FILL)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("bar groups: 3 group(s) for 4 bars", p.stderr)

    def test_bar_delimiter_empty_group_is_named(self):
        p = self.author({"verse_1.L1": "| 2:2 | 1:2 | 2:2"},
                        "--merge", FILL)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("bar group 1", p.stderr)
        self.assertIn("is empty", p.stderr)

    def test_bar_delimiter_group_must_fill_its_bar(self):
        p = self.author({"verse_1.L1": "1:1 | 2:2 | 1:2 | 2:2"},
                        "--merge", FILL)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("bar group 1", p.stderr)
        self.assertIn("short by", p.stderr)

    def test_output_passes_the_compiler_check(self):
        fill = load(FILL)
        skeleton = load(SKELETON)
        lines = {k: v for k, v in line_strings(fill, skeleton).items()
                 if not k.startswith(("intro.", "interlude."))}
        p = self.author(lines, "--merge", FILL)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        p = run([os.path.join(SCRIPTS, "compile_abc.py"), "--check",
                 "--skeleton", SKELETON, "--fill", self.path("fill.json"),
                 "--intake", INTAKE])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("CHECK OK", p.stdout)

    def test_sung_groups_count_a_melisma_as_one_syllable(self):
        self.assertEqual(sung_groups("(1:.25 b2:.25) 1:1 r:1"), 2)
        self.assertEqual(sung_groups("rest"), 0)
        self.assertEqual(sung_groups("1:1 | 2:1"), 2)

    def test_derive_syl_ranges_and_total_check(self):
        ranges = derive_line_syl("v.L1", ["1:1 1:1", "rest", "1:1"], 3)
        self.assertEqual(ranges, ["@v.L1:1-2", "", "@v.L1:3-3"])
        with self.assertRaises(Exception) as caught:
            derive_line_syl("v.L1", ["1:1 1:1"], 3)
        self.assertIn("3 syllables", str(caught.exception))

    def test_derive_syl_cli_writes_ranges_and_compiles(self):
        fill = load(FILL)
        skeleton = load(SKELETON)
        lines = line_strings(fill, skeleton)
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump(lines, f)
        out = self.path("derived.json")
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", SKELETON, "--lines", lines_path,
                 "--out", out, "--merge", FILL, "--derive-syl",
                 "--intake", INTAKE])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        derived = load(out)
        for sec in skeleton["sections"]:
            for bar, row in zip(sec["bars"], derived["fill"].get(sec["id"], [])):
                if bar.get("syl"):
                    line = bar["syl"].split("@", 1)[1].rsplit(":", 1)[0]
                    self.assertTrue(str(row[3]).startswith("@" + line + ":"))
        p = run([os.path.join(SCRIPTS, "compile_abc.py"), "--check",
                 "--skeleton", SKELETON, "--fill", out, "--intake", INTAKE])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("CHECK OK", p.stdout)

    def test_derive_syl_requires_intake(self):
        p = self.author({"verse_1.L1": "1:4"}, "--merge", FILL,
                        "--derive-syl")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("--derive-syl needs --intake", p.stderr)

    def test_literal_syl_names_the_accepted_form(self):
        skeleton = load(SKELETON)
        skeleton["sections"][1]["bars"][0]["syl"] = "1 2 3"
        path = self.path("literal_syl.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(skeleton, f)
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"verse_1.L1": "1:1"}, f)
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", path, "--lines", lines_path,
                 "--out", self.path("out.json"), "--merge", FILL])
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("literal syl", p.stderr)
        self.assertIn("accepted: @line references from intake", p.stderr)

    def test_bar_with_two_lines_is_rejected(self):
        skeleton = load(SKELETON)
        skeleton["sections"][1]["bars"][0]["syl"] = (
            "@verse_1.L1:1-1 @verse_1.L2:1-1")
        path = self.path("two_lines.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(skeleton, f)
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"verse_1.L1": "1:1", "verse_1.L2": "1:1"}, f)
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", path, "--lines", lines_path,
                 "--out", self.path("out.json"), "--merge", FILL])
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("carries lines", p.stderr)

    def test_twelve_syllables_over_four_bars_make_three_groups_each(self):
        skeleton = {"meta": {"meter": "4/4", "key": "Dm"}, "sections": [
            {"id": "v1", "kind": "verse", "bars": [
                {"syl": "@v1.L1:1-3"}, {"syl": "@v1.L1:4-6"},
                {"syl": "@v1.L1:7-9"}, {"syl": "@v1.L1:10-12"}]}]}
        skel_path = self.path("skeleton.json")
        with open(skel_path, "w", encoding="utf-8") as f:
            json.dump(skeleton, f)
        intake_path = self.path("intake.json")
        with open(intake_path, "w", encoding="utf-8") as f:
            json.dump({"lines": [{"id": "v1.L1",
                                  "syllables": ["a"] * 12}]}, f)
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"v1.L1": ("1:1 2:1 3:2 " * 4).strip()}, f)
        out = self.path("fill.json")
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", skel_path, "--lines", lines_path,
                 "--out", out, "--derive-syl", "--intake", intake_path])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        rows = load(out)["fill"]["v1"]
        self.assertEqual(len(rows), 4)
        self.assertEqual([sung_groups(row[0]) for row in rows], [3, 3, 3, 3])
        for row in rows:
            self.assertEqual(row[0], "1:1 2:1 3:2")
            self.assertTrue(str(row[3]).startswith("@v1.L1:"))


    def test_a_trailing_answer_bar_with_empty_syl_is_left_alone(self):
        """0.3.6 W5: a 3+1 line cuts into 3 bars and keeps the rest bar."""
        skeleton = {"meta": {"meter": "2/4", "key": "Dm"}, "sections": [
            {"id": "v1", "kind": "verse", "bars": [
                {"syl": "@v1.L1:1-3"}, {"syl": "@v1.L1:4-6"},
                {"syl": "@v1.L1:7-9"}, {"syl": ""}]}]}
        skel_path = self.path("skeleton.json")
        with open(skel_path, "w", encoding="utf-8") as f:
            json.dump(skeleton, f)
        intake_path = self.path("intake.json")
        with open(intake_path, "w", encoding="utf-8") as f:
            json.dump({"lines": [{"id": "v1.L1",
                                  "syllables": ["a"] * 9}]}, f)
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"v1.L1": "1:.5 b2:.5 1:1 | 5:.5 4:.5 3:1 | "
                                "2:.5 1:.5 b2:1"}, f)
        out = self.path("fill.json")
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", skel_path, "--lines", lines_path,
                 "--out", out, "--derive-syl", "--intake", intake_path])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        rows = load(out)["fill"]["v1"]
        self.assertEqual(len(rows), 4)
        self.assertEqual([sung_groups(row[0]) for row in rows], [3, 3, 3, 0])
        self.assertEqual(rows[3], ["rest", "rest"])


    def _five_bar_inputs(self, plan=None, syllables=10):
        skeleton = {
            "meta": {"key": "Dm", "meter": "2/4", "tempo": 90},
            "sections": [{"id": "v", "kind": "verse", "bars": [
                {"ch": "Dm", "syl": f"@v.L1:{i * 2 + 1}-{i * 2 + 2}"}
                for i in range(5)
            ]}],
        }
        intake = {"lines": [{
            "id": "v.L1", "role": "sadr", "bayt": 1,
            "syllables": ["a"] * syllables, "text": "a b",
        }]}
        if plan is not None:
            intake["line_plan"] = {"lines": {"v.L1": plan}}
        paths = {}
        for name, data in (("skeleton", skeleton), ("intake", intake)):
            paths[name] = self.path(name + ".json")
            with open(paths[name], "w", encoding="utf-8") as f:
                json.dump(data, f)
        return paths

    def test_five_bar_line_needs_all_five_cells_and_names_the_fifth(self):
        inputs = self._five_bar_inputs()
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"v.L1": "1:2 2:2 1:2 2:2"}, f)
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", inputs["skeleton"], "--lines", lines_path,
                 "--out", self.path("fill.json")])
        self.assertEqual(p.returncode, 2)
        self.assertIn("line stops before v bar 5", p.stderr)
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"v.L1": "1:1 2:1 | 1:1 2:1 | 1:1 2:1 | "
                               "1:1 2:1 | 1:1 2:1"}, f)
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", inputs["skeleton"], "--lines", lines_path,
                 "--out", self.path("fill.json")])
        self.assertEqual(p.returncode, 0, p.stderr)
        fill = load(self.path("fill.json"))
        self.assertEqual(len(fill["fill"]["v"]), 5)
        self.assertEqual(fill["fill"]["v"][0][0], "1:1 2:1")
        self.assertEqual(fill["fill"]["v"][4][0], "1:1 2:1")

    def test_line_plan_inserts_inner_breath_and_ending_rest(self):
        inputs = self._five_bar_inputs(plan={
            "ending": "rest:0.5",
            "inner_breaths": [{"after_syl": 3, "max_beats": 0.5}],
        })
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"v.L1": "1:1 2:1 1:1 2:1 1:1 2:1 1:1 2:1 "
                               "1:1 2:1"}, f)
        out = self.path("fill.json")
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", inputs["skeleton"], "--lines", lines_path,
                 "--out", out, "--intake", inputs["intake"],
                 "--derive-syl"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        fill = load(out)
        rows = fill["fill"]["v"]
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[1][0], "1:1/2 r:1/2 2:1")
        self.assertEqual(rows[4][0], "1:1 2:1/2 r:1/2")
        self.assertEqual(rows[1][3], "@v.L1:3-4")
        # The compiled score records the planned rests as present.
        report_path = self.path("report.json")
        p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                 "--skeleton", inputs["skeleton"], "--fill", out,
                 "--intake", inputs["intake"], "-o", self.path("song.abc"),
                 "--report", report_path])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        report = load(report_path)
        self.assertTrue(report.get("line_plan_applied"))
        line = report["line_plan"]["lines"]["v.L1"]
        self.assertTrue(line["applied"])
        self.assertEqual(line["inner_breaths"][0]["status"], "present")
        self.assertEqual(line["ending"]["status"], "present")
        self.assertEqual(line["inner_breaths"][0]["present_beats"], 0.5)

    def test_written_rest_at_the_planned_boundary_is_kept(self):
        inputs = self._five_bar_inputs(plan={
            "ending": "rest:0.5",
            "inner_breaths": [{"after_syl": 3, "max_beats": 1.0}],
        })
        lines_path = self.path("lines.json")
        cells = ["1:1 2:1", "1:1/2 r:1/2 2:1", "1:1 2:1",
                 "1:1 2:1", "1:1 2:1/2 r:1/2"]
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"v.L1": " | ".join(cells)}, f)
        out = self.path("fill.json")
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", inputs["skeleton"], "--lines", lines_path,
                 "--out", out, "--intake", inputs["intake"]])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        rows = load(out)["fill"]["v"]
        self.assertEqual([row[0] for row in rows], cells)

    def test_planned_breath_with_no_room_fails_naming_line_and_bar(self):
        inputs = self._five_bar_inputs(
            plan={"ending": "run",
                  "inner_breaths": [{"after_syl": 1, "max_beats": 1.0}]},
            syllables=2)
        # One 2/4 bar with eight 1/4-beat notes leaves no note trimmable.
        skeleton = load(inputs["skeleton"])
        skeleton["sections"][0]["bars"] = [
            {"ch": "Dm", "syl": "@v.L1:1-2"}]
        with open(inputs["skeleton"], "w", encoding="utf-8") as f:
            json.dump(skeleton, f)
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"v.L1": " ".join(["1:.25"] * 8)}, f)
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", inputs["skeleton"], "--lines", lines_path,
                 "--out", self.path("fill.json"),
                 "--intake", inputs["intake"]])
        self.assertEqual(p.returncode, 2)
        self.assertIn("v.L1", p.stderr)
        self.assertIn("planned breath after syllable 1", p.stderr)
        self.assertIn("v bar 1", p.stderr)
        self.assertFalse(os.path.exists(self.path("fill.json")))

    def test_planned_ending_rest_with_no_room_fails_clearly(self):
        inputs = self._five_bar_inputs(
            plan={"ending": "rest:1.0", "inner_breaths": []})
        skeleton = load(inputs["skeleton"])
        skeleton["sections"][0]["bars"] = [
            {"ch": "Dm", "syl": "@v.L1:1-2"}]
        with open(inputs["skeleton"], "w", encoding="utf-8") as f:
            json.dump(skeleton, f)
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"v.L1": " ".join(["1:.25"] * 8)}, f)
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", inputs["skeleton"], "--lines", lines_path,
                 "--out", self.path("fill.json"),
                 "--intake", inputs["intake"]])
        self.assertEqual(p.returncode, 2)
        self.assertIn("v.L1", p.stderr)
        self.assertIn("planned ending rest:1.0", p.stderr)
        self.assertIn("v bar 1", p.stderr)
        self.assertFalse(os.path.exists(self.path("fill.json")))

    def test_legacy_lines_alias_still_reads_old_degree_string(self):
        inputs = self._five_bar_inputs()
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"v.L1": " | ".join(["1:1 2:1"] * 5)}, f)
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", inputs["skeleton"], "--legacy-lines",
                 lines_path, "--out", self.path("fill.json")])
        self.assertEqual(p.returncode, 0, p.stderr)
        rows = load(self.path("fill.json"))["fill"]["v"]
        self.assertEqual(len(rows), 5)
        self.assertTrue(all(row[0] == "1:1 2:1" for row in rows))

    def test_melody_needs_intake(self):
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", SKELETON, "--melody", self.path("m.json"),
                 "--out", self.path("fill.json")])
        self.assertEqual(p.returncode, 2)
        self.assertIn("--melody needs --intake", p.stderr)

    def test_no_line_plan_adds_no_forced_rest(self):
        inputs = self._five_bar_inputs()
        lines_path = self.path("lines.json")
        with open(lines_path, "w", encoding="utf-8") as f:
            json.dump({"v.L1": "1:1 2:1 1:1 2:1 1:1 2:1 1:1 2:1 "
                               "1:1 2:1"}, f)
        out = self.path("fill.json")
        p = run([os.path.join(SCRIPTS, "author_fill.py"),
                 "--skeleton", inputs["skeleton"], "--lines", lines_path,
                 "--out", out, "--intake", inputs["intake"]])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        rows = load(out)["fill"]["v"]
        self.assertTrue(all("r:" not in row[0] for row in rows))


def test_melisma_pitches_never_get_zero_duration():
    token = _degree_token_dur(["1", "2"], Fraction(1, 2), "verse_1.L1: bar 1")
    assert ":0" not in token and token == "(1:1/4 2:1/4)"
    error = None
    try:
        _degree_token_dur(["1", "2", "3"], Fraction(1, 2), "verse_1.L1: bar 1")
    except FillError as exc:
        error = str(exc)
    assert error is not None
    assert "verse_1.L1: bar 1" in error
    assert ":0" not in error
    assert "melisma has 3 pitches" in error


if __name__ == "__main__":
    unittest.main(verbosity=2)
