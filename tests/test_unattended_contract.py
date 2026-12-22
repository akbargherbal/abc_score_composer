#!/usr/bin/env python3
"""The unattended contract is bounded and self-stopping."""

from __future__ import annotations

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def text(rel: str) -> str:
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def test_agent_steps_match_the_tight_caps():
    song = text("agents/song.md")
    composer = text("agents/composer.md")
    interpreter = text("agents/interpreter.md")
    assert "\nsteps: 60\n" in song
    assert "\nsteps: 120\n" in composer
    assert "\nsteps: 20\n" in interpreter


def test_composer_has_bounded_repair_and_hard_stop():
    card = text("agents/composer.md")
    low = card.lower()
    assert "at most twice" in low
    assert "return one failure line" in low
    assert "a hard pass is the stop signal" in low
    assert "never reopen a step" in low
    assert "never blocks packaging" in low


def test_song_retries_the_composer_once_with_no_question():
    card = text("agents/song.md")
    low = card.lower()
    assert "retry the composer once" in low
    assert "never retry the composer a second time" in low
    assert "never ask a question" in low
    assert "report-only rows never reopen a step" in low


def flat(rel: str) -> str:
    return " ".join(text(rel).lower().split())


def test_runtime_docs_do_not_reopen_report_rows():
    for rel in ("SKILL.md", "agents/composer.md", "agents/song.md",
                "references/gates.md"):
        low = flat(rel)
        assert "reopen the owning step" not in low, rel
    skill = flat("SKILL.md")
    assert "never reopen a step" in skill
    assert "at most twice" in skill
    gates = flat("references/gates.md")
    assert "at most five errors" in gates
    assert "next: package" in gates
    assert "never reopen a step" in gates


def test_stage_cards_name_the_stop_and_cap():
    from subprocess import run
    import sys
    script = os.path.join(ROOT, "scripts", "step_card.py")
    validate = run([sys.executable, script, "validate"],
                   capture_output=True, text=True, check=True).stdout
    assert "at most twice" in validate
    assert "never reopen a step" in validate
    assert "next: package" in validate
    assert "references/" not in validate
    package = run([sys.executable, script, "package"],
                  capture_output=True, text=True, check=True).stdout
    assert "song_state.py done" in package
