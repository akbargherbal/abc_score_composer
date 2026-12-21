#!/usr/bin/env python3
"""Smoke-test an installed abc-score-writer folder.

Usage:
    python3 tests/smoke_deployed.py /path/to/skills/abc-score-writer

The helper is deliberately stdlib-only and never imports repository modules:
it runs the scripts that were copied into the destination, from that
destination, exactly as an installed skill would.  It generates a minimal fill
for the shipped example prompt, compiles, inspects and packages it.

Exit status is non-zero on the first failure.  ``abc2midi`` is required for the
inspect step; without it the helper prints an ``[abc2midi]`` message and exits
non-zero.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from fractions import Fraction

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ASSETS = os.path.join(BASE, "assets")

FIXED_SLOTS = [
    "00_lyrics.txt", "00_source.json", "01_lyrics_working.txt",
    "02_brief.json", "02_budget.json",
    "04_form_plan.json", "05_lyrics_scan.json", "06_intake.json",
    "07_blueprint_skeleton.json", "08_melody.json", "08_fill.json",
    "09_song.abc", "10_song.report.json", "11_song.validation.abc",
    "12_report.json", "14_provenance.json", "15_trace.jsonl",
]
SYL_RE = re.compile(r"@([^:\s]+):(\d+)-(\d+)")


def fail(message: str) -> None:
    print("SMOKE FAILED: " + message, file=sys.stderr)
    raise SystemExit(1)


def run(args: list[str], cwd: str) -> subprocess.CompletedProcess:
    p = subprocess.run([sys.executable] + args, cwd=cwd,
                       capture_output=True, text=True)
    if p.returncode != 0:
        print(p.stdout, end="", file=sys.stderr)
        print(p.stderr, end="", file=sys.stderr)
        fail("command failed: " + " ".join(args))
    return p


def bar_beats(meter: str) -> Fraction:
    num, den = meter.split("/", 1)
    return Fraction(int(num) * 4, int(den))


def syllable_count(syl) -> int:
    total = 0
    for _line, start, end in SYL_RE.findall(str(syl or "")):
        total += int(end) - int(start) + 1
    return total


def example_plan(assets: str, tmp: str) -> str:
    """A form plan with the repository example skeleton's section lengths."""
    with open(os.path.join(assets, "example_blueprint_skeleton.json"),
              encoding="utf-8") as f:
        skel = json.load(f)
    plan = {"schema": "form_plan/1", "sections": [
        {"id": s["id"], "kind": s.get("kind", "verse"), "source": s["id"],
         "bars": len(s.get("bars") or [])}
        for s in skel.get("sections") or []]}
    path = os.path.join(tmp, "form_plan.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(plan, f)
    return path


def make_fill(skeleton: dict) -> dict:
    """One 1/16 note per syllable, then a rest to fill the bar."""
    meter_default = skeleton.get("meta", {}).get("meter", "4/4")
    fill = {}
    for sec in skeleton.get("sections") or []:
        if sec.get("same_as"):
            continue
        rows = []
        beats = bar_beats(sec.get("meter") or meter_default)
        for bar in sec.get("bars") or []:
            count = syllable_count(bar.get("syl"))
            if not count:
                rows.append(["rest", "rest"])
                continue
            unit = Fraction(1, 4)
            used = count * unit
            if used > beats:
                fail(f"{sec.get('id')} has {count} syllables in a "
                     f"{beats}-beat bar; cannot fit one 1/16 note each")
            tokens = ["1:0.25"] * count
            rest = beats - used
            if rest > 0:
                tokens.append(f"r:{rest}")
            rows.append([" ".join(tokens), "rest"])
        fill[sec["id"]] = rows
    return {"meta": {}, "motifs": {}, "fill": fill}


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    dest = os.path.abspath(sys.argv[1])
    if not os.path.isdir(dest):
        fail("not a directory: " + dest)
    if not shutil.which("abc2midi"):
        print("[abc2midi] abc2midi is not on PATH; the deployed smoke test "
              "needs it for validation", file=sys.stderr)
        return 1

    scripts = os.path.join(dest, "scripts")
    tmp = tempfile.mkdtemp(prefix="abc_smoke_")
    try:
        song = os.path.join(tmp, "song")
        os.makedirs(song)
        intake = os.path.join(song, "intake.json")
        skeleton_path = os.path.join(song, "blueprint_skeleton.json")
        fill_path = os.path.join(song, "fill.json")
        abc = os.path.join(song, "song.abc")
        report = os.path.join(song, "song.report.json")
        validation = os.path.join(song, "song.validation.abc")
        out = os.path.join(tmp, "out.zip")
        prompt = os.path.join(REPO_ASSETS, "example_prompt.txt")
        with open(prompt, encoding="utf-8") as f:
            lyrics = f.read()
        for name in ("lyrics.txt", "lyrics_working.txt"):
            with open(os.path.join(song, name), "w", encoding="utf-8") as f:
                f.write(lyrics)
        raw = lyrics.encode("utf-8")
        with open(os.path.join(song, "source.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"schema": "lyrics_source/1",
                       "sha256": hashlib.sha256(raw).hexdigest(),
                       "bytes": len(raw), "source": "smoke"}, f)
        with open(os.path.join(song, "lyrics_scan.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"schema": "lyrics_scan/1", "lines": []}, f)
        with open(os.path.join(song, "budget.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"schema": "budget/1", "bars_needed": 0}, f)
        with open(os.path.join(song, "melody.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"schema": "melody/2", "rhythm_cells": {}, "lines": {}}, f)
        compact = os.path.join(song, "report.json")

        run([os.path.join(scripts, "intake_lyrics.py"),
             "--in", prompt,
             "-o", intake, "--skeleton", skeleton_path,
             "--form-plan", example_plan(REPO_ASSETS, song)], dest)

        with open(skeleton_path, encoding="utf-8") as f:
            skeleton = json.load(f)
        with open(fill_path, "w", encoding="utf-8") as f:
            json.dump(make_fill(skeleton), f, ensure_ascii=False)

        run([os.path.join(scripts, "compile_abc.py"),
             "--skeleton", skeleton_path, "--fill", fill_path,
             "-o", abc, "--intake", intake, "--report", report,
             "--validation-out", validation, "--strict"], dest)

        inspected = run([os.path.join(scripts, "validate_and_inspect.py"), abc,
                         "--report", report, "--validation", validation,
                         "--compact-out", compact], dest)
        first = (inspected.stdout.splitlines() or [""])[0]
        if not first.startswith("NOTATION OK"):
            fail("inspector did not print an OK card: " + first)

        with open(report, encoding="utf-8") as f:
            report_data = json.load(f)
        plan_path = os.path.join(song, "form_plan.json")
        with open(plan_path, encoding="utf-8") as f:
            plan = json.load(f)
        sections = []
        for sec in skeleton.get("sections") or []:
            bars = len(sec.get("bars") or [])
            if sec.get("same_as"):
                bars = len(next(x for x in skeleton["sections"]
                                if x["id"] == sec["same_as"])["bars"])
            sections.append({"id": sec["id"],
                             "name": sec["id"].replace("_", " ").title(),
                             "bars": bars,
                             "kind": sec.get("kind") or "verse"})
        meta = skeleton.get("meta") or {}
        brief = {"schema": "brief/1",
                 "parameters": {"key": meta.get("key"),
                                "maqam": meta.get("maqam"),
                                "meter": meta.get("meter"),
                                "tempo": meta.get("tempo")},
                 "lines": [{"id": "B1", "role": "spine",
                            "text": "the first line"}],
                 "style_decisions": []}
        shape = {"schema": "shape/1", "spine": "one pass",
                 "sections": sections, "relations": [], "anchors": {},
                 "cut": []}
        record = {"schema": "record/1", "entries": [
            {"bar": 1, "what": "the voice enters", "serves": "B1",
             "alternative": "start with oud"}]}
        answers = [{"question": q, "text": "answered in the score", "bar": 1}
                   for q in ("stop", "height", "return", "second_line",
                             "peak")]
        for name, data in (("brief.json", brief), ("shape.json", shape),
                           ("record.json", record),
                           ("read_back.json", {"schema": "read_back/1",
                                               "answers": answers})):
            with open(os.path.join(song, name), "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
        with open(os.path.join(song, "provenance.json"), "w",
                  encoding="utf-8") as f:
            json.dump([], f)
        run([os.path.join(scripts, "paper.py"), "render", song], dest)

        run([os.path.join(scripts, "package_out.py"),
             "--song-dir", song, "-o", out], dest)

        with zipfile.ZipFile(out) as z:
            names = z.namelist()
        if names != FIXED_SLOTS:
            fail(f"unexpected archive members: {names}")

        print("SMOKE OK  " + dest)
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
