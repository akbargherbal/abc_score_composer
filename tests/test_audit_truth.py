#!/usr/bin/env python3
"""0.3.18 W1: audit counts real notes, shared bars and named maqam errors."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
AUDIT = os.path.join(SCRIPTS, "audit_score.py")
VALIDATE = os.path.join(SCRIPTS, "validate_and_inspect.py")
COMPILE = os.path.join(SCRIPTS, "compile_abc.py")
sys.path.insert(0, SCRIPTS)


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def compile_example(kind="example"):
    tmp = tempfile.mkdtemp(prefix="abc_audit_truth_")
    abc = os.path.join(tmp, "song.abc")
    report = os.path.join(tmp, "song.report.json")
    validation = os.path.join(tmp, "song.validation.abc")
    p = run([COMPILE,
             "--skeleton", os.path.join(ASSETS, f"{kind}_blueprint_skeleton.json"),
             "--fill", os.path.join(ASSETS, f"{kind}_fill.json"),
             "--intake", os.path.join(ASSETS, f"{kind}_intake.json"),
             "-o", abc, "--report", report,
             "--validation-out", validation, "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    return tmp, abc, report, validation


def compact_for(tmp, abc, report, validation):
    out = os.path.join(tmp, "report.json")
    p = run([VALIDATE, abc, "--report", report, "--validation", validation,
             "--abc2midi", "none", "--compact-out", out, "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    with open(out, encoding="utf-8") as f:
        return json.load(f)


def audit_json(abc, maqam="kurd"):
    p = run([AUDIT, abc, "--maqam", maqam, "--json"])
    assert p.returncode == 0, p.stdout + p.stderr
    return json.loads(p.stdout)[0]


def test_bundled_example_counts_notes_without_chord_symbols():
    data = audit_json(os.path.join(ASSETS, "example_song.abc"))
    assert data["vocal_notes"] == 115
    assert data["bars"] == 30 and data["file_bars"] == 31
    assert data["instr_bar_share"] == 20.0
    assert data["ins_under_vocal"] == 0.5
    assert data["full_bar_rest_count"] == 6
    assert data["full_bar_rest_answered"] == 6
    assert data["full_bar_answer_ratio"] == 1.0
    assert data["chorus_lift"] == 5.0


def test_audit_rest_metrics_match_compact_report_on_bundled_example():
    tmp, abc, report, validation = compile_example("example")
    compact = compact_for(tmp, abc, report, validation)
    data = audit_json(abc)
    assert data["vocal_notes"] == 115
    for key in ("full_bar_rest_count", "full_bar_rest_answered",
                "full_bar_answer_ratio", "in_bar_gap_count",
                "in_bar_gap_answered", "in_bar_gap_answer_ratio"):
        assert data[key] == compact[key], key
    assert data["chorus_lift"] == compact["behavior"]["chorus_lift"]
    assert data["ins_under_vocal"] == compact["behavior"][
        "instrument_under_vocal_share"]
    # The stop bar is written once, not counted as a full-bar rest.
    assert data["bars"] == compact["bars"]
    assert data["file_bars"] == compact["file_bars"]


def test_craft_example_counts_116_vocal_notes_with_chords_on_rests():
    tmp, abc, report, validation = compile_example("example_craft")
    compact = compact_for(tmp, abc, report, validation)
    data = audit_json(abc)
    assert data["vocal_notes"] == 116
    assert data["instr_bar_share"] > 0
    assert data["full_bar_rest_count"] == compact["full_bar_rest_count"]
    assert data["full_bar_rest_answered"] == compact["full_bar_rest_answered"]
    assert data["full_bar_answer_ratio"] == compact["full_bar_answer_ratio"]


def test_chord_symbol_does_not_change_vocal_pitch_counts_or_flip_hard_row():
    score = ("X:1\nT:\nM:2/4\nL:1/16\nQ:1/4=100\n"
             "V: Vocal\nV: Ins\nK:Dm\n"
             "V: Vocal\n\"E\"_E4D4|\"E\"D4D4|D4D4|D4D4|D4D4|\n"
             "V: Ins\nz8|z8|z8|z8|z8|\n")
    plain = re.sub(r'"[^"]*"', "", score)
    with tempfile.TemporaryDirectory() as tmp:
        chorded = os.path.join(tmp, "chorded.abc")
        bare = os.path.join(tmp, "bare.abc")
        for path, text in ((chorded, score), (bare, plain)):
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        p = run([AUDIT, chorded, "--maqam", "kurd"])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "PASS" in p.stdout
        drawn = audit_json(chorded)
        clean = audit_json(bare)
        assert drawn["vocal_notes"] == clean["vocal_notes"] == 10
        assert drawn["in_maqam"] == clean["in_maqam"] == 100.0
        assert drawn["flat2_pct"] == clean["flat2_pct"] == 10.0
        assert drawn["natural2_pct"] == clean["natural2_pct"] == 0.0


def test_d_only_vocal_still_fails_flat_2_requirement():
    score = ("X:1\nT:\nM:2/4\nL:1/16\nQ:1/4=100\n"
             "V: Vocal\nV: Ins\nK:Dm\n"
             "V: Vocal\nD4D4|D4D4|\n"
             "V: Ins\nz8|z8|\n")
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "donly.abc")
        with open(path, "w", encoding="utf-8") as f:
            f.write(score)
        p = run([AUDIT, path, "--maqam", "kurd"])
        assert p.returncode == 1
        assert "vocal stays in kurd" in p.stdout
        data = audit_json(path)
        assert data["flat2_pct"] == 0.0 and data["natural2_pct"] == 0.0


def test_unknown_maqam_is_a_named_error_and_known_maqams_run():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "song.abc")
        with open(path, "w", encoding="utf-8") as f:
            f.write("X:1\nM:4/4\nL:1/4\nQ:1/4=100\nK:Dm\n"
                    "V:Vocal\nD4 _E4 D4 D4 | D4 D4 _E4 D4 |\n"
                    "V:Ins\nD4 D4 D4 D4 | D4 D4 D4 D4 |\n")
        p = run([AUDIT, path, "--maqam", "not-a-maqam"])
        assert p.returncode == 2
        assert "unknown maqam" in p.stderr
        assert "kurd" in p.stderr and "hijaz" in p.stderr
        for maqam in ("kurd", "bayati", "nahawand", "hijaz", "rast",
                      "ajam", "saba", "huzam"):
            p = run([AUDIT, path, "--maqam", maqam, "--json"])
            assert p.returncode == 0, (maqam, p.stderr)
            data = json.loads(p.stdout)[0]
            assert data["_maqam"] == maqam
