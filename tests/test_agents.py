#!/usr/bin/env python3
"""0.3.1 W1: the four OpenCode agents have real metadata and sane permissions."""

from __future__ import annotations

import os

from support.agent_meta import load, rules, validate

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = os.path.join(BASE, "agents")
FILES = ("song.md", "interpreter.md", "composer.md", "judge.md")


def agent(name: str):
    return load(os.path.join(AGENTS, name))


def test_all_four_files_parse_and_validate():
    for name in FILES:
        meta, body = agent(name)
        assert body.strip(), name
        assert not validate(meta), (name, validate(meta))


def test_modes_are_right():
    assert agent("song.md")[0]["mode"] == "primary"
    assert agent("interpreter.md")[0]["mode"] == "subagent"
    assert agent("composer.md")[0]["mode"] == "subagent"
    assert agent("judge.md")[0]["mode"] == "subagent"


def test_descriptions_exist_and_differ():
    descriptions = [agent(name)[0]["description"] for name in FILES]
    assert all(description.strip() for description in descriptions)
    assert len(set(descriptions)) == 4


def test_song_may_launch_only_the_two_children():
    meta, _ = agent("song.md")
    got = rules(meta)
    assert ("subagent", "*", "deny") in got
    assert ("subagent", "interpreter", "allow") in got
    assert ("subagent", "composer", "allow") in got
    assert ("subagent", "judge", "allow") in got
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


def test_judge_is_read_only_and_writes_only_judge_page():
    meta, body = agent("judge.md")
    got = rules(meta)
    assert ("subagent", "*", "deny") in got
    assert ("edit", "*", "deny") in got
    assert ("edit", "**/judge.md", "allow") in got
    edits = [rule for rule in got
             if rule[0] == "edit" and rule[2] == "allow"]
    assert edits == [("edit", "**/judge.md", "allow")]
    assert ("shell", "*", "deny") in got
    shells = [rule for rule in got
              if rule[0] == "shell" and rule[2] == "allow"]
    assert shells == [("shell", "python3 **/scripts/audit_score.py *", "allow")]
    assert ("skill", "abc-score-writer", "allow") in got
    low = body.lower()
    for phrase in ("read-only", "judge.md", "never edit", "no overall score",
                   "must fix", "16_work/craft_decisions.json"):
        assert phrase in low, phrase


def test_steps_leave_room_for_a_song():
    song = agent("song.md")[0]
    interpreter = agent("interpreter.md")[0]
    composer = agent("composer.md")[0]
    assert song.get("steps", 0) >= 50
    assert composer.get("steps", 0) >= 200
    assert interpreter.get("steps", 0) <= 50
