#!/usr/bin/env python3
"""0.3.11 W5: prosody cards are reports, and rhythm settings fill bars."""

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
PROSODY = os.path.join(SCRIPTS, "prosody.py")
INTAKE = os.path.join(SCRIPTS, "intake_lyrics.py")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(BASE, "tests"))

from intake_lyrics import syllabify_line  # noqa: E402
from prosody import (  # noqa: E402
    RHYTHM_SETTINGS, analyze_text, build_block, load_meters, match_line,
    rhythm_settings, summarize_lines,
)
from prosody_weight import weights as syllable_weights  # noqa: E402
from support.plan_from_headers import write_plan_from_text  # noqa: E402

KAMIL = "وَلَقَدْ ذَكَرْتُكِ وَالرِّمَاحُ نَوَاهِلٌ"
FREE = "هَذَا نَصٌّ حُرٌّ لَا وَزْنَ لَهُ"


def run(args):
    return subprocess.run([sys.executable, *args], capture_output=True,
                          text=True, cwd=BASE)


class MeterTests(unittest.TestCase):
    def test_table_names_the_required_classical_metres(self):
        table = load_meters()
        meters = table["meters"]
        for name in ("al-Kāmil", "al-Wāfir", "al-Ṭawīl", "al-Basīṭ",
                     "al-Ramal", "al-Khafīf", "al-Sarīʿ", "al-Mutaqārib"):
            self.assertIn(name, meters)
            entry = meters[name]
            self.assertTrue(entry.get("source"))
            self.assertTrue(entry.get("definition"))
            self.assertTrue(entry.get("feet"))
            self.assertEqual(len(entry["feet"]), len(entry["foot_names"]))
            self.assertEqual(len(entry["feet"]), len(entry["boundaries"]))
            for foot in entry["feet"]:
                self.assertTrue(set(foot) <= {"H", "L"})

    def test_known_kamil_line_matches_with_foot_cuts(self):
        tokens, heavy = syllable_weights(KAMIL)
        result = match_line(tokens, heavy)
        self.assertEqual(set(result), {
            "meter", "feet", "scans", "irregular", "fallback"})
        self.assertEqual(result["meter"], "al-Kāmil")
        self.assertTrue(result["scans"])
        self.assertEqual(result["irregular"], [])
        self.assertIsNone(result["fallback"])
        self.assertEqual([foot["pattern"] for foot in result["feet"]],
                         ["LLHLH", "LLHLH", "LLHLH"])
        self.assertEqual([foot["end"] for foot in result["feet"]],
                         [5, 10, 15])
        self.assertEqual(result["feet"][-1]["kind"], "canonical")

    def test_final_cut_is_a_licence_and_not_irregular(self):
        result = match_line(weights="LLHLHLLHLHLLHH")
        self.assertEqual(result["meter"], "al-Kāmil")
        self.assertTrue(result["scans"])
        self.assertEqual(result["irregular"], [])
        self.assertEqual(result["feet"][-1]["pattern"], "LLHH")
        self.assertEqual(result["feet"][-1]["cut"], "qat'")
        self.assertEqual(result["feet"][-1]["kind"], "final_cut")

    def test_irregular_syllable_is_flagged_without_a_gate(self):
        tokens, heavy = syllable_weights(KAMIL)
        altered = list(heavy)
        altered[3] = not altered[3]
        result = match_line(tokens, altered)
        self.assertEqual(result["meter"], "al-Kāmil")
        self.assertTrue(result["scans"])
        self.assertEqual(result["irregular"], [4])
        # The CLI reports the same line and still exits 0.
        weights_text = "".join("H" if value else "L" for value in altered)
        p = run([PROSODY, "--weights", weights_text, "--json"])
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        self.assertTrue(data["scans"])
        self.assertEqual(data["irregular"], [4])
        self.assertTrue(data["flagged"])

    def test_free_verse_returns_fallback_with_no_made_up_feet(self):
        tokens, heavy = syllable_weights(FREE)
        result = match_line(tokens, heavy)
        self.assertIsNone(result["meter"])
        self.assertFalse(result["scans"])
        self.assertEqual(result["feet"], [])
        self.assertEqual(result["irregular"], [])
        self.assertEqual(result["fallback"], "free")
        block = analyze_text(FREE)
        self.assertFalse(block["scans"])
        self.assertEqual(block["feet"], [])
        self.assertEqual(block["fallback"], "free")
        self.assertTrue(block["flagged"])
        p = run([PROSODY, "--text", FREE, "--json"])
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        self.assertFalse(data["scans"])
        self.assertEqual(data["fallback"], "free")


