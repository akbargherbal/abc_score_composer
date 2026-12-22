#!/usr/bin/env python3
"""The three OpenCode agents have real metadata and sane permissions."""

from __future__ import annotations

import os

from support.agent_meta import load, rules, validate

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = os.path.join(BASE, "agents")
FILES = ("song.md", "interpreter.md", "composer.md")


def agent(name: str):
    return load(os.path.join(AGENTS, name))


def test_all_three_files_parse_and_validate():
    for name in FILES:
        meta, body = agent(name)
        assert body.strip(), name
        assert not validate(meta), (name, validate(meta))


def test_modes_are_right():
    assert agent("song.md")[0]["mode"] == "primary"
    assert agent("interpreter.md")[0]["mode"] == "subagent"
    assert agent("composer.md")[0]["mode"] == "subagent"


def test_descriptions_exist_and_differ():
    descriptions = [agent(name)[0]["description"] for name in FILES]
    assert all(description.strip() for description in descriptions)
    assert len(set(descriptions)) == 3


def test_song_may_launch_only_the_two_children():
    meta, _ = agent("song.md")
    got = rules(meta)
    assert ("subagent", "*", "deny") in got
    assert ("subagent", "interpreter", "allow") in got
    assert ("subagent", "composer", "allow") in got
    assert ("subagent", "judge", "allow") not in got
    assert ("edit", ".opencode/**", "deny") in got
    assert ("shell", "python3 **/scripts/paper.py *", "allow") in got
    assert ("shell", "python3 **/scripts/song_state.py *", "allow") in got


def test_interpreter_shell_is_the_scan_and_the_budget_card_only():
    meta, _ = agent("interpreter.md")
    got = rules(meta)
    assert ("shell", "*", "deny") in got
    allowed = [rule for rule in got
               if rule[0] == "shell" and rule[2] == "allow"]
    assert set(allowed) == {
        ("shell", "python3 **/scripts/save_lyrics.py *", "allow"),
        ("shell", "python3 **/scripts/intake_lyrics.py --scan *", "allow"),
        ("shell", "python3 **/scripts/song_budget.py *", "allow"),
    }
    assert ("subagent", "*", "deny") in got
    assert ("skill", "*", "deny") in got


def test_composer_can_run_the_scripts_but_not_edit_them():
    meta, _ = agent("composer.md")
    got = rules(meta)
    assert ("shell", "*", "deny") in got
    assert ("shell", "python3 **/scripts/*", "allow") in got
    for path in ("SKILL.md", "scripts/**", "references/**", "assets/**"):
        assert ("edit", path, "deny") in got, path
    assert ("skill", "abc-score-writer", "allow") in got


def test_steps_match_the_bounded_run_caps():
    song = agent("song.md")[0]
    interpreter = agent("interpreter.md")[0]
    composer = agent("composer.md")[0]
    assert song.get("steps", 0) == 60
    assert composer.get("steps", 0) == 120
    assert interpreter.get("steps", 0) == 20
