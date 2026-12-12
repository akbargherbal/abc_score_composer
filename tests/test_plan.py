#!/usr/bin/env python3
"""0.3.5 W6: plan.json is committed before the fill and checked against it."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
sys.path.insert(0, os.path.join(BASE, "tests"))
from test_form_plan import reviewed_shape, song_with_shape  # noqa: E402

PAPER = os.path.join(SCRIPTS, "paper.py")


def run(args, check=False):
    p = subprocess.run([sys.executable] + args, capture_output=True,
                       text=True, cwd=BASE)
    if check and p.returncode != 0:
        raise AssertionError(f"{args}\n{p.stdout}\n{p.stderr}")
    return p


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def song(tmp, tempo=112, ceiling=265):
    song_with_shape(tmp, tempo, ceiling, reviewed_shape(40))
    run([PAPER, "form-plan", tmp, "--apply"], check=True)
    return tmp


def fill_plan(tmp):
    path = os.path.join(tmp, "plan.json")
    plan = load(path)
    for sec in plan["sections"]:
        sec["mean_pitch"] = 66
    for line in plan["lines"]:
        line["cadence"] = "open"
        line["end_degree"] = "5"
    plan["hook"] = {"bars": [1, 2, 3, 4],
                    "statements": [{"bar": 1, "change": "none"}]}
    plan["climax"] = {"bar": 60, "prepared_by": "verse_2"}
    write(path, plan)
    return plan


def test_plan_writes_every_section_and_line():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        p = run([PAPER, "plan", tmp])
        assert p.returncode == 0, p.stderr
        plan = load(os.path.join(tmp, "plan.json"))
        shape = load(os.path.join(tmp, "shape.json"))
        scan = load(os.path.join(tmp, "lyrics_scan.json"))
        assert plan["schema"] == "plan/1"
        assert [s["id"] for s in plan["sections"]] == [
            s["id"] for s in shape["sections"]]
        assert all(s["mean_pitch"] is None for s in plan["sections"])
        assert [line["id"] for line in plan["lines"]] == [
            row["id"] for row in scan["lines"]]
        assert all(line["cadence"] == "" for line in plan["lines"])
        assert "fill every mean_pitch" in p.stdout


def test_an_empty_template_fails_with_the_missing_fields():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        run([PAPER, "plan", tmp], check=True)
        p = run([PAPER, "check", tmp, "--require-plan"])
        assert p.returncode == 1
        assert "mean_pitch is empty" in p.stderr
        assert "cadence is empty" in p.stderr
        assert "hook.bars is empty" in p.stderr
        assert "climax bar None" in p.stderr


def test_a_filled_plan_passes_the_schema_check():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        run([PAPER, "plan", tmp], check=True)
        fill_plan(tmp)
        p = run([PAPER, "check", tmp, "--require-plan"])
        assert p.returncode == 0, p.stderr
        assert "[check] plan ok" in p.stdout


def test_require_plan_refuses_a_missing_file():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        p = run([PAPER, "check", tmp, "--require-plan"])
        assert p.returncode == 1
        assert "plan.json is required but missing" in p.stderr
        p = run([PAPER, "check", tmp])
        assert p.returncode == 0, p.stderr
        assert "plan ok" not in p.stdout


def test_a_bad_line_id_and_a_bar_outside_the_song_fail():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        run([PAPER, "plan", tmp], check=True)
        plan = fill_plan(tmp)
        plan["lines"][0]["id"] = "verse_9.L1"
        plan["hook"]["bars"] = [121]
        write(os.path.join(tmp, "plan.json"), plan)
        p = run([PAPER, "check", tmp, "--require-plan"])
        assert p.returncode == 1
        assert "is not in lyrics_scan.json" in p.stderr
        assert "outside 1..120" in p.stderr


def test_plan_does_not_overwrite_a_filled_file_without_force():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        run([PAPER, "plan", tmp], check=True)
        fill_plan(tmp)
        p = run([PAPER, "plan", tmp])
        assert p.returncode == 1
        assert "exists; edit it or use --force" in p.stderr
        assert load(os.path.join(tmp, "plan.json"))["sections"][0][
            "mean_pitch"] == 66
