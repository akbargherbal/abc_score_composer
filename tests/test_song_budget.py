#!/usr/bin/env python3
"""0.3.4 W1: the length card derives letters, seconds, ceiling and bars."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(BASE, "scripts", "song_budget.py")
LYRICS = os.path.join(BASE, "tests", "fixtures", "target", "lyrics_only.txt")
EXAMPLE = os.path.join(BASE, "assets", "example_prompt.txt")
REVIEW = os.path.join(BASE, "tests", "fixtures", "review_0_3_4")
REVIEW_LYRICS = os.path.join(REVIEW, "lyrics.txt")
REVIEW_SCAN = os.path.join(REVIEW, "lyrics_scan.json")
BAGHDAD = os.path.join(BASE, "docs", "archive", "BUG_REPORTS", "evidence",
                       "baghdad_score_v0.3.7")
BAGHDAD_LYRICS = os.path.join(BAGHDAD, "00_lyrics.txt")
BAGHDAD_SCAN = os.path.join(BAGHDAD, "05_lyrics_scan.json")
sys.path.insert(0, os.path.join(BASE, "scripts"))

from lyric_duration import (  # noqa: E402
    arabic_letters, bars_for_seconds, cap_seconds, window,
)


def run(args):
    return subprocess.run([sys.executable, SCRIPT, *args],
                          capture_output=True, text=True, cwd=BASE)


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class BudgetTests(unittest.TestCase):
    def test_the_chain_is_derived_from_the_lyric(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "budget.json")
            p = run(["--lyrics", LYRICS, "--tempo", "74", "--meter", "2/4",
                     "--max-seconds", "300", "--out", out])
            self.assertEqual(p.returncode, 0, p.stderr)
            data = read(out)
            letters = arabic_letters(open(LYRICS, encoding="utf-8").read())
            self.assertEqual(data["schema"], "budget/1")
            self.assertEqual(data["letters"], letters)
            self.assertEqual(data["natural_seconds"],
                             round(cap_seconds(letters)))
            self.assertEqual(data["ceiling_seconds"], 300)
            self.assertEqual(data["max_seconds"], 300)
            self.assertEqual(data["ceiling_source"], "owner_maximum")
            self.assertEqual(
                data["reference_window"]["max_seconds"],
                window(letters)["max_s"])
            self.assertEqual(
                data["reference_window"]["role"], "informational_reference")
            self.assertEqual(
                data["bar_budget"],
                bars_for_seconds(data["ceiling_seconds"], 74, "2/4"))
            self.assertEqual(data["tempo"], 74)
            self.assertEqual(data["meter"], "2/4")
            self.assertEqual(data["syllables_per_bar"],
                             round(data["syllables"] / data["bar_budget"], 2))
            self.assertIn("[budget]", p.stdout)

    def test_tempo_changes_the_bar_budget_and_nothing_else(self):
        with tempfile.TemporaryDirectory() as tmp:
            slow = os.path.join(tmp, "slow.json")
            fast = os.path.join(tmp, "fast.json")
            run(["--lyrics", LYRICS, "--tempo", "69", "--meter", "4/4",
                 "--max-seconds", "300", "--out", slow])
            run(["--lyrics", LYRICS, "--tempo", "92", "--meter", "4/4",
                 "--max-seconds", "300", "--out", fast])
            a, b = read(slow), read(fast)
            self.assertNotEqual(a["bar_budget"], b["bar_budget"])
            for key in ("letters", "natural_seconds", "ceiling_seconds",
                        "syllables", "meter"):
                self.assertEqual(a[key], b[key], key)
            self.assertNotEqual(a["syllables_per_bar"],
                                b["syllables_per_bar"])

    def test_an_example_prompt_still_prints(self):
        p = run(["--lyrics", EXAMPLE, "--tempo", "80", "--meter", "4/4"])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("[budget]", p.stdout)
        self.assertIn("note:", p.stdout)

    def test_the_room_table_uses_the_scan_bar_need(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "budget.json")
            p = run(["--lyrics", REVIEW_LYRICS, "--scan", REVIEW_SCAN,
                     "--tempo", "109", "--meter", "4/4", "--max-seconds", "265",
                     "--tempo-min", "104", "--tempo-max", "115",
                     "--step", "1", "--verbose", "--out", out])
            self.assertEqual(p.returncode, 0, p.stderr)
            data = read(out)
            rows = {row["tempo"]: row for row in data["tempo_table"]}
            self.assertEqual(data["bars_needed"], 120)
            self.assertEqual(data["ceiling_seconds"], 265)
            self.assertEqual(rows[104]["seconds"], 277)
            self.assertEqual(rows[104]["fits"], False)
            self.assertEqual(rows[109]["seconds"], 264)
            self.assertEqual(rows[109]["fits"], True)
            self.assertEqual(rows[109]["recommended"], True)
            self.assertEqual(rows[112]["seconds"], 257)
            self.assertEqual(rows[115]["seconds"], 250)
            self.assertEqual(data["recommended_tempo"], 109)
            self.assertTrue(data["chosen_tempo_fits"])
            self.assertEqual(rows[109]["syllables_per_bar"], 2.85)
            self.assertEqual(rows[109]["beats_per_syllable"], 1.4)
            self.assertIn("tempo  bars  seconds  fits", p.stdout)
            self.assertIn("109   120     264", p.stdout)
            self.assertIn("recommended tempo: 109 BPM", p.stdout)

    def test_a_chosen_tempo_that_does_not_fit_exits_two_and_names_the_fit(self):
        p = run(["--lyrics", REVIEW_LYRICS, "--scan", REVIEW_SCAN,
                 "--tempo", "104", "--meter", "4/4", "--max-seconds", "265",
                 "--tempo-min", "104", "--tempo-max", "115", "--step", "1"])
        self.assertEqual(p.returncode, 2)
        self.assertIn("The slowest fitting tempo in range is 109 BPM",
                      p.stderr)
        self.assertNotIn("density waiver", p.stdout + p.stderr)

    def test_a_faster_fitting_tempo_is_noted_against_the_recommendation(self):
        p = run(["--lyrics", REVIEW_LYRICS, "--scan", REVIEW_SCAN,
                 "--tempo", "112", "--meter", "4/4", "--max-seconds", "265",
                 "--tempo-min", "104", "--tempo-max", "115", "--step", "1"])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("chosen 112 BPM is faster than the slowest fitting "
                      "tempo 109 BPM", p.stdout)

    def test_the_room_table_does_not_change_the_words_or_the_ceiling(self):
        with tempfile.TemporaryDirectory() as tmp:
            slow = os.path.join(tmp, "slow.json")
            fast = os.path.join(tmp, "fast.json")
            base = ["--lyrics", REVIEW_LYRICS, "--scan", REVIEW_SCAN,
                    "--meter", "4/4", "--tempo-min", "104",
                    "--tempo-max", "115", "--step", "1"]
            run([*base, "--tempo", "109", "--out", slow])
            run([*base, "--tempo", "112", "--out", fast])
            a, b = read(slow), read(fast)
            for key in ("letters", "natural_seconds", "ceiling_seconds",
                        "meter", "bars_needed", "scan_syllables"):
                self.assertEqual(a[key], b[key], key)
            self.assertEqual(a["tempo_table"][1]["bars"],
                             b["tempo_table"][1]["bars"])

    def test_a_short_lyric_fits_at_every_tempo(self):
        with tempfile.TemporaryDirectory() as tmp:
            lyrics = os.path.join(tmp, "lyrics.txt")
            with open(lyrics, "w", encoding="utf-8") as f:
                f.write(("قلبي " * 5 + "\n") * 2)
            scan = os.path.join(tmp, "scan.json")
            with open(scan, "w", encoding="utf-8") as f:
                json.dump({"schema": "lyrics_scan/1",
                           "totals": {"syllables": 20},
                           "lines": [{"id": "L1", "est_bars": 4}]}, f)
            out = os.path.join(tmp, "budget.json")
            p = run(["--lyrics", lyrics, "--scan", scan, "--tempo", "90",
                     "--meter", "4/4", "--tempo-min", "90",
                     "--tempo-max", "115", "--step", "5", "--out", out])
            self.assertEqual(p.returncode, 0, p.stderr)
            data = read(out)
            self.assertTrue(data["tempo_table"])
            self.assertTrue(all(row["fits"] for row in data["tempo_table"]))

    def test_the_room_table_has_no_planned_bar_count_option(self):
        p = run(["--lyrics", REVIEW_LYRICS, "--scan", REVIEW_SCAN,
                 "--tempo", "109", "--meter", "4/4", "--bars", "80"])
        self.assertEqual(p.returncode, 2)
        self.assertIn("unrecognized arguments: --bars 80", p.stderr)

    def test_the_table_always_uses_the_scan_need(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "budget.json")
            p = run(["--lyrics", REVIEW_LYRICS, "--scan", REVIEW_SCAN,
                     "--tempo", "110", "--meter", "4/4", "--max-seconds", "265",
                     "--tempo-min", "104", "--tempo-max", "115", "--out", out])
            self.assertEqual(p.returncode, 0, p.stderr)
            data = read(out)
            self.assertEqual(data["bars_needed"], 120)
            self.assertNotIn("bars_source", data)
            self.assertTrue(all(row["bars"] == 120
                                for row in data["tempo_table"]))
            self.assertNotIn("planned bars", p.stdout)

    def test_a_missing_scan_is_one_clear_error(self):
        p = run(["--lyrics", REVIEW_LYRICS, "--scan",
                 "/no/such/scan.json", "--tempo", "104", "--meter", "4/4"])
        self.assertEqual(p.returncode, 2)
        self.assertEqual(p.stderr.strip(),
                         "[bad_scan] missing /no/such/scan.json")

    def test_the_baghdad_reproduction_at_p95_refuses_and_says_widen(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "budget.json")
            p = run(["--lyrics", BAGHDAD_LYRICS, "--scan", BAGHDAD_SCAN,
                     "--tempo", "92", "--meter", "4/4", "--max-seconds", "265",
                     "--tempo-min", "85", "--tempo-max", "95", "--step", "1",
                     "--quantile", "0.95", "--out", out])
            self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
            self.assertTrue(os.path.exists(out))
            data = read(out)
            self.assertEqual(data["bars_needed"], 120)
            self.assertTrue(data["tempo_table"])
            self.assertIn("120 bars", p.stderr)
            self.assertIn("313 s exceeds the 265 s ceiling", p.stderr)
            self.assertIn("TRADE:", p.stdout)
            self.assertIn("widen tempo", p.stdout)
            self.assertIn("longer ceiling", p.stdout)
            self.assertIn("shorter lines", p.stdout)
            self.assertIn("beats per syllable", p.stdout)
            self.assertNotIn("density waiver", p.stdout + p.stderr)
            self.assertIn("no tempo in 85-95 fits the 265 s owner ceiling at "
                          "120 bars", p.stdout)
            self.assertIn("priced shorter_line trade", p.stdout)
            self.assertIn("never silently cut bars or delete a breath", p.stdout)
            self.assertNotIn("do not cut bars", p.stdout)

    def test_the_baghdad_reproduction_at_0975_recommends_105_bpm(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "budget.json")
            p = run(["--lyrics", BAGHDAD_LYRICS, "--scan", BAGHDAD_SCAN,
                     "--tempo", "105", "--meter", "4/4", "--max-seconds", "275",
                     "--tempo-min", "100", "--tempo-max", "110", "--step", "1",
                     "--quantile", "0.975", "--out", out])
            self.assertEqual(p.returncode, 0, p.stderr)
            data = read(out)
            self.assertEqual(data["ceiling_seconds"], 275)
            self.assertEqual(data["bars_needed"], 120)
            self.assertEqual(data["recommended_tempo"], 105)
            rows = {row["tempo"]: row for row in data["tempo_table"]}
            self.assertEqual(rows[105]["seconds"], 274)
            self.assertTrue(rows[105]["recommended"])
            self.assertIn("recommended tempo: 105 BPM", p.stdout)

    def test_a_lyric_without_arabic_letters_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "lyrics.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("no words here\n")
            p = run(["--lyrics", path, "--tempo", "80", "--meter", "4/4"])
            self.assertEqual(p.returncode, 2)
            self.assertIn("[bad_lyrics]", p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
