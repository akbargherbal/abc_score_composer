#!/usr/bin/env python3
"""W1: every shipped artifact comes from one source.

The byte comparison is the point.  A stub that checks a folder name would have
passed the 0.3.4 review pack, whose `paper.py` was a different file.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import pytest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
    VERSION = f.read().strip()
SKILL_ID = "abc-score-writer"
INSTALL = os.path.join(BASE, "install.sh")
sys.path.insert(0, os.path.join(BASE, "scripts"))

from build_claude_skill import build_to as build_claude  # noqa: E402


def allowlist() -> list[str]:
    p = subprocess.run([INSTALL, "--list"], cwd=BASE, capture_output=True,
                       text=True)
    assert p.returncode == 0, p.stderr
    files, section = [], None
    for line in p.stdout.splitlines():
        line = line.strip()
        if line == "[skill]":
            section = "skill"
        elif line == "[agents]":
            break
        elif line and section == "skill":
            files.append(line)
    return files


def install_temp(tmp: str) -> str:
    p = subprocess.run([INSTALL, "--project", tmp], cwd=BASE,
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return os.path.join(tmp, ".opencode", "skills", SKILL_ID)


def sha(data: bytes) -> str:
    import hashlib
    return hashlib.sha256(data).hexdigest()


@pytest.fixture(scope="module")
def bundles():
    tmp = tempfile.mkdtemp(prefix="artifact_truth_")
    opencode = install_temp(tmp)
    claude_tmp, claude_zip = build_claude(VERSION)
    try:
        with zipfile.ZipFile(claude_zip) as z:
            names = {n[len(SKILL_ID) + 1:]: z.read(n) for n in z.namelist()}
        yield {"opencode": opencode, "claude": names}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(claude_tmp, ignore_errors=True)


def test_every_runtime_file_is_the_repo_file(bundles):
    files = allowlist()
    for rel in files:
        with open(os.path.join(BASE, rel), "rb") as f:
            expected = f.read()
        with open(os.path.join(bundles["opencode"], rel), "rb") as f:
            assert f.read() == expected, rel
        if rel != "SKILL.md":
            assert bundles["claude"][rel] == expected, rel


def test_legacy_scaffold_is_not_in_either_bundle(bundles):
    for rel in ("scripts/scaffold_fill.py", "scripts/build_rhythm_vocab.py",
                "assets/example_prompt.txt",
                "assets/example_blueprint_skeleton.json"):
        assert not os.path.exists(os.path.join(bundles["opencode"], rel)), rel
        assert rel not in bundles["claude"], rel


def test_runtime_bundle_has_the_behavior_examples_it_names(bundles):
    for rel in ("assets/example_blueprint.json", "assets/example_song.abc",
                "assets/example_craft_blueprint_skeleton.json",
                "assets/example_craft_fill.json"):
        assert os.path.isfile(os.path.join(bundles["opencode"], rel)), rel
        assert rel in bundles["claude"], rel


def test_the_claude_upload_has_no_project_scaffold(bundles):
    assert "references/judge.md" not in bundles["claude"]
    assert "scripts/audit_score.py" not in bundles["claude"]
    assert "AGENTS.md" not in bundles["claude"]
    assert not any(name.startswith("scaffolding/") for name in bundles["claude"])


def test_no_guessed_mount_path_and_no_brief_guide(bundles):
    text = bundles["claude"]["SKILL.md"].decode("utf-8")
    assert "/mnt/skills/user" not in text
    assert "references/brief_guide.md" not in bundles["claude"]
    assert "scripts/paper.py" in text


def test_the_upload_has_the_repo_phases_and_scripts(bundles):
    repo = open(os.path.join(BASE, "SKILL.md"), encoding="utf-8").read()
    upload = bundles["claude"]["SKILL.md"].decode("utf-8")

    def headings(text):
        return re.findall(r"^##\s+(\d+\.\s+[^\n]+)$", text, re.M)

    def scripts(text):
        return set(re.findall(r"scripts/([A-Za-z0-9_]+\.py)", text))

    assert headings(upload) == headings(repo)
    assert scripts(upload) == scripts(repo)
    for name in scripts(upload):
        assert os.path.isfile(os.path.join(BASE, "scripts", name)), name
        assert f"scripts/{name}" in bundles["claude"], name
        assert os.path.isfile(os.path.join(bundles["opencode"],
                                           "scripts", name)), name


def test_documented_duration_keys_pass_in_the_extracted_upload(bundles):
    tmp = tempfile.mkdtemp(prefix="claude_brief_")
    try:
        scripts = os.path.join(tmp, "scripts")
        os.makedirs(scripts)
        for name, data in bundles["claude"].items():
            if name.startswith("scripts/"):
                path = os.path.join(tmp, name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as f:
                    f.write(data)
        brief = {
            "schema": "brief/1",
            "parameters": {"key": "Dm", "maqam": "kurd",
                           "meter": "4/4", "tempo": 109},
            "duration": {"min_seconds": 210, "max_seconds": 260,
                         "ceiling_seconds": 265, "natural_seconds": 240,
                         "bar_budget": 120},
            "lines": [{"id": "B1", "role": "spine", "text": "the horse"}],
            "style_decisions": [],
        }
        with open(os.path.join(tmp, "brief.json"), "w", encoding="utf-8") as f:
            json.dump(brief, f)
        p = subprocess.run([sys.executable, os.path.join(scripts, "paper.py"),
                            "check-brief", tmp, "--require-duration"],
                           capture_output=True, text=True)
        assert p.returncode == 0, p.stdout + p.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_check_reports_drift(tmp_path):
    p = subprocess.run([sys.executable,
                        os.path.join(BASE, "scripts", "build_claude_skill.py"),
                        "--check"], cwd=BASE, capture_output=True, text=True)
    assert p.returncode == 0, p.stdout + p.stderr
