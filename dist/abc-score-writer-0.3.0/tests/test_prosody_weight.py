#!/usr/bin/env python3
"""Syllable weights: hand-labelled words, unchanged tokens, deterministic."""

from __future__ import annotations

import os
import sys
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))

from intake_lyrics import WORD_RE, syllabify_word  # noqa: E402
from prosody_weight import weight_string, weights  # noqa: E402


class WeightTests(unittest.TestCase):
    def test_hand_labelled_long_vowel_and_coda(self):
        # نُ + ونِ: the waw makes the first syllable heavy, the kasra ends the
        # second light.  قَ + الَتْ: the alef makes the first heavy and the
        # sukun makes the second heavy.
        self.assertEqual(weights("نُونِ"), (["نُ", "ونِ"], [True, False]))
        self.assertEqual(weights("قَالَتْ"), (["قَ", "الَتْ"], [True, True]))

    def test_tokens_are_the_skill_tokens_in_order(self):
        line = "غَدَا وَلَلصَّبْرُ جَمِيلُ"
        tokens, heavy = weights(line)
        expected = []
        for word in WORD_RE.findall(line):
            expected += list(syllabify_word(word)[0])
        self.assertEqual(tokens, expected)
        self.assertEqual(len(tokens), len(heavy))
        self.assertTrue(all(isinstance(value, bool) for value in heavy))

    def test_shadda_closes_the_previous_syllable(self):
        tokens, heavy = weights("وَلَلصَّبْرُ")
        index = next(i for i, token in enumerate(tokens) if "ّ" in token)
        self.assertGreater(index, 0)
        self.assertTrue(heavy[index - 1])
        self.assertTrue(heavy[index])

    def test_tanween_and_sukun_are_heavy(self):
        self.assertEqual(weight_string(weights("كِتَابًا")[1]), "LHH")
        self.assertEqual(weight_string(weights("مِنْ")[1]), "H")

    def test_unvocalized_text_still_lines_up(self):
        tokens, heavy = weights("قالت لي")
        self.assertEqual(len(tokens), len(heavy))
        self.assertGreaterEqual(len(tokens), 2)

    def test_deterministic(self):
        line = "وَفَاءَ وَفَاءَتْ بَادِرَاتٍ وَكُلُّهَا"
        self.assertEqual(weights(line), weights(line))
        self.assertEqual(weight_string(weights(line)[1]),
                         weight_string(weights(line)[1]))


if __name__ == "__main__":
    unittest.main()
