#!/usr/bin/env python3
"""0.3.1 W4: install.sh puts the skill and the four agents in the project."""

from __future__ import annotations

import os
import subprocess
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(BASE, "install.sh")
SKILL_ID = "abc-score-writer"
AGENTS = ("song.md", "interpreter.md", "composer.md", "judge.md")


def run_install(*args, env=None):
    if os.access(INSTALL, os.X_OK):
        cmd = [INSTALL, *args]
    else:
        cmd = ["bash", INSTALL, *args]
    return subprocess.run(cmd, cwd=BASE, capture_output=True, text=True,
                          env=env)


def read_source(name: str) -> bytes:
    with open(os.path.join(BASE, "agents", name), "rb") as f:
        return f.read()


def test_project_installs_the_skill_and_four_agents():
    with tempfile.TemporaryDirectory() as tmp:
        p = run_install("--project", tmp)
        assert p.returncode == 0, p.stderr
        skill = os.path.join(tmp, ".opencode", "skills", SKILL_ID)
        assert os.path.isfile(os.path.join(skill, "SKILL.md"))
        agents = os.path.join(tmp, ".opencode", "agents")
        for name in AGENTS:
            with open(os.path.join(agents, name), "rb") as f:
                assert f.read() == read_source(name), name


def test_list_names_both_sets():
    p = run_install("--list")
    assert p.returncode == 0, p.stderr
    assert "[skill]" in p.stdout
    assert "[agents]" in p.stdout
    for name in AGENTS:
        assert name in p.stdout.splitlines()


def test_global_installs_agents_under_config():
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, HOME=home)
        p = run_install("--global", env=env)
        assert p.returncode == 0, p.stderr
        agents = os.path.join(home, ".config", "opencode", "agents")
        for name in AGENTS:
            assert os.path.isfile(os.path.join(agents, name)), name


def test_claude_is_skill_only_with_a_warning():
    with tempfile.TemporaryDirectory() as tmp:
        p = run_install("--project", tmp, "--claude")
        assert p.returncode == 0, p.stderr
        assert "OpenCode-only" in p.stdout
        assert os.path.isfile(os.path.join(
            tmp, ".claude", "skills", SKILL_ID, "SKILL.md"))
        assert not os.path.exists(os.path.join(tmp, ".opencode", "agents"))


def test_force_keeps_an_unrelated_agent_and_overwrites_ours():
    with tempfile.TemporaryDirectory() as tmp:
        agents = os.path.join(tmp, ".opencode", "agents")
        os.makedirs(agents)
        other = os.path.join(agents, "other.md")
        with open(other, "w", encoding="utf-8") as f:
            f.write("---\ndescription: other\nmode: subagent\n---\n")
        ours = os.path.join(agents, "song.md")
        with open(ours, "w", encoding="utf-8") as f:
            f.write("old")
        p = run_install("--project", tmp, "--force")
        assert p.returncode == 0, p.stderr
        assert os.path.isfile(other)
        with open(ours, "rb") as f:
            assert f.read() == read_source("song.md")
