#!/usr/bin/env python3
"""Build the claude.ai upload from the same runtime allowlist as the skill.

The upload is not a second copy of the code.  It is the installed skill with a
small reviewed overlay: the environment block and the frontmatter that
claude.ai accepts.  Every other file is byte-identical to the repository.

Usage:
    python3 scripts/build_claude_skill.py
    python3 scripts/build_claude_skill.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(BASE, "install.sh")
ENVIRONMENT = os.path.join(BASE, "packaging", "claude", "environment.md")
SKILL_ID = "abc-score-writer"
START = "<!-- environment:start -->"
END = "<!-- environment:end -->"


def version() -> str:
    with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def artifact(version_text: str | None = None) -> str:
    return os.path.join(BASE, "dist",
                        f"{SKILL_ID}-{version_text or version()}-claude.skill")


def sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def install_to(project: str) -> str:
    cmd = [INSTALL, "--project", project, "--scaffold", "none"]
    if not os.access(INSTALL, os.X_OK):
        cmd = ["bash", *cmd]
    p = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit(p.stdout + p.stderr)
    return os.path.join(project, ".opencode", "skills", SKILL_ID)


def frontmatter(text: str) -> tuple[str, str]:
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        raise SystemExit("[claude] SKILL.md has no frontmatter")
    return match.group(1), text[match.end():]


def _front_value(raw: str, key: str) -> str | None:
    """Read a frontmatter scalar, including YAML folded block style."""
    lines = raw.splitlines()
    for index, line in enumerate(lines):
        match = re.match(rf"^{re.escape(key)}:\s*(.*)$", line)
        if not match:
            continue
        value = match.group(1).strip()
        if value not in (">-", ">", "|", "|-"):
            return value
        parts = []
        for follow in lines[index + 1:]:
            if follow and not follow.startswith((" ", "\t")):
                break
            if follow.strip():
                parts.append(follow.strip())
        return " ".join(parts)
    return None


def upload_frontmatter(raw: str) -> str:
    """Keep what claude.ai accepts; move the version under metadata."""
    name = _front_value(raw, "name")
    description = _front_value(raw, "description")
    version_match = re.search(
        r'^[ \t]+version:\s*"?([^"\s]+)"?\s*$', raw, re.M)
    if not version_match:
        version_match = re.search(
            r'^version:\s*"?([^"\s]+)"?\s*$', raw, re.M)
    if not name or not description:
        raise SystemExit("[claude] SKILL.md needs name and description")
    # The upload shows one short line.  Use the first sentence of the repo
    # description so both artifacts keep the same promise.
    text = description.strip()
    short = re.split(r"(?<=[.!?])\s+", text, maxsplit=1)[0]
    if len(short) > 200:
        short = short[:197].rstrip() + "..."
    lines = [f"name: {name.strip()}",
             f"description: {short}"]
    if version_match:
        lines += ["metadata:", f"  version: \"{version_match.group(1)}\""]
    return "\n".join(lines)


def transform(skill_text: str) -> str:
    env_path = ENVIRONMENT
    if not os.path.isfile(env_path):
        raise SystemExit(f"[claude] missing {env_path}")
    with open(env_path, encoding="utf-8") as f:
        env = f.read().strip()
    if START not in skill_text or END not in skill_text:
        raise SystemExit("[claude] SKILL.md has no environment block markers")
    before, rest = skill_text.split(START, 1)
    _old, after = rest.split(END, 1)
    text = before + env + after
    text = text.replace("<skill>/", "$SKILL/")
    raw, body = frontmatter(text)
    return "---\n" + upload_frontmatter(raw) + "\n---\n" + body


def build_to(version_text: str | None = None) -> tuple[str, str]:
    """Build into a temporary folder. Return (folder, archive path)."""
    v = version_text or version()
    tmp = tempfile.mkdtemp(prefix="claude_skill_")
    try:
        installed = install_to(tmp)
        root = os.path.join(tmp, SKILL_ID)
        shutil.copytree(installed, root)
        skill_path = os.path.join(root, "SKILL.md")
        with open(skill_path, encoding="utf-8") as f:
            text = f.read()
        with open(skill_path, "w", encoding="utf-8") as f:
            f.write(transform(text))
        out = artifact(v)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        tmp_zip = out + ".tmp"
        with zipfile.ZipFile(tmp_zip, "w", zipfile.ZIP_DEFLATED) as z:
            for cur, dirs, files in os.walk(root):
                dirs[:] = sorted(d for d in dirs
                                 if d not in {"__pycache__", ".pytest_cache"})
                for name in sorted(files):
                    if name.endswith(".pyc"):
                        continue
                    path = os.path.join(cur, name)
                    rel = os.path.relpath(path, root)
                    z.write(path, os.path.join(SKILL_ID, rel))
        os.replace(tmp_zip, out)
        return tmp, out
    except Exception:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


def build(version_text: str | None = None) -> str:
    tmp, out = build_to(version_text)
    shutil.rmtree(tmp, ignore_errors=True)
    return out


def check(version_text: str | None = None) -> int:
    expected = artifact(version_text)
    if not os.path.isfile(expected):
        print(f"[claude] missing artifact: {expected}", file=sys.stderr)
        return 1
    tmp, built = build_to(version_text)
    try:
        with zipfile.ZipFile(expected) as a, zipfile.ZipFile(built) as b:
            names_a = sorted(a.namelist())
            names_b = sorted(b.namelist())
            if names_a != names_b:
                print("[claude] file list drift", file=sys.stderr)
                for name in sorted(set(names_a) ^ set(names_b)):
                    print(f"  {name}", file=sys.stderr)
                return 1
            for name in names_a:
                ha = hashlib.sha256(a.read(name)).hexdigest()
                hb = hashlib.sha256(b.read(name)).hexdigest()
                if ha != hb:
                    print(f"[claude] content drift: {name}", file=sys.stderr)
                    return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"[claude] ok: {os.path.relpath(expected, BASE)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="compare the checked-in artifact with a fresh build")
    args = ap.parse_args(argv)
    if args.check:
        return check()
    out = build()
    with zipfile.ZipFile(out) as z:
        count = len(z.namelist())
    print(f"{os.path.relpath(out, BASE)}: {count} files, "
          f"{os.path.getsize(out)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
