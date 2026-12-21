#!/usr/bin/env python3
"""0.3.14 W6: every kept example is current and passes the commands it teaches."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def compile_asset(name):
    tmp = tempfile.mkdtemp(prefix="abc_example_")
    abc = os.path.join(tmp, "song.abc")
    report = os.path.join(tmp, "song.report.json")
    validation = os.path.join(tmp, "song.validation.abc")
    p = run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", os.path.join(ASSETS,
                                        f"{name}_blueprint_skeleton.json"),
             "--fill", os.path.join(ASSETS, f"{name}_fill.json"),
             "--intake", os.path.join(ASSETS, f"{name}_intake.json"),
             "-o", abc, "--report", report,
             "--validation-out", validation, "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    return abc, report


def test_live_docs_and_assets_have_no_stale_example_schema():
    files = [os.path.join(BASE, "README.md"),
             os.path.join(BASE, "SKILL.md")]
    for folder in ("references", "agents"):
        files += [os.path.join(BASE, folder, f)
                  for f in os.listdir(os.path.join(BASE, folder))
                  if f.endswith(".md")]
    for path in files:
        text = open(path, encoding="utf-8").read()
        assert not re.search(r'"schema"\s*:\s*"ins/1"', text), path
        assert not re.search(r'"line_bars"\s*:\s*\d+\s*[,}]', text), path
        assert "one rule per skeleton section" not in text or "ins/2" in text, path
    for name in os.listdir(ASSETS):
        if not name.endswith(".json"):
            continue
        text = open(os.path.join(ASSETS, name), encoding="utf-8").read()
        assert not re.search(r'"schema"\s*:\s*"ins/1"', text), name
        if '"line_bars"' in text:
            assert not re.search(r'"line_bars"\s*:\s*\d+', text), name


def test_example_blueprint_compiles_validates_and_passes_audit_hard_rows():
    abc, report = compile_asset("example")
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc,
             "--report", report, "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc,
             "--report", report, "--max-seconds", "299", "--maqam", "kurd",
             "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "AUDIT HARD" in p.stdout
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
             os.path.join(ASSETS, "example_song.abc"),
             "--max-seconds", "299", "--maqam", "kurd", "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "AUDIT HARD" in p.stdout


def test_example_craft_compiles_validates_passes_craft_and_audit_truth():
    abc, report = compile_asset("example_craft")
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc,
             "--report", report, "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "CRAFT 5 pass / 0 below / 0 waived" in p.stdout
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc,
             "--report", report, "--max-seconds", "299", "--maqam", "kurd",
             "--strict"])
    # The folded rows still count only real vocal notes; this example's final
    # sung note is F, so the tonic row reports FAIL without blocking.
    assert p.returncode == 0, p.stdout + p.stderr
    assert "vocal stays in kurd" in p.stdout
    assert "ends on the tonic" in p.stdout
    assert "FAIL" in p.stdout


def test_vocal_craft_gap_example_is_current_ins2_with_explicit_rest():
    text = open(os.path.join(BASE, "references", "vocal_craft.md"),
                encoding="utf-8").read()
    assert '"schema": "ins/2"' in text
    assert '"on": "vocal_gaps"' in text
    assert "r:1" in text
    old = '"voc": "1:1 b2:1", "ins": "rest"'
    assert old not in text


def test_paper_brief_example_validates_with_current_rules():
    text = open(os.path.join(BASE, "references", "paper.md"), encoding="utf-8").read()
    block = text.split("## The brief", 1)[1]
    match = re.search(r"```json\n(\{.*?\})\n```", block, re.S)
    assert match, "paper.md brief example not found"
    brief = json.loads(match.group(1))
    sys.path.insert(0, SCRIPTS)
    import paper
    paper.validate_brief(brief, require_parameters=True, require_duration=True, require_style=True)
