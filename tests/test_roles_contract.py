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
JUDGE = os.path.join(ROOT, "agents", "judge.md")
ROLES_DOC = os.path.join(ROOT, "docs", "ROLES.md")
ORDER = ["**Brief.**", "**Scan and budget.**",
         "**Arrange and build the skeleton.**", "**Write the melody.**",
         "**Fill, write the second voice and compile.**",
         "**Inspect, audit and revise.**", "**Package.**"]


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
    assert ROOT_DIR + ".opencode/agents/judge.md" in names, names
    assert ROOT_DIR + ".opencode/skills/abc-score-writer/references/judge.md" in names


def test_composer_keeps_the_default_loop_order():
    text = read(COMPOSER)
    positions = []
    for word in ORDER:
        at = text.find(word)
        assert at >= 0, word
        positions.append(at)
    assert positions == sorted(positions), positions


def test_composer_has_no_old_loop_or_shape_first_default():
    text = read(COMPOSER).lower()
    assert "intake -> fill -> compile" not in text
    assert "intake->fill->compile" not in text
    assert "build `shape.json` before a note" not in text
    assert "full review" in text
    assert "melody.json" in text
    assert "--default-form" in text


def test_interpreter_names_the_four_failures_and_two_tests():
    text = read(INTERPRETER)
    for word in ("Mirror", "Novelist", "Diplomat", "Poet"):
        assert word in text, word
    assert "Substitution Test" in text
    assert "And Therefore?" in text


def test_interpreter_names_delivery_and_full_review_modes():
    text = read(INTERPRETER)
    scripts = set(re.findall(r"[a-z_]+\.py", text))
    assert scripts == {"save_lyrics.py", "intake_lyrics.py", "song_budget.py",
                       "arrange.py"}, scripts
    for name in ("paper.py", "compile_abc", "package_out"):
        assert name not in text, name
    assert "full_review" in text
    assert "min_seconds" in text and "optional" in text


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


def test_composer_review_is_before_package_and_not_a_gate():
    text = read(COMPOSER)
    low = text.lower()
    review = text.find("16_work/revision.md")
    package = text.find("**Package.**")
    assert review >= 0 and package > review
    assert "never blocks packaging" in low
    assert "no report row is a gate" in low
    assert "required repair" not in low


def test_judge_runs_after_verify_and_before_done():
    text = read(SONG)
    low = text.lower()
    verify = low.find("song_state.py verify")
    judge = low.find("spawn the `judge`")
    done = low.find("song_state.py done")
    assert verify >= 0 and judge > verify and done > judge
    assert "judge.md" in text
    assert "judge failure never undoes delivery" in text.lower()
    assert "never pass `judge.md` to the composer" in text.lower()
    assert "judge" in read(ROLES_DOC).lower()
    assert "judge.md" in read(ROLES_DOC)


def test_composer_never_reads_the_judge_page():
    low = read(COMPOSER).lower()
    assert "never read `judge.md`" in low
    assert "passing mechanics is not acceptance" in low
    assert "judge.md" in low


def test_judge_card_is_read_only_owner_advice():
    text = read(JUDGE)
    low = text.lower()
    for phrase in ("read-only", "judge.md", "beside `out.zip`",
                   "compliance", "craft / generic tells", "ear / render",
                   "score fact", "likely ear", "needs ear",
                   "at most three listening checks", "choice or default",
                   "no overall score", "never goes back to the composer"):
        assert phrase in low, phrase
