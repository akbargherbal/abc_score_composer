#!/usr/bin/env python3
"""Failure messages name the accepted forms (0.2.17 R2).

These tests read the compiler's JSON errors, so they do not depend on the
human-readable check card.  R3 adds the bracketed tags on top.
"""

from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
SKELETON = os.path.join(ASSETS, "example_blueprint_skeleton.json")
FILL = os.path.join(ASSETS, "example_fill.json")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def check(skeleton, fill):
    tmp = tempfile.mkdtemp(prefix="abc_errors_")
    skel = os.path.join(tmp, "skeleton.json")
    fill_path = os.path.join(tmp, "fill.json")
    with open(skel, "w", encoding="utf-8") as f:
        json.dump(skeleton, f)
    with open(fill_path, "w", encoding="utf-8") as f:
        json.dump(fill, f)
    p = subprocess.run(
        [sys.executable, os.path.join(SCRIPTS, "compile_abc.py"),
         "--skeleton", skel, "--fill", fill_path, "--check", "--json"],
        capture_output=True, text=True, cwd=BASE)
    return p, json.loads(p.stdout)


def message(data):
    return " ".join(err.get("msg", "") for err in data.get("errors") or [])


class BadFillFormsTests(unittest.TestCase):
    def setUp(self):
        self.skeleton = load(SKELETON)
        self.fill = load(FILL)

    def test_row_shape_lists_the_three_accepted_rows(self):
        fill = copy.deepcopy(self.fill)
        fill["fill"]["intro"][0] = 3
        p, data = check(self.skeleton, fill)
        self.assertEqual(p.returncode, 1)
        msg = message(data)
        self.assertIn("[bad_fill]", msg)
        self.assertIn("[voc, ins]", msg)
        self.assertIn("[voc, ins, ch, syl]", msg)
        self.assertIn("{voc, ins, ch, syl}", msg)

    def test_unknown_key_lists_the_four_keys(self):
        fill = copy.deepcopy(self.fill)
        fill["fill"]["intro"][0] = {"voc": "rest", "ins": "rest", "bogus": 1}
        p, data = check(self.skeleton, fill)
        self.assertEqual(p.returncode, 1)
        msg = message(data)
        self.assertIn("[bad_fill]", msg)
        self.assertIn("accepted keys: voc, ins, ch, syl", msg)

    def test_top_level_lists_the_three_keys(self):
        fill = {"fill": "not a section map"}
        p, data = check(self.skeleton, fill)
        self.assertEqual(p.returncode, 1)
        self.assertIn("[bad_fill]", message(data))
        self.assertIn("accepted top-level keys: meta, motifs, fill",
                      message(data))

    def test_unknown_section_lists_known_sections(self):
        fill = copy.deepcopy(self.fill)
        fill["fill"]["nope"] = []
        p, data = check(self.skeleton, fill)
        self.assertEqual(p.returncode, 1)
        msg = message(data)
        self.assertIn("[bad_fill]", msg)
        self.assertIn("known sections:", msg)
        self.assertIn("intro", msg)

    def test_missing_section_names_the_same_as_rule(self):
        fill = copy.deepcopy(self.fill)
        del fill["fill"]["intro"]
        p, data = check(self.skeleton, fill)
        self.assertEqual(p.returncode, 1)
        msg = message(data)
        self.assertIn("[bad_fill]", msg)
        self.assertIn("add every skeleton section", msg)
        self.assertIn("same_as sections are filled through their source", msg)


class BadChordFormsTests(unittest.TestCase):
    def setUp(self):
        self.skeleton = load(SKELETON)
        self.fill = load(FILL)

    def test_bad_symbol_lists_accepted_qualities(self):
        skeleton = copy.deepcopy(self.skeleton)
        skeleton["sections"][0]["bars"][0]["ch"] = "Hm"
        p, data = check(skeleton, self.fill)
        self.assertEqual(p.returncode, 1)
        msg = message(data)
        self.assertIn("[bad_chord]", msg)
        self.assertIn("unsupported chord symbol", msg)
        self.assertIn("m7b5", msg)
        self.assertIn("accepted roots A-G", msg)

    def test_bad_entry_lists_the_two_accepted_shapes(self):
        skeleton = copy.deepcopy(self.skeleton)
        skeleton["sections"][0]["bars"][0]["ch"] = [0]
        p, data = check(skeleton, self.fill)
        self.assertEqual(p.returncode, 1)
        msg = message(data)
        self.assertIn("[bad_chord]", msg)
        self.assertIn("bad chord entry", msg)
        self.assertIn("{'beat': 0, 'symbol': 'Dm'}", msg)
        self.assertIn("[0, 'Dm']", msg)


if __name__ == "__main__":
    unittest.main()
