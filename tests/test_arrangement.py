#!/usr/bin/env python3
"""0.3.12 W1/W2: the arrangement tools and their no-LLM regression."""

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
ARRANGE = os.path.join(SCRIPTS, "arrange.py")
SKETCH = os.path.join(SCRIPTS, "sketch_melody.py")
WRITE_INS = os.path.join(SCRIPTS, "write_ins.py")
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
    style_line = ("Maqam Kurd, 4/4, 90-110 BPM, melismatic, call and response, "
                  "big chorus, epic" if style_epic
                  else "Maqam Kurd, 4/4, 90-110 BPM, melismatic")
    paste = (style_line + "\n\n---\n\n" + words)
    with open(os.path.join(song, "input.txt"), "w", encoding="utf-8") as f:
        f.write(paste)
    with open(os.path.join(song, "style.txt"), "w", encoding="utf-8") as f:
        f.write(paste.split("\n---", 1)[0])
    p = run([SAVE, song, "--from", os.path.join(song, "input.txt")])
    assert p.returncode == 0, p.stdout + p.stderr
    terms = ([{"term": "melismatic", "status": "kept", "target": "melisma",
               "why": "the style asks for melisma"},
              {"term": "belting", "status": "kept", "target": "chorus_lift",
               "why": "the chorus lifts"},
              {"term": "call and response", "status": "kept",
               "target": "call_response",
               "why": "the second voice answers"},
              {"term": "big chorus", "status": "adapted",
               "why": "the chorus sections repeat and lift"},
              {"terms": ["massive choir", "electric oud", "epic"],
               "status": "scheduled", "where": "verse_1",
               "why": "the arranged form schedules the choir and oud"}]
             if style_epic else
             [{"term": "melismatic", "status": "kept", "target": "melisma",
               "why": "the style asks for melisma"}])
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


def write_arrangement_choice(song, form=None, design=None, total_bars=None,
                             tempo=None, mutate=None, mode=None):
    """Write a model-style arrangement.json from the computed options table."""
    opts = load(os.path.join(song, "arrangement_options.json"))
    option = None
    candidates = []
    for cand in opts["options"]:
        if form and cand.get("form") != form:
            continue
        if design and cand.get("design") != design:
            continue
        if total_bars is not None and cand["total_bars"] != total_bars:
            continue
        if mode and cand.get("mode") != mode:
            continue
        candidates.append(cand)
    if candidates and not (form or design or total_bars or mode):
        preferred = [c for c in candidates if not c.get("requires_trade")]
        option = preferred[0] if preferred else candidates[0]
    elif candidates:
        option = candidates[0]
    assert option is not None, (form, design, total_bars, mode)
    spec = {
        "schema": "arrangement/1",
        "form": option["form"],
        "meter": opts["meter"],
        "tempo": int(tempo or min(option["slowest_fit_bpm"] + 2,
                                  opts["tempo_max"])),
        "tempo_min": opts["tempo_min"],
        "tempo_max": opts["tempo_max"],
        "step": opts["step"],
        "max_seconds": opts["max_seconds"],
        "sections": json.loads(json.dumps(option["sections"])),
        "note": "Model choice from arrangement_options.json.",
    }
    if option.get("requires_trade"):
        trade = json.loads(json.dumps(option["shorter_line"]["trade"]))
        trade["reason"] = ("fixture model chooses the leaner arrangement "
                           "under the limit")
        spec["trade"] = trade
    if mutate:
        mutate(spec)
    dump(os.path.join(song, "arrangement.json"), spec)
    return spec


def options_for(song, *extra):
    return run([ARRANGE, "options", "--song-dir", song,
                "--tempo-min", "90", "--tempo-max", "110",
                "--max-seconds", "299", *extra])


def suggest_and_apply(song, *extra):
    p = options_for(song, *extra)
    assert p.returncode == 0, p.stdout + p.stderr
    write_arrangement_choice(song)
    p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
    assert p.returncode == 0, p.stdout + p.stderr
    return p


