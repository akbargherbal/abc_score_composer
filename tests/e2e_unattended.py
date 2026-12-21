#!/usr/bin/env python3
"""Manual end-to-end test for the unattended song session.

This script prepares a real workspace from the shipped template and extracts
the Antara lyrics-and-style input from the nested archives:

    docs/archive/v0223_docs.zip -> docs/scores.zip ->
    scores/kurd_lyrics_style_antara.txt

With ``--run`` it calls OpenCode with the ``song`` agent and the paste as the
message, then reads the return contract. Without ``--run`` it prints the
workspace and the command, so the owner can paste by hand.

Examples:
    python3 tests/e2e_unattended.py
    python3 tests/e2e_unattended.py --run
    python3 tests/e2e_unattended.py --workdir /tmp/antara-run --run
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
    VERSION = f.read().strip()
TEMPLATE = os.path.join(BASE, "docs", "templates",
                        f"abc-song-template-{VERSION}.zip")
ARCHIVE = os.path.join(BASE, "docs", "archive", "v0223_docs.zip")
LYRIC_NAME = "kurd_lyrics_style_antara.txt"


def fail(message: str) -> int:
    print("[e2e] " + message, file=sys.stderr)
    return 1


def extract_antara(dest: str) -> str:
    """Extract both archives and return the lyric file path."""
    outer = os.path.join(dest, "_outer")
    os.makedirs(outer, exist_ok=True)
    with zipfile.ZipFile(ARCHIVE) as z:
        z.extractall(outer)
    scores_zip = os.path.join(outer, "docs", "scores.zip")
    if not os.path.isfile(scores_zip):
        raise SystemExit(f"[e2e] missing {scores_zip}")
    with zipfile.ZipFile(scores_zip) as z:
        z.extractall(outer)
    found = glob.glob(os.path.join(outer, "**", LYRIC_NAME), recursive=True)
    if not found:
        raise SystemExit(f"[e2e] {LYRIC_NAME} is not in the nested archives")
    return found[0]


def prepare(workdir: str) -> tuple[str, str]:
    if not os.path.isfile(TEMPLATE):
        raise SystemExit(f"[e2e] missing template: {TEMPLATE}")
    workspace = os.path.join(workdir, "song-workspace")
    shutil.rmtree(workspace, ignore_errors=True)
    with zipfile.ZipFile(TEMPLATE) as z:
        z.extractall(workdir)
    if not os.path.isdir(workspace):
        raise SystemExit(f"[e2e] template has no song-workspace/: {TEMPLATE}")
    source = extract_antara(workdir)
    return workspace, source


def find_run(workspace: str) -> str | None:
    runs = sorted(glob.glob(os.path.join(workspace, "songs", "*")))
    runs = [run for run in runs if os.path.isdir(run)]
    return runs[-1] if runs else None


def report(workspace: str) -> int:
    run = find_run(workspace)
    if not run:
        return fail("no song folder under songs/")
    status_path = os.path.join(run, "status.json")
    if not os.path.isfile(status_path):
        return fail(f"no status.json in {run}")
    with open(status_path, encoding="utf-8") as f:
        status = json.load(f)
    print(f"[e2e] song: {run}")
    print(f"[e2e] state: {status.get('state')}  stage: {status.get('stage')}")
    if status.get("error"):
        print(f"[e2e] error: {status['error']}")
    if status.get("state") != "done":
        return 1
    out = status.get("out_zip") or os.path.join(run, "out.zip")
    if not os.path.isfile(out):
        return fail(f"status is done but out.zip is missing: {out}")
    with zipfile.ZipFile(out) as z:
        names = z.namelist()
    if "09_song.abc" not in names:
        return fail("out.zip has no 09_song.abc")
    pages = [name for name in ("brief.md", "shape.md", "record.md",
                               "read_back.md")
             if os.path.isfile(os.path.join(run, name))]
    print(f"[e2e] out.zip: {out}")
    print(f"[e2e] pages: {', '.join(pages) if pages else '-'}")
    run_md = os.path.join(run, "RUN.md")
    if os.path.isfile(run_md):
        print(f"[e2e] RUN.md: {run_md}")
        print(open(run_md, encoding="utf-8").read().rstrip())
    return 0


def main(argv=None) -> int:
    global TEMPLATE
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--template", default=TEMPLATE)
    ap.add_argument("--workdir", default=None,
                    help="keep the workspace here instead of a temp folder")
    ap.add_argument("--run", action="store_true",
                    help="call opencode with the paste as the message")
    ap.add_argument("--model", default=None,
                    help="provider/model#variant passed to opencode run")
    ap.add_argument("--agent", default="song")
    args = ap.parse_args(argv)

    TEMPLATE = os.path.abspath(args.template)
    workdir = os.path.abspath(args.workdir) if args.workdir else tempfile.mkdtemp(
        prefix="antara_e2e_")
    os.makedirs(workdir, exist_ok=True)
    workspace, source = prepare(workdir)
    with open(source, encoding="utf-8") as f:
        paste = f.read()
    print(f"[e2e] workspace: {workspace}")
    print(f"[e2e] input: {source}")
    print(f"[e2e] paste: {len(paste)} bytes")

    if not args.run:
        print("[e2e] run it with:")
        print(f"  cd {workspace}")
        print(f"  opencode run --agent {args.agent} --auto "
              f"\"$(cat {source})\"")
        return 0

    if not shutil.which("opencode"):
        return fail("opencode is not on PATH")
    cmd = ["opencode", "run", "--agent", args.agent, "--auto"]
    if args.model:
        cmd += ["--model", args.model]
    cmd.append(paste)
    print("[e2e] running: " + " ".join(cmd[:6]) + " <paste>")
    p = subprocess.run(cmd, cwd=workspace)
    if p.returncode != 0:
        return fail(f"opencode exited {p.returncode}")
    return report(workspace)


if __name__ == "__main__":
    raise SystemExit(main())
