"""0.3.17 W1: author_fill --check validates melody/2 without writing."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
AUTHOR = os.path.join(SCRIPTS, "author_fill.py")


def write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def make_song(tmp):
    song = os.path.join(tmp, "song")
    os.makedirs(song)
    write(os.path.join(song, "blueprint_skeleton.json"), {
        "meta": {"key": "Dm", "meter": "2/4", "tempo": 80},
        "sections": [{"id": "v", "kind": "verse", "bars": [
            {"ch": "Dm", "syl": "@v.L1:1-4"},
            {"ch": "Dm", "syl": "@v.L1:5-8"}]}]})
    write(os.path.join(song, "intake.json"), {"lines": [{
        "id": "v.L1", "section": "v", "text": "a b c d e f g h",
        "syllables": list("abcdefgh")}]})
    write(os.path.join(song, "melody.json"), {
        "schema": "melody/2",
        "rhythm_cells": {"c": "1/2 1/2 1/2 1/2 | 1/2 1/2 1/2 1/2"},
        "lines": {"v.L1": {"rhythm": "c", "pitches": ["1"] * 8}}})
    return song


def run(song, *extra):
    return subprocess.run([
        sys.executable, AUTHOR,
        "--skeleton", os.path.join(song, "blueprint_skeleton.json"),
        "--melody", os.path.join(song, "melody.json"),
        "--intake", os.path.join(song, "intake.json"), *extra],
        capture_output=True, text=True, cwd=BASE)


def test_check_reports_counts_and_writes_nothing():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp)
        out = os.path.join(song, "fill.json")
        p = run(song, "--check")
        assert p.returncode == 0, p.stdout + p.stderr
        assert "v.L1: 8 syllable(s), 2 bar(s)" in p.stdout
        assert "v bar 1: groups 4 / 4; beats 2 / 2" in p.stdout
        assert "no file written" in p.stdout
        assert not os.path.exists(out)


def test_check_fails_named_bar_sum_and_writes_nothing():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp)
        write(os.path.join(song, "melody.json"), {
            "schema": "melody/2",
            "rhythm_cells": {"c": "1/2 1/2 1/2 1 | 1/2 1/2 1/2 1/2"},
            "lines": {"v.L1": {"rhythm": "c", "pitches": ["1"] * 8}}})
        out = os.path.join(song, "fill.json")
        p = run(song, "--check")
        assert p.returncode == 2
        assert "v bar 1" in p.stderr and "sums to 5/2 beats" in p.stderr
        assert not os.path.exists(out)


def test_check_without_melody_is_refused():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp)
        p = subprocess.run([
            sys.executable, AUTHOR,
            "--skeleton", os.path.join(song, "blueprint_skeleton.json"),
            "--intake", os.path.join(song, "intake.json"), "--check"],
            capture_output=True, text=True, cwd=BASE)
        assert p.returncode == 2
        assert "--check" in p.stderr


def test_integer_pitch_error_names_a_quoted_json_string():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp)
        write(os.path.join(song, "melody.json"), {
            "schema": "melody/2",
            "rhythm_cells": {"c": "1/2 1/2 1/2 1/2 | 1/2 1/2 1/2 1/2"},
            "lines": {"v.L1": {"rhythm": "c", "pitches": [1] * 8}}})
        p = run(song, "--check")
        assert p.returncode == 2
        assert 'quoted JSON string' in p.stderr
        assert '"1"' in p.stderr
