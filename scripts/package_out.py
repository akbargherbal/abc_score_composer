#!/usr/bin/env python3
"""Zip one song folder into ``out.zip``, in the order the loop produced it.

The folder uses fixed names.  The archive prefixes each name with a two-digit
slot so the zip lists in pipeline order; a skipped optional file leaves a gap
rather than renumbering the rest.

    00_lyrics.txt
    01_lyrics_working.txt
    02_brief.json            02_brief.md
    03_shape.json            03_shape.md
    04_form_plan.json        04_plan.json
    05_lyrics_scan.json
    06_intake.json
    07_blueprint_skeleton.json
    08_fill.json
    09_song.abc
    10_song.report.json       10_craft.json
    11_song.validation.abc
    12_record.json           12_record.md
    13_read_back.json        13_read_back.md
    14_provenance.json
    15_trace.jsonl
    16_work/...              every agent-written file that is not a slot

Before writing, it runs the two hard gates: ``check_lyrics.py`` (the words are
fixed) and ``paper.py check`` (citations resolve).  A broken gate prints one
line and writes no zip.

Usage:
    python3 package_out.py --song-dir song -o out.zip
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from datetime import datetime, timezone

SCRIPTS = os.path.dirname(os.path.abspath(__file__))

# (slot, folder name, archive name, required)
SLOTS = [
    ("00", "lyrics.txt", "lyrics.txt", True),
    ("01", "lyrics_working.txt", "lyrics_working.txt", True),
    ("02", "brief.json", "brief.json", True),
    ("02", "brief.md", "brief.md", True),
    ("03", "shape.json", "shape.json", True),
    ("03", "shape.md", "shape.md", True),
    ("04", "form_plan.json", "form_plan.json", True),
    ("04", "plan.json", "plan.json", False),
    ("05", "lyrics_scan.json", "lyrics_scan.json", True),
    ("06", "intake.json", "intake.json", True),
    ("07", "blueprint_skeleton.json", "blueprint_skeleton.json", True),
    ("08", "fill.json", "fill.json", True),
    ("09", "song.abc", "song.abc", True),
    ("10", "song.report.json", "song.report.json", True),
    ("10", "craft.json", "craft.json", False),
    ("11", "song.validation.abc", "song.validation.abc", True),
    ("12", "record.json", "record.json", True),
    ("12", "record.md", "record.md", True),
    ("13", "read_back.json", "read_back.json", True),
    ("13", "read_back.md", "read_back.md", True),
    ("14", "provenance.json", "provenance.json", True),
]


TRACE = "trace.jsonl"
WORK_PREFIX = "16_work/"


def archive_name(prefix: str, name: str) -> str:
    return f"{prefix}_{name}"


def sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def skill_version() -> str:
    """The version in SKILL.md, which always sits beside scripts/."""
    path = os.path.join(os.path.dirname(SCRIPTS), "SKILL.md")
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                hit = re.match(r"\s*version:\s*\"?([^\"\s]+)", line)
                if hit:
                    return hit.group(1)
    except OSError:
        pass
    return "unknown"


def work_files(song_dir: str, out: str) -> list[str]:
    """Agent-written files in the song folder, relative and sorted."""
    slots = {name for _prefix, name, _arc, _required in SLOTS}
    skip_dirs = {".git", "__pycache__", ".pytest_cache"}
    out_abs = os.path.abspath(out)
    found = []
    for root, dirs, files in os.walk(song_dir):
        dirs[:] = sorted(d for d in dirs if d not in skip_dirs)
        for name in sorted(files):
            path = os.path.join(root, name)
            rel = os.path.relpath(path, song_dir)
            if rel in slots or rel == TRACE or name.endswith(".tmp"):
                continue
            if os.path.abspath(path) == out_abs:
                continue
            found.append(rel)
    return sorted(found)


def work_arc(rel: str) -> str:
    """The archive name for an agent file, with one ``16_work/`` at most."""
    rel = rel.replace(os.sep, "/")
    if rel.startswith(WORK_PREFIX):
        return rel
    return WORK_PREFIX + rel


def provenance_is_ledger(path: str) -> bool:
    """A ledger is a list; ``{}`` is the 0.3.3 empty file that taught nothing."""
    try:
        with open(path, encoding="utf-8") as f:
            return isinstance(json.load(f), list)
    except (OSError, json.JSONDecodeError):
        return False


def write_trace(song_dir: str, out: str) -> str:
    """Write trace.jsonl: the run record the zip carries."""
    path = os.path.join(song_dir, TRACE)
    inputs = {}
    for name in ("input.txt", "lyrics.txt", "lyrics_working.txt", "brief.json"):
        candidate = os.path.join(song_dir, name)
        if os.path.isfile(candidate):
            inputs[name] = sha256(candidate)
    lines = [{
        "schema": "trace/1",
        "tool": "package_out.py",
        "version": skill_version(),
        "at": datetime.now(timezone.utc).replace(microsecond=0)
              .isoformat().replace("+00:00", "Z"),
        "inputs": inputs,
    }]
    for prefix, name, _arc, _required in SLOTS:
        candidate = os.path.join(song_dir, name)
        if os.path.isfile(candidate):
            arc = archive_name(prefix, name)
            lines.append({"file": arc, "role": "slot",
                          "bytes": os.path.getsize(candidate),
                          "sha256": sha256(candidate)})
    for rel in work_files(song_dir, out):
        candidate = os.path.join(song_dir, rel)
        arc = work_arc(rel)
        if any(row.get("file") == arc for row in lines):
            raise SystemExit(f"[collision] package_out: two files map to {arc}")
        lines.append({"file": arc, "role": "agent",
                      "bytes": os.path.getsize(candidate),
                      "sha256": sha256(candidate)})
    with open(path, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(json.dumps(line, ensure_ascii=False, sort_keys=True) + "\n")
    return path


def missing_files(song_dir: str) -> list[str]:
    missing = []
    for _prefix, name, _arc, required in SLOTS:
        path = os.path.join(song_dir, name)
        if not os.path.isfile(path) or os.path.getsize(path) == 0:
            if required:
                missing.append(name)
    return missing


def gate(cmd: list[str]) -> str | None:
    """Run one hard gate.  Return a one-line reason, or None when it passes."""
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode == 0:
        return None
    lines = [ln.strip() for ln in (p.stderr or p.stdout).splitlines()
             if ln.strip()]
    return lines[-1] if lines else f"{os.path.basename(cmd[0])} failed"


def craft_reason(song_dir: str, allow: str | None) -> str | None:
    """Block on a fail that no waiver names; record an explicit exception."""
    path = os.path.join(song_dir, "craft.json")
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return "[craft] craft.json is not readable JSON"
    if allow:
        data["allow_craft"] = allow
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        return None
    for row in data.get("tests") or []:
        if row.get("status") == "fail":
            return (f"[craft] {row.get('test')} FAIL: {row.get('detail')}; "
                    "fix it, waive it in the brief, or pass "
                    "--allow-craft \"reason\"")
    return None


def build(song_dir: str, out: str, allow_craft: str | None = None,
          require_craft: bool = False) -> list[str]:
    """Write ``out`` and return the archive member names in order."""
    missing = missing_files(song_dir)
    if missing:
        raise SystemExit("[missing_file] package_out: cannot build out.zip; "
                         "missing " + ", ".join(missing))

    reason = gate([sys.executable, os.path.join(SCRIPTS, "check_lyrics.py"),
                   song_dir])
    if reason:
        raise SystemExit(reason)
    reason = gate([sys.executable, os.path.join(SCRIPTS, "paper.py"), "check",
                   song_dir])
    if reason:
        raise SystemExit(reason)
    if require_craft and not os.path.isfile(os.path.join(song_dir, "craft.json")):
        raise SystemExit("[craft] package_out: craft.json is missing; the "
                         "composer passes --require-craft")
    reason = craft_reason(song_dir, allow_craft)
    if reason:
        raise SystemExit(reason)

    provenance = os.path.join(song_dir, "provenance.json")
    if not provenance_is_ledger(provenance):
        raise SystemExit(
            "[empty_provenance] package_out: provenance.json must be a list; "
            "write [] when nothing was reused, or the entries from "
            "corpus_use.py")
    trace = write_trace(song_dir, out)

    members = []
    tmp = out + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for prefix, name, _arc, required in SLOTS:
            path = os.path.join(song_dir, name)
            if not os.path.isfile(path) or os.path.getsize(path) == 0:
                if required:
                    raise SystemExit(
                        "[missing_file] package_out: cannot build out.zip; "
                        f"missing {name}")
                continue
            arc = archive_name(prefix, name)
            z.write(path, arc)
            members.append(arc)
        z.write(trace, "15_" + TRACE)
        members.append("15_" + TRACE)
        for rel in work_files(song_dir, out):
            arc = work_arc(rel)
            if arc in members:
                raise SystemExit(
                    f"[collision] package_out: two files map to {arc}")
            z.write(os.path.join(song_dir, rel), arc)
            members.append(arc)
    os.replace(tmp, out)
    return members


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--song-dir", required=True,
                    help="song folder with the fixed file names")
    ap.add_argument("-o", "--out", default="out.zip",
                    help="archive to write (default: out.zip)")
    ap.add_argument("--require-craft", action="store_true",
                    help="refuse to package when craft.json is missing")
    ap.add_argument("--allow-craft", default=None, metavar="REASON",
                    help="record why a failing craft row is delivered")
    args = ap.parse_args(argv)
    if not os.path.isdir(args.song_dir):
        print(f"[missing_file] package_out: no such song folder: "
              f"{args.song_dir}", file=sys.stderr)
        return 1
    try:
        reason = (args.allow_craft or "").strip()
        if args.allow_craft is not None and not reason:
            print("[craft] --allow-craft needs a reason", file=sys.stderr)
            return 1
        members = build(args.song_dir, args.out, allow_craft=reason or None,
                        require_craft=args.require_craft)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"{args.out}: " + ", ".join(members))
    return 0


if __name__ == "__main__":
    sys.exit(main())
