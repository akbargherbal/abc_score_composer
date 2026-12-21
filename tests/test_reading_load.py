#!/usr/bin/env python3
"""0.3.11 W6: the default working sheet is short and self-contained."""

from __future__ import annotations

import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(BASE, "SKILL.md")


def read_skill() -> str:
    with open(SKILL, encoding="utf-8") as f:
        return f.read()


def test_skill_is_at_most_12000_chars():
    text = read_skill()
    assert len(text) <= 12_000
    # Recorded default bytes for this release; the hard cap above is the test.
    # 0.3.16 W2 adds the step-local contract keys; hard cap stays 12,000 chars.
    assert len(text.encode("utf-8")) < 10_500


def test_no_reference_is_mandatory_before_the_first_note():
    text = read_skill()
    before_worked = text.split("## Worked half-line", 1)[0]
    low = text.lower()
    for phrase in ("must read", "mandatory read", "read `references/",
                   "read references/", "read all references"):
        assert phrase not in low, phrase
    # The default loop names no schema reference as a required read.
    loop = before_worked.split("## Default loop", 1)[-1]
    assert "read `references/" not in loop.lower()
    assert "melody.json" in loop
    assert "author_fill.py" in loop
    assert "arrange.py" in loop
    assert "write_ins.py" in loop
    assert "validate_and_inspect.py" in loop


def test_default_loop_has_one_sheet_and_links_after_use():
    text = read_skill()
    assert "## Default loop" in text
    assert "references/gates.md" in text
    assert text.count("references/gates.md") == 1
    # The sheet names references as links, not as mandatory reading blocks.
    for match in re.finditer(r"`(references/[^`]+)`", text):
        assert os.path.exists(os.path.join(BASE, match.group(1))), match.group(1)
