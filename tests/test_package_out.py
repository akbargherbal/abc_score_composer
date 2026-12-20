#!/usr/bin/env python3
"""0.3.11 W6: packaging has a short delivery mode and full review."""

from __future__ import annotations

import hashlib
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
DEFAULT_EXPECTED = [
    "00_lyrics.txt",
    "00_source.json",
    "01_lyrics_working.txt",
    "02_brief.json",
    "02_budget.json",
    "04_form_plan.json",
    "05_lyrics_scan.json",
    "06_intake.json",
    "07_blueprint_skeleton.json",
    "08_melody.json",
    "08_fill.json",
    "09_song.abc",
    "10_song.report.json",
    "11_song.validation.abc",
    "12_report.json",
    "14_provenance.json",
    "15_trace.jsonl",
]
FULL_EXPECTED = [
    "00_lyrics.txt",
    "00_source.json",
    "01_lyrics_working.txt",
    "02_brief.json",
    "02_brief.md",
    "03_shape.json",
    "03_shape.md",
    "04_form_plan.json",
    "04_plan.json",
    "05_lyrics_scan.json",
    "06_intake.json",
    "07_blueprint_skeleton.json",
    "08_fill.json",
    "09_song.abc",
    "10_song.report.json",
    "10_craft.json",
    "11_song.validation.abc",
    "12_record.json",
    "12_record.md",
    "13_read_back.json",
    "13_read_back.md",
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


def write_source(song):
    write(os.path.join(song, "lyrics.txt"), LYRICS)
    raw = LYRICS.encode("utf-8")
    write_json(os.path.join(song, "source.json"), {
        "schema": "lyrics_source/1",
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw), "source": "test"})
    write(os.path.join(song, "lyrics_working.txt"), LYRICS)


def make_delivery_song(tmp: str) -> str:
    song = os.path.join(tmp, "song")
    os.makedirs(song)
    write_source(song)
    write_json(os.path.join(song, "brief.json"), {
        "schema": "brief/1", "mode": "delivery",
        "parameters": {"key": "Dm", "maqam": "kurd", "meter": "2/4",
                       "tempo": 74},
        "duration": {"ceiling_seconds": 300, "natural_seconds": 60,
                     "bar_budget": 10},
        "assumed": [], "assumptions": [],
        "spine": "one verse",
        "lines": [{"id": "B1", "role": "spine", "text": "يا ليل"}],
        "style_terms": [
            {"term": "melismatic", "status": "adapted",
             "why": "the vocal line carries the turns"}],
        "style_decisions": [],
    })
    write_json(os.path.join(song, "budget.json"), {
        "schema": "budget/1", "bars_needed": 2,
        "ceiling_seconds": 300,
        "recommended_tempo": 74})
    write_json(os.path.join(song, "form_plan.json"), {
        "schema": "form_plan/1",
        "sections": [{"id": "verse_1", "kind": "verse",
                      "source": "verse_1", "bars": 2}],
    })
    write_json(os.path.join(song, "lyrics_scan.json"), {
        "schema": "lyrics_scan/1", "lines": [],
        "prosody": {"schema": "prosody_scan/1", "meter_guess": None,
                    "scanned": 0, "free": 0}})
    write_json(os.path.join(song, "intake.json"), {"sections": []})
    write_json(os.path.join(song, "blueprint_skeleton.json"),
               {"meta": {}, "sections": []})
    write_json(os.path.join(song, "melody.json"), {
        "schema": "melody/2", "rhythm_cells": {}, "lines": {}})
    write_json(os.path.join(song, "fill.json"), {"fill": {}})
    write(os.path.join(song, "song.abc"), "X:1\nK:Dm\n")
    write_json(os.path.join(song, "song.report.json"), {"bars": 2})
    write(os.path.join(song, "song.validation.abc"), "X:1\n")
    write_json(os.path.join(song, "report.json"), {
        "schema": "report/1", "ok": True, "errors": []})
    write_json(os.path.join(song, "provenance.json"), [])
    return song


