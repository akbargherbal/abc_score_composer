#!/usr/bin/env python3
"""0.3.6 W2a: a missing abc2midi is soft; a present one that complains is hard."""

from __future__ import annotations

import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
GOOD = os.path.join(BASE, "tests", "fixtures", "craft_good")
INSPECT = os.path.join(SCRIPTS, "validate_and_inspect.py")


def run(*extra):
    return subprocess.run(
        [sys.executable, INSPECT, os.path.join(GOOD, "song.abc"),
         "--report", os.path.join(GOOD, "song.report.json"),
         "--strict", *extra],
        capture_output=True, text=True, cwd=BASE)


def test_without_the_binary_a_clean_score_passes_and_says_not_checked():
    p = run("--abc2midi", "none", "--json")
    assert p.returncode == 0, p.stdout + p.stderr
    data = json.loads(p.stdout)
    assert data["abc2midi"] == {"available": False}
    assert not any(str(e).startswith("[abc2midi]")
                   for e in data.get("errors") or [])


def test_the_card_prints_the_not_checked_line():
    p = run("--abc2midi", "none")
    assert p.returncode == 0, p.stdout + p.stderr
    assert "NOTATION not checked (abc2midi missing)" in p.stdout
    assert "abc2midi not checked" in p.stdout


def test_no_development_vm_path_is_hardcoded():
    source = open(INSPECT, encoding="utf-8").read()
    assert "/tmp/opencode/abcmidi" not in source


def test_a_present_binary_that_reports_an_error_is_still_hard(tmp_path):
    fake = tmp_path / "abc2midi"
    fake.write_text("#!/bin/sh\necho 'Error: bar 3 has the wrong length'\n",
                    encoding="utf-8")
    fake.chmod(0o755)
    p = run("--abc2midi", str(fake))
    assert p.returncode == 1, p.stdout + p.stderr
    assert "[abc2midi] Error: bar 3 has the wrong length" in p.stdout
