#!/usr/bin/env python3
"""0.3.1 W4: .skill is the runtime bundle; .zip is the source archive."""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import tempfile
import zipfile

import pytest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
    VERSION = f.read().strip()
SKILL = os.path.join(BASE, "dist", f"abc-score-writer-{VERSION}.skill")
SOURCE = os.path.join(BASE, "dist", f"abc-score-writer-{VERSION}.zip")
PREFIX = f"abc-score-writer-{VERSION}/"

pytestmark = pytest.mark.skipif(
    not (os.path.isfile(SKILL) and os.path.isfile(SOURCE)),
    reason="release dist artifacts are not present in this tree")


def names(path: str) -> list[str]:
    with zipfile.ZipFile(path) as z:
        return z.namelist()


def sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def test_skill_is_the_runtime_bundle():
    prefix = PREFIX
    got = [name[len(prefix):] for name in names(SKILL)
           if name.startswith(prefix)]
    for name in (".opencode/agents/song.md",
                 ".opencode/agents/interpreter.md",
                 ".opencode/agents/composer.md",
                 ".opencode/skills/abc-score-writer/SKILL.md",
                 ".opencode/skills/abc-score-writer/scripts/paper.py",
                 ".opencode/skills/abc-score-writer/scripts/song_state.py"):
        assert name in got, name
    for gone in (".opencode/agents/judge.md",
                 ".opencode/skills/abc-score-writer/references/judge.md",
                 ".opencode/skills/abc-score-writer/scripts/audit_score.py"):
        assert gone not in got, gone
    assert not any("/tests/" in name for name in got)
    assert not any("/docs/" in name for name in got)
    assert "opencode.json" not in got
    assert "AGENTS.md" not in got
    assert not any(name.startswith(".opencode/commands/") for name in got)
    assert "README.md" not in got
    assert "CHANGELOG.md" not in got
    assert not any(name.startswith(prefix + ".git/") for name in names(SKILL))


def test_zip_is_the_source_archive():
    got = names(SOURCE)
    for name in ("README.md", "tests/test_paper.py", "docs/CONTEXT.md",
                 "agents/song.md", "agents/composer.md",
                 "install.sh", "scaffolding/agents_usage.md"):
        assert PREFIX + name in got, name
    assert not any(name.startswith(PREFIX + ".git/") for name in got)
    assert not any(name.startswith(PREFIX + ".opencode/") for name in got)
    assert not any("/sessions/" in name for name in got)
    assert PREFIX + f"dist/abc-score-writer-{VERSION}.zip" not in got


def test_the_two_artifacts_are_not_identical():
    assert os.path.getsize(SKILL) != os.path.getsize(SOURCE)
    assert sha256(SKILL) != sha256(SOURCE)


def test_source_archive_matches_the_tree():
    with zipfile.ZipFile(SOURCE) as z:
        drift = []
        for name in z.namelist():
            if name.endswith("/"):
                continue
            rel = name[len(PREFIX):]
            path = os.path.join(BASE, rel)
            if not os.path.isfile(path):
                drift.append("missing: " + rel)
                continue
            with open(path, "rb") as f:
                if z.read(name) != f.read():
                    drift.append("differs: " + rel)
    assert not drift, drift[:20]


def test_docs_describe_two_jobs():
    with open(os.path.join(BASE, "README.md"), encoding="utf-8") as f:
        readme = f.read().lower()
    with open(os.path.join(BASE, "CHANGELOG.md"), encoding="utf-8") as f:
        changelog = f.read()
    entry = changelog.split(f"## {VERSION}", 1)[1].split("\n## ", 1)[0].lower()
    text = readme + "\n" + entry
    assert "byte-identical" not in text
    assert "runtime bundle" in text
    assert "source archive" in text


@pytest.mark.skipif(not os.environ.get("ABC_DIST_FULL_SUITE"),
                    reason="set ABC_DIST_FULL_SUITE=1 to run the extracted suite")
def test_extracted_source_suite_is_green():
    tmp = tempfile.mkdtemp(prefix="dist_suite_")
    with zipfile.ZipFile(SOURCE) as z:
        z.extractall(tmp)
    root = os.path.join(tmp, f"abc-score-writer-{VERSION}")
    p = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=root,
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stdout[-4000:] + p.stderr[-2000:]