def write_melody_fixture(song):
    """A small model-written melody/2: pitches plus named rhythm cells."""
    scan = load(os.path.join(song, "lyrics_scan.json"))
    skeleton = load(os.path.join(song, "blueprint_skeleton.json"))
    brief = load(os.path.join(song, "brief.json"))
    plan = load(os.path.join(song, "form_plan.json"))
    meter = brief["parameters"].get("meter") or "4/4"
    a, b = str(meter).split("/")
    beats = int(a) * 4 // int(b)
    kinds = {s["id"]: s.get("kind") for s in plan.get("sections") or []}
    boxes = {}
    for sec in skeleton.get("sections") or []:
        if sec.get("same_as"):
            continue
        for bar in sec.get("bars") or []:
            text = str(bar.get("syl") or "")
            hits = re.findall(r"@([^:\s]+):(\d+)-(\d+)", text) if False else []
            import re as _re
            hits = _re.findall(r"@([^:\s]+):(\d+)-(\d+)", text)
            if not hits:
                continue
            lid = hits[0][0]
            count = sum(int(z) - int(x) + 1 for name, x, z in hits
                        if name == lid)
            boxes.setdefault(lid, []).append(count)

    def rhythm_bar(count):
        total_halves = beats * 2
        base, rem = divmod(total_halves, count)
        if base <= 0:
            raise AssertionError((count, beats))
        vals = [base + (1 if i < rem else 0) for i in range(count)]
        return " ".join(str(v) + "/2" if v % 2 else str(v // 2)
                        for v in vals)

    cells = {}
    cell_for = {}
    lines = {}
    scan_lines = scan["lines"]
    for li, line in enumerate(scan_lines):
        lid = line["id"]
        bar_counts = boxes.get(lid) or []
        key = tuple(bar_counts)
        if key not in cell_for:
            name = "cell_%d" % (len(cell_for) + 1)
            cell_for[key] = name
            cells[name] = " | ".join(rhythm_bar(c) for c in bar_counts)
        kind = kinds.get(line.get("section")) or "verse"
        if kind == "chorus":
            palette = ["4", "5", "b6", "b7", "1+", "b7", "b6", "5"]
        else:
            palette = ["1", "b2", "b3", "4", "5", "4", "b3", "b2"]
        pitches = []
        n = len(line["syllables"])
        last_line = li == len(scan_lines) - 1
        for j in range(n):
            deg = palette[(j + li) % len(palette)]
            if last_line and j == n - 1:
                deg = "1"
            if j % 2 == 1 and not (last_line and j == n - 1):
                nxt = palette[(j + li + 1) % len(palette)]
                pitches.append([deg, nxt])
            else:
                pitches.append(deg)
        lines[lid] = {"rhythm": cell_for[key], "pitches": pitches}
    dump(os.path.join(song, "melody.json"), {
        "schema": "melody/2", "rhythm_cells": cells, "lines": lines})


def write_ins_fixture(song):
    """A small model-written ins/2 object used by the no-LLM pipeline tests."""
    sk = load(os.path.join(song, "blueprint_skeleton.json"))
    sections = {}
    n_inter = 0
    for sec in sk["sections"]:
        sid = sec["id"]
        bars = sec.get("bars") or []
        rules = [{"cell": "motif", "on": "instrumental", "density": 4},
                 {"cell": "answer", "on": "line_ends", "density": 1}]
        if sec.get("kind") == "interlude":
            n_inter += 1
            rules = [{"cell": "motif" if n_inter == 1 else "turn",
                      "on": "all", "density": 4}]
        if sec.get("kind") == "outro" and bars:
            rules[-1] = dict(rules[-1], rest_bars=[len(bars)])
        sections[sid] = rules
    dump(os.path.join(song, "ins.json"), {
        "schema": "ins/2",
        "cells": {
            "motif": [
                "1:.5 b2:.5 b3:.5 4:.5 5:.5 b6:.5 b7:.5 1+:.5",
                "1+:.5 b7:.5 b6:.5 5:.5 4:.5 b3:.5 b2:.5 1-:.5",
            ],
            "answer": ["b3:1 4:.5 5:.5 b3:1 1:1"],
            "turn": ["5:1 b6:1 5:.5 4:.5 4:1"],
        },
        "sections": sections,
    })


class ArrangeOptionsTests(unittest.TestCase):
    def test_options_writes_the_fit_table_and_no_arrangement(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, ANTARA)
            p = options_for(song)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertFalse(os.path.exists(
                os.path.join(song, "arrangement.json")))
            opts = load(os.path.join(song, "arrangement_options.json"))
            self.assertEqual(opts["schema"], "arrangement_options/2")
            self.assertEqual(opts["lines"], 28)
            self.assertTrue(opts["line_floors"])
            self.assertEqual([s["id"] for s in opts["poem_sections"]],
                             ["intro", "verse_1", "verse_2", "verse_3", "outro"])
            raw = " ".join(o["form"] for o in opts["options"])
            self.assertNotIn("epic_arc", raw)
            self.assertNotIn("plain", raw)
            no_trade = [o for o in opts["options"]
                        if not o["requires_trade"]]
            self.assertTrue(no_trade)
            fit = no_trade[0]
            self.assertEqual(fit["total_bars"], 136)
            self.assertEqual(fit["slowest_fit_bpm"], 110)
            self.assertEqual(fit["sung_bars"], 136)
            self.assertEqual(fit["instrumental_bars"], 0)
            self.assertIn("tempo_table", fit)
            self.assertTrue(all("seconds" in row
                                for row in fit["tempo_table"]))
            for sec in fit["sections"]:
                if sec.get("lines"):
                    self.assertIsInstance(sec["line_bars"], dict)
                    self.assertEqual(len(sec["line_bars"]),
                                     sec["lines"][1] - sec["lines"][0] + 1)
            trade = next(o for o in opts["options"]
                         if o["requires_trade"] and o["form"] == "poem")
            self.assertTrue(trade["shorter_line"]["required"])
            self.assertTrue(trade["shorter_line"]["lines"])
            self.assertLess(trade["shorter_line"]["cost"]
                            ["beats_per_syllable"], 2)
            self.assertTrue(all("beats_per_syllable" in row
                                for row in trade["shorter_line"]["lines"]))
            instrumented = [o for o in opts["options"]
                            if o["instrumental_bars"] > 0]
            self.assertTrue(instrumented)
            self.assertTrue(any(s["kind"] == "interlude"
                                for s in instrumented[0]["sections"]))
            for option in opts["options"]:
                used = []
                for s in option["sections"]:
                    if s.get("lines"):
                        used += list(range(s["lines"][0],
                                           s["lines"][1] + 1))
                self.assertEqual(used, list(range(1, 29)), option["form"])

    def test_options_respects_form_filter_and_short_lyrics(self):
        lines = ["قلبي قلبي قلبي قلبي قلبي ي"] * 5
        for count in (1, 3, 5):
            for form in ("poem", "poem_interludes"):
                with tempfile.TemporaryDirectory() as tmp:
                    path = os.path.join(tmp, "lyrics.txt")
                    with open(path, "w", encoding="utf-8") as f:
                        f.write("\n".join(lines[:count]) + "\n")
                    song = make_song(tmp, path,
                                     style_epic=(form == "poem_interludes"))
                    p = options_for(song, "--form", form)
                    self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                    opts = load(os.path.join(song,
                                             "arrangement_options.json"))
                    self.assertTrue(opts["options"])
                    self.assertTrue(all(o["form"] == form
                                        for o in opts["options"]))
                    if form == "poem_interludes":
                        self.assertTrue(any(o["instrumental_bars"] > 0
                                            for o in opts["options"]))
                    write_arrangement_choice(song, form=form)
                    spec = load(os.path.join(song, "arrangement.json"))
                    used = []
                    for s in spec["sections"]:
                        if s.get("lines"):
                            used += list(range(s["lines"][0],
                                               s["lines"][1] + 1))
                    self.assertEqual(used, list(range(1, count + 1)),
                                     (count, form))

    def test_options_accepts_2_4_and_requires_a_meter(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, ANTARA)
            p = run([ARRANGE, "options", "--song-dir", song,
                     "--tempo-min", "60", "--tempo-max", "120",
                     "--max-seconds", "300", "--meter", "2/4"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            opts = load(os.path.join(song, "arrangement_options.json"))
            self.assertEqual(opts["meter"], "2/4")
            row = opts["options"][0]
            tempo = row["tempo_table"][0]
            expected = row["total_bars"] * 2 * 60.0 / tempo["tempo"]
            expected_file = round(expected + 2 * 60.0 / tempo["tempo"], 1)
            self.assertAlmostEqual(tempo["seconds"], round(expected, 1), places=1)
            self.assertEqual(tempo["file_seconds"], expected_file)
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, ANTARA)
            brief = load(os.path.join(song, "brief.json"))
            brief["parameters"].pop("meter")
            dump(os.path.join(song, "brief.json"), brief)
            p = options_for(song)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("meter", p.stderr)


class ArrangeApplyTests(unittest.TestCase):
    def test_apply_retags_words_keeps_words_and_carries_per_line_map(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, ANTARA)
            suggest_and_apply(song)
            brief = load(os.path.join(song, "brief.json"))
            self.assertEqual(brief["parameters"]["tempo"], 110)
            self.assertIn("tempo", brief["assumed"])
            self.assertEqual(brief["duration"]["max_seconds"], 299)
            self.assertEqual(brief["duration"]["ceiling_seconds"], 299)
            self.assertNotIn("trade", brief["duration"])
            form = load(os.path.join(song, "form_plan.json"))
            self.assertEqual(sum(form["line_bars"].values()), 136)
            self.assertTrue(all(isinstance(s.get("line_bars"), dict)
                                for s in form["sections"] if s.get("lines")))
            with open(os.path.join(song, "lyrics_working.txt"),
                      encoding="utf-8") as f:
                working = f.read()
            self.assertIn("[Verse 1 |", working)
            self.assertNotIn("[Interlude 1 |", working)
            p = run([PAPER, "check-brief", song, "--require-parameters",
                     "--require-duration", "--require-style"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertTrue(os.path.isfile(os.path.join(song, "budget.json")))
            budget = load(os.path.join(song, "budget.json"))
            self.assertEqual(budget["schema"], "budget/1")
            self.assertEqual(budget["tempo"], 110)
            self.assertEqual(budget["line_bars"], form["line_bars"])
            scan = load(os.path.join(song, "lyrics_scan.json"))
            self.assertEqual(scan["line_bars"], form["line_bars"])
            intake = load(os.path.join(song, "intake.json"))
            self.assertEqual(intake["line_bars"], form["line_bars"])
            skeleton = load(os.path.join(song, "blueprint_skeleton.json"))
            self.assertEqual(skeleton["line_bars"], form["line_bars"])
            self.assertEqual(sum(len(s["bars"]) for s in skeleton["sections"]
                                 if not s.get("same_as")), 136)
            hist = os.path.join(song, "16_work", "history",
                                "before_arrange")
            self.assertTrue(os.path.isfile(
                os.path.join(hist, "brief.json")))
            self.assertTrue(os.path.isfile(
                os.path.join(hist, "lyrics_working.txt")))

    def test_apply_records_an_explicit_shorter_line_trade(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, ANTARA)
            p = options_for(song)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            write_arrangement_choice(song, form="poem", mode="trade")
            p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            brief = load(os.path.join(song, "brief.json"))
            trade = brief["duration"]["trade"]
            self.assertEqual(trade["kind"], "shorter_line")
            self.assertEqual(trade["accepted_by"], "assumption")
            self.assertTrue(trade["line_bars"])
            self.assertTrue(trade["line_costs"])
            self.assertTrue(all("beats_per_syllable" in row["cost"]
                                for row in trade["line_costs"]))
            self.assertGreater(trade["cost"]["beats_per_syllable"], 0)
            p = run([PAPER, "check-brief", song, "--require-parameters",
                     "--require-duration", "--require-style"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)


class ArrangeApplyValidationTests(unittest.TestCase):
    def test_apply_requires_a_model_arrangement_and_validates_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, ANTARA)
            p = options_for(song)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            # No choice yet: apply never creates one.
            p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("missing or empty arrangement.json", p.stderr)

            write_arrangement_choice(song)
            base = load(os.path.join(song, "arrangement.json"))

            def reject(mutate, needle):
                spec = json.loads(json.dumps(base))
                mutate(spec)
                dump(os.path.join(song, "arrangement.json"), spec)
                p = run([ARRANGE, "apply", "--song-dir", song,
                         "--engine", BASE])
                self.assertNotEqual(p.returncode, 0, needle)
                self.assertIn(needle, p.stderr)

            reject(lambda s: s.update({"tempo": 115}),
                   "outside the arrangement's own range")
            reject(lambda s: s.pop("tempo_min"),
                   "missing 'tempo_min'")
            def first_sung(spec):
                return next(sec for sec in spec["sections"]
                            if sec.get("lines"))

            reject(lambda s: first_sung(s).update({"line_bars": 4}),
                   "not one integer per section")
            reject(lambda s: first_sung(s).pop("line_bars"),
                   "missing 'line_bars'")
            reject(lambda s: first_sung(s)["line_bars"].pop(
                next(iter(first_sung(s)["line_bars"]))),
                "must name every line in the section once")
            reject(lambda s: first_sung(s)["line_bars"].update(
                {"nope.L9": 4}),
                "must name every line in the section once")
            reject(lambda s: s.update({
                "sections": [
                    dict(s["sections"][0],
                         lines=[2, 3])] + s["sections"][1:]}),
                "use every lyric line once")

            def cut_one(spec):
                sec = first_sung(spec)
                lid = next(iter(sec["line_bars"]))
                sec["line_bars"][lid] = 1
                spec.pop("trade", None)

            reject(cut_one, "below the scan floor")

    def test_model_can_choose_a_non_default_option(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, ANTARA)
            p = options_for(song)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            opts = load(os.path.join(song, "arrangement_options.json"))
            no_trade = [o for o in opts["options"]
                        if not o["requires_trade"]]
            chosen = no_trade[0]
            self.assertTrue(any(o["total_bars"] != chosen["total_bars"]
                                for o in opts["options"]))
            write_arrangement_choice(song, form=chosen["form"],
                                     total_bars=chosen["total_bars"],
                                     tempo=chosen["slowest_fit_bpm"],
                                     mode="no_trade")
            spec = load(os.path.join(song, "arrangement.json"))
            old_sec = spec["sections"][0]
            old_id = old_sec["id"]
            old_sec["name"] = "Cold Open"
            old_sec["id"] = "cold_open"
            old_sec["cue"] = "model-chosen opening cue"
            old_sec["line_bars"] = {
                lid.replace(old_id + ".", "cold_open.", 1): bars
                for lid, bars in old_sec["line_bars"].items()
            }
            dump(os.path.join(song, "arrangement.json"), spec)
            with open(os.path.join(song, "lyrics.txt"), encoding="utf-8") as f:
                source_words = f.read()
            p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            form = load(os.path.join(song, "form_plan.json"))
            skeleton = load(os.path.join(song, "blueprint_skeleton.json"))
            self.assertEqual(sum(len(s["bars"]) for s in skeleton["sections"]
                                 if not s.get("same_as")),
                             chosen["total_bars"])
            self.assertEqual(form["sections"][0]["name"], "Cold Open")
            self.assertEqual(form["sections"][0]["source"], "cold_open")
            brief = load(os.path.join(song, "brief.json"))
            self.assertNotIn("trade", brief["duration"])
            with open(os.path.join(song, "lyrics.txt"), encoding="utf-8") as f:
                self.assertEqual(f.read(), source_words)
            with open(os.path.join(song, "lyrics_working.txt"),
                      encoding="utf-8") as f:
                self.assertIn("[Cold Open | model-chosen opening cue]",
                              f.read())
            p = run([PAPER, "check-brief", song, "--require-parameters",
                     "--require-duration", "--require-style"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)


class ArrangementPipelineTests(unittest.TestCase):
    def test_no_llm_pipeline_reaches_the_reference_feel_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, REVIEW)
            p = options_for(song)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            write_arrangement_choice(song, form="poem_interludes",
                                     design="four", mode="trade", tempo=100)
            p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            p = run([SKETCH, "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertFalse(os.path.exists(os.path.join(song, "melody.json")))
            write_melody_fixture(song)
            melody = load(os.path.join(song, "melody.json"))
            scan = load(os.path.join(song, "lyrics_scan.json"))
            self.assertEqual(melody["schema"], "melody/2")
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
            self.assertTrue(report.get("audit") and report["audit"]["rows"])
            self.assertEqual(report["audit"]["in_maqam"], 100.0)
            plan = load(os.path.join(song, "form_plan.json"))
            kinds = [sec["kind"] for sec in plan["sections"]]
            self.assertGreaterEqual(kinds.count("chorus"), 1)
            self.assertGreater(kinds.count("interlude"), 0)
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
                         "16_work/arrangement.json",
                         "16_work/arrangement_options.json",
                         "16_work/ins.json"):
                self.assertIn(slot, names)
            self.assertNotIn("16_work/history/before_arrange/brief.json",
                             names)
            self.assertNotIn("16_work/history/fill.before_ins.json",
                             names)


class AuditTests(unittest.TestCase):
    def test_profile_asset_and_folded_rows(self):
        profile = load(PROFILE)
        self.assertEqual(profile["schema"], "benchmark_profile/1")
        self.assertNotIn("feel", profile)
        self.assertIn("legacy_note", profile)
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, REVIEW)
            suggest_and_apply(song)
            run([SKETCH, "--song-dir", song])
            write_melody_fixture(song)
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
            p = run([VALIDATE, os.path.join(song, "song.abc"),
                     "--maqam", "kurd", "--strict"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertNotIn("FEEL", p.stdout)
            self.assertIn("AUDIT HARD", p.stdout)
            self.assertIn("ends on the tonic", p.stdout)

    def test_folded_hard_rows_are_report_only_and_name_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = os.path.join(tmp, "good.abc")
            bad = os.path.join(tmp, "bad.abc")
            with open(good, "w", encoding="utf-8") as f:
                f.write("X:1\nM:4/4\nL:1/4\nQ:1/4=100\nK:Dm\n"
                        "V:Vocal\nD4|D4|D4|D4|\nV:Ins\nD4|D4|D4|D4|\n")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("X:1\nM:4/4\nL:1/4\nQ:1/4=100\nK:Dm\n"
                        "V:Vocal\nA4|A4|A4|A4|\nV:Ins\nA4|A4|A4|A4|\n")
            p = run([VALIDATE, good, "--max-seconds", "299", "--maqam", "kurd",
                     "--json"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            data = json.loads(p.stdout)
            self.assertTrue(data["audit"]["ends_on_tonic"])
            p = run([VALIDATE, bad, "--max-seconds", "299", "--maqam", "kurd"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("ends on the tonic", p.stdout)
            self.assertIn("FAIL", p.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)


def test_sections_writes_the_chosen_arrangement_draft():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp, ANTARA)
        p = options_for(song)
        assert p.returncode == 0, p.stdout + p.stderr
        opts = load(os.path.join(song, "arrangement_options.json"))
        chosen = next(o for o in opts["options"] if not o["requires_trade"])
        p = run([ARRANGE, "sections", "--song-dir", song,
                 "--form", chosen["form"], "--design", chosen["design"]])
        assert p.returncode == 0, p.stdout + p.stderr
        spec = load(os.path.join(song, "arrangement.json"))
        assert [s["id"] for s in spec["sections"]] == [
            s["id"] for s in chosen["sections"]]
        assert spec["tempo"] == chosen["slowest_fit_bpm"]
        assert spec["meter"] == opts["meter"]
        p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
        assert p.returncode == 0, p.stdout + p.stderr


def test_apply_counts_the_stop_bar_against_the_owner_ceiling(tmp_path):
    """A 180-bar 4/4 plan is 300 s musical but 301.7 s in the file at 144 BPM."""
    song = make_song(str(tmp_path), ANTARA)
    p = options_for(song)
    assert p.returncode == 0, p.stdout + p.stderr
    write_arrangement_choice(song)
    spec = load(os.path.join(song, "arrangement.json"))
    # Raise one line well above its floor so the whole plan is 180 bars.
    sung = next(sec for sec in spec["sections"] if sec.get("lines"))
    lid = next(iter(sung["line_bars"]))
    extra = 180 - sum(
        sum(int(v) for v in (sec.get("line_bars") or {}).values())
        + sum(int(v) for v in (sec.get("answer_bars") or {}).values())
        + int(sec.get("lead_bars") or 0) + int(sec.get("tail_bars") or 0)
        + (int(sec["bars"]) if not sec.get("lines") else 0)
        for sec in spec["sections"])
    assert extra == 44
    sung["line_bars"][lid] = int(sung["line_bars"][lid]) + extra
    spec.update({"tempo": 144, "tempo_min": 140, "tempo_max": 150,
                 "max_seconds": 300})
    dump(os.path.join(song, "arrangement.json"), spec)
    p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
    assert p.returncode != 0
    assert "301.7 s file" in p.stderr and "300 s limit" in p.stderr
    spec["tempo"] = 145
    dump(os.path.join(song, "arrangement.json"), spec)
    p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "299.6 s file" in p.stdout
