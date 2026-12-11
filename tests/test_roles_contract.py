#!/usr/bin/env python3
"""0.3.0 W6: the two agent roles say the same order as the skill."""

from __future__ import annotations

import os
import re
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP = os.path.join(ROOT, "docs", "templates",
                   "abc-debug-template-0.3.0.zip")
ROOT_DIR = "abc-debug-template-0.3.0/"
COMPOSER = ROOT_DIR + ".opencode/agents/composer.md"
INTERPRETER = ROOT_DIR + ".opencode/agents/interpreter.md"
ORDER = ["Brief", "Shape", "Form plan", "Words", "Write", "Inspect",
         "Read-back"]


def read(name: str) -> str:
    with zipfile.ZipFile(ZIP) as z:
        return z.read(name).decode("utf-8")


def test_template_zip_exists():
    assert os.path.isfile(ZIP), ZIP
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
    assert COMPOSER in names, names
    assert INTERPRETER in names, names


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


def test_interpreter_mentions_no_script():
    text = read(INTERPRETER)
    assert ".py" not in text, "script name in interpreter role"
    assert not re.search(r"\bpython3?\b", text), "python in interpreter role"
    for name in ("paper.py", "intake", "compile_abc", "package_out"):
        assert name not in text, name


def test_roles_page_is_in_the_template():
    with zipfile.ZipFile(ZIP) as z:
        assert ROOT_DIR + "docs/ROLES.md" in z.namelist()
