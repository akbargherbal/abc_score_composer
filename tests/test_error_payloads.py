#!/usr/bin/env python3
"""Mechanical errors are compact, bounded and leave no partial output."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from test_e2e_acceptance import BASE, SCRIPTS, build_pipeline, run


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def block_has_fields(text: str):
    for field in ("file:", "where:", "expected:", "actual:", "rerun:"):
        assert field in text, (field, text)


def test_author_fill_error_block_names_melody_and_writes_nothing(tmp_path):
    got = build_pipeline(str(tmp_path))
    root = got["song"]
    melody = load(os.path.join(root, "melody.json"))
    first = next(iter(melody["lines"]))
    melody["lines"][first]["pitches"] = []
    bad = os.path.join(root, "bad_melody.json")
    with open(bad, "w", encoding="utf-8") as f:
        json.dump(melody, f)
    out = os.path.join(root, "bad_fill.json")
    p = run([os.path.join(SCRIPTS, "author_fill.py"),
             "--skeleton", os.path.join(root, "blueprint_skeleton.json"),
             "--melody", bad,
             "--intake", os.path.join(root, "intake.json"),
             "--out", out])
    assert p.returncode != 0
    assert not os.path.exists(out)
    block_has_fields(p.stderr)
    assert bad in p.stderr
    assert "author_fill.py" in p.stderr.splitlines()[-1]


def test_write_ins_error_block_names_section_and_leaves_fill_untouched(tmp_path):
    got = build_pipeline(str(tmp_path))
    root = got["song"]
    fill_path = os.path.join(root, "fill.json")
    before = Path(fill_path).read_bytes()
    spec = load(os.path.join(root, "ins.json"))
    first_section = spec["sections"][next(iter(spec["sections"]))]
    first_rule = first_section[0] if isinstance(first_section, list) else first_section
    first_rule["on"] = "nowhere"
    with open(os.path.join(root, "ins.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f)
    p = run([os.path.join(SCRIPTS, "write_ins.py"), "--song-dir", root])
    assert p.returncode != 0
    assert Path(fill_path).read_bytes() == before
    block_has_fields(p.stderr)
    assert "ins.json" in p.stderr
    assert "write_ins.py" in p.stderr.splitlines()[-1]


def test_compile_failure_writes_no_abc_or_report_and_prints_block(tmp_path):
    skeleton = os.path.join(BASE, "assets", "example_blueprint_skeleton.json")
    fill = load(os.path.join(BASE, "assets", "example_fill.json"))
    fill["fill"]["intro"][0][0] = "1:1"
    bad_fill = str(tmp_path / "bad_fill.json")
    with open(bad_fill, "w", encoding="utf-8") as f:
        json.dump(fill, f)
    abc = str(tmp_path / "song.abc")
    report = str(tmp_path / "song.report.json")
    p = run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", skeleton, "--fill", bad_fill,
             "--intake", os.path.join(BASE, "assets", "example_intake.json"),
             "-o", abc, "--report", report, "--strict"])
    assert p.returncode == 1
    assert not os.path.exists(abc)
    assert not os.path.exists(report)
    block_has_fields(p.stderr)
    assert bad_fill in p.stderr


def test_validate_failure_caps_five_errors_and_writes_no_report(tmp_path):
    abc = tmp_path / "bad.abc"
    abc.write_text(
        "X:1\nM:4/4\nL:1/16\nQ:1/4=100\nK:Dm\n"
        "V:Vocal\n" + "D8|" * 8 + "\n"
        "V:Ins\n" + "D8|" * 8 + "\n", encoding="utf-8")
    compact = tmp_path / "report.json"
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), str(abc),
             "--abc2midi", "none", "--compact-out", str(compact)])
    assert p.returncode != 0
    assert not compact.exists()
    lines = p.stdout.splitlines()
    assert "ERRORS" in lines
    shown = [line for line in lines if line.startswith("  [")]
    assert 0 < len(shown) <= 5, shown
    assert any("more errors" in line for line in lines)
    assert lines[-1].startswith("next: fix "), lines[-1]
    assert any(line.startswith("RERUN ") for line in lines)


def test_validate_pass_ends_with_next_package():
    abc = os.path.join(BASE, "assets", "example_song.abc")
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc,
             "--abc2midi", "none"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert p.stdout.splitlines()[-1] == "next: package"


def test_package_failure_writes_no_zip_or_tmp_and_prints_block(tmp_path):
    from test_package_out import make_delivery_song
    song = make_delivery_song(str(tmp_path))
    os.remove(os.path.join(song, "report.json"))
    out = str(tmp_path / "out.zip")
    p = run([os.path.join(SCRIPTS, "package_out.py"),
             "--song-dir", song, "-o", out])
    assert p.returncode != 0
    assert not os.path.exists(out)
    assert not os.path.exists(out + ".tmp")
    block_has_fields(p.stderr)
    assert "package_out.py" in p.stderr.splitlines()[-1]


def test_write_ins_reports_multiple_cell_errors_in_one_block(tmp_path):
    got = build_pipeline(str(tmp_path))
    root = got["song"]
    spec = load(os.path.join(root, "ins.json"))
    names = list(spec["cells"])
    spec["cells"][names[0]] = ["z1"]
    spec["cells"][names[1]] = ["z2"]
    with open(os.path.join(root, "ins.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f)
    p = run([os.path.join(SCRIPTS, "write_ins.py"), "--song-dir", root])
    assert p.returncode != 0
    block_has_fields(p.stderr)
    assert names[0] in p.stderr and names[1] in p.stderr
    assert p.stderr.count("needs degree:beats") >= 2


def test_author_fill_rejects_octave_prefix_before_writing(tmp_path):
    got = build_pipeline(str(tmp_path))
    root = got["song"]
    melody = load(os.path.join(root, "melody.json"))
    first = next(iter(melody["lines"]))
    melody["lines"][first]["pitches"][0] = "+1"
    bad = os.path.join(root, "bad_melody.json")
    with open(bad, "w", encoding="utf-8") as f:
        json.dump(melody, f)
    out = os.path.join(root, "bad_fill.json")
    p = run([os.path.join(SCRIPTS, "author_fill.py"),
             "--skeleton", os.path.join(root, "blueprint_skeleton.json"),
             "--melody", bad,
             "--intake", os.path.join(root, "intake.json"),
             "--out", out])
    assert p.returncode != 0
    assert not os.path.exists(out)
    assert "bad degree '+1'" in p.stderr
    block_has_fields(p.stderr)
