"""Collect the file pointers that SKILL.md makes.

A shipped skill has no ``docs/`` folder, so a repo-only pointer is a dead
pointer after install.  The tests use one parser for the repo and the installed
skill.
"""

from __future__ import annotations

import re

PREFIXES = ("references/", "assets/", "scripts/", "docs/")
ROOT_FILES = {"SKILL.md", "README.md", "PROGRESS.md", "CHANGELOG.md",
              "VERSION", "install.sh", "AGENTS.md"}


def pointers(text: str) -> list[str]:
    found: set[str] = set()
    for match in re.finditer(r"<skill>/([A-Za-z0-9_./-]+)", text):
        found.add(match.group(1).rstrip(".,;:)"))
    for match in re.finditer(r"`([A-Za-z0-9_./-]+)`", text):
        token = match.group(1)
        if (token in ROOT_FILES or token.startswith(PREFIXES)
                or token.rstrip("/") in {"references", "assets", "scripts"}):
            found.add(token.rstrip(".,;:)"))
    for match in re.finditer(r"\]\(([^)]+)\)", text):
        token = match.group(1).strip()
        if token.startswith(("http://", "https://", "#")):
            continue
        token = token.split("#", 1)[0]
        if token in ROOT_FILES or token.startswith(PREFIXES):
            found.add(token)
    return sorted(found)
