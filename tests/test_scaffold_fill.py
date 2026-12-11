#!/usr/bin/env python3
"""0.3.2 W4: the scaffold is a legal grid, and same_as sections stay out."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAFFOLD = os.path.join(BASE, "scripts", "scaffold_fill.py")
COMPILE = os.path.join(BASE, "scripts", "compile_abc.py")


class ScaffoldFillTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name

    def write(self, name, data):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        return path

    def scaffold(self, skeleton):
        p = subprocess.run([sys.executable, SCAFFOLD, skeleton],
                           capture_output=True, text=True, cwd=BASE)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def check(self, skeleton, fill):
        return subprocess.run(
            [sys.executable, COMPILE, "--skeleton", skeleton,
             "--fill", fill, "--check-fill"],
            capture_output=True, text=True, cwd=BASE)

    def test_the_placeholder_is_legal_and_names_the_missing_vocal(self):
        skel = self.write("skeleton.json", {
            "meta": {"meter": "4/4", "key": "Dm"},
            "sections": [{"id": "v1", "kind": "verse", "bars": [
                {"syl": "@v1.L1:1-2"},
                {"syl": "@v1.L1:3-4"},
            ]}],
        })
        data = self.scaffold(skel)
        self.assertEqual(list(data["fill"]), ["v1"])
        for row in data["fill"]["v1"]:
            self.assertEqual(row["voc"], "rest")
            self.assertEqual(row["ins"], "rest")
            self.assertNotIn("/*", row["voc"])
        fill = self.write("fill.json", data)
        p = self.check(skel, fill)
        self.assertEqual(p.returncode, 1)
        self.assertNotIn("bad_duration", p.stdout)
        self.assertIn("still need a vocal line", p.stderr)
        self.assertIn("[check-fill]", p.stderr)

    def test_same_as_section_is_not_in_the_scaffold(self):
        skel = self.write("skeleton.json", {
            "meta": {"meter": "4/4", "key": "Dm"},
            "sections": [
                {"id": "v1", "kind": "verse", "bars": [
                    {"syl": "@v1.L1:1-2"}]},
                {"id": "v2", "kind": "verse", "same_as": "v1",
                 "syl": ["@v2.L1:1-2"]},
            ],
        })
        data = self.scaffold(skel)
        self.assertEqual(list(data["fill"]), ["v1"])

    def test_check_fill_does_not_require_a_same_as_section(self):
        skel = self.write("skeleton.json", {
            "meta": {"meter": "4/4", "key": "Dm"},
            "sections": [
                {"id": "v1", "kind": "verse", "bars": [
                    {"syl": "@v1.L1:1-1"}]},
                {"id": "v2", "kind": "verse", "same_as": "v1",
                 "syl": ["@v2.L1:1-1"]},
            ],
        })
        fill = self.write("fill.json", {"fill": {"v1": [
            {"voc": "1:4", "ins": "rest", "syl": "@v1.L1:1-1"}]}})
        p = self.check(skel, fill)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn('"ok": true', p.stdout)


if __name__ == "__main__":
    unittest.main()
