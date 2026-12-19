#!/usr/bin/env python3
"""0.3.16 W3: one owner ceiling and no hidden margin in audit."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
AUDIT = os.path.join(SCRIPTS, "audit_score.py")


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def abc_for(seconds):
    bars, rem = divmod(int(seconds), 4)
    body = ["C C C C |" for _ in range(bars)]
    if rem:
        body.append(" ".join(["C"] * rem) + " |")
    return ("X:1\nM:4/4\nL:1/4\nQ:1/4=60\nK:C\n"
            "V:Vocal\n" + "\n".join(body) + "\nV:Ins\nZ\n")


def audit_seconds(seconds, limit=300):
    with tempfile.TemporaryDirectory() as tmp:
        abc = os.path.join(tmp, "song.abc")
        with open(abc, "w", encoding="utf-8") as f:
            f.write(abc_for(seconds))
        return run([AUDIT, abc, "--max-seconds", str(limit),
                    "--maqam", "ajam"])


def test_299_seconds_fits_a_300_second_owner_ceiling():
    p = audit_seconds(299)
    assert p.returncode == 0, p.stdout + p.stderr
    assert "299 s of 300" in p.stdout
    assert "299 s of 299" not in p.stdout


def test_300_seconds_fits_and_301_fails_named_hard_row():
    p = audit_seconds(300)
    assert p.returncode == 0, p.stdout + p.stderr
    p = audit_seconds(301)
    assert p.returncode == 1
    assert "duration <= owner limit" in p.stdout
    assert "301 s of 300" in p.stdout


def test_audit_has_no_hidden_margin_constant():
    profile = os.path.join(BASE, "assets", "benchmark_profile.json")
    import json
    data = json.load(open(profile, encoding="utf-8"))
    assert data["hard"]["duration_margin"] == 1.0
