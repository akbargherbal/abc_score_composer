#!/usr/bin/env python3
"""0.3.6 W4c: the shipped craft example passes all five ear tests."""

from __future__ import annotations

import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


def compile_example(tmp):
    abc = os.path.join(tmp, "song.abc")
    report = os.path.join(tmp, "song.report.json")
    p = run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", os.path.join(ASSETS,
                                        "example_craft_blueprint_skeleton.json"),
             "--fill", os.path.join(ASSETS, "example_craft_fill.json"),
             "--intake", os.path.join(ASSETS, "example_craft_intake.json"),
             "-o", abc, "--report", report])
    assert p.returncode == 0, p.stdout + p.stderr
    return abc, report


def test_the_craft_example_passes_all_five_tests(tmp_path):
    abc, report = compile_example(str(tmp_path))
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc,
             "--report", report, "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "CRAFT 5 pass / 0 below / 0 waived" in p.stdout
    assert "CRAFT variation     PASS" in p.stdout
    assert "returning cell(s)" in p.stdout
    p = run([os.path.join(SCRIPTS, "audit_score.py"), abc,
             "--max-seconds", "299", "--maqam", "kurd"])
    # The craft example ends its vocal line on F (not tonic D); the audit
    # reports that HARD row honestly after chord roots stop counting as notes.
    assert p.returncode == 1, p.stdout + p.stderr
    assert "OBSERVATIONS (not targets)" in p.stdout
    assert "FEEL rows passed" not in p.stdout
    assert "ends on the tonic" in p.stdout
    assert "FAIL" in p.stdout


def test_the_craft_example_has_the_3_plus_1_rest_bar(tmp_path):
    with open(os.path.join(ASSETS, "example_craft_blueprint_skeleton.json"),
              encoding="utf-8") as f:
        skeleton = json.load(f)
    empty = [bar for sec in skeleton["sections"]
             for bar in sec["bars"] if bar.get("syl") == ""]
    assert empty, "the teaching example needs one answer bar with syl=\"\""
    with open(os.path.join(ASSETS, "example_craft_fill.json"),
              encoding="utf-8") as f:
        fill = json.load(f)
    rests = [row for rows in fill["fill"].values() for row in rows
             if row[0] == "rest"]
    assert rests, "the answer bar needs a vocal rest row"
