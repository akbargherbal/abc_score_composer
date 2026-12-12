#!/usr/bin/env python3
"""0.3.6 W3b: the scan says which tempo its seconds use, and est_bars is
tempo-free."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAN = os.path.join(BASE, "scripts", "intake_lyrics.py")

LYRICS = "[Verse 1]\nhello world this is a test line\nanother line here\n"


def run_scan(tmp, name, brief=None):
    lyrics = os.path.join(tmp, "lyrics.txt")
    with open(lyrics, "w", encoding="utf-8") as f:
        f.write(LYRICS)
    out = os.path.join(tmp, name)
    args = [sys.executable, SCAN, "--scan", lyrics, "-o", out]
    if brief is not None:
        path = os.path.join(tmp, f"{name}.brief.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"schema": "brief/1",
                       "parameters": {"key": "Dm", "maqam": "kurd",
                                      "meter": "4/4", "tempo": brief},
                       "lines": [], "style_decisions": []}, f)
        args += ["--brief", path]
    p = subprocess.run(args, capture_output=True, text=True, cwd=BASE)
    assert p.returncode == 0, p.stderr
    with open(out, encoding="utf-8") as f:
        return json.load(f)


def test_without_a_brief_the_note_says_placeholder():
    with tempfile.TemporaryDirectory() as tmp:
        scan = run_scan(tmp, "scan.json")
        params = scan["parameters"]
        assert params["tempo_placeholder"] is True
        assert "placeholder" in params["seconds_note"]


def test_with_a_brief_the_note_names_the_brief_tempo():
    with tempfile.TemporaryDirectory() as tmp:
        scan = run_scan(tmp, "scan.json", brief=104)
        params = scan["parameters"]
        assert params["tempo_placeholder"] is False
        assert "placeholder" not in params["seconds_note"]
        assert "104" in params["seconds_note"]


def test_est_bars_is_identical_at_two_tempos():
    with tempfile.TemporaryDirectory() as tmp:
        slow = run_scan(tmp, "slow.json", brief=80)
        fast = run_scan(tmp, "fast.json", brief=104)
        assert [row["est_bars"] for row in slow["lines"]] == [
            row["est_bars"] for row in fast["lines"]]