class RhythmTests(unittest.TestCase):
    def test_every_setting_fills_bars_exactly_and_heavy_is_not_shorter(self):
        heavy = [True, False, False, False, False, True, True, True, False]
        settings = rhythm_settings(heavy, bars=2, meter="2/4", foot_cuts=[])
        self.assertEqual(set(settings), {"A", "B", "C"})
        for name, spec in RHYTHM_SETTINGS.items():
            self.assertGreaterEqual(spec["heavy"], spec["light"])
            row = settings[name]
            self.assertTrue(row["fills_bars"], name)
            self.assertEqual(len(row["durations"]), len(heavy))
            self.assertAlmostEqual(sum(row["durations"]), 4.0)
            self.assertGreater(row["heavy"], 0)
            self.assertGreater(row["light"], 0)
            for bar in row["bars"]:
                self.assertTrue(bar["fills_bar"], name)
                self.assertAlmostEqual(bar["total_beats"], 2.0)
                indices = [i - 1 for i in bar["indices"]]
                heavies = [row["durations"][i] for i in indices
                           if heavy[i]]
                lights = [row["durations"][i] for i in indices
                          if not heavy[i]]
                if heavies and lights:
                    self.assertGreaterEqual(min(heavies), max(lights),
                                            (name, bar))

    def test_kamil_line_offers_foot_cut_bars_and_corpus_counts(self):
        block = analyze_text(KAMIL, bars=3, meter="2/4")
        self.assertEqual(block["foot_cuts"], [5, 10, 15])
        self.assertEqual(set(block["rhythm"]), {"A", "B", "C"})
        for row in block["rhythm"].values():
            self.assertTrue(row["fills_bars"])
            self.assertEqual(len(row["bars"]), 3)
            self.assertEqual([bar["syllables"] for bar in row["bars"]],
                             [5, 5, 5])
            for bar in row["bars"]:
                self.assertAlmostEqual(bar["total_beats"], 2.0)

    def test_two_settings_differ_on_a_sample_line(self):
        settings = rhythm_settings("HLLH", bars=1, meter="4/4")
        patterns = {name: tuple(row["durations"])
                    for name, row in settings.items()}
        self.assertNotEqual(patterns["A"], patterns["B"])
        self.assertNotEqual(patterns["B"], patterns["C"])
        self.assertEqual(len(set(patterns.values())), 3)

    def test_section_variation_is_reported(self):
        records = []
        for lid, section, name, text in (
                ("v.L1", "verse_1", "Verse 1", KAMIL),
                ("c.L1", "chorus_1", "Chorus", FREE)):
            tokens, _count, _estimated = syllabify_line(text)
            record = {"id": lid, "section": section, "section_name": name,
                      "text": text, "syllables": tokens}
            record["prosody"] = analyze_text(text, syllables=tokens,
                                             bars=2, meter="2/4")
            records.append(record)
        summary = summarize_lines(records)
        self.assertEqual(summary["meter_guess"], "al-Kāmil")
        self.assertEqual(summary["scanned"], 1)
        self.assertEqual(summary["free"], 1)
        self.assertEqual(summary["flagged_lines"], ["c.L1"])
        self.assertEqual(summary["free_lines"], ["c.L1"])
        variation = summary["section_variation"]
        self.assertTrue(variation["varied"])
        self.assertEqual(len(variation["sections"]), 2)
        suggested = {row["section"]: row["suggested"]
                     for row in variation["sections"]}
        self.assertEqual(suggested["chorus_1"], "C")
        self.assertNotEqual(suggested["verse_1"], suggested["chorus_1"])

    def test_scan_and_intake_are_deterministic(self):
        lyrics = f"[Verse 1]\n{KAMIL}\n[Chorus]\n{FREE}\n"
        with tempfile.TemporaryDirectory() as tmp:
            lyrics_path = os.path.join(tmp, "lyrics.txt")
            with open(lyrics_path, "w", encoding="utf-8") as f:
                f.write(lyrics)
            first_scan = os.path.join(tmp, "scan-a.json")
            second_scan = os.path.join(tmp, "scan-b.json")
            pa = run([INTAKE, "--scan", lyrics_path, "-o", first_scan])
            pb = run([INTAKE, "--scan", lyrics_path, "-o", second_scan])
            self.assertEqual(pa.returncode, 0, pa.stderr)
            self.assertEqual(pb.returncode, 0, pb.stderr)
            with open(first_scan, "rb") as f:
                scan_a = f.read()
            with open(second_scan, "rb") as f:
                scan_b = f.read()
            self.assertEqual(scan_a, scan_b)
            scan = json.loads(scan_a)
            self.assertIn("prosody", scan)
            self.assertEqual(scan["lines"][0]["prosody"]["foot_cuts"],
                             [5, 10, 15])
            self.assertIn("prosody", scan["lines"][1])
            self.assertEqual(scan["lines"][1]["prosody"]["fallback"], "free")
            self.assertEqual(scan["prosody"]["meter_guess"], "al-Kāmil")

            plan_path = os.path.join(tmp, "plan.json")
            write_plan_from_text(lyrics, plan_path, tempo=74)
            brief_path = os.path.join(tmp, "brief.json")
            with open(brief_path, "w", encoding="utf-8") as f:
                json.dump({
                    "schema": "brief/1",
                    "parameters": {"key": "Dm", "maqam": "bayati",
                                   "meter": "2/4", "tempo": 74},
                    "lines": [], "style_decisions": [],
                }, f)
            outputs = []
            for name in ("intake-a.json", "intake-b.json"):
                out = os.path.join(tmp, name)
                skel = os.path.join(tmp, name.replace(".json", "-skel.json"))
                p = run([INTAKE, "--in", lyrics_path, "-o", out,
                         "--skeleton", skel, "--form-plan", plan_path,
                         "--brief", brief_path, "--line-plan", "plan"])
                self.assertEqual(p.returncode, 0, p.stderr)
                with open(out, "rb") as f:
                    outputs.append(f.read())
            self.assertEqual(outputs[0], outputs[1])
            intake = json.loads(outputs[0])
            self.assertIn("prosody", intake)
            self.assertIn("line_plan", intake)
            first_line = intake["line_plan"]["lines"]["verse_1.L1"]
            self.assertEqual(first_line["foot_cuts"], [5, 10, 15])
            self.assertEqual(set(first_line["rhythm"]), {"A", "B", "C"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
