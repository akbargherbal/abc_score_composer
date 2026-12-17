#!/usr/bin/env python3
"""0.3.5 W9: the archived 0.3.4 pack reproduces the reported baseline."""

from __future__ import annotations

import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
REVIEW = os.path.join(BASE, "tests", "fixtures", "review_0_3_4")


def craft_report():
    p = subprocess.run(
        [sys.executable, os.path.join(SCRIPTS, "validate_and_inspect.py"),
         os.path.join(REVIEW, "song.abc"),
         "--report", os.path.join(REVIEW, "song.report.json"),
         "--craft-out", os.path.join(REVIEW, "craft.tmp.json")],
        cwd=BASE, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    try:
        with open(os.path.join(REVIEW, "craft.tmp.json"),
                  encoding="utf-8") as f:
            return json.load(f)
    finally:
        os.remove(os.path.join(REVIEW, "craft.tmp.json"))


def rows(craft):
    return {row["test"]: row for row in craft["tests"]}


def test_the_baseline_numbers_are_reproducible():
    craft = craft_report()
    data = rows(craft)
    assert data["melisma"]["value"] == 1.08
    assert round(data["variation"]["value"], 2) == 0.65
    assert data["tessitura"]["status"] == "pass"
    assert data["climax"]["status"] == "pass"
    assert data["phrasing"]["status"] == "below"
    assert data["variation"]["status"] == "below"
    assert data["counterpoint"]["status"] == "below"


def test_the_readback_reports_the_measured_lift():
    read_back = craft_report()["read_back"]
    height = read_back["height"]
    assert height["means"]["verse_1"] == 66.2
    assert height["means"]["verse_2"] == 67.6
    assert height["chorus_lift"] == 5.1
    assert read_back["stop"]["first_full_rest"] is None
    assert read_back["second_line"]["contour_sections"] == []
    assert read_back["peak"]["bar"] == 45


def test_the_five_tests_are_two_pass_and_four_fail():
    data = rows(craft_report())
    five = ("phrasing", "tessitura", "variation", "counterpoint", "climax")
    passed = [name for name in five if data[name]["status"] == "pass"]
    failed = [name for name in five if data[name]["status"] == "below"]
    assert passed == ["tessitura", "climax"]
    assert failed == ["phrasing", "variation", "counterpoint"]
    summary = craft_report()["summary"]
    assert summary == {"pass": 3, "below": 4, "waived": 0}


def test_the_archive_matches_the_fixture():
    for name in ("song.abc", "song.report.json", "lyrics_scan.json"):
        with open(os.path.join(REVIEW, name), "rb") as f:
            fixture = f.read()
        with open(os.path.join(BASE, "docs", "archive", "review_0.3.4",
                               name), "rb") as f:
            archived = f.read()
        assert fixture == archived, name
