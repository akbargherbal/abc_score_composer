#!/usr/bin/env python3
"""0.3.12 W1/W2: the arrangement tools and their no-LLM regression."""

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
SCRIPTS = os.path.join(BASE, "scripts")
ARRANGE = os.path.join(SCRIPTS, "arrange.py")
SKETCH = os.path.join(SCRIPTS, "sketch_melody.py")
WRITE_INS = os.path.join(SCRIPTS, "write_ins.py")
AUDIT = os.path.join(SCRIPTS, "audit_score.py")
SAVE = os.path.join(SCRIPTS, "save_lyrics.py")
AUTHOR = os.path.join(SCRIPTS, "author_fill.py")
COMPILE = os.path.join(SCRIPTS, "compile_abc.py")
VALIDATE = os.path.join(SCRIPTS, "validate_and_inspect.py")
PAPER = os.path.join(SCRIPTS, "paper.py")
PACKAGE = os.path.join(SCRIPTS, "package_out.py")
ANTARA = os.path.join(BASE, "tests", "fixtures", "antara_lyrics.txt")
REVIEW = os.path.join(BASE, "tests", "fixtures", "review_0_3_4",
                      "lyrics.txt")
PROFILE = os.path.join(BASE, "assets", "benchmark_profile.json")


def run(args, cwd=BASE):
    return subprocess.run([sys.executable, *args], cwd=cwd,
                          capture_output=True, text=True)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def make_song(tmp, lyrics_path, *, style_epic=True, max_seconds=299):
    song = os.path.join(tmp, "song")
    os.makedirs(song)
    with open(lyrics_path, encoding="utf-8") as f:
        words = f.read()
    paste = ("Maqam Kurd, 4/4, 90-110 BPM, melismatic, call and response, "
             "big chorus, epic\n\n---\n\n" + words)
    with open(os.path.join(song, "input.txt"), "w", encoding="utf-8") as f:
        f.write(paste)
    with open(os.path.join(song, "style.txt"), "w", encoding="utf-8") as f:
        f.write(paste.split("\n---", 1)[0])
    p = run([SAVE, song, "--from", os.path.join(song, "input.txt")])
    assert p.returncode == 0, p.stdout + p.stderr
    terms = ([{"term": "melismatic", "status": "kept", "target": "melisma"},
              {"term": "belting", "status": "kept", "target": "chorus_lift"},
              {"term": "call and response", "status": "kept",
               "target": "call_response"},
              {"terms": ["massive choir", "electric oud", "epic"],
               "status": "scheduled", "where": "chorus_3",
               "why": "the arranged form schedules the choir and oud"}]
             if style_epic else
             [{"term": "melismatic", "status": "kept", "target": "melisma"}])
    targets = ({"melisma": 1.2, "chorus_lift": 3, "call_response": 0.5}
               if style_epic else {"melisma": 1.2})
    brief = {
        "schema": "brief/1", "mode": "delivery",
        "parameters": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                       "tempo": 106},
        "duration": {"max_seconds": max_seconds,
                     "ceiling_seconds": max_seconds,
                     "natural_seconds": 206},
        "assumed": ["key", "maqam", "meter", "tempo"],
        "assumptions": [
            {"field": "key", "value": "Dm", "why": "kurd on D"},
            {"field": "maqam", "value": "kurd", "why": "the style names it"},
            {"field": "meter", "value": "4/4", "why": "four-beat drive"},
            {"field": "tempo", "value": 106, "why": "inside the range"},
        ],
        "lines": [{"id": "B1", "role": "spine",
                   "text": "the heart repeats its question"}],
        "spine": "the heart repeats its question",
        "style_terms": terms, "targets": targets,
        "style_decisions": [],
    }
    dump(os.path.join(song, "brief.json"), brief)
    return song


def suggest_and_apply(song, *extra):
    p = run([ARRANGE, "suggest", "--song-dir", song,
             "--tempo-min", "90", "--tempo-max", "110",
             "--max-seconds", "299", *extra])
    assert p.returncode == 0, p.stdout + p.stderr
    p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
    assert p.returncode == 0, p.stdout + p.stderr
    return p


