#!/usr/bin/env python3
"""0.3.11 W6: delivery uses one compact report; full review stays opt-in."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
REVIEW = os.path.join(BASE, "tests", "fixtures", "review_0_3_4")
VALIDATE = os.path.join(SCRIPTS, "validate_and_inspect.py")
COMPILE = os.path.join(SCRIPTS, "compile_abc.py")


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


class CompactReportTests(unittest.TestCase):
    def test_compact_report_has_mechanics_totals_words_and_prosody(self):
        with tempfile.TemporaryDirectory() as tmp:
            abc = os.path.join(tmp, "song.abc")
            report = os.path.join(tmp, "song.report.json")
            validation = os.path.join(tmp, "song.validation.abc")
            p = run([COMPILE, "--skeleton",
                     os.path.join(ASSETS, "example_blueprint_skeleton.json"),
                     "--fill", os.path.join(ASSETS, "example_fill.json"),
                     "--intake", os.path.join(ASSETS, "example_intake.json"),
                     "-o", abc, "--report", report,
                     "--validation-out", validation])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            intake = load(os.path.join(ASSETS, "example_intake.json"))
            lyrics = "يا ليل يا عين\n"
            with open(os.path.join(tmp, "lyrics.txt"), "w",
                      encoding="utf-8") as f:
                f.write(lyrics)
            raw = lyrics.encode("utf-8")
            source = {
                "schema": "lyrics_source/1",
                "sha256": hashlib.sha256(raw).hexdigest(),
                "bytes": len(raw),
            }
            dump(os.path.join(tmp, "source.json"), source)
            dump(os.path.join(tmp, "intake.json"), intake)
            dump(os.path.join(tmp, "brief.json"), {
                "schema": "brief/1", "mode": "delivery",
                "parameters": {"key": "Dm", "maqam": "kurd",
                               "meter": "2/4", "tempo": 80},
                "lines": [], "style_decisions": [],
            })
            prosody = {
                "schema": "prosody_scan/1", "meter_guess": "al-Kāmil",
                "scanned": 1, "free": 0, "flagged_lines": [],
            }
            dump(os.path.join(tmp, "lyrics_scan.json"), {
                "schema": "lyrics_scan/1",
                "totals": {"lines": intake["totals"]["lines"],
                           "syllables": intake["totals"]["syllables"]},
                "lines": [],
                "prosody": prosody,
            })
            compact = os.path.join(tmp, "compact.json")
            p = run([VALIDATE, abc, "--report", report,
                     "--validation", validation,
                     "--compact-out", compact, "--strict"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            data = load(compact)
            self.assertEqual(data["schema"], "report/1")
            self.assertTrue(data["ok"])
            self.assertEqual(data["errors"], [])
            self.assertEqual(data["source_sha256"], source["sha256"])
            with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
                self.assertEqual(data["skill_version"], f.read().strip())
            self.assertEqual(data["bars"], 30)
            with open(report, encoding="utf-8") as f:
                raw_report = json.load(f)
            self.assertEqual(data["tempo"], raw_report["meta"]["tempo"])
            self.assertTrue(data["lines"]["matched"])
            self.assertTrue(data["syllables"]["matched"])
            self.assertEqual(data["lines"]["scan"],
                             intake["totals"]["lines"])
            self.assertEqual(data["syllables"]["score"],
                             intake["totals"]["syllables"])
            self.assertTrue(data["word_table"])
            real_texts = [row.get("text") for row in data["word_table"]]
            self.assertTrue(any(text and "s" not in str(text)[:1]
                                for text in real_texts))
            self.assertGreater(data["word_table_summary"]["rows"], 0)
            craft_rows = {row["test"]: row for row in data["craft"]}
            self.assertEqual(set(craft_rows), {
                "phrasing", "tessitura", "variation", "counterpoint",
                "climax"})
            for row in craft_rows.values():
                self.assertIn(row["status"], ("pass", "below", "waived"))
            self.assertEqual(data["prosody"], prosody)
            self.assertIn("12_report.json", data["package_slots"])
            self.assertNotIn("02_brief.md", data["package_slots"])
            self.assertIn("duration", data)
            self.assertIn("targets", data)
            self.assertIn("waivers", data)
            self.assertIn("notes", data)

    def test_validate_writes_report_json_by_default_and_below_stays_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            abc = os.path.join(tmp, "song.abc")
            report = os.path.join(tmp, "song.report.json")
            shutil.copy(os.path.join(REVIEW, "song.abc"), abc)
            shutil.copy(os.path.join(REVIEW, "song.report.json"), report)
            dump(os.path.join(tmp, "brief.json"), {
                "schema": "brief/1", "mode": "delivery",
                "parameters": {"key": "Dm", "maqam": "kurd",
                               "meter": "2/4", "tempo": 80},
                "lines": [], "style_decisions": [],
            })
            dump(os.path.join(tmp, "intake.json"), {"lines": []})
            p = run([VALIDATE, abc, "--report", report, "--strict"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            data = load(os.path.join(tmp, "report.json"))
            self.assertTrue(data["ok"])
            statuses = {row["test"]: row["status"]
                        for row in data["craft"]}
            self.assertIn("below", statuses.values())
            self.assertTrue(data["targets"])
            self.assertTrue(all(row["status"] in ("met", "below", "waived")
                                for row in data["targets"]))
            self.assertTrue(any(row["status"] == "below"
                                for row in data["targets"]))


def test_missing_maqam_is_named_not_silently_kurd(tmp_path):
    song = tmp_path / "song"
    song.mkdir()
    (song / "brief.json").write_text('{"parameters": {"meter": "4/4"}}', encoding="utf-8")
    for name in ("lyrics_scan.json", "blueprint_skeleton.json", "form_plan.json",
                 "fill.json", "ins.json"):
        (song / name).write_text("{}", encoding="utf-8")
    p = run([os.path.join(SCRIPTS, "sketch_melody.py"), "--song-dir", str(song)])
    assert p.returncode != 0
    assert "[missing_maqam]" in p.stderr
    assert "kurd" not in p.stdout.lower()
    p = run([os.path.join(SCRIPTS, "write_ins.py"), "--song-dir", str(song)])
    assert p.returncode != 0
    assert "[missing_maqam]" in p.stderr


if __name__ == "__main__":
    unittest.main(verbosity=2)


def test_package_works_with_and_without_review_note_and_craft_below():
    import zipfile
    sys.path.insert(0, os.path.join(BASE, "tests"))
    from test_package_out import make_delivery_song
    with tempfile.TemporaryDirectory() as tmp:
        song = make_delivery_song(tmp)
        # A craft-below report and a visible leap warning do not block package.
        dump(os.path.join(song, "craft.json"), {
            "schema": "craft/1", "checked": True,
            "tests": [{"test": "variation", "status": "below",
                       "detail": "low variation"}],
            "summary": {"pass": 0, "below": 1, "waived": 0}})
        out = os.path.join(tmp, "out1.zip")
        p = run([os.path.join(SCRIPTS, "package_out.py"),
                 "--song-dir", song, "-o", out])
        assert p.returncode == 0, p.stderr
        note = os.path.join(song, "16_work", "revision.md")
        os.makedirs(os.path.dirname(note), exist_ok=True)
        with open(note, "w", encoding="utf-8") as f:
            f.write("# Revision\n\nLeft the ending alone; the rest reads well.\n")
        out2 = os.path.join(tmp, "out2.zip")
        p = run([os.path.join(SCRIPTS, "package_out.py"),
                 "--song-dir", song, "-o", out2])
        assert p.returncode == 0, p.stderr
        with zipfile.ZipFile(out2) as z:
            assert "16_work/revision.md" in z.namelist()
