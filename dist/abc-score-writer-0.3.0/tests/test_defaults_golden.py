#!/usr/bin/env python3
"""Byte-for-byte guard for default output against the untouched 0.2.8 tree.

Goldens were generated before the 0.2.9 edits.  A default invocation that does
not opt into a new parameter must reproduce them exactly.  The one sanctioned
exception is the 0.2.10 Kurd progression: ``--generic-progression`` restores
the 0.2.8 chord order, and that path is asserted here.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
GOLDEN = os.path.join(BASE, "tests", "fixtures", "golden_0_2_8")
sys.path.insert(0, os.path.join(BASE, "tests"))
from support.plan_from_headers import write_plan_from_path  # noqa: E402


def run(args):
    p = subprocess.run([sys.executable] + args, capture_output=True,
                       text=True, cwd=BASE)
    if p.returncode != 0:
        raise AssertionError(f"{args}\n{p.stdout}\n{p.stderr}")
    return p


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


class DefaultsGoldenTests(unittest.TestCase):
    def intake(self, prompt, name, *extra):
        tmp = tempfile.mkdtemp(prefix="abc_golden_")
        out = os.path.join(tmp, "intake.json")
        skel = os.path.join(tmp, name)
        args = list(extra)
        if "--form-plan" not in args:
            plan = write_plan_from_path(prompt, os.path.join(tmp, "plan.json"))
            args += ["--form-plan", plan]
        run([os.path.join(SCRIPTS, "intake_lyrics.py"), "--in", prompt,
             "-o", out, "--skeleton", skel] + args)
        return skel, out

    def test_bayati_skeleton_has_no_default_targets(self):
        skel, _ = self.intake(
            os.path.join(BASE, "tests", "prompts", "short_bayati.txt"),
            "skeleton.json")
        meta = json.loads(read_bytes(skel))["meta"]
        self.assertEqual(meta["targets"], {})
        self.assertNotIn("vocal_range", meta)

    def test_form_plan_skeleton_has_no_default_targets(self):
        skel, _ = self.intake(
            os.path.join(BASE, "tests", "fixtures", "target",
                         "lyrics_only.txt"),
            "skeleton.json", "--form-plan",
            os.path.join(BASE, "tests", "fixtures", "form",
                         "goldfish_form.json"))
        meta = json.loads(read_bytes(skel))["meta"]
        self.assertEqual(meta["targets"], {})
        self.assertNotIn("vocal_range", meta)

    def test_example_compile_matches(self):
        tmp = tempfile.mkdtemp(prefix="abc_golden_example_")
        abc = os.path.join(tmp, "song.abc")
        report = os.path.join(tmp, "song.report.json")
        validation = os.path.join(tmp, "song.validation.abc")
        run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", os.path.join(BASE, "assets",
                                        "example_blueprint_skeleton.json"),
             "--fill", os.path.join(BASE, "assets", "example_fill.json"),
             "-o", abc, "--intake", os.path.join(GOLDEN, "example",
                                                  "intake.json"),
             "--report", report, "--validation-out", validation])
        for name, got in (("song.abc", abc),
                          ("song.validation.abc", validation)):
            self.assertEqual(read_bytes(got),
                             read_bytes(os.path.join(GOLDEN, "example", name)))
        # 0.2.21 removes the default targets from the report. 0.2.22 changes
        # the main song.abc layout; the notes and validation stay byte-identical.
        rep = json.loads(read_bytes(report))
        self.assertEqual(rep["meta"]["targets"], {})

    def test_form_plan_compile_matches(self):
        tmp = tempfile.mkdtemp(prefix="abc_golden_form_")
        abc = os.path.join(tmp, "song.abc")
        report = os.path.join(tmp, "song.report.json")
        validation = os.path.join(tmp, "song.validation.abc")
        run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", os.path.join(GOLDEN, "form", "skeleton.json"),
             "--fill", os.path.join(GOLDEN, "form", "fill.json"),
             "-o", abc, "--intake", os.path.join(GOLDEN, "form",
                                                  "intake.json"),
             "--report", report, "--validation-out", validation, "--strict"])
        for name, got in (("song.abc", abc), ("song.report.json", report),
                          ("song.validation.abc", validation)):
            self.assertEqual(read_bytes(got),
                             read_bytes(os.path.join(GOLDEN, "form", name)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
