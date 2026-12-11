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

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from fractions import Fraction

FIXED_SLOTS = ["01_intake.json", "02_blueprint_skeleton.json", "03_fill.json",
               "04_song.abc", "05_song.report.json", "06_song.validation.abc"]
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
    """A form plan with the shipped example skeleton's section lengths."""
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
    assets = os.path.join(dest, "assets")
    tmp = tempfile.mkdtemp(prefix="abc_smoke_")
    try:
        intake = os.path.join(tmp, "intake.json")
        skeleton_path = os.path.join(tmp, "blueprint_skeleton.json")
        fill_path = os.path.join(tmp, "fill.json")
        abc = os.path.join(tmp, "song.abc")
        report = os.path.join(tmp, "song.report.json")
        validation = os.path.join(tmp, "song.validation.abc")
        out = os.path.join(tmp, "out.zip")

        run([os.path.join(scripts, "intake_lyrics.py"),
             "--in", os.path.join(assets, "example_prompt.txt"),
             "-o", intake, "--skeleton", skeleton_path,
             "--form-plan", example_plan(assets, tmp)], dest)

        with open(skeleton_path, encoding="utf-8") as f:
            skeleton = json.load(f)
        with open(fill_path, "w", encoding="utf-8") as f:
            json.dump(make_fill(skeleton), f, ensure_ascii=False)

        run([os.path.join(scripts, "compile_abc.py"),
             "--skeleton", skeleton_path, "--fill", fill_path,
             "-o", abc, "--intake", intake, "--report", report,
             "--validation-out", validation, "--strict"], dest)

        inspected = run([os.path.join(scripts, "validate_and_inspect.py"), abc,
                         "--report", report, "--validation", validation], dest)
        first = (inspected.stdout.splitlines() or [""])[0]
        if not first.startswith("OK"):
            fail("inspector did not print an OK card: " + first)

        run([os.path.join(scripts, "package_out.py"),
             "--intake", intake, "--skeleton", skeleton_path,
             "--fill", fill_path, "--abc", abc, "--report", report,
             "--validation", validation, "-o", out], dest)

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
