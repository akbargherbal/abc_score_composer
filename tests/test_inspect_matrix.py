#!/usr/bin/env python3
"""0.3.5 W7: the contour sparkline and the self-similarity block are views."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VALIDATOR = os.path.join(BASE, "scripts", "validate_and_inspect.py")
REVIEW = os.path.join(BASE, "tests", "fixtures", "review_0_3_4")
GOOD = os.path.join(BASE, "tests", "fixtures", "craft_good")


def run(base, *extra):
    return subprocess.run(
        [sys.executable, VALIDATOR, os.path.join(base, "song.abc"),
         "--report", os.path.join(base, "song.report.json"), *extra],
        cwd=BASE, capture_output=True, text=True)


def test_contour_has_one_level_per_bar_and_section():
    p = run(REVIEW, "--contour")
    assert p.returncode == 0, p.stderr
    lines = [line for line in p.stdout.splitlines()
             if line.startswith("CONTOUR ")]
    assert lines
    verse = [line for line in lines if line.startswith("CONTOUR verse_1")][0]
    chars = verse.split()[-1]
    assert len(chars) == 32
    assert set(chars) <= {"L", "M", "H", "-"}
    assert "CONTOUR intro" in p.stdout


def test_matrix_is_a_square_block_with_same_and_different_cells():
    p = run(REVIEW, "--matrix")
    assert p.returncode == 0, p.stderr
    assert "MATRIX verse_1 (32 bars)" in p.stdout
    rows = [line.split()[-1] for line in p.stdout.splitlines()
            if line.startswith("   1  ")]
    assert rows
    assert all(len(row) in (8, 16) for row in rows)
    assert any("=" in row for row in rows)
    assert any("." in row for row in rows)


def test_the_views_do_not_change_the_result():
    plain = run(GOOD)
    viewed = run(GOOD, "--contour", "--matrix")
    assert plain.returncode == viewed.returncode == 0
    assert "NOTATION OK" in viewed.stdout
    assert "CONTOUR" in viewed.stdout
    assert "MATRIX" in viewed.stdout


def test_validation_w_arabic_tokens_still_count_a_melisma_once():
    sys.path.insert(0, os.path.join(BASE, "scripts"))
    from validate_and_inspect import parse_w_melisma
    with tempfile.TemporaryDirectory() as tmp:
        bp = {
            "meta": {"key": "Dm", "meter": "2/4", "tempo": 80},
            "sections": [{"id": "v", "kind": "verse", "bars": [{
                "voc": "(1:.5 2:.5) 3:1", "ins": "rest",
                "syl": "@v.L1:1-2",
            }]}],
        }
        intake = {"lines": [{
            "id": "v.L1", "section": "v", "role": "sadr", "bayt": 1,
            "text": "وَ لَ", "syllables": ["وَ", "لَ"],
        }]}
        bp_path = os.path.join(tmp, "bp.json")
        intake_path = os.path.join(tmp, "intake.json")
        validation = os.path.join(tmp, "validation.abc")
        with open(bp_path, "w", encoding="utf-8") as f:
            json.dump(bp, f, ensure_ascii=False)
        with open(intake_path, "w", encoding="utf-8") as f:
            json.dump(intake, f, ensure_ascii=False)
        p = subprocess.run(
            [sys.executable, os.path.join(BASE, "scripts", "compile_abc.py"),
             bp_path, "--intake", intake_path,
             "-o", os.path.join(tmp, "song.abc"),
             "--validation-out", validation],
            capture_output=True, text=True, cwd=BASE)
        assert p.returncode == 0, p.stdout + p.stderr
        counted = parse_w_melisma(validation)
        assert counted["notes"] == 3
        assert counted["syllables"] == 2
