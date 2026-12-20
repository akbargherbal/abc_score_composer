#!/usr/bin/env python3
"""Build the 0.3.x release artifacts from this checkout.

Four artifacts, one build:

    docs/templates/abc-song-template-<version>.zip
        A ready workspace: opencode.json, the four agents and the skill.
    dist/abc-score-writer-<version>.skill
        The runtime bundle: the skill and the four agents.
    dist/abc-score-writer-<version>-claude.skill
        The claude.ai upload: the same runtime allowlist plus its overlay.
    dist/abc-score-writer-<version>.zip
        The source archive: the full repository.

The skill and agent files come from ``install.sh``, so the artifacts cannot
drift from what a user installs.  Stdlib only.

Usage:
    python3 scripts/build_release.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(BASE, "install.sh")
SKILL_ID = "abc-score-writer"
AGENTS = ("song.md", "interpreter.md", "composer.md", "judge.md")

EXCLUDE_DIRS = {".git", "dist", ".opencode", "__pycache__", ".pytest_cache",
                "songs", "sessions", ".venv", "node_modules"}
EXCLUDE_TOP = {"abc-score-writer-workspace", "skills", "local_workspace"}


def version() -> str:
    with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def install(project: str, scaffold: str = "usage") -> None:
    cmd = [INSTALL, "--project", project, "--scaffold", scaffold]
    if not os.access(INSTALL, os.X_OK):
        cmd = ["bash", *cmd]
    p = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit(p.stdout + p.stderr)


def zip_dir(root: str, arc_root: str, out: str) -> None:
    skip = {"__pycache__", ".pytest_cache"}
    tmp = out + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for cur, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in skip)
            for name in sorted(files):
                if name.endswith(".pyc"):
                    continue
                path = os.path.join(cur, name)
                rel = os.path.relpath(path, root)
                z.write(path, os.path.join(arc_root, rel))
    os.replace(tmp, out)


def build_template(v: str, out_dir: str | None = None) -> str:
    tmp = tempfile.mkdtemp(prefix="template_")
    try:
        workspace = os.path.join(tmp, "song-workspace")
        os.makedirs(workspace)
        install(workspace)
        with open(os.path.join(workspace, "opencode.json"), "w",
                  encoding="utf-8") as f:
            f.write('{\n  "default_agent": "song"\n}\n')
        os.makedirs(os.path.join(workspace, "songs"))
        with open(os.path.join(workspace, "songs", ".gitkeep"), "w",
                  encoding="utf-8") as f:
            f.write("")
        with open(os.path.join(workspace, "README.md"), "w",
                  encoding="utf-8") as f:
            f.write(
                "# Song workspace\n\n"
                "Paste lyrics and style into a new session. The session opens\n"
                "with `song` as the default agent. Leave; the run does not ask\n"
                "questions.\n\n"
                "Return and open `songs/<run>/out.zip`. `status.json` and\n"
                "`RUN.md` say what happened.\n")
        out = os.path.join(out_dir or os.path.join(BASE, "docs", "templates"),
                           f"abc-song-template-{v}.zip")
        zip_dir(workspace, "song-workspace", out)
        return out
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def build_skill(v: str) -> str:
    tmp = tempfile.mkdtemp(prefix="skill_")
    try:
        root = os.path.join(tmp, f"abc-score-writer-{v}")
        os.makedirs(root)
        install(root, scaffold="none")
        out = os.path.join(BASE, "dist", f"abc-score-writer-{v}.skill")
        zip_dir(root, os.path.basename(root), out)
        return out
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def build_source(v: str) -> str:
    out = os.path.join(BASE, "dist", f"abc-score-writer-{v}.zip")
    tmp = out + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for cur, dirs, files in os.walk(BASE):
            rel_cur = os.path.relpath(cur, BASE)
            parts = [] if rel_cur == "." else rel_cur.split(os.sep)
            if parts and parts[0] in EXCLUDE_DIRS | EXCLUDE_TOP:
                dirs[:] = []
                continue
            dirs[:] = sorted(d for d in dirs
                             if d not in EXCLUDE_DIRS and d not in EXCLUDE_TOP)
            for name in sorted(files):
                if name.endswith(".pyc"):
                    continue
                path = os.path.join(cur, name)
                rel = os.path.relpath(path, BASE)
                z.write(path, os.path.join(f"abc-score-writer-{v}", rel))
    os.replace(tmp, out)
    return out


def build_claude(v: str) -> str:
    sys.path.insert(0, os.path.join(BASE, "scripts"))
    from build_claude_skill import build as build_upload
    return build_upload(v)


def main() -> int:
    v = version()
    os.makedirs(os.path.join(BASE, "dist"), exist_ok=True)
    for build in (build_template, build_skill, build_claude, build_source):
        path = build(v)
        size = os.path.getsize(path)
        with zipfile.ZipFile(path) as z:
            count = len(z.namelist())
        print(f"{os.path.relpath(path, BASE)}: {count} files, {size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