def write_ins_fixture(song):
    """A small model-written ins/1 object used by the no-LLM pipeline tests."""
    sk = load(os.path.join(song, "blueprint_skeleton.json"))
    sections = {}
    for sec in sk["sections"]:
        sid = sec["id"]
        bars = sec.get("bars") or []
        rules = [{"cell": "motif", "on": "instrumental", "density": 4},
                 {"cell": "answer", "on": "line_ends", "density": 1}]
        if sec.get("kind") == "interlude":
            rules = [{"cell": "motif", "on": "all", "density": 4}]
        if sec.get("kind") == "outro" and bars:
            rules[-1] = dict(rules[-1], rest_bars=[len(bars)])
        sections[sid] = rules
    dump(os.path.join(song, "ins.json"), {
        "schema": "ins/1",
        "motif": [
            "1:.5 b2:.5 b3:.5 4:.5 5:.5 b6:.5 b7:.5 1+:.5",
            "1+:.5 b7:.5 b6:.5 5:.5 4:.5 b3:.5 b2:.5 1-:.5",
        ],
        "answer": ["b3:1 4:.5 5:.5 b3:1 1:1"],
        "sections": sections,
    })


class ArrangeSuggestTests(unittest.TestCase):
    def test_auto_epic_plan_matches_the_reference_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, ANTARA)
            p = run([ARRANGE, "suggest", "--song-dir", song,
                     "--tempo-min", "90", "--tempo-max", "110",
                     "--max-seconds", "299"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            spec = load(os.path.join(song, "arrangement.json"))
            self.assertEqual(spec["schema"], "arrangement/1")
            self.assertEqual(spec["preset"], "epic_arc")
            self.assertEqual(spec["tempo"], 104)
            self.assertEqual(spec["meter"], "4/4")
            sections = spec["sections"]
            self.assertEqual(sum(1 for s in sections if s["kind"] == "chorus"),
                             3)
            self.assertEqual(
                sum(1 for s in sections if s["kind"] == "interlude"), 2)
            self.assertEqual(sections[0]["kind"], "intro")
            self.assertEqual(sections[-1]["kind"], "outro")
            used = []
            for s in sections:
                if s.get("lines"):
                    used += list(range(s["lines"][0], s["lines"][1] + 1))
            self.assertEqual(used, list(range(1, 29)))
            total_bars = sum(
                (s["lines"][1] - s["lines"][0] + 1) * s["line_bars"]
                if s.get("lines") else s["bars"]
                for s in sections) + sum(s.get("lead_bars", 0)
                                         for s in sections)
            self.assertEqual(total_bars, 126)

    def test_auto_plain_for_a_melodic_only_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, REVIEW, style_epic=False)
            p = run([ARRANGE, "suggest", "--song-dir", song,
                     "--tempo-min", "90", "--tempo-max", "110",
                     "--max-seconds", "299"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            spec = load(os.path.join(song, "arrangement.json"))
            self.assertEqual(spec["preset"], "plain")
            kinds = [s["kind"] for s in spec["sections"]]
            self.assertNotIn("chorus", kinds)
            self.assertNotIn("interlude", kinds)
            used = []
            for s in spec["sections"]:
                if s.get("lines"):
                    used += list(range(s["lines"][0], s["lines"][1] + 1))
            self.assertEqual(used, list(range(1, 25)))

    def test_short_and_odd_line_counts_do_not_crash(self):
        lines = ["قلبي قلبي قلبي قلبي قلبي ي"] * 5
        for count in (1, 3, 5):
            for preset in ("plain", "epic_arc"):
                with tempfile.TemporaryDirectory() as tmp:
                    path = os.path.join(tmp, "lyrics.txt")
                    with open(path, "w", encoding="utf-8") as f:
                        f.write("\n".join(lines[:count]) + "\n")
                    song = make_song(tmp, path,
                                     style_epic=(preset == "epic_arc"))
                    p = run([ARRANGE, "suggest", "--song-dir", song,
                             "--preset", preset, "--max-seconds", "299"])
                    self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                    spec = load(os.path.join(song, "arrangement.json"))
                    used = []
                    for s in spec["sections"]:
                        if s.get("lines"):
                            used += list(range(s["lines"][0],
                                               s["lines"][1] + 1))
                    self.assertEqual(used, list(range(1, count + 1)),
                                     (count, preset))


class ArrangeApplyTests(unittest.TestCase):
    def test_apply_retags_words_keeps_words_and_records_the_trade(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, ANTARA)
            suggest_and_apply(song)
            brief = load(os.path.join(song, "brief.json"))
            self.assertEqual(brief["parameters"]["tempo"], 104)
            self.assertIn("tempo", brief["assumed"])
            self.assertTrue(any(a.get("field") == "tempo"
                                and "104" in json.dumps(a)
                                for a in brief["assumptions"]))
            trade = brief["duration"]["trade"]
            self.assertEqual(trade["kind"], "shorter_line")
            self.assertEqual(trade["accepted_by"], "assumption")
            self.assertEqual(trade["new"], "98 sung bars")
            self.assertAlmostEqual(
                trade["cost"]["beats_per_syllable"], 1.02, places=2)
            self.assertEqual(brief["duration"]["max_seconds"], 299)
            self.assertEqual(brief["duration"]["ceiling_seconds"], 299)
            with open(os.path.join(song, "lyrics_working.txt"),
                      encoding="utf-8") as f:
                working = f.read()
            self.assertIn("[Chorus 1 |", working)
            self.assertIn("[Interlude 1 |", working)
            p = run([PAPER, "check-brief", song, "--require-parameters",
                     "--require-duration", "--require-style"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertTrue(os.path.isfile(os.path.join(song, "budget.json")))
            budget = load(os.path.join(song, "budget.json"))
            self.assertEqual(budget["schema"], "budget/1")
            self.assertEqual(budget["tempo"], 104)
            form = load(os.path.join(song, "form_plan.json"))
            self.assertEqual(len(form["sections"]), 9)
            self.assertEqual(
                sum(1 for s in form["sections"] if s["kind"] == "chorus"), 3)
            self.assertEqual(
                sum(1 for s in form["sections"] if s["kind"] == "interlude"), 2)
            skeleton = load(os.path.join(song, "blueprint_skeleton.json"))
            self.assertEqual(sum(len(s["bars"]) for s in skeleton["sections"]
                                 if not s.get("same_as")), 126)


class ArrangementPipelineTests(unittest.TestCase):
    def test_no_llm_pipeline_reaches_the_reference_feel_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, REVIEW)
            suggest_and_apply(song)
            p = run([SKETCH, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            melody = load(os.path.join(song, "melody.json"))
            scan = load(os.path.join(song, "lyrics_scan.json"))
            self.assertEqual(melody["schema"], "melody/1")
            self.assertEqual(set(melody["lines"]),
                             {l["id"] for l in scan["lines"]})
            allowed = {"1", "b2", "b3", "4", "5", "b6", "b7"}
            for line in scan["lines"]:
                entry = melody["lines"][line["id"]]
                self.assertEqual(len(entry["pitches"]),
                                 len(line["syllables"]), line["id"])
                for pitch in entry["pitches"]:
                    values = pitch if isinstance(pitch, list) else [pitch]
                    for value in values:
                        self.assertIn(value.rstrip("+-"), allowed, value)
            p = run([AUTHOR, "--skeleton",
                     os.path.join(song, "blueprint_skeleton.json"),
                     "--melody", os.path.join(song, "melody.json"),
                     "--intake", os.path.join(song, "intake.json"),
                     "--out", os.path.join(song, "fill.json")])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            write_ins_fixture(song)
            p = run([WRITE_INS, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            fill = load(os.path.join(song, "fill.json"))
            self.assertEqual(fill["fill"]["outro"][-1][1], "rest")
            self.assertTrue(all(row[1] != "rest"
                                for row in fill["fill"]["interlude_1"]))
            skill = load(os.path.join(song, "blueprint_skeleton.json"))
            for sec in skill["sections"]:
                rows = fill["fill"][sec["id"]]
                self.assertEqual(len(rows), len(sec["bars"]))
            p = run([COMPILE, "--skeleton",
                     os.path.join(song, "blueprint_skeleton.json"),
                     "--fill", os.path.join(song, "fill.json"),
                     "--intake", os.path.join(song, "intake.json"),
                     "-o", os.path.join(song, "song.abc"),
                     "--report", os.path.join(song, "song.report.json"),
                     "--validation-out", os.path.join(song, "song.validation.abc"),
                     "--strict"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            p = run([VALIDATE, os.path.join(song, "song.abc"),
                     "--report", os.path.join(song, "song.report.json"),
                     "--validation", os.path.join(song, "song.validation.abc"),
                     "--compact-out", os.path.join(song, "report.json"),
                     "--strict"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            report = load(os.path.join(song, "report.json"))
            self.assertTrue(report["ok"])
            p = run([AUDIT, os.path.join(song, "song.abc"),
                     "--max-seconds", "299", "--maqam", "kurd",
                     "--brief", os.path.join(song, "brief.json")])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("song.abc 8/8", p.stdout)
            audit = json.loads(run([AUDIT, os.path.join(song, "song.abc"),
                                    "--json", "--maqam", "kurd"]).stdout)
            self.assertEqual(audit[0]["in_maqam"], 100.0)
            self.assertEqual(audit[0]["n_chorus"], 3)
            self.assertEqual(audit[0]["n_interlude"], 2)
            dump(os.path.join(song, "provenance.json"), [])
            p = run([PACKAGE, "--song-dir", song, "-o",
                     os.path.join(song, "out.zip")])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            with zipfile.ZipFile(os.path.join(song, "out.zip")) as z:
                names = set(z.namelist())
            for slot in ("00_lyrics.txt", "00_source.json",
                         "02_budget.json", "04_form_plan.json",
                         "08_melody.json", "08_fill.json", "09_song.abc",
                         "12_report.json", "14_provenance.json",
                         "16_work/arrangement.json", "16_work/ins.json"):
                self.assertIn(slot, names)


class AuditTests(unittest.TestCase):
    def test_profile_asset_and_override(self):
        profile = load(PROFILE)
        self.assertEqual(profile["schema"], "benchmark_profile/1")
        self.assertIn("feel", profile)
        self.assertIn("chorus_lift_min_st", profile["feel"])
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, REVIEW)
            suggest_and_apply(song)
            run([SKETCH, "--song-dir", song])
            run([AUTHOR, "--skeleton",
                 os.path.join(song, "blueprint_skeleton.json"),
                 "--melody", os.path.join(song, "melody.json"),
                 "--intake", os.path.join(song, "intake.json"),
                 "--out", os.path.join(song, "fill.json")])
            write_ins_fixture(song)
            run([WRITE_INS, "--song-dir", song])
            p = run([COMPILE, "--skeleton",
                     os.path.join(song, "blueprint_skeleton.json"),
                     "--fill", os.path.join(song, "fill.json"),
                     "--intake", os.path.join(song, "intake.json"),
                     "-o", os.path.join(song, "song.abc")])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            strict = load(PROFILE)
            strict["feel"]["chorus_lift_min_st"] = 99
            custom = os.path.join(tmp, "profile.json")
            dump(custom, strict)
            p = run([AUDIT, os.path.join(song, "song.abc"), "--profile",
                     custom, "--maqam", "kurd"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertNotIn("8/8", p.stdout)

    def test_hard_fail_checks_every_file_and_brief_warns_dropped(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = os.path.join(tmp, "good.abc")
            bad = os.path.join(tmp, "bad.abc")
            with open(good, "w", encoding="utf-8") as f:
                f.write("X:1\nM:4/4\nL:1/4\nQ:1/4=100\nK:Dm\n"
                        "V:Vocal\nD4|D4|D4|D4|\nV:Ins\nD4|D4|D4|D4|\n")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("X:1\nM:4/4\nL:1/4\nQ:1/4=100\nK:Dm\n"
                        "V:Vocal\nA4|A4|A4|A4|\nV:Ins\nA4|A4|A4|A4|\n")
            brief = os.path.join(tmp, "brief.json")
            dump(brief, {"style_terms": [
                {"term": "massive choir", "status": "dropped",
                 "why": "too small", "replaced_by": "one answer voice"},
            ]})
            p = run([AUDIT, good, bad, "--max-seconds", "299",
                     "--maqam", "kurd", "--brief", brief])
            self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
            self.assertIn("STYLE words with no recorded delivery", p.stdout)
            self.assertIn("massive choir", p.stdout)
            p = run([AUDIT, good, "--max-seconds", "299", "--maqam", "kurd"])
            self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
            # The good fixture is missing the flat second; raise the bar for
            # this tiny fixture by checking the tonic row instead.
            self.assertIn("ends on the tonic", p.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
