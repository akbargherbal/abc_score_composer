#!/usr/bin/env python3
"""Every file pointer in SKILL.md must exist inside the installed skill.

The skill is installed as one folder.  A pointer to ``docs/`` or to a file that
the installer does not copy is dead at the moment the owner uses it.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile

from support.skill_links import pointers

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(BASE, "install.sh")
SKILL_ID = "abc-score-writer"


def installed_skill() -> str:
    tmp = tempfile.mkdtemp(prefix="skill_links_")
    if os.access(INSTALL, os.X_OK):
        cmd = [INSTALL, "--project", tmp]
    else:
        cmd = ["bash", INSTALL, "--project", tmp]
    p = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return os.path.join(tmp, ".opencode", "skills", SKILL_ID)


def test_no_docs_pointer_in_skill():
    with open(os.path.join(BASE, "SKILL.md"), encoding="utf-8") as f:
        text = f.read()
    assert "docs/" not in text, "the shipped skill has no docs/ folder"


def test_every_skill_pointer_resolves_after_install():
    dest = installed_skill()
    with open(os.path.join(dest, "SKILL.md"), encoding="utf-8") as f:
        text = f.read()
    missing = []
    for token in pointers(text):
        path = os.path.join(dest, token.rstrip("/"))
        if not os.path.exists(path):
            missing.append(token)
    assert not missing, "dead pointers in installed SKILL.md: " + ", ".join(missing)


def test_scripts_named_in_skill_are_installed():
    with open(os.path.join(BASE, "SKILL.md"), encoding="utf-8") as f:
        text = f.read()
    for token in pointers(text):
        if token.startswith("scripts/"):
            assert os.path.isfile(os.path.join(BASE, token)), token
