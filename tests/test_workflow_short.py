#!/usr/bin/env python3
"""0.3.11 W7: deterministic default and full-review workflows, no LLM."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
REVIEW_LYRICS = os.path.join(BASE, "tests", "fixtures", "review_0_3_4",
                             "lyrics.txt")
INTAKE = os.path.join(SCRIPTS, "intake_lyrics.py")
SAVE = os.path.join(SCRIPTS, "save_lyrics.py")
BUDGET = os.path.join(SCRIPTS, "song_budget.py")
AUTHOR = os.path.join(SCRIPTS, "author_fill.py")
COMPILE = os.path.join(SCRIPTS, "compile_abc.py")
VALIDATE = os.path.join(SCRIPTS, "validate_and_inspect.py")
PAPER = os.path.join(SCRIPTS, "paper.py")
PACKAGE = os.path.join(SCRIPTS, "package_out.py")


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


def default_song(tmp: str) -> dict:
    """Run the full default workflow in ``tmp/song`` and return its paths."""
    song = os.path.join(tmp, "song")
    os.makedirs(song)
    with open(REVIEW_LYRICS, encoding="utf-8") as f:
        lyrics = f.read().replace("[Verse 1]", "[Verse 1 | soft]", 1)
    paste = ("Maqam kurd, 4/4, 104 BPM, melismatic, steady two-voice pulse\n\n"
             "---\n\n" + lyrics)
    with open(os.path.join(song, "input.txt"), "w", encoding="utf-8") as f:
        f.write(paste)
    p = run([SAVE, song, "--from", os.path.join(song, "input.txt")])
    assert p.returncode == 0, p.stderr
    p = run([INTAKE, "--scan", os.path.join(song, "lyrics_working.txt"),
             "-o", os.path.join(song, "lyrics_scan.json")])
    assert p.returncode == 0, p.stderr
    p = run([BUDGET, "--lyrics", os.path.join(song, "lyrics.txt"),
             "--scan", os.path.join(song, "lyrics_scan.json"),
             "--tempo", "104", "--meter", "4/4", "--max-seconds", "265",
             "--tempo-min", "90", "--tempo-max", "110", "--step", "1",
             "--out", os.path.join(song, "budget.json")])
    assert p.returncode == 2, p.stdout + p.stderr
    assert "TRADE" in p.stdout
    budget = load(os.path.join(song, "budget.json"))
    brief = {
        "schema": "brief/1", "mode": "delivery",
        "parameters": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                       "tempo": 104},
        "duration": {
            "ceiling_seconds": budget["ceiling_seconds"],
            "natural_seconds": budget["natural_seconds"],
            "bar_budget": budget["bar_budget"],
        },
        "lines": [{"id": "B1", "role": "spine",
                   "text": "the heart repeats its question"}],
        "spine": "the heart repeats its question",
        "style_terms": [
            {"term": "melismatic", "status": "kept", "target": "melisma",
             "why": "the paste names it"},
            {"term": "steady two-voice pulse", "status": "adapted",
             "why": "a steady vocal with restful instrument rows"},
        ],
        "targets": {"melisma": 1.4},
        "waivers": [],
        "style_decisions": [],
    }
    dump(os.path.join(song, "brief.json"), brief)
    p = run([PAPER, "check-brief", song, "--require-parameters",
             "--require-duration", "--require-style"])
    assert p.returncode == 1, p.stdout + p.stderr
    p = run([PAPER, "check-brief", song, "--allow-long",
             "review fixture: 120 bars at 104 BPM is 277 s",
             "--accepted-by", "assumption"])
    assert p.returncode == 0, p.stdout + p.stderr
    p = run([INTAKE, "--in", os.path.join(song, "lyrics_working.txt"),
             "-o", os.path.join(song, "intake.json"),
             "--skeleton", os.path.join(song, "blueprint_skeleton.json"),
             "--default-form", "--brief", os.path.join(song, "brief.json")])
    assert p.returncode == 0, p.stdout + p.stderr
    scan = load(os.path.join(song, "lyrics_scan.json"))
    skeleton = load(os.path.join(song, "blueprint_skeleton.json"))
    brief = load(os.path.join(song, "brief.json"))
    ma, mb = str(brief["parameters"].get("meter") or "4/4").split("/")
    beats = int(ma) * 4 // int(mb)
    boxes = {}
    for sec in skeleton.get("sections") or []:
        if sec.get("same_as"):
            continue
        for bar in sec.get("bars") or []:
            hits = re.findall(r"@([^:\s]+):(\d+)-(\d+)",
                              str(bar.get("syl") or ""))
            if not hits:
                continue
            lid = hits[0][0]
            count = sum(int(z) - int(x) + 1 for name, x, z in hits
                        if name == lid)
            boxes.setdefault(lid, []).append(count)
    cells = {}
    cell_for = {}
    pattern = ["1", "b2", "b3", "2", "1", "5-", "1", "5"]
    pattern = ["1", "b2", "b3", "4", "5", "4", "b3", "1"]
    melody = {"schema": "melody/2", "rhythm_cells": cells, "lines": {}}
    for index, line in enumerate(scan["lines"]):
        lid = line["id"]
        key = tuple(boxes.get(lid) or [])
        if key not in cell_for:
            name = "cell_%d" % (len(cell_for) + 1)
            cell_for[key] = name
            bars = []
            for count in key:
                halves = beats * 2
                base, rem = divmod(halves, count)
                bars.append(" ".join(
                    (str(v) + "/2" if v % 2 else str(v // 2))
                    for v in [base + (1 if j < rem else 0)
                              for j in range(count)]))
            cells[name] = " | ".join(bars)
        pitches = [pattern[(j + index) % len(pattern)]
                   for j in range(len(line["syllables"]))]
        if lid.endswith(".L2") or index == len(scan["lines"]) - 1:
            pitches[-1] = "1"
        melody["lines"][lid] = {"rhythm": cell_for[key], "pitches": pitches}
    dump(os.path.join(song, "melody.json"), melody)
    p = run([AUTHOR, "--skeleton",
             os.path.join(song, "blueprint_skeleton.json"),
             "--melody", os.path.join(song, "melody.json"),
             "--intake", os.path.join(song, "intake.json"),
             "--out", os.path.join(song, "fill.json")])
    assert p.returncode == 0, p.stdout + p.stderr
    p = run([COMPILE, "--skeleton",
             os.path.join(song, "blueprint_skeleton.json"),
             "--fill", os.path.join(song, "fill.json"),
             "--intake", os.path.join(song, "intake.json"),
             "-o", os.path.join(song, "song.abc"),
             "--report", os.path.join(song, "song.report.json"),
             "--validation-out", os.path.join(song, "song.validation.abc"),
             "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    p = run([VALIDATE, os.path.join(song, "song.abc"),
             "--report", os.path.join(song, "song.report.json"),
             "--validation", os.path.join(song, "song.validation.abc"),
             "--compact-out", os.path.join(song, "report.json"),
             "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    dump(os.path.join(song, "provenance.json"), [])
    p = run([PACKAGE, "--song-dir", song, "-o",
             os.path.join(song, "out.zip")])
    assert p.returncode == 0, p.stdout + p.stderr
    return {"song": song, "budget": budget, "scan": scan}


class DefaultWorkflowTests(unittest.TestCase):
    def test_default_workflow_from_paste_to_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = default_song(tmp)
            song = state["song"]
            scan = state["scan"]
            # Saved source, hash and cue survive verbatim.
            source = load(os.path.join(song, "source.json"))
            with open(os.path.join(song, "lyrics.txt"), "rb") as f:
                raw = f.read()
            self.assertEqual(source["schema"], "lyrics_source/1")
            self.assertEqual(source["sha256"],
                             hashlib.sha256(raw).hexdigest())
            self.assertEqual(source["bytes"], len(raw))
            self.assertIn("[Verse 1 | soft]".encode("utf-8"), raw)
            self.assertIn(b"[Chorus]", raw)
            # The conflict was shown and the trade recorded.
            brief = load(os.path.join(song, "brief.json"))
            self.assertEqual(brief["duration"]["trade"]["kind"],
                             "longer_ceiling")
            self.assertEqual(
                brief["duration"]["trade"]["accepted_by"], "assumption")
            self.assertTrue(brief["duration"]["allow_long"])
            self.assertTrue(os.path.isfile(os.path.join(song, "budget.json")))
            # Default skeleton, melody fill and line references line up.
            fill = load(os.path.join(song, "fill.json"))
            refs = []
            for rows in fill["fill"].values():
                for row in rows:
                    if len(row) > 3 and row[3]:
                        refs.extend(str(row[3]).split())
            self.assertTrue(refs)
            self.assertTrue(all(ref.startswith("@") for ref in refs))
            total = 0
            for ref in refs:
                match = re.match(r"^@([^:]+):(\d+)-(\d+)$", ref)
                self.assertIsNotNone(match, ref)
                total += int(match.group(3)) - int(match.group(2)) + 1
            self.assertEqual(total, scan["totals"]["syllables"])
            # Validation w: lines carry the real Arabic tokens, not s1.
            with open(os.path.join(song, "song.validation.abc"),
                      encoding="utf-8") as f:
                words = [line[2:].strip() for line in f
                         if line.startswith("w:")]
            joined = " ".join(words)
            self.assertIn("قلبي", joined)
            self.assertNotIn("s1", joined)
            report = load(os.path.join(song, "report.json"))
            self.assertTrue(report["ok"])
            self.assertEqual(report["syllables"]["score"],
                             scan["totals"]["syllables"])
            self.assertTrue(report["syllables"]["matched"])
            self.assertEqual(report["lines"]["score"], scan["totals"]["lines"])
            self.assertTrue(report["word_table"])
            self.assertEqual(report["word_table"][0]["text"], "قلبي")
            self.assertTrue(any(row["status"] == "below"
                                for row in report["craft"]))
            self.assertEqual(report["targets"], [])
            self.assertIn("behavior", report)
            self.assertIn("call_response_breakdown", report)
            self.assertIn("prosody", report)
            self.assertIn("12_report.json", report["package_slots"])
            # Package has default slots and no owner pages or paper plan.
            out = os.path.join(song, "out.zip")
            with zipfile.ZipFile(out) as z:
                names = z.namelist()
                trace = [json.loads(line) for line in
                         z.read("15_trace.jsonl").decode("utf-8").splitlines()]
            required = {
                "00_lyrics.txt", "00_source.json", "01_lyrics_working.txt",
                "02_brief.json", "02_budget.json", "04_form_plan.json",
                "05_lyrics_scan.json", "06_intake.json",
                "07_blueprint_skeleton.json", "08_melody.json",
                "08_fill.json", "09_song.abc", "11_song.validation.abc",
                "12_report.json", "14_provenance.json", "15_trace.jsonl",
            }
            self.assertTrue(required <= set(names), sorted(required - set(names)))
            for forbidden in ("02_brief.md", "03_shape.json", "03_shape.md",
                              "04_plan.json", "12_record.json",
                              "12_record.md", "13_read_back.json",
                              "13_read_back.md", "10_craft.json"):
                self.assertNotIn(forbidden, names)
            self.assertEqual(trace[0]["mode"], "delivery")


class FullReviewWorkflowTests(unittest.TestCase):
    def test_full_review_fixture_with_papers_and_paper_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = default_song(tmp)
            song = state["song"]
            scan = state["scan"]
            form_plan = load(os.path.join(song, "form_plan.json"))
            brief = load(os.path.join(song, "brief.json"))
            brief["mode"] = "full_review"
            dump(os.path.join(song, "brief.json"), brief)
            sections = []
            for sec in form_plan["sections"]:
                bars = int(sec.get("bars") or 0)
                sections.append({
                    "id": sec["id"], "name": sec.get("name") or sec["id"],
                    "bars": bars, "vocal_bars": bars,
                    "kind": sec.get("kind") or "verse",
                })
            shape = {
                "schema": "shape/1",
                "spine": "the heart repeats its question",
                "sections": sections, "relations": [],
                "anchors": {}, "cut": [],
            }
            dump(os.path.join(song, "shape.json"), shape)
            record = {
                "schema": "record/1",
                "entries": [{"bar": 1, "what": "the voice enters",
                             "serves": "B1",
                             "alternative": "start with the oud"}],
            }
            dump(os.path.join(song, "record.json"), record)
            answers = [{"question": q, "text": "answered in the score",
                        "bar": 1}
                       for q in ("stop", "height", "return", "second_line",
                                 "peak")]
            dump(os.path.join(song, "read_back.json"), {
                "schema": "read_back/1", "answers": answers})
            p = run([PAPER, "render", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            # Write a complete plan from the shape and scan.
            p = run([PAPER, "plan", song, "--force"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            plan = load(os.path.join(song, "plan.json"))
            for sec in plan.get("sections") or []:
                sec["texture"] = "medium"
                sec["voices"] = ["voc"]
                sec["second_voice"] = "silent"
                sec["mean_pitch"] = None
            for line in plan.get("lines") or []:
                line["cadence"] = "open"
                line["end_degree"] = "1"
            plan["hook"] = {"bars": [1],
                            "statements": [{"bar": 1, "change": "none"}]}
            plan["climax"] = {"bar": 1,
                              "prepared_by": plan["sections"][0]["id"]}
            dump(os.path.join(song, "plan.json"), plan)
            p = run([VALIDATE, os.path.join(song, "song.abc"),
                     "--report", os.path.join(song, "song.report.json"),
                     "--validation", os.path.join(song, "song.validation.abc"),
                     "--craft-out", os.path.join(song, "craft.json"),
                     "--strict"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            p = run([PAPER, "check", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            out = os.path.join(song, "out.zip")
            p = run([PACKAGE, "--song-dir", song, "-o", out, "--full-review"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            with zipfile.ZipFile(out) as z:
                names = set(z.namelist())
                trace = [json.loads(line) for line in
                         z.read("15_trace.jsonl").decode("utf-8").splitlines()]
            required = {
                "02_brief.md", "03_shape.json", "03_shape.md",
                "04_plan.json", "10_craft.json", "10_song.report.json",
                "12_record.json", "12_record.md", "13_read_back.json",
                "13_read_back.md",
            }
            self.assertTrue(required <= names,
                            sorted(required - names))
            self.assertEqual(trace[0]["mode"], "full_review")


class LegacyPathTests(unittest.TestCase):
    def test_old_degree_fill_compiles_only_as_legacy_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            blueprint = {
                "meta": {"key": "Dm", "meter": "2/4", "tempo": 80},
                "sections": [{
                    "id": "verse_1", "kind": "verse",
                    "bars": [{"voc": "1:.5 2:.5 b3:.5 2:.5",
                              "ins": "rest", "syl": "a b c d"}],
                }],
            }
            bp = os.path.join(tmp, "legacy_blueprint.json")
            dump(bp, blueprint)
            intake = {
                "lines": [{
                    "id": "v.L1", "section": "verse_1", "role": "sadr",
                    "bayt": 1, "text": "a b c d",
                    "syllables": ["a", "b", "c", "d"],
                }],
            }
            intake_path = os.path.join(tmp, "legacy_intake.json")
            dump(intake_path, intake)
            abc = os.path.join(tmp, "song.abc")
            report = os.path.join(tmp, "song.report.json")
            p = run([COMPILE, bp, "--intake", intake_path, "-o", abc,
                     "--report", report])
            self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
            self.assertIn("literal_syl", p.stdout + p.stderr)
            p = run([COMPILE, bp, "--intake", intake_path,
                     "--allow-literal-syl", "-o", abc, "--report", report])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            data = load(report)
            self.assertIs(data["line_map"], False)
            self.assertEqual(data["alignment"]["syllables_used"], 4)
            self.assertEqual([row["text"] for row in data["word_table"]],
                             ["a", "b", "c", "d"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
