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
                     "--out", out])
            self.assertEqual(p.returncode, 0, p.stderr)
            data = read(out)
            letters = arabic_letters(open(LYRICS, encoding="utf-8").read())
            self.assertEqual(data["schema"], "budget/1")
            self.assertEqual(data["letters"], letters)
            self.assertEqual(data["natural_seconds"],
                             round(cap_seconds(letters)))
            self.assertEqual(data["ceiling_seconds"], window(letters)["max_s"])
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
                 "--out", slow])
            run(["--lyrics", LYRICS, "--tempo", "92", "--meter", "4/4",
                 "--out", fast])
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
