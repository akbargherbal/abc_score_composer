#!/usr/bin/env python3
"""0.3.6 W5: the authoring page matches the values the code accepts."""

from __future__ import annotations

import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))

from paper import DEGREE_RE, SECOND_VOICES  # noqa: E402

PAGE = os.path.join(BASE, "references", "inputs.md")


def text():
    with open(PAGE, encoding="utf-8") as f:
        return f.read()


def test_second_voice_values_match_the_code():
    page = text()
    for value in SECOND_VOICES:
        assert f"`{value}`" in page, value
    row = [line for line in page.splitlines() if "second_voice" in line][0]
    for value in row.replace("`", "").split("|")[2].split(","):
        assert value.strip() in SECOND_VOICES, value


def test_degree_examples_are_valid():
    page = text()
    examples = re.findall(r"`(b?[1-7][+\-]*)`", page)
    assert examples, "the page needs degree examples"
    for degree in examples:
        assert DEGREE_RE.match(degree), degree


def test_command_names_are_distinguished():
    page = text()
    assert "--check-fill" in page
    assert "--check`" in page or "--check " in page


def test_fill_envelope_and_rest_bar_are_documented():
    page = text()
    for token in ('"motifs"', '"fill"', 'r:<beats>', 'syl: ""'):
        assert token in page, token


def test_craft_cards_section_is_advisory_only():
    page = " ".join(text().split())
    assert "## 6. Behavior observations and craft cards" in page
    for token in ("assets/craft_cards.json", "craft_cards.py show",
                  "observation-only", "there is no answer record"):
        assert token in page, token
    assert "craft_cards.py init" not in page


def test_no_stale_behavior_default_numbers_in_inputs():
    page = text()
    for stale in ('"melisma": 1.4', '"ins_under_vocal": 0.5',
                  "call_response >= 0.5", "melisma >= 1.4"):
        assert stale not in page, stale
