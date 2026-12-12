#!/usr/bin/env python3
"""0.3.1 W2: the song prompt is a one-way relay, not a conversation."""

from __future__ import annotations

import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SONG = os.path.join(BASE, "agents", "song.md")


def body():
    with open(SONG, encoding="utf-8") as f:
        text = f.read()
    return text.split("---", 2)[2]


def test_interpreter_comes_before_composer():
    text = body()
    first = text.find("Spawn the `interpreter`")
    second = text.find("Spawn the `composer`")
    assert first >= 0, "no interpreter spawn"
    assert second >= 0, "no composer spawn"
    assert first < second


def test_it_waits_instead_of_polling():
    text = body()
    assert "End your turn and wait" in text
    assert "Do not poll" in text


def test_it_never_answers_a_child_question():
    text = body()
    assert "Never answer a child's question" in text
    assert "failed" in text


def test_the_composer_never_gets_the_raw_paste():
    text = body()
    assert "Never pass `input.txt` or `style.txt` to the composer" in text
    assert "Pass only the folder path to a child" in text


def test_the_return_contract_is_a_file():
    text = body()
    assert "status.json" in text
    assert "RUN.md" in text
    assert "song_state.py done" in text
    assert "absolute" in text.lower()


def test_it_does_not_compose_or_interpret():
    text = body().lower()
    assert "you do not compose" in text
    assert "do not write the brief, the shape, the score" in text
