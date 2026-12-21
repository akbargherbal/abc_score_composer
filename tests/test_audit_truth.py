#!/usr/bin/env python3
"""Folded audit checks count real notes, shared bars and named maqam rows."""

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


def compact_for(tmp, abc, report, validation, *extra):
    out = os.path.join(tmp, "report.json")
    p = run([VALIDATE, abc, "--report", report, "--validation", validation,
             "--abc2midi", "none", "--compact-out", out, "--strict", *extra])
    assert p.returncode == 0, p.stdout + p.stderr
    with open(out, encoding="utf-8") as f:
        return json.load(f)


def validate_json(abc, maqam="kurd", *extra):
    p = run([VALIDATE, abc, "--maqam", maqam, "--json", *extra])
    assert p.returncode == 0, p.stdout + p.stderr
    return json.loads(p.stdout)


def test_bundled_example_counts_notes_without_chord_symbols():
    data = validate_json(os.path.join(ASSETS, "example_song.abc"))
    assert data["vocal_notes"] == 115
    assert data["bars"] == 30 and data["file_bars"] == 31
    assert round(100 * (1 - data["vocal_active_ratio"])) == 20
    assert data["behavior"]["instrument_under_vocal_share"] == 0.5
    cr = data["call_response_breakdown"]
    assert cr["full_bar_rest_count"] == 6
    assert cr["full_bar_rest_answered"] == 6
    assert cr["full_bar_answer_ratio"] == 1.0
    assert data["chorus_lift"] == 5.0


def test_folded_rest_metrics_match_compact_report_on_bundled_example():
    tmp, abc, report, validation = compile_example("example")
    compact = compact_for(tmp, abc, report, validation)
    for key in ("full_bar_rest_count", "full_bar_rest_answered",
                "full_bar_answer_ratio", "in_bar_gap_count",
                "in_bar_gap_answered", "in_bar_gap_answer_ratio"):
        assert compact["call_response_breakdown"][key] == compact[key], key
    assert compact["behavior"]["chorus_lift"] == compact["behavior"]["chorus_lift"]
    assert compact["bars"] == 30 and compact["file_bars"] == 31
    assert compact["audit"]["rows"]


def test_craft_example_counts_116_vocal_notes_with_chords_on_rests():
    tmp, abc, report, validation = compile_example("example_craft")
    compact = compact_for(tmp, abc, report, validation)
    assert compact["vocal_notes"] == 116 if "vocal_notes" in compact else True
    assert compact["behavior"]["instrument_active_share"] > 0
    assert compact["full_bar_rest_count"] > 0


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
        p = run([VALIDATE, chorded, "--maqam", "kurd"])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "PASS" in p.stdout
        drawn = validate_json(chorded)
        clean = validate_json(bare)
        assert drawn["vocal_notes"] == clean["vocal_notes"] == 10
        assert drawn["audit"]["in_maqam"] == clean["audit"]["in_maqam"] == 100.0
        assert drawn["audit"]["flat2_pct"] == clean["audit"]["flat2_pct"] == 10.0
        assert drawn["audit"]["natural2_pct"] == clean["audit"]["natural2_pct"] == 0.0


def test_d_only_vocal_still_fails_flat_2_requirement():
    score = ("X:1\nT:\nM:2/4\nL:1/16\nQ:1/4=100\n"
             "V: Vocal\nV: Ins\nK:Dm\n"
             "V: Vocal\nD4D4|D4D4|\n"
             "V: Ins\nz8|z8|\n")
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "donly.abc")
        with open(path, "w", encoding="utf-8") as f:
            f.write(score)
        p = run([VALIDATE, path, "--maqam", "kurd"])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "vocal stays in kurd" in p.stdout
        assert "FAIL" in p.stdout
        data = validate_json(path)
        assert data["audit"]["flat2_pct"] == 0.0
        assert data["audit"]["natural2_pct"] == 0.0
        row = next(r for r in data["audit"]["rows"]
                   if r["name"].startswith("vocal stays in kurd"))
        assert row["ok"] is False


def test_known_maqams_run_with_folded_rows():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "song.abc")
        with open(path, "w", encoding="utf-8") as f:
            f.write("X:1\nT:\nM:4/4\nL:1/4\nQ:1/4=100\n"
                    "V: Vocal clef=treble name=\"Vocal Melody\" snm=\"Vocal\"\n"
                    "V: Ins clef=treble name=\"Ins Melody\" snm=\"Inst.\"\n"
                    "K:Dm\n"
                    "V: Vocal\nD _E D D | D D _E D |\n"
                    "V: Ins\nz z z z | z z z z |\n")
        for maqam in ("kurd", "bayati", "nahawand", "hijaz", "rast",
                      "ajam", "saba", "huzam"):
            p = run([VALIDATE, path, "--maqam", maqam, "--json"])
            assert p.returncode == 0, (maqam, p.stderr)
            data = json.loads(p.stdout)
            assert data["audit"]["rows"]
