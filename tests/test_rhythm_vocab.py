#!/usr/bin/env python3
"""0.3.4 W3: the vocabulary is cut from the phrase bank, and the menu covers."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
BUILD = os.path.join(SCRIPTS, "build_rhythm_vocab.py")
MENU = os.path.join(SCRIPTS, "rhythm_menu.py")
BANK = os.path.join(BASE, "assets", "phrase_bank.json")


def run(args):
    return subprocess.run([sys.executable, *args], capture_output=True,
                          text=True, cwd=BASE)


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build(tmp, meters="4/4,2/4"):
    out = os.path.join(tmp, "vocab.json")
    p = run([BUILD, "--bank", BANK, "--meters", meters, "--out", out])
    assert p.returncode == 0, p.stderr
    return out, read(out)


def write_skeleton(tmp, meter, counts):
    bars = []
    start = 1
    for count in counts:
        bars.append({"syl": f"@v.L1:{start}-{start + count - 1}"})
        start += count
    path = os.path.join(tmp, "skel.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"meta": {"meter": meter, "tempo": 80},
                   "sections": [{"id": "v", "kind": "verse", "bars": bars}]},
                  f, ensure_ascii=False)
    return path


class VocabularyTests(unittest.TestCase):
    def test_every_shape_sums_to_its_bar(self):
        with tempfile.TemporaryDirectory() as tmp:
            _path, vocab = build(tmp)
            self.assertEqual(vocab["schema"], "rhythm_vocab/1")
            self.assertIn("4/4", vocab["meters"])
            self.assertIn("2/4", vocab["meters"])
            bank_ids = {row["id"] for row in read(BANK)["phrases"]}
            for meter, block in vocab["meters"].items():
                self.assertTrue(block["shapes"], meter)
                for shape in block["shapes"]:
                    total = 0.0
                    syllables = 0
                    for token in shape["rhythm"].split():
                        if token.startswith("r:"):
                            total += float(token[2:])
                        else:
                            total += float(token)
                            syllables += 1
                    self.assertAlmostEqual(total, shape["beats"], msg=shape)
                    self.assertEqual(syllables, shape["syllables"], shape)
                    self.assertTrue(set(shape["sources"]) <= bank_ids)
                    self.assertGreater(shape["count"], 0)

    def test_four_syllable_bars_get_at_least_eight_shapes(self):
        with tempfile.TemporaryDirectory() as tmp:
            _path, vocab = build(tmp)
            shapes = [row for row in vocab["meters"]["4/4"]["shapes"]
                      if row["syllables"] == 4]
            self.assertGreaterEqual(len(shapes), 8)

    def test_the_build_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = os.path.join(tmp, "a.json")
            second = os.path.join(tmp, "b.json")
            run([BUILD, "--bank", BANK, "--meters", "4/4", "--out", first])
            run([BUILD, "--bank", BANK, "--meters", "4/4", "--out", second])
            self.assertEqual(open(first, "rb").read(),
                             open(second, "rb").read())

    def test_a_meter_the_bank_cannot_fill_is_left_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            _path, vocab = build(tmp, meters="6/8")
            self.assertEqual(vocab["meters"], {})
            self.assertIn("6/8", vocab["counts"]["empty_meters"])


class MenuTests(unittest.TestCase):
    def test_every_sung_bar_gets_a_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            vocab, _data = build(tmp)
            skel = write_skeleton(tmp, "4/4", [3, 4, 5, 4])
            out = os.path.join(tmp, "menu.json")
            p = run([MENU, "--skeleton", skel, "--vocab", vocab, "--out", out])
            self.assertEqual(p.returncode, 0, p.stderr)
            menu = read(out)
            self.assertEqual(menu["counts"]["sung_bars"], 4)
            self.assertEqual(menu["counts"]["with_shape"], 4)
            self.assertEqual(menu["counts"]["fallback"], 0)
            for bar in menu["bars"]:
                self.assertTrue(bar["shapes"], bar)
                self.assertEqual(bar["syllables"], bar["matched_syllables"])

    def test_a_thin_count_falls_back_and_never_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            vocab, _data = build(tmp)
            skel = write_skeleton(tmp, "4/4", [10, 4])
            out = os.path.join(tmp, "menu.json")
            p = run([MENU, "--skeleton", skel, "--vocab", vocab, "--out", out])
            self.assertEqual(p.returncode, 0, p.stderr)
            menu = read(out)
            first, second = menu["bars"]
            self.assertTrue(first["fallback"])
            self.assertTrue(first["shapes"])
            self.assertFalse(second["fallback"])

    def test_a_two_four_skeleton_gets_a_menu(self):
        with tempfile.TemporaryDirectory() as tmp:
            vocab, _data = build(tmp)
            skel = write_skeleton(tmp, "2/4", [3, 4])
            out = os.path.join(tmp, "menu.json")
            p = run([MENU, "--skeleton", skel, "--vocab", vocab, "--out", out])
            self.assertEqual(p.returncode, 0, p.stderr)
            menu = read(out)
            self.assertEqual(menu["meters"], ["2/4"])
            self.assertTrue(all(bar["shapes"] for bar in menu["bars"]))

    def test_a_meter_with_no_vocabulary_names_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            vocab, _data = build(tmp)
            skel = write_skeleton(tmp, "6/8", [3])
            p = run([MENU, "--skeleton", skel, "--vocab", vocab])
            self.assertEqual(p.returncode, 2)
            self.assertIn("[no_meter]", p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
