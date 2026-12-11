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
SKILL = os.path.join(BASE, "dist", "abc-score-writer-0.3.1.skill")
SOURCE = os.path.join(BASE, "dist", "abc-score-writer-0.3.1.zip")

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
    prefix = "abc-score-writer-0.3.1/"
    got = [name[len(prefix):] for name in names(SKILL)
           if name.startswith(prefix)]
    for name in (".opencode/agents/song.md",
                 ".opencode/agents/interpreter.md",
                 ".opencode/agents/composer.md",
                 ".opencode/skills/abc-score-writer/SKILL.md",
                 ".opencode/skills/abc-score-writer/scripts/paper.py",
                 ".opencode/skills/abc-score-writer/scripts/song_state.py"):
        assert name in got, name
    assert not any("/tests/" in name for name in got)
    assert not any("/docs/" in name for name in got)
    assert "opencode.json" not in got
    assert "README.md" not in got
    assert "CHANGELOG.md" not in got
    assert not any(name.startswith(prefix + ".git/") for name in names(SKILL))


def test_zip_is_the_source_archive():
    got = names(SOURCE)
    assert "abc-score-writer-0.3.1/README.md" in got
    assert "abc-score-writer-0.3.1/tests/test_paper.py" in got
    assert "abc-score-writer-0.3.1/docs/CONTEXT.md" in got
    assert "abc-score-writer-0.3.1/agents/song.md" in got
    assert "abc-score-writer-0.3.1/install.sh" in got
    assert not any(name.startswith("abc-score-writer-0.3.1/.git/")
                   for name in got)
    assert not any(name.startswith("abc-score-writer-0.3.1/.opencode/")
                   for name in got)
    assert "abc-score-writer-0.3.1/dist/abc-score-writer-0.3.1.zip" not in got


def test_the_two_artifacts_are_not_identical():
    assert os.path.getsize(SKILL) != os.path.getsize(SOURCE)
    assert sha256(SKILL) != sha256(SOURCE)


def test_docs_describe_two_jobs():
    with open(os.path.join(BASE, "README.md"), encoding="utf-8") as f:
        readme = f.read().lower()
    with open(os.path.join(BASE, "CHANGELOG.md"), encoding="utf-8") as f:
        changelog = f.read()
    entry = changelog.split("## 0.3.1", 1)[1].split("## 0.3.0", 1)[0].lower()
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
    root = os.path.join(tmp, "abc-score-writer-0.3.1")
    p = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=root,
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stdout[-4000:] + p.stderr[-2000:]