def make_song(tmp: str) -> str:
    """The full-review fixture, including all paper slots."""
    song = os.path.join(tmp, "song")
    os.makedirs(song)
    write_source(song)
    write_json(os.path.join(song, "brief.json"), {
        "schema": "brief/1", "mode": "full_review",
        "parameters": {"key": "Dm", "maqam": "kurd", "meter": "2/4",
                       "tempo": 74},
        "duration": {"ceiling_seconds": 300, "natural_seconds": 60,
                     "bar_budget": 10},
        "assumed": [], "assumptions": [],
        "spine": "one verse",
        "lines": [{"id": "B1", "role": "spine", "text": "يا ليل"}],
        "style_terms": [
            {"term": "melismatic", "status": "adapted",
             "why": "the vocal line carries the turns"}],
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
    write_json(os.path.join(song, "craft.json"), {
        "schema": "craft/1", "checked": True,
        "tests": [{"test": "phrasing", "status": "pass"}],
        "summary": {"pass": 1, "below": 0, "waived": 0}})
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


class DeliveryPackageTests(unittest.TestCase):
    def test_default_packages_only_short_slots(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_delivery_song(tmp)
            # Paper files left in the folder do not enter a delivery zip.
            write(os.path.join(song, "brief.md"), "# old brief\n")
            write_json(os.path.join(song, "record.json"), {"entries": []})
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                self.assertEqual(z.namelist(), DEFAULT_EXPECTED)
                report = json.loads(z.read("12_report.json"))
            self.assertTrue(report["ok"])
            self.assertIn(": ", p.stdout)

    def test_delivery_requires_budget_melody_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_delivery_song(tmp)
            for name in ("budget.json", "melody.json", "report.json"):
                os.remove(os.path.join(song, name))
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertIn("[missing_file]", p.stderr)
            for name in ("budget.json", "melody.json", "report.json"):
                self.assertIn(name, p.stderr)
            self.assertFalse(os.path.exists(out))

    def test_a_failed_compact_report_writes_no_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_delivery_song(tmp)
            write_json(os.path.join(song, "report.json"), {
                "schema": "report/1", "ok": False,
                "errors": ["[bar_sum] bar 1"]})
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertIn("[report]", p.stderr)
            self.assertFalse(os.path.exists(out))

    def test_corpus_receipt_is_the_last_slot(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_delivery_song(tmp)
            entry = [{"line": "verse_1.L1", "kind": "phrase",
                      "phrase_id": "P001", "source_id": "suno-0031.abc",
                      "source_bars": [63, 64], "adaptation": "new ending"}]
            write_json(os.path.join(song, "provenance.json"), entry)
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                self.assertEqual(z.namelist(), DEFAULT_EXPECTED)
                self.assertEqual(json.loads(z.read("14_provenance.json")),
                                 entry)

    def test_empty_provenance_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_delivery_song(tmp)
            write_json(os.path.join(song, "provenance.json"), {})
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertIn("[empty_provenance]", p.stderr)
            self.assertFalse(os.path.exists(out))

    def test_agent_files_ride_in_work_and_the_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_delivery_song(tmp)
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
            self.assertEqual(trace[0]["mode"], "delivery")
            self.assertEqual(trace[0].get("gates"), {
                "check_lyrics": True, "check_brief": True, "report": True})
            self.assertIn("lyrics_working.txt", trace[0]["inputs"] or {})
            self.assertTrue(any(row.get("file") == "16_work/compose.py"
                                and row.get("role") == "agent"
                                for row in trace))

    def test_a_file_in_16_work_keeps_one_prefix(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_delivery_song(tmp)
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
            song = make_delivery_song(tmp)
            write(os.path.join(song, "compose.py"), "print(1)\n")
            os.makedirs(os.path.join(song, "16_work"))
            write(os.path.join(song, "16_work", "compose.py"), "print(2)\n")
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertIn("[collision]", p.stderr)
            self.assertIn("16_work/compose.py", p.stderr)
            self.assertFalse(os.path.exists(out))

    def test_stale_zip_archives_are_not_packaged(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_delivery_song(tmp)
            write(os.path.join(song, "out2.zip"), "not a zip\n")
            write(os.path.join(song, "OUT_SAVED.ZIP"), "not a zip\n")
            os.makedirs(os.path.join(song, "16_work"), exist_ok=True)
            write(os.path.join(song, "16_work", "old.zip"), "not a zip\n")
            out = os.path.join(song, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                names = z.namelist()
                self.assertFalse(any(n.lower().endswith(".zip") for n in names),
                                 names)

    def test_optional_craft_json_rides_in_slot_10_and_below_does_not_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_delivery_song(tmp)
            write_json(os.path.join(song, "craft.json"), {
                "schema": "craft/1", "checked": True,
                "tests": [{"test": "phrasing", "status": "below",
                           "detail": "no full-bar rest"}],
                "summary": {"pass": 0, "below": 1, "waived": 0},
            })
            out = os.path.join(tmp, "out.zip")
            p = run(song, out, "--require-craft",
                    "--allow-craft", "owner accepted the stop")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("deprecated", p.stderr)
            with zipfile.ZipFile(out) as z:
                names = z.namelist()
            self.assertIn("10_craft.json", names)
            self.assertLess(names.index("10_craft.json"),
                            names.index("11_song.validation.abc"))
            self.assertLess(names.index("09_song.abc"),
                            names.index("10_craft.json"))

    def test_judge_page_stays_beside_out_zip_and_never_rides_inside(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_delivery_song(tmp)
            write(os.path.join(song, "judge.md"), "# Judge: song\n")
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                names = z.namelist()
                trace = z.read("15_trace.jsonl").decode("utf-8")
            self.assertNotIn("judge.md", names)
            self.assertNotIn("16_work/judge.md", names)
            self.assertNotIn("judge.md", trace)
            self.assertTrue(os.path.isfile(os.path.join(song, "judge.md")))

    def test_missing_brief_fails_by_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_delivery_song(tmp)
            os.remove(os.path.join(song, "brief.json"))
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertIn("brief.json", p.stderr)
            self.assertIn("[missing_file]", p.stderr)
            self.assertFalse(os.path.exists(out))


class FullReviewPackageTests(unittest.TestCase):
    def test_full_review_packages_the_paper_slots(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                self.assertEqual(z.namelist(), FULL_EXPECTED)
                trace = [json.loads(line) for line in
                         z.read("15_trace.jsonl").decode("utf-8").splitlines()]
            self.assertEqual(trace[0]["mode"], "full_review")

    def test_full_review_flag_overrides_delivery_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            brief_path = os.path.join(song, "brief.json")
            with open(brief_path, encoding="utf-8") as f:
                brief = json.load(f)
            brief["mode"] = "delivery"
            write_json(brief_path, brief)
            out = os.path.join(tmp, "out.zip")
            p = run(song, out, "--full-review")
            self.assertEqual(p.returncode, 0, p.stderr)
            with zipfile.ZipFile(out) as z:
                self.assertEqual(z.namelist(), FULL_EXPECTED)

    def test_full_review_requires_paper_slots_by_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            os.remove(os.path.join(song, "record.md"))
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertIn("[missing_file]", p.stderr)
            self.assertIn("record.md", p.stderr)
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


if __name__ == "__main__":
    unittest.main(verbosity=2)


def test_delivery_refuses_an_incomplete_brief_and_writes_no_zip():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_delivery_song(tmp)
        path = os.path.join(song, "brief.json")
        with open(path, encoding="utf-8") as f:
            brief = json.load(f)
        del brief["parameters"]["key"]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(brief, f)
        out = os.path.join(tmp, "out.zip")
        p = run(song, out)
        assert p.returncode == 1
        assert "key" in p.stderr
        assert not os.path.exists(out)
