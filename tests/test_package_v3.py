#!/usr/bin/env python3
"""0.3.0 W5: packaging refuses a broken word gate or a broken citation."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(BASE, "scripts", "package_out.py")
sys.path.insert(0, os.path.join(BASE, "tests"))
from test_package_out import make_song, run  # noqa: E402


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


class PackageGateTests(unittest.TestCase):
    def test_broken_words_write_no_zip_and_one_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            with open(os.path.join(song, "lyrics_working.txt"), "w",
                      encoding="utf-8") as f:
                f.write("يا ليل يا عين\nقلبي تعب وحدي هناك\n")
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertFalse(os.path.exists(out))
            lines = [ln for ln in p.stderr.splitlines() if ln.strip()]
            self.assertEqual(len(lines), 1, p.stderr)
            self.assertTrue(lines[0].startswith("[lyrics_changed]"),
                            lines[0])

    def test_bar_999_writes_no_zip_and_names_the_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            record = load(os.path.join(song, "record.json"))
            record["entries"][0]["bar"] = 999
            save(os.path.join(song, "record.json"), record)
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertFalse(os.path.exists(out))
            lines = [ln for ln in p.stderr.splitlines() if ln.strip()]
            self.assertEqual(len(lines), 1, p.stderr)
            self.assertIn("[check] record entry 1", lines[0])
            self.assertIn("999", lines[0])

    def test_plan_mismatch_writes_no_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp)
            plan = load(os.path.join(song, "form_plan.json"))
            plan["sections"][0]["bars"] = 3
            save(os.path.join(song, "form_plan.json"), plan)
            out = os.path.join(tmp, "out.zip")
            p = run(song, out)
            self.assertEqual(p.returncode, 1)
            self.assertFalse(os.path.exists(out))
            self.assertIn("[check] form plan section 1", p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
