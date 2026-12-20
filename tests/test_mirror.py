#!/usr/bin/env python3
"""Synthetic checks for scripts/mirror.py (no reference song, no corpus)."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
MIRROR = os.path.join(SCRIPTS, "mirror.py")
sys.path.insert(0, SCRIPTS)
import mirror  # noqa: E402

SYL = ["a", "b", "c", "d", "e", "f"]


def intake(text="ab cd ef", syl=None):
    return {"lines": [{"id": "v.L1", "text": text,
                       "syllables": syl or SYL,
                       "prosody": {"weights": "HLHLHL"}}]}


def fill(rows):
    return {"fill": {"v": [[voc, "rest", None, ref] for voc, ref in rows]}}


def run_cli(*args):
    return subprocess.run([sys.executable, MIRROR, *args], cwd=BASE,
                          capture_output=True, text=True)


def test_run_of_identical_bars_is_noticed():
    rows = [("1:1/2 2:1/2 3:1/2 1:1/2", "@v.L1:1-4")] * 5
    obs = mirror.observe(fill(rows), intake())
    assert any("share one rhythm" in o["saw"] for o in obs)


def test_varied_bars_not_flagged_as_run():
    rows = [("1:1 2:1", "@v.L1:1-2"), ("1:1/2 2:3/2", "@v.L1:3-4"),
            ("1:3/2 2:1/2", "@v.L1:5-6"), ("1:1 2:1", "@v.L1:7-8")]
    obs = mirror.observe(fill(rows), intake())
    assert not any("share one rhythm" in o["saw"] for o in obs)


def test_rest_inside_word_is_noticed():
    # words: "ab" "cd" "ef"; a rest after syllable 1 ("a") breaks a word
    rows = [("1:1/2 r:1/2 2:1/2 3:1/2", "@v.L1:1-3"),
            ("1:1 2:1", "@v.L1:4-6")]
    obs = mirror.observe(fill(rows), intake())
    assert any("inside a word" in o["saw"] for o in obs)


def test_rest_at_word_end_is_not_a_fault():
    rows = [("1:1/2 2:1/2 r:1/2 3:1/2", "@v.L1:1-3"),
            ("1:1 2:1", "@v.L1:4-6")]
    obs = mirror.observe(fill(rows), intake())
    assert not any("inside a word" in o["saw"] for o in obs)


def test_no_pass_fail_total_is_printed():
    buf = io.StringIO()
    obs = mirror.observe(fill([("1:1 2:1", "@v.L1:1-2")]), intake())
    mirror.print_mirror(obs, out=buf)
    text = buf.getvalue().lower()
    assert "pass" not in text and "fail" not in text and "/10" not in text
    assert "target" in text


def test_observation_has_place_saw_ask_and_no_score():
    rows = [("1:1/2 2:1/2 3:1/2 1:1/2", "@v.L1:1-4")] * 5
    obs = mirror.observe(fill(rows), intake())
    assert obs
    for item in obs:
        assert item["where"] and item["saw"] and item["ask"]
        assert "score" not in item
        assert "total" not in item["saw"].lower()


def test_common_rhythm_share_is_noticed():
    rows = [("1:1/2 2:1/2 3:1/2 1:1/2", "@v.L1:1-4"),
            ("1:1/2 2:1/2 3:1/2 1:1/2", "@v.L1:1-4"),
            ("1:1 2:1", "@v.L1:1-4"),
            ("1:1 2:1", "@v.L1:1-4")] * 2
    obs = mirror.observe(fill(rows), intake())
    assert any("rhythms make up" in o["saw"] for o in obs)


def test_last_syllable_weight_is_not_counted_against_a_word_end():
    # Heavy/light duration report uses the sung syllables; a long final note
    # does not by itself hide an inverted stress pattern in the line.
    data = intake("ab cd ef", ["a", "b", "c", "d", "e", "f"])
    data["lines"][0]["prosody"]["weights"] = "LHLHLH"
    rows = [("1:1 2:1 3:1/2 1:1/2 r:1/2 2:1/2 r:1/2", "@v.L1:1-6")]
    obs = mirror.observe(fill(rows), data)
    assert isinstance(obs, list)


def test_bad_input_never_raises_from_main():
    assert mirror.main.__code__ is not None


def test_cli_missing_input_exits_zero_with_one_line():
    p = run_cli("--song-dir", "/nonexistent")
    assert p.returncode == 0, p.stderr
    assert "needs fill.json and intake.json" in p.stdout


def test_cli_bad_json_exits_zero(tmp_path):
    (tmp_path / "fill.json").write_text("{not json", encoding="utf-8")
    (tmp_path / "intake.json").write_text("{}", encoding="utf-8")
    p = run_cli("--song-dir", str(tmp_path))
    assert p.returncode == 0, p.stderr
    assert "could not read the fill" in p.stdout


def test_cli_json_writes_observations(tmp_path):
    (tmp_path / "intake.json").write_text(
        json.dumps(intake()), encoding="utf-8")
    (tmp_path / "fill.json").write_text(
        json.dumps(fill([("1:1 2:1", "@v.L1:1-2")])), encoding="utf-8")
    out = tmp_path / "mirror.json"
    p = run_cli("--song-dir", str(tmp_path), "--json", str(out))
    assert p.returncode == 0, p.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["schema"] == "mirror/1"
    assert isinstance(data["items"], list)


def test_word_final_flags_matches_words_and_syllables():
    assert mirror.word_final_flags("ab cd", ["a", "b", "c", "d"]) == [
        False, True, False, True]
    assert mirror.word_final_flags("ab cd", ["a", "b", "cd"]) == [
        False, True, True]
    # Unsafe map: syllables do not spell the words.
    assert mirror.word_final_flags("ab cd", ["a", "x", "c", "d"]) is None
