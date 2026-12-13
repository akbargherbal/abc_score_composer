#!/usr/bin/env python3
"""0.3.8: install.sh scaffolds a project with a managed AGENTS.md.

The block is marked so a reinstall updates only its own text.  The usage
block is a song workspace; the dev block is a skill-debug workspace; none
writes nothing.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(BASE, "install.sh")
SKILL_ID = "abc-score-writer"
BEGIN = "<!-- abc-score-writer:begin (managed by install.sh; edits inside are replaced) -->"
END = "<!-- abc-score-writer:end -->"


def run_install(*args: str, env: dict | None = None):
    cmd = [INSTALL, *args]
    if not os.access(INSTALL, os.X_OK):
        cmd = ["bash", *cmd]
    return subprocess.run(cmd, cwd=BASE, capture_output=True, text=True,
                          env=env)


def read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def test_missing_project_gets_the_usage_block():
    with tempfile.TemporaryDirectory() as tmp:
        project = os.path.join(tmp, "nested", "song")
        p = run_install("--project", project)
        assert p.returncode == 0, p.stderr
        text = read(os.path.join(project, "AGENTS.md"))
        assert BEGIN in text and END in text
        assert "This is a song workspace" in text
        assert ".opencode/skills/abc-score-writer/SKILL.md" in text
        assert "Do not write ABC notes by hand" in text
        assert "song" in text


def test_existing_agents_md_keeps_its_own_text():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "AGENTS.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write("# My rules\n\n- keep me\n")
        p = run_install("--project", tmp)
        assert p.returncode == 0, p.stderr
        text = read(path)
        assert text.startswith("# My rules\n\n- keep me\n")
        assert text.count(BEGIN) == 1
        assert text.count(END) == 1


def test_force_run_leaves_one_block():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "AGENTS.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write("# Mine\n")
        assert run_install("--project", tmp).returncode == 0
        assert run_install("--project", tmp, "--force").returncode == 0
        text = read(path)
        assert text.count(BEGIN) == 1
        assert text.count(END) == 1
        assert "# Mine" in text


def test_dev_block_names_the_source_and_the_suite():
    with tempfile.TemporaryDirectory() as tmp:
        p = run_install("--project", tmp, "--scaffold", "dev")
        assert p.returncode == 0, p.stderr
        text = read(os.path.join(tmp, "AGENTS.md"))
        assert "This is a debug workspace" in text
        assert BASE in text
        assert "python3 -m pytest -q" in text
        assert "build output" in text
        assert "This is a song workspace" not in text


def test_none_writes_no_agents_md():
    with tempfile.TemporaryDirectory() as tmp:
        p = run_install("--project", tmp, "--scaffold", "none")
        assert p.returncode == 0, p.stderr
        assert not os.path.exists(os.path.join(tmp, "AGENTS.md"))
        assert "scaffold: none" in p.stdout


def test_claude_install_uses_the_claude_skill_path():
    with tempfile.TemporaryDirectory() as tmp:
        p = run_install("--project", tmp, "--claude")
        assert p.returncode == 0, p.stderr
        text = read(os.path.join(tmp, "AGENTS.md"))
        assert ".claude/skills/abc-score-writer/SKILL.md" in text
        assert not os.path.exists(os.path.join(tmp, ".opencode", "agents"))


def test_global_install_writes_no_project_file():
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, HOME=home)
        p = run_install("--global", env=env)
        assert p.returncode == 0, p.stderr
        assert not os.path.exists(os.path.join(home, "AGENTS.md"))
        assert not os.path.exists(
            os.path.join(home, ".config", "opencode", "AGENTS.md"))
        assert "scaffold: skipped (global install)" in p.stdout


def test_project_path_with_spaces_and_ampersand():
    with tempfile.TemporaryDirectory() as tmp:
        project = os.path.join(tmp, "song & style")
        p = run_install("--project", project)
        assert p.returncode == 0, p.stderr
        assert os.path.isfile(os.path.join(project, "AGENTS.md"))


def test_bad_scaffold_mode_is_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        p = run_install("--project", tmp, "--scaffold", "bogus")
        assert p.returncode != 0
        assert "usage, dev or none" in p.stderr
        assert not os.path.exists(os.path.join(tmp, "AGENTS.md"))


def test_command_is_off_by_default():
    with tempfile.TemporaryDirectory() as tmp:
        p = run_install("--project", tmp)
        assert p.returncode == 0, p.stderr
        assert not os.path.exists(
            os.path.join(tmp, ".opencode", "commands", "song.md"))
        assert "command: none" in p.stdout


def test_command_is_written_when_asked():
    with tempfile.TemporaryDirectory() as tmp:
        p = run_install("--project", tmp, "--command")
        assert p.returncode == 0, p.stderr
        path = os.path.join(tmp, ".opencode", "commands", "song.md")
        text = read(path)
        assert "agent: song" in text
        assert "abc-score-writer" in text
        assert "$ARGUMENTS" in text
        assert "Do not write ABC by hand" in text


def test_existing_command_is_kept_without_force():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, ".opencode", "commands", "song.md")
        os.makedirs(os.path.dirname(path))
        with open(path, "w", encoding="utf-8") as f:
            f.write("my command\n")
        p = run_install("--project", tmp, "--command")
        assert p.returncode == 0, p.stderr
        assert read(path) == "my command\n"
        assert "kept:" in p.stdout
        p = run_install("--project", tmp, "--command", "--force")
        assert p.returncode == 0, p.stderr
        assert "agent: song" in read(path)


def test_command_with_none_scaffold_is_legal():
    with tempfile.TemporaryDirectory() as tmp:
        p = run_install("--project", tmp, "--scaffold", "none", "--command")
        assert p.returncode == 0, p.stderr
        assert not os.path.exists(os.path.join(tmp, "AGENTS.md"))
        assert os.path.isfile(
            os.path.join(tmp, ".opencode", "commands", "song.md"))


def test_claude_and_command_are_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        p = run_install("--project", tmp, "--claude", "--command")
        assert p.returncode != 0
        assert "OpenCode-only" in p.stderr


def test_global_and_command_are_rejected():
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, HOME=home)
        p = run_install("--global", "--command", env=env)
        assert p.returncode != 0
        assert "needs --project" in p.stderr


def test_global_and_explicit_scaffold_are_rejected():
    for mode in ("usage", "dev"):
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, HOME=home)
            p = run_install("--global", "--scaffold", mode, env=env)
            assert p.returncode != 0, mode
            assert "needs --project" in p.stderr


def test_global_with_none_scaffold_is_allowed():
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, HOME=home)
        p = run_install("--global", "--scaffold", "none", env=env)
        assert p.returncode == 0, p.stderr
        assert not os.path.exists(os.path.join(home, "AGENTS.md"))


def test_source_checkout_is_refused_and_its_agents_md_is_unchanged():
    path = os.path.join(BASE, "AGENTS.md")
    before = read(path)
    for extra in ((), ("--scaffold", "dev"), ("--scaffold", "none"),
                  ("--command",)):
        p = run_install("--project", BASE, *extra)
        assert p.returncode != 0, extra
        assert "source checkout" in p.stderr
    assert read(path) == before
    assert not os.path.exists(
        os.path.join(BASE, ".opencode", "skills", SKILL_ID))
    assert not os.path.exists(
        os.path.join(BASE, ".opencode", "commands", "song.md"))


def test_block_replacement_keeps_text_on_both_sides():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "AGENTS.md")
        old = f"# Mine\n\n{BEGIN}\nold block\n{END}\n\n# Tail\n- keep\n"
        with open(path, "w", encoding="utf-8") as f:
            f.write(old)
        p = run_install("--project", tmp)
        assert p.returncode == 0, p.stderr
        text = read(path)
        assert text.startswith("# Mine\n\n")
        assert text.endswith("# Tail\n- keep\n")
        assert "old block" not in text
        assert "This is a song workspace" in text
        assert text.count(BEGIN) == 1


def test_scaffold_mode_matrix():
    cases = [
        ((), True, "This is a song workspace", False),
        (("--scaffold", "dev"), True, "This is a debug workspace", False),
        (("--scaffold", "none"), False, None, False),
        (("--command",), True, "This is a song workspace", True),
    ]
    for extra, has_agents, phrase, has_command in cases:
        with tempfile.TemporaryDirectory() as tmp:
            p = run_install("--project", tmp, *extra)
            assert p.returncode == 0, (extra, p.stderr)
            agents = os.path.join(tmp, "AGENTS.md")
            assert os.path.exists(agents) is has_agents, extra
            if phrase:
                assert phrase in read(agents), extra
            command = os.path.join(tmp, ".opencode", "commands", "song.md")
            assert os.path.isfile(command) is has_command, extra


def test_list_does_not_gain_a_scaffold_section():
    p = run_install("--list")
    assert p.returncode == 0, p.stderr
    assert "[scaffold]" not in p.stdout
    assert "[skill]" in p.stdout and "[agents]" in p.stdout


def test_template_build_has_the_usage_block():
    sys.path.insert(0, os.path.join(BASE, "scripts"))
    from build_release import build_template
    with tempfile.TemporaryDirectory() as tmp:
        path = build_template("test", out_dir=tmp)
        with zipfile.ZipFile(path) as z:
            text = z.read("song-workspace/AGENTS.md").decode("utf-8")
        assert BEGIN in text and END in text
        assert "This is a song workspace" in text
        assert ".opencode/skills/abc-score-writer/SKILL.md" in text
