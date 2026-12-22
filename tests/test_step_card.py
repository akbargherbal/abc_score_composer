#!/usr/bin/env python3
"""The runtime contract cards stay small and match the stage contracts."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "step_card.py"
NAMES = ("brief", "arrange", "melody", "second_voice", "validate", "package")


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args],
                          capture_output=True, text=True, check=True)


def card(name):
    return run(name).stdout


def test_all_six_cards_print_under_the_limit():
    for name in NAMES:
        text = card(name)
        assert text.strip(), name
        assert len(text) <= 3500, (name, len(text))


def test_list_names_all_cards():
    assert run("list").stdout.split() == sorted(NAMES)


def test_each_card_has_required_contract_terms():
    checks = {
        "brief": ("brief/1", "parameters", "duration", "style_terms",
                  "assumed", "assumptions", "check-brief",
                  "REQUIRED before"),
        "arrange": ("arrangement.json", "line_bars", "answer_bars",
                    "shorter_line", "arrange.py apply", "arrange.py sections",
                    "TOP-LEVEL"),
        "melody": ("melody/2", "rhythm_cells", "r:<beats>", "melisma",
                   "author_fill.py", "quoted JSON strings"),
        "second_voice": ("ins/2", "cells", "vocal_gaps", "gap_min",
                         "write_ins.py"),
        "validate": ("compile_abc.py", "validate_and_inspect.py", "HARD",
                     "report-only", "--strict", "song.report.json"),
        "package": ("corpus_use.py init", "package_out.py", "song_state.py verify",
                    "out.zip", "sha256"),
    }
    for name, terms in checks.items():
        text = card(name)
        for term in terms:
            assert term in text, (name, term)


def test_json_examples_parse():
    for name in ("brief", "arrange", "melody", "second_voice"):
        text = card(name)
        match = re.search(r"\{\n.*?\n\}", text, re.S)
        assert match, name
        doc = json.loads(match.group(0))
        assert isinstance(doc, dict), name


def test_runtime_pages_point_at_step_cards_not_reference_reads():
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    composer = (ROOT / "agents" / "composer.md").read_text(encoding="utf-8")
    interpreter = (ROOT / "agents" / "interpreter.md").read_text(encoding="utf-8")
    assert "step_card.py" in skill
    assert "step_card.py" in composer
    assert "step_card.py brief" in interpreter
    assert "references/arrangement.md" not in composer
    assert "references/paper.md" not in interpreter


def test_default_loop_checks_the_brief_before_arranging():
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    assert "check-brief" in skill
    assert skill.index("check-brief") < skill.index("arrange.py options")
    assert "arrange.py sections" in skill
    assert "Never retype" in skill and "input.txt" in skill
