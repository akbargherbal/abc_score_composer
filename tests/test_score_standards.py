#!/usr/bin/env python3
"""0.3.23: the closed YuE2 native rules used by the validator."""

from __future__ import annotations

import os
import sys
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))

from abc_common import native_format_errors  # noqa: E402

HEADER = (
    "X:1\nT:\nM:4/4\nL:1/32\nQ:1/4=88\n"
    'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
    'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
    "K:Dm\n"
)


def score(vocal='% verse\nV: Vocal\n"Dm"D8F8A8G8|F8E8D8z8|\n',
          ins="V: Ins\nD8F8A8G8|Z|\n", header=HEADER):
    return header + vocal + ins


class NativeStandardsTests(unittest.TestCase):
    def test_minimal_score_is_clean(self):
        text = (
            "X:1\nT:\nM:4/4\nL:1/32\nQ:1/4=88\n"
            'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
            'V: Ins clef=treble name="Ins Melody" snm="Inst."\nK:Dm\n'
            "% intro\nV: Vocal\n\"Dm\"z32|z32|\nV: Ins\nD8F8A8d8|d8A8F8D8|\n"
            "% verse\nV: Vocal\n\"Dm\"D8F8A8G8|F8E8D8z8|\nV: Ins\nD8F8A8G8|Z|\n"
            "% outro\nV: Vocal\nD8z24|Z|\nV: Ins\nD8z24|Z|\n"
        )
        self.assertEqual(native_format_errors(text), [])

    def test_compiled_example_asset_is_clean(self):
        with open(os.path.join(BASE, "assets", "example_song.abc"),
                  encoding="utf-8") as f:
            self.assertEqual(native_format_errors(f.read()), [])

    def test_section_labels_must_be_exact_native_labels(self):
        for label in ("% verse_1", "% foo", "% verse 2"):
            errs = native_format_errors(score(vocal=label + "\nV: Vocal\n"
                                              '"Dm"D8F8A8G8|F8E8D8z8|\n'))
            self.assertTrue(any("section label" in e for e in errs), (label, errs))
        errs = native_format_errors(score(vocal="%verse\nV: Vocal\n"
                                          '"Dm"D8F8A8G8|F8E8D8z8|\n'))
        self.assertTrue(any("'% '" in e for e in errs), errs)
        errs = native_format_errors(score() + "% verse\n")
        self.assertTrue(any("dangling section comment" in e for e in errs), errs)

    def test_chords_match_native_vocabulary_and_vocal_only(self):
        ok = score(vocal='% verse\nV: Vocal\n"Cm(maj7)"C8C8C8C8|'
                          '"Cbbm7b5/Bbb"C8C8C8C8|\n')
        self.assertEqual(native_format_errors(ok), [])
        bad = score(vocal='% verse\nV: Vocal\n"Cmaj9"C8C8C8C8|C8C8C8C8|\n')
        self.assertTrue(any("unsupported chord" in e for e in
                            native_format_errors(bad)))
        bad_ins = score(ins='V: Ins\n"Dm"D8F8A8G8|Z|\n')
        self.assertTrue(any("chords belong in Vocal" in e for e in
                            native_format_errors(bad_ins)))

    def test_header_values_are_closed(self):
        cases = [
            (HEADER.replace("M:4/4", "M:4/3"), "M:"),
            (HEADER.replace("M:4/4", "M:4/2048"), "M:"),
            (HEADER.replace("L:1/32", "L:1/24"), "L:"),
            (HEADER.replace("Q:1/4=88", "Q:1/4=0"), "Q:"),
            (HEADER.replace("K:Dm", "K:G#"), "unsupported key"),
            (HEADER.replace("X:1", "X:2"), "X:1"),
            (HEADER.replace("T:", "T: Song"), "empty T:"),
        ]
        for header, needle in cases:
            errs = native_format_errors(score(header=header))
            self.assertTrue(any(needle in e for e in errs), (needle, errs))

    def test_blank_lines_directives_and_extra_text_are_rejected(self):
        for extra, needle in (
            ("\n", "blank lines"),
            ("%%MIDI gchordoff\n", "comments must start"),
            ("w: a b c\n", "expected V: Vocal"),
            ("P:A\n", "expected V: Vocal"),
            ("X:2\n", "expected V: Vocal"),
            ("junk\n", "expected V: Vocal"),
        ):
            errs = native_format_errors(score() + extra)
            self.assertTrue(any(needle in e for e in errs), (extra, errs))

    def test_unsupported_abc_forms_are_rejected(self):
        bad_bars = [
            ("C8/2C8C8C8C8", "unsupported token"),
            ("(3C8C8C8C8C8", "unsupported token"),
            ("{C}C8C8C8C8C8", "unsupported token"),
            ("!f!C8C8C8C8C8", "unsupported token"),
            ("[CG]C8C8C8C8C8", "unsupported token"),
            ("C8>C8C8C8C8C8", "unsupported token"),
            ("|:C8C8C8C8C8:|", "empty measure"),
            ("C5C8C8C8C8C8", "unsupported duration"),
            ("C8C8C8C8C8C8C8C8", "exceeds meter duration"),
        ]
        for bar, needle in bad_bars:
            text = score(vocal=("% verse\nV: Vocal\n" + bar + "|\n"),
                         ins="V: Ins\nZ|\n")
            errs = native_format_errors(text)
            self.assertTrue(errs, bar)
            self.assertTrue(any(needle in e for e in errs), (bar, needle, errs))

    def test_standalone_key_line_and_inline_meter_are_rejected(self):
        text = score(vocal="% verse\nV: Vocal\n[K:Dm]\nD8F8A8G8|F8E8D8z8|\n")
        errs = native_format_errors(text)
        self.assertTrue(any("must end with a plain |" in e for e in errs), errs)
        text = score(vocal='% verse\nV: Vocal\n[M:2/4]D8F8A8G8|F8E8D8z8|\n')
        errs = native_format_errors(text)
        self.assertTrue(any("inline [M:" in e for e in errs), errs)

    def test_ties_and_rests_are_checked(self):
        # A tie into a rest is rejected.
        text = score(vocal='% verse\nV: Vocal\nC8-z8C8C8C8C8C8C8|\n',
                     ins="V: Ins\nZ|\n")
        self.assertTrue(any("tie enters a rest" in e for e in
                            native_format_errors(text)))
        # An unresolved final tie is rejected.
        text = score(vocal='% verse\nV: Vocal\nC8C8C8C8-|\n',
                     ins="V: Ins\nZ|\n")
        self.assertTrue(any("unresolved tie" in e for e in
                            native_format_errors(text)))
        # A rest may not carry an accidental.
        text = score(vocal='% verse\nV: Vocal\n^z8C8C8C8C8|\n',
                     ins="V: Ins\nZ|\n")
        self.assertTrue(any("rest cannot have" in e for e in
                            native_format_errors(text)))
        # A clean same-pitch tie across a barline passes.
        text = score(vocal='% verse\nV: Vocal\nC8C8C8C8-|C8C8C8C8|\n',
                     ins="V: Ins\nZ|Z|\n")
        self.assertEqual(native_format_errors(text), [])

    def test_voice_meter_and_key_timelines_must_match(self):
        text = score(vocal="% verse\nV: Vocal\nD8F8A8G8|F8E8D8z8|\n",
                     ins="V: Ins\nM:2/4\nD8F8|Z|\n")
        errs = native_format_errors(text)
        self.assertTrue(any("meter" in e for e in errs), errs)
        text = score(vocal="% verse\nV: Vocal\n[K:G]D8F8A8G8|F8E8D8z8|\n",
                     ins="V: Ins\nD8F8A8G8|Z|\n")
        errs = native_format_errors(text)
        self.assertTrue(any("key-change" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
