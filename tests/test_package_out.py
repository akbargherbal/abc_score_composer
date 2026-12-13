#!/usr/bin/env python3
"""0.3.0 W5: out.zip uses the folder's fixed names, in pipeline order."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(BASE, "scripts", "package_out.py")

LYRICS = "يا ليل يا عين\nقلبي تعب وحدي هنا\n"
EXPECTED = [
    "00_lyrics.txt",
    "01_lyrics_working.txt",
    "02_brief.json", "02_brief.md",
    "03_shape.json", "03_shape.md",
    "04_form_plan.json", "04_plan.json",
    "05_lyrics_scan.json",
    "06_intake.json",
    "07_blueprint_skeleton.json",
    "08_fill.json",
    "09_song.abc",
    "10_song.report.json",
    "11_song.validation.abc",
    "12_record.json", "12_record.md",
    "13_read_back.json", "13_read_back.md",
    "14_provenance.json",
    "15_trace.jsonl",
]


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def make_song(tmp: str) -> str:
    song = os.path.join(tmp, "song")
    os.makedirs(song)
    write(os.path.join(song, "lyrics.txt"), LYRICS)
    write(os.path.join(song, "lyrics_working.txt"), LYRICS)
    write_json(os.path.join(song, "brief.json"), {
        "schema": "brief/1",
        "parameters": {"key": "Dm", "maqam": "kurd", "meter": "2/4",
                       "tempo": 74},
        "lines": [{"id": "B1", "role": "spine", "text": "يا ليل"}],
        "style_decisions": [],
    })
    write(os.path.join(song, "brief.md"), "# Brief\n")
    write_json(os.path.join(song, "shape.json"), {
        "schema": "shape/1", "spine": "one verse",
        "sections": [{"id": "verse_1", "name": "Verse 1", "bars": 2,
                      "kind": "verse"}],
        "relations": [], "anchors": {}, "cut": [],
    })
    write(os.path.join(song, "shape.md"), "# Shape\n")
    write_json(os.path.join(song, "form_plan.json"), {
        "schema": "form_plan/1",
        "sections": [{"id": "verse_1", "kind": "verse",
                      "source": "verse_1", "bars": 2}],
    })
    write_json(os.path.join(song, "plan.json"), {
        "schema": "plan/1", "form": "verse",
        "sections": [{"id": "verse_1", "mean_pitch": 66,
                      "texture": "medium", "voices": ["voc"],
                      "second_voice": "silent"}],
        "lines": [],
        "hook": {"bars": [1], "statements": [{"bar": 1, "change": "none"}]},
        "climax": {"bar": 1, "prepared_by": "verse_1"}})
    write_json(os.path.join(song, "lyrics_scan.json"), {
        "schema": "lyrics_scan/1", "lines": []})
    write_json(os.path.join(song, "intake.json"), {"sections": []})
    write_json(os.path.join(song, "blueprint_skeleton.json"),
               {"meta": {}, "sections": []})
    write_json(os.path.join(song, "fill.json"), {"fill": {}})
    write(os.path.join(song, "song.abc"), "X:1\nK:Dm\n")
    write_json(os.path.join(song, "song.report.json"), {"bars": 2})
    write(os.path.join(song, "song.validation.abc"), "X:1\n")
    write_json(os.path.join(song, "record.json"), {
        "schema": "record/1",
        "entries": [{"bar": 1, "what": "the voice enters",
                     "serves": "B1", "alternative": "start with oud"}],
    })
    write(os.path.join(song, "record.md"), "# Record\n")
    write_json(os.path.join(song, "read_back.json"), {
        "schema": "read_back/1",
        "answers": [
            {"question": "stop", "text": "voice stops", "bar": 2},
            {"question": "height", "text": "median rises", "bar": 1},
            {"question": "return", "text": "chorus returns", "bar": 1},
            {"question": "second_line", "text": "ins answers", "bar": 2},
            {"question": "peak", "text": "barest bar", "bar": 2},
        ],
    })
    write(os.path.join(song, "read_back.md"), "# Read back\n")
    write_json(os.path.join(song, "provenance.json"), [])
    return song


def run(song, out, *extra):
    return subprocess.run([sys.executable, SCRIPT, "--song-dir", song,
                           "-o", out, *extra], capture_output=True, text=True)


class PackageOutTests(unittest.TestCase):
    def test_ordered_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                self.assertEqual(z.namelist(), EXPECTED)
            self.assertIn(": ", p.stdout)

    def test_corpus_receipt_is_the_last_slot(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            entry = [{"line": "verse_1.L1", "kind": "phrase",
                      "phrase_id": "P001", "source_id": "suno-0031.abc",
                      "source_bars": [63, 64], "adaptation": "new ending"}]
            write_json(os.path.join(song, "provenance.json"), entry)
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                self.assertEqual(z.namelist(), EXPECTED)
                self.assertEqual(json.loads(z.read("14_provenance.json")),
                                 entry)

    def test_empty_provenance_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            write_json(os.path.join(song, "provenance.json"), {})
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertIn("[empty_provenance]", p.stderr)
            self.assertFalse(os.path.exists(out))

    def test_agent_files_ride_in_work_and_the_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            write(os.path.join(song, "compose.py"), "print('hi')\n")
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                names = z.namelist()
                self.assertIn("16_work/compose.py", names)
                trace = [json.loads(line) for line in
                         z.read("15_trace.jsonl").decode("utf-8").splitlines()]
            self.assertEqual(trace[0]["schema"], "trace/1")
            self.assertIn("lyrics_working.txt", trace[0]["inputs"] or {})
            self.assertTrue(any(row.get("file") == "16_work/compose.py"
                                and row.get("role") == "agent"
                                for row in trace))

    def test_a_file_in_16_work_keeps_one_prefix(self):
        """0.3.6 W1b: the archive and the trace both say 16_work once."""
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            os.makedirs(os.path.join(song, "16_work"))
            write(os.path.join(song, "16_work", "compose.py"), "print(1)\n")
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                names = z.namelist()
                trace = [json.loads(line) for line in
                         z.read("15_trace.jsonl").decode("utf-8").splitlines()]
            self.assertIn("16_work/compose.py", names)
            self.assertNotIn("16_work/16_work/compose.py", names)
            rows = [row for row in trace if row.get("role") == "agent"]
            self.assertEqual([row["file"] for row in rows],
                             ["16_work/compose.py"])

    def test_two_files_that_map_to_one_arc_name_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            write(os.path.join(song, "compose.py"), "print(1)\n")
            os.makedirs(os.path.join(song, "16_work"))
            write(os.path.join(song, "16_work", "compose.py"), "print(2)\n")
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertIn("[collision]", p.stderr)
            self.assertIn("16_work/compose.py", p.stderr)
            self.assertFalse(os.path.exists(out))

    def test_a_three_entry_record_packages(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            write_json(os.path.join(song, "record.json"), {
                "schema": "record/1",
                "entries": [
                    {"bar": 1, "what": "the voice enters alone",
                     "serves": "-", "alternative": "start with the oud"},
                    {"bar": 2, "what": "the peak lands",
                     "serves": "-", "alternative": "keep it low"},
                    {"bar": 1, "what": "the head returns with a new tail",
                     "serves": "-", "alternative": "copy the chorus"},
                ],
            })
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                names = z.namelist()
                self.assertIn("12_record.json", names)

    def test_craft_json_rides_in_slot_10(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            write_json(os.path.join(song, "craft.json"), {
                "schema": "craft/1", "checked": True,
                "tests": [{"test": "phrasing", "status": "pass"}],
                "summary": {"pass": 1, "fail": 0, "waived": 0},
            })
            out = os.path.join(tmp, "out.zip")
            p = run(song, out, "--require-craft")
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                names = z.namelist()
                self.assertIn("10_craft.json", names)
                self.assertLess(names.index("10_song.report.json"),
                                names.index("10_craft.json"))
                self.assertLess(names.index("10_craft.json"),
                                names.index("11_song.validation.abc"))
                trace = [json.loads(line) for line in
                         z.read("15_trace.jsonl").decode("utf-8").splitlines()]
            self.assertTrue(any(row.get("file") == "10_craft.json"
                                for row in trace))

    def test_require_craft_refuses_a_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            out = os.path.join(tmp, "out.zip")
            p = run(song, out, "--require-craft")
            self.assertEqual(p.returncode, 1)
            self.assertIn("[craft]", p.stderr)
            self.assertFalse(os.path.exists(out))

    def test_a_failing_craft_row_is_refused_by_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            write_json(os.path.join(song, "craft.json"), {
                "schema": "craft/1", "checked": True,
                "tests": [{"test": "phrasing", "status": "fail",
                           "detail": "no full-bar rest"}],
                "summary": {"pass": 0, "fail": 1, "waived": 0},
            })
            out = os.path.join(tmp, "out.zip")
            p = run(song, out, "--require-craft")
            self.assertEqual(p.returncode, 1)
            self.assertIn("phrasing FAIL", p.stderr)
            self.assertFalse(os.path.exists(out))

    def test_allow_craft_records_the_exception(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            write_json(os.path.join(song, "craft.json"), {
                "schema": "craft/1", "checked": True,
                "tests": [{"test": "phrasing", "status": "fail",
                           "detail": "no full-bar rest"}],
                "summary": {"pass": 0, "fail": 1, "waived": 0},
            })
            out = os.path.join(tmp, "out.zip")
            p = run(song, out, "--require-craft",
                    "--allow-craft", "owner accepted the stop")
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(os.path.join(song, "craft.json"),
                      encoding="utf-8") as f:
                self.assertEqual(json.load(f)["allow_craft"],
                                 "owner accepted the stop")

    def test_allow_craft_needs_a_reason(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            out = os.path.join(tmp, "out.zip")
            p = run(song, out, "--allow-craft", " ")
            self.assertEqual(p.returncode, 1)
            self.assertIn("needs a reason", p.stderr)
            self.assertFalse(os.path.exists(out))

    def test_missing_brief_fails_by_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            os.remove(os.path.join(song, "brief.json"))
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertIn("brief.json", p.stderr)
            self.assertIn("[missing_file]", p.stderr)
            self.assertFalse(os.path.exists(out))


if __name__ == "__main__":
    unittest.main(verbosity=2)
