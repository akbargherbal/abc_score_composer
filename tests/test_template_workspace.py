#!/usr/bin/env python3
"""0.3.1 W4: the template workspace opens with song as the default agent."""

from __future__ import annotations

import json
import os
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
    VERSION = f.read().strip()
ZIP = os.path.join(BASE, "docs", "templates",
                   f"abc-song-template-{VERSION}.zip")
ROOT = "song-workspace/"
AGENTS = ("song.md", "interpreter.md", "composer.md", "judge.md")


def read(name: str) -> bytes:
    with zipfile.ZipFile(ZIP) as z:
        return z.read(ROOT + name)


def test_opencode_json_sets_song_as_default():
    data = json.loads(read("opencode.json").decode("utf-8"))
    assert data["default_agent"] == "song"


def test_the_four_agents_match_the_source():
    for name in AGENTS:
        with open(os.path.join(BASE, "agents", name), "rb") as f:
            assert read(".opencode/agents/" + name) == f.read(), name


def test_the_skill_is_installed_in_the_template():
    assert read(".opencode/skills/abc-score-writer/SKILL.md")
    assert read(".opencode/skills/abc-score-writer/scripts/paper.py")
    assert read(".opencode/skills/abc-score-writer/scripts/song_state.py")


def test_songs_folder_and_quickstart_exist():
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
    assert ROOT + "songs/.gitkeep" in names
    text = read("README.md").decode("utf-8").lower()
    assert "paste" in text
    assert "out.zip" in text


def test_agents_md_is_the_usage_block():
    text = read("AGENTS.md").decode("utf-8")
    assert "abc-score-writer:begin" in text
    assert "This is a song workspace" in text
    assert ".opencode/skills/abc-score-writer/SKILL.md" in text


def test_template_has_no_song_command():
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
    assert ROOT + ".opencode/commands/song.md" not in names
