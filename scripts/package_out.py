#!/usr/bin/env python3
"""Zip one song folder into ``out.zip``, in the order the loop produced it.

The folder uses fixed names.  The archive prefixes each name with a two-digit
slot so the zip lists in pipeline order; a skipped optional file leaves a gap
rather than renumbering the rest.

    00_lyrics.txt
    01_lyrics_working.txt
    02_brief.json            02_brief.md
    03_shape.json            03_shape.md
    04_form_plan.json
    05_lyrics_scan.json
    06_intake.json
    07_blueprint_skeleton.json
    08_fill.json
    09_song.abc
    10_song.report.json
    11_song.validation.abc
    12_record.json           12_record.md
    13_read_back.json        13_read_back.md
    14_provenance.json

Before writing, it runs the two hard gates: ``check_lyrics.py`` (the words are
fixed) and ``paper.py check`` (citations resolve).  A broken gate prints one
line and writes no zip.

Usage:
    python3 package_out.py --song-dir song -o out.zip
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import zipfile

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
    ("05", "lyrics_scan.json", "lyrics_scan.json", True),
    ("06", "intake.json", "intake.json", True),
    ("07", "blueprint_skeleton.json", "blueprint_skeleton.json", True),
    ("08", "fill.json", "fill.json", True),
    ("09", "song.abc", "song.abc", True),
    ("10", "song.report.json", "song.report.json", True),
    ("11", "song.validation.abc", "song.validation.abc", True),
    ("12", "record.json", "record.json", True),
    ("12", "record.md", "record.md", True),
    ("13", "read_back.json", "read_back.json", True),
    ("13", "read_back.md", "read_back.md", True),
    ("14", "provenance.json", "provenance.json", True),
]


def archive_name(prefix: str, name: str) -> str:
    return f"{prefix}_{name}"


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


def build(song_dir: str, out: str) -> list[str]:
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
    os.replace(tmp, out)
    return members


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--song-dir", required=True,
                    help="song folder with the fixed file names")
    ap.add_argument("-o", "--out", default="out.zip",
                    help="archive to write (default: out.zip)")
    args = ap.parse_args(argv)
    if not os.path.isdir(args.song_dir):
        print(f"[missing_file] package_out: no such song folder: "
              f"{args.song_dir}", file=sys.stderr)
        return 1
    try:
        members = build(args.song_dir, args.out)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"{args.out}: " + ", ".join(members))
    return 0


if __name__ == "__main__":
    sys.exit(main())
