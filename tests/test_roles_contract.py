#!/usr/bin/env python3
"""0.3.1: the three role files say the same order as the skill."""

from __future__ import annotations

import os
import re
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
    VERSION = f.read().strip()
ZIP = os.path.join(ROOT, "docs", "templates",
                   f"abc-song-template-{VERSION}.zip")
ROOT_DIR = "song-workspace/"
COMPOSER = os.path.join(ROOT, "agents", "composer.md")
INTERPRETER = os.path.join(ROOT, "agents", "interpreter.md")
SONG = os.path.join(ROOT, "agents", "song.md")
ORDER = ["**Brief.**", "**Shape.**", "**Form plan.**", "**Words.**",
         "**Write.**", "**Inspect and revise.**",
         "**Read-back and record, then deliver.**"]


def read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def test_template_zip_exists():
    assert os.path.isfile(ZIP), ZIP
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
    assert ROOT_DIR + ".opencode/agents/song.md" in names, names
    assert ROOT_DIR + ".opencode/agents/composer.md" in names, names
    assert ROOT_DIR + ".opencode/agents/interpreter.md" in names, names


def test_composer_keeps_the_seven_step_order():
    text = read(COMPOSER)
    positions = []
    for word in ORDER:
        at = text.find(word)
        assert at >= 0, word
        positions.append(at)
    assert positions == sorted(positions), positions


def test_composer_has_no_old_loop():
    text = read(COMPOSER).lower()
    assert "intake -> fill -> compile" not in text
    assert "intake->fill->compile" not in text


def test_interpreter_names_the_four_failures_and_two_tests():
    text = read(INTERPRETER)
    for word in ("Mirror", "Novelist", "Diplomat", "Poet"):
        assert word in text, word
    assert "Substitution Test" in text
    assert "And Therefore?" in text


def test_interpreter_mentions_only_the_scan_and_the_budget_card():
    text = read(INTERPRETER)
    scripts = set(re.findall(r"[a-z_]+\.py", text))
    assert scripts == {"save_lyrics.py", "intake_lyrics.py", "song_budget.py"}, scripts
    for name in ("paper.py", "compile_abc", "package_out"):
        assert name not in text, name


def test_interpreter_records_a_widened_range_as_an_assumption():
    text = read(INTERPRETER).lower()
    for phrase in ("widen", "old range", "new range", "assumptions"):
        assert phrase in text, phrase


def test_composer_uses_the_one_box_and_consumes_the_line_plan():
    text = read(COMPOSER).lower()
    for phrase in ("line_bars", "author_fill.py", "line_plan",
                   "never raise the tempo or cut a line's bars", "mirror"):
        assert phrase in text, phrase


def test_song_body_is_the_run_not_the_music():
    text = read(SONG).lower()
    assert "interpreter" in text
    assert "composer" in text
    assert "status.json" in text
    assert "run.md" in text
    assert "do not compose" in text
