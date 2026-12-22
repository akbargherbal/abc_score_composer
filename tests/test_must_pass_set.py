#!/usr/bin/env python3
"""v0.2.13 gate: the sixteen user-rated good scores must show a clean card.

"Clean" is defined in docs/PLAN_v0.2.13.md section 2. The files are the
must-pass set: s00 plus g01-g15 in tests/fixtures/good/. They were rated 8/10
or better by the user, so a style warning on any of them is a false alarm.

Run: python3 -m unittest tests.test_must_pass_set -v
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
FIXTURES = os.path.join(BASE, "tests", "fixtures", "good")
PROFILE = os.path.join(BASE, "assets", "target_profile.json")
GOOD = ["s00"] + [f"g{i:02d}" for i in range(1, 16)]

STYLE_LINE = re.compile(
    r"(CRAFT|TARGET|VARIETY|PACE) \(info\)|TARGET |"
    r"CRAFT FLAGS|TARGET FLAGS|VARIETY FLAGS|PACE ")


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


def inspect(path):
    """Run the inspector three ways, as tests/test_roundtrip.py::_inspect does."""
    binary = os.environ.get("ABC2MIDI") or shutil.which("abc2midi")
    extra = ["--abc2midi", binary] if binary else []
    plain = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), path,
                 "--json", "--target-profile", PROFILE] + extra)
    strict = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), path,
                  "--json", "--strict", "--target-profile", PROFILE] + extra)
    card = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), path] + extra)
    verbose = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), path,
                   "--verbose"] + extra)
    try:
        data = json.loads(plain.stdout)
    except json.JSONDecodeError:
        data = {}
    return data, plain.returncode, strict.returncode, card.stdout, verbose.stdout


class MustPassSetTests(unittest.TestCase):
    def test_good_scores_have_a_clean_card(self):
        for label in GOOD:
            with self.subTest(label=label):
                path = os.path.join(FIXTURES, f"{label}.abc")
                self.assertTrue(os.path.isfile(path), path)
                data, rc, rc_strict, card, verbose = inspect(path)
                self.assertEqual(rc, 0, f"{label}: inspect exit {rc}\n{card}")
                self.assertEqual(rc_strict, 0,
                                 f"{label}: --strict exit {rc_strict}\n{card}")
                self.assertTrue(data.get("ok"), f"{label}: ok is false")
                midi = data.get("abc2midi") or {}
                self.assertFalse(midi.get("errors") or midi.get("warnings"),
                                 f"{label}: abc2midi errors/warnings")
                self.assertEqual((data.get("craft") or {}).get("flags"), [],
                                 f"{label}: craft flags")
                for key in ("variety_flags", "pace_flags", "target_deltas",
                            "flags", "errors", "warnings"):
                    self.assertEqual(data.get(key), [], f"{label}: {key}")
                lines = card.splitlines()
                first = lines[0] if lines else ""
                self.assertTrue(first.startswith("NOTATION OK "),
                                f"{label}: first line {first!r}")
                self.assertNotIn("TARGET matches profile", first,
                                 f"{label}: first line {first!r}")
                self.assertTrue(data.get("target_loaded"),
                                f"{label}: target was not loaded")
                later = [ln for ln in lines[1:] if STYLE_LINE.match(ln)]
                self.assertFalse(later, f"{label}: style line(s) on card {later}")
                allowed = [ln for ln in lines[1:]
                           if ln.startswith(("VOCAL range ", "DURATION ",
                                             "CRAFT not checked",
                                             "NOTATION not checked",
                                             "next: "))]
                self.assertEqual(len(allowed), len(lines) - 1,
                                 f"{label}: unexpected card lines {lines[1:]}")
                style_verbose = [ln for ln in verbose.splitlines()
                                 if STYLE_LINE.match(ln)]
                self.assertFalse(style_verbose,
                                 f"{label}: style line(s) in verbose "
                                 f"{style_verbose}")
                self.assertNotIn("p50", verbose, label)
                self.assertNotIn("BAND", verbose, label)
                self.assertNotIn("REFERENCE", verbose, label)


if __name__ == "__main__":
    unittest.main()
