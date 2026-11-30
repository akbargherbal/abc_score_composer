#!/usr/bin/env python3
"""0.2.8 WP3: middle-weighted syllable split and the breath error text."""

from __future__ import annotations

import contextlib
import io
import os
import re
import sys
import unittest
from fractions import Fraction

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
sys.path.insert(0, SCRIPTS)
from compile_abc import CompileError, ensure_breath  # noqa: E402
from intake_lyrics import bar_syllable_ranges  # noqa: E402
from validate_and_inspect import print_auto_breath  # noqa: E402

RANGE_RE = re.compile(r"@L:(\d+)-(\d+)$")


def sizes(line_id: str, count: int, bars: int) -> list[int]:
    out = []
    for rng in bar_syllable_ranges(line_id, count, bars):
        m = RANGE_RE.search(rng)
        assert m, rng
        lo, hi = int(m.group(1)), int(m.group(2))
        out.append(hi - lo + 1)
    return out


class SyllableSplitTests(unittest.TestCase):
    def test_eighteen_over_four_is_middle_weighted(self):
        self.assertEqual(sizes("L", 18, 4), [4, 5, 5, 4])

    def test_last_bar_never_takes_the_extra_syllable(self):
        for count in range(1, 41):
            for bars in range(1, min(count, 8) + 1):
                got = sizes("L", count, bars)
                self.assertEqual(sum(got), count, (count, bars, got))
                if bars > 1:
                    self.assertLessEqual(got[-1], max(got[:-1]),
                                         (count, bars, got))

    def test_count_smaller_than_bars_uses_one_bar_per_syllable(self):
        self.assertEqual(sizes("L", 3, 8), [1, 1, 1])


class BreathErrorTests(unittest.TestCase):
    def test_error_names_section_bar_and_groups(self):
        events = [{"type": "note", "dur": Fraction(1, 4), "midi": 60}
                  for _ in range(8)]
        with self.assertRaises(CompileError) as ctx:
            ensure_breath(events, 1.0, "verse_1", 3)
        msg = str(ctx.exception)
        self.assertIn("verse_1 bar 3", msg)
        self.assertIn("8 vocal groups", msg)
        self.assertIn("move a syllable to a neighbouring bar", msg)
        self.assertNotIn("shorten an earlier note", msg)
        self.assertEqual(ctx.exception.code, "breath_space")
        self.assertEqual(ctx.exception.section, "verse_1")
        self.assertEqual(ctx.exception.bar, 3)

    def test_shortening_reports_the_freed_beats(self):
        events = [{"type": "note", "dur": Fraction(2), "midi": 60}]
        freed = ensure_breath(events, 1.0, "verse_1", 1)
        self.assertEqual(freed, Fraction(1))
        self.assertEqual(events[0]["dur"], Fraction(1))

    def test_auto_breath_is_printed_as_info(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print_auto_breath({"auto_breath": [
                {"section": "verse_1", "bar": 4, "beats": 0.25,
                 "required": 1.0}]})
        self.assertIn("INFO compiler shortened verse_1 bar 4 by 0.25 beats",
                      buf.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
