#!/usr/bin/env python3
"""0.3.11 W3: the length trade card, scan-based fit and shorter-line trade."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
PAPER = os.path.join(SCRIPTS, "paper.py")
BUDGET = os.path.join(SCRIPTS, "song_budget.py")
INTAKE = os.path.join(SCRIPTS, "intake_lyrics.py")
REVIEW = os.path.join(BASE, "tests", "fixtures", "review_0_3_4")
LYRICS = os.path.join(REVIEW, "lyrics.txt")
SCAN = os.path.join(REVIEW, "lyrics_scan.json")


def run(args, cwd=BASE):
    return subprocess.run([sys.executable, *args], capture_output=True,
                          text=True, cwd=cwd)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def trade_fixture(tmp, kind="shorter_line", cost=1.12):
    scan = load(SCAN)
    line_bars = {row["id"]: 4 for row in scan["lines"]}
    trade = {
        "kind": kind,
        "reason": "the owner accepted the 4-bar line to fit the ceiling",
        "old": "5 bars per line",
        "new": "4 bars per line",
        "accepted_by": "assumption",
    }
    if kind == "shorter_line":
        trade["line_bars"] = line_bars
        trade["cost"] = {"beats_per_syllable": cost}
    return trade, line_bars


def song_dir(tmp, *, tempo=104, ceiling=265, trade=None, with_scan=True):
    os.makedirs(tmp, exist_ok=True)
    shutil.copy(LYRICS, os.path.join(tmp, "lyrics.txt"))
    if with_scan:
        shutil.copy(SCAN, os.path.join(tmp, "lyrics_scan.json"))
    duration = {"ceiling_seconds": ceiling, "natural_seconds": 206}
    if trade is not None:
        duration["trade"] = trade
    brief = {
        "schema": "brief/1",
        "parameters": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                       "tempo": tempo},
        "duration": duration,
        "lines": [{"id": "B1", "role": "spine", "text": "the warning"}],
        "style_decisions": [],
    }
    save(os.path.join(tmp, "brief.json"), brief)
    return tmp


def test_review_conflict_writes_budget_and_prints_one_trade_card(tmp_path):
    out = tmp_path / "budget.json"
    p = run([BUDGET, "--lyrics", LYRICS, "--scan", SCAN,
             "--tempo", "104", "--meter", "4/4", "--max-seconds", "265",
             "--tempo-min", "90", "--tempo-max", "110", "--step", "1",
             "--verbose", "--out", str(out)])
    assert p.returncode == 2, p.stdout + p.stderr
    assert out.exists()
    data = load(out)
    assert data["tempo_table"]
    assert "90   120" in p.stdout and "110   120" in p.stdout
    assert "TRADE:" in p.stdout
    assert "widen tempo" in p.stdout
    assert "slower" not in p.stdout.lower() or "slowest fitting tempo" in p.stdout
    assert "109 BPM" in p.stdout
    assert "longer ceiling" in p.stdout
    assert "shorter lines" in p.stdout
    assert "beats per syllable" in p.stdout
    assert "density waiver" not in (p.stdout + p.stderr)


def test_check_brief_fails_from_scan_without_budget_json(tmp_path):
    song_dir(str(tmp_path))
    assert not (tmp_path / "budget.json").exists()
    p = run([PAPER, "check-brief", str(tmp_path)])
    assert p.returncode == 1
    assert "does not fit 120 bars" in p.stderr
    assert "265 s" in p.stderr
    assert "TRADE" in p.stderr or "trade" in p.stderr


def test_no_owner_length_omits_bounds_and_passes(tmp_path):
    d = song_dir(str(tmp_path), tempo=109)
    brief = load(tmp_path / "brief.json")
    assert "min_seconds" not in brief["duration"]
    assert "max_seconds" not in brief["duration"]
    p = run([PAPER, "check-brief", str(tmp_path)])
    assert p.returncode == 0, p.stderr
    assert "[brief] ok" in p.stdout


def test_allow_long_records_the_matching_trade_and_compile_accepts_it(tmp_path):
    d = song_dir(str(tmp_path))
    p = run([PAPER, "check-brief", d, "--allow-long",
             "the owner asked for the longer version"])
    assert p.returncode == 0, p.stderr
    brief = load(tmp_path / "brief.json")
    trade = brief["duration"]["trade"]
    assert trade["kind"] == "longer_ceiling"
    assert trade["reason"] == "the owner asked for the longer version"
    assert trade["accepted_by"] == "owner"
    assert brief["duration"]["allow_long"] == trade["reason"]
    # A matching trade alone is enough for compile even without allow_long.
    q = run([PAPER, "check-brief", d])
    assert q.returncode == 0, q.stderr
    assert "longer_ceiling" in q.stdout


def test_longer_ceiling_trade_passes_compile(tmp_path):
    skeleton = {
        "meta": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                 "tempo": 80},
        "sections": [{"id": "verse", "kind": "verse",
                      "bars": [{} for _ in range(8)]}],
    }
    fill = {"fill": {"verse": [["1:4", "1:4"] for _ in range(8)]}}
    save(str(tmp_path / "skeleton.json"), skeleton)
    save(str(tmp_path / "fill.json"), fill)
    intake = {
        "duration": {
            "ceiling_seconds": 12,
            "trade": {
                "kind": "longer_ceiling",
                "reason": "the owner asked for a long tail",
                "old": "12 s ceiling",
                "new": "27 s",
                "accepted_by": "owner",
            },
        }
    }
    save(str(tmp_path / "intake.json"), intake)
    p = run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", str(tmp_path / "skeleton.json"),
             "--fill", str(tmp_path / "fill.json"),
             "--intake", str(tmp_path / "intake.json"),
             "-o", str(tmp_path / "song.abc")])
    assert p.returncode == 0, p.stdout + p.stderr


def test_shorter_line_trade_missing_or_wrong_bars_and_cost_fails(tmp_path):
    trade, line_bars = trade_fixture(None)
    # Missing line_bars.
    bad = dict(trade)
    bad.pop("line_bars")
    d = song_dir(str(tmp_path / "missing"), trade=bad)
    p = run([PAPER, "check-brief", d])
    assert p.returncode == 1
    assert "line_bars" in p.stderr

    # Unknown line id.
    bad = dict(trade)
    bad["line_bars"] = dict(line_bars)
    bad["line_bars"]["nope.L1"] = 4
    d = song_dir(str(tmp_path / "unknown"), trade=bad)
    p = run([PAPER, "check-brief", d])
    assert p.returncode == 1
    assert "not in the scan" in p.stderr

    # Wrong cost value (not a positive number).
    bad = dict(trade)
    bad["cost"] = {"beats_per_syllable": "tight"}
    d = song_dir(str(tmp_path / "cost"), trade=bad)
    p = run([PAPER, "check-brief", d])
    assert p.returncode == 1
    assert "beats_per_syllable" in p.stderr

    # Cost missing.
    bad = dict(trade)
    bad.pop("cost")
    d = song_dir(str(tmp_path / "nocost"), trade=bad)
    p = run([PAPER, "check-brief", d])
    assert p.returncode == 1
    assert "cost" in p.stderr


def test_matching_shorter_trade_drives_form_plan_and_default_intake(tmp_path):
    trade, line_bars = trade_fixture(None)
    d = song_dir(str(tmp_path / "form"), trade=trade)
    run([PAPER, "init", d])
    shape = {
        "schema": "shape/1", "spine": "",
        "sections": [
            {"id": "verse_1", "name": "Verse 1", "kind": "verse",
             "bars": 20, "vocal_bars": 20},
            {"id": "chorus", "name": "Chorus", "kind": "chorus",
             "bars": 10, "vocal_bars": 10},
            {"id": "verse_2", "name": "Verse 2", "kind": "verse",
             "bars": 20, "vocal_bars": 20},
            {"id": "chorus_2", "name": "Chorus 2", "kind": "chorus",
             "bars": 10, "vocal_bars": 10},
            {"id": "bridge", "name": "Bridge", "kind": "bridge",
             "bars": 10, "vocal_bars": 10},
            {"id": "outro", "name": "Outro", "kind": "outro",
             "bars": 10, "vocal_bars": 10},
        ],
        "questions": {}, "answers": [],
    }
    save(os.path.join(d, "shape.json"), shape)
    save(os.path.join(d, "read_back.json"), {
        "schema": "read_back/1",
        "answers": [{"question": q, "text": "not yet"}
                    for q in ("stop", "height", "return", "second_line", "peak")],
    })
    p = run([PAPER, "form-plan", d, "--apply"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "shorter_line trade" in p.stdout
    assert "1.12 beats per syllable" in p.stdout
    plan = load(os.path.join(d, "form_plan.json"))
    assert plan["line_bars"] == line_bars
    assert sum(s["bars"] for s in plan["sections"]) == 96
    out_shape = load(os.path.join(d, "shape.json"))
    bars = {s["id"]: (s["bars"], s["vocal_bars"])
            for s in out_shape["sections"]}
    assert bars["verse_1"] == (32, 32)
    assert bars["chorus"] == (8, 8)

    # Default intake builds its own form plan and skeleton with the trade.
    default = tmp_path / "default"
    default.mkdir()
    shutil.copy(LYRICS, default / "lyrics.txt")
    shutil.copy(SCAN, default / "lyrics_scan.json")
    shutil.copy(os.path.join(d, "brief.json"), default / "brief.json")
    p = run([INTAKE, "--in", str(default / "lyrics.txt"),
             "--brief", str(default / "brief.json"),
             "--default-form",
             "-o", str(default / "intake.json"),
             "--skeleton", str(default / "skeleton.json")])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "shorter_line trade accepted" in p.stdout
    assert "1.12 beats per syllable" in p.stdout
    built_plan = load(str(default / "form_plan.json"))
    assert built_plan["line_bars"] == line_bars
    intake = load(str(default / "intake.json"))
    assert intake["line_bars"] == line_bars
    assert intake["density"]["errors"] == []
    skel = load(str(default / "skeleton.json"))
    assert sum(len(s["bars"]) for s in skel["sections"]) == 96


def test_default_path_stops_before_fill_when_no_trade_is_recorded(tmp_path):
    d = song_dir(str(tmp_path), tempo=104, ceiling=265, trade=None)
    p = run([INTAKE, "--in", LYRICS, "--brief",
             os.path.join(d, "brief.json"), "--default-form",
             "-o", os.path.join(d, "intake.json"),
             "--skeleton", os.path.join(d, "skeleton.json")])
    assert p.returncode == 2, p.stdout + p.stderr
    assert "no trade" not in p.stderr.lower() or "trade" in p.stderr
    assert "duration.trade" in p.stderr
    assert not os.path.exists(os.path.join(d, "intake.json"))
    assert not os.path.exists(os.path.join(d, "skeleton.json"))
