#!/usr/bin/env python3
"""0.3.9 W4: an optional helper says it is optional, and the gates page comes
before the write step."""

from __future__ import annotations

import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))

from package_out import SLOTS  # noqa: E402

with open(os.path.join(BASE, "SKILL.md"), encoding="utf-8") as f:
    SKILL = f.read()


def folder_block() -> str:
    start = SKILL.index("Every song lives in one folder")
    end = SKILL.index("`paper.py` owns the four owner pages")
    return SKILL[start:end]


def required_block() -> str:
    block = folder_block()
    start = block.index("required:")
    end = block.index("optional in the package:")
    return block[start:end]


def test_every_required_package_slot_is_in_the_required_list():
    block = required_block()
    missing = [name for _p, name, _a, required in SLOTS
               if required and f"`{name}`" not in block]
    assert not missing, missing


def test_rhythm_menu_is_not_a_required_file():
    block = folder_block()
    assert "`rhythm_menu.json`" in block
    assert "`rhythm_menu.json`" not in required_block()
    assert "optional helpers" in block


def test_the_four_optional_helpers_say_so():
    for name in ("scaffold_fill.py", "rhythm_menu.py", "novelty_check.py",
                 "corpus_use.py"):
        idx = SKILL.index(name)
        assert idx > 0
    assert "Optional: `scaffold_fill.py" in SKILL
    assert "This step is optional; nothing in the loop" in SKILL
    assert "optional source-match receipt, never a gate" in SKILL
    assert "Optional when you reuse nothing" in SKILL


def test_the_gate_summary_sits_inside_step_five():
    start = SKILL.index("## 5. Write")
    end = SKILL.index("## 6. Inspect")
    step = SKILL[start:end]
    assert "references/gates.md" in step
    for word in ("phrasing:", "tessitura:", "variation:", "counterpoint:",
                 "climax:"):
        assert word in step, word


def test_the_gate_summary_matches_the_gate_page():
    with open(os.path.join(BASE, "references", "gates.md"),
              encoding="utf-8") as f:
        gates = f.read()
    for needle in ("every sung verse or chorus of 8+ bars stops for a full bar",
                   "the chorus lifts by 3 st",
                   "0.28 distinct bar patterns, 3 cadence types",
                   "every non-final section of 8+ sung bars",
                   "2 st above the next bar or prepared"):
        assert needle in gates, needle
    assert "0.28 distinct bar patterns, 3 cadence types" in SKILL
    assert re.search(r"2 st above the next bar or prepared", SKILL)
