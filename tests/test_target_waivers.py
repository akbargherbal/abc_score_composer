#!/usr/bin/env python3
"""0.3.9 W1: a declared target can be waived, measured and printed."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
PAPER = os.path.join(SCRIPTS, "paper.py")
VALIDATOR = os.path.join(SCRIPTS, "validate_and_inspect.py")
GOOD = os.path.join(BASE, "tests", "fixtures", "craft_good")

sys.path.insert(0, SCRIPTS)


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def brief():
    return {
        "schema": "brief/1",
        "spine": "a warrior cannot cry for his horse, so the song cries for him",
        "parameters": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                       "tempo": 109},
        "lines": [{"id": "B1", "role": "spine", "text": "the horse"}],
        "style_terms": [
            {"term": "melismatic", "status": "kept", "target": "melisma"},
            {"term": "sweeping chorus", "status": "adapted",
             "target": "chorus_lift",
             "why": "the last refrain moves up a step"},
            {"term": "operatic intro", "status": "dropped",
             "why": "the poem opens on a wound",
             "replaced_by": "a bare oud bar"},
        ],
        "targets": {"melisma": 1.4, "chorus_lift": 3},
        "waivers": [],
        "style_decisions": [],
    }


def check_brief(tmp):
    return run([PAPER, "check-brief", tmp])


def card_rows(text):
    rows = {}
    for line in text.splitlines():
        hit = re.match(r"CRAFT\s+(\w+)\s+(PASS|FAIL|WAIVED)\s+(.*)", line)
        if hit:
            rows[hit.group(1)] = {"status": hit.group(2),
                                  "detail": hit.group(3)}
    return rows


def inspect(abc, report, craft=None, *extra):
    args = [VALIDATOR, abc, "--report", report]
    if craft:
        args += ["--craft-out", craft]
    args += list(extra)
    return run(args)


def copy_good(tmp):
    abc = os.path.join(tmp, "song.abc")
    report = os.path.join(tmp, "song.report.json")
    shutil.copy(os.path.join(GOOD, "song.abc"), abc)
    shutil.copy(os.path.join(GOOD, "song.report.json"), report)
    return abc, report


def below_target(report_path):
    data = load(report_path)
    data["meta"]["targets"] = {"melisma": 99.0}
    data["meta"]["intake_targets"] = {"melisma": 99.0}
    write(report_path, data)
    return data


def test_a_below_target_melisma_fails_strict_without_a_waiver():
    with tempfile.TemporaryDirectory() as tmp:
        abc, report = copy_good(tmp)
        below_target(report)
        p = inspect(abc, report, None, "--strict")
        assert p.returncode == 1, p.stdout + p.stderr
        assert "CRAFT melisma" in p.stdout
        assert "FAIL" in p.stdout


def test_a_target_waiver_lifts_the_gate_and_prints_reason_and_value():
    with tempfile.TemporaryDirectory() as tmp:
        abc, report = copy_good(tmp)
        data = below_target(report)
        waiver = {"kind": "target", "name": "melisma",
                  "why": "the poem is syllabic; decoration would be padding"}
        data["meta"]["waivers"] = [waiver]
        data["meta"]["intake_waivers"] = [waiver]
        write(report, data)
        craft = os.path.join(tmp, "craft.json")
        p = inspect(abc, report, craft, "--strict")
        assert p.returncode == 0, p.stdout + p.stderr
        assert "WAIVED melisma:" in p.stdout
        assert "the poem is syllabic" in p.stdout
        assert card_rows(p.stdout)["melisma"]["status"] == "WAIVED"
        saved = load(craft)
        assert saved["targets_waived"][0]["key"] == "melisma"
        assert saved["targets_waived"][0]["why"] == waiver["why"]


def test_a_waiver_without_a_reason_fails_check_brief():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["waivers"] = [{"kind": "target", "name": "chorus_lift",
                            "why": " "}]
        write(os.path.join(tmp, "brief.json"), data)
        p = check_brief(tmp)
        assert p.returncode == 1
        assert "reason" in p.stderr


def test_a_waiver_for_an_undeclared_target_fails_check_brief():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["waivers"] = [{"kind": "target", "name": "call_response",
                            "why": "not declared"}]
        write(os.path.join(tmp, "brief.json"), data)
        p = check_brief(tmp)
        assert p.returncode == 1
        assert "not declared" in p.stderr


def test_a_kept_row_blocks_a_waiver_for_the_same_target():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["waivers"] = [{"kind": "target", "name": "melisma",
                            "why": "cannot reach it"}]
        write(os.path.join(tmp, "brief.json"), data)
        p = check_brief(tmp)
        assert p.returncode == 1
        assert "kept style term" in p.stderr


def test_a_valid_target_waiver_passes_check_brief_and_renders():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["waivers"] = [{"kind": "target", "name": "chorus_lift",
                            "why": "the poem asks for a low refrain"}]
        write(os.path.join(tmp, "brief.json"), data)
        assert check_brief(tmp).returncode == 0
        assert run([PAPER, "render-brief", tmp]).returncode == 0
        page = open(os.path.join(tmp, "brief.md"), encoding="utf-8").read()
        assert "target: chorus_lift" in page
        assert "the poem asks for a low refrain" in page


def test_an_edited_target_waiver_fails_strict():
    with tempfile.TemporaryDirectory() as tmp:
        abc, report = copy_good(tmp)
        data = below_target(report)
        waiver = {"kind": "target", "name": "melisma", "why": "original"}
        data["meta"]["waivers"] = [waiver]
        data["meta"]["intake_waivers"] = [waiver]
        data["meta"]["waivers"] = [
            {"kind": "target", "name": "melisma", "why": "rewritten later"}]
        write(report, data)
        p = inspect(abc, report, None, "--strict")
        assert p.returncode == 1
        assert "warrant edited" in p.stdout


def test_compile_carries_both_waiver_lists_into_the_report():
    with tempfile.TemporaryDirectory() as tmp:
        skel = load(os.path.join(BASE, "assets",
                                 "example_blueprint_skeleton.json"))
        waivers = [{"kind": "test", "name": "tessitura", "why": "a qasida"},
                   {"kind": "target", "name": "melisma", "why": "syllabic"}]
        skel["meta"]["waivers"] = waivers
        skel["meta"]["intake_waivers"] = waivers
        skel_path = os.path.join(tmp, "skel.json")
        write(skel_path, skel)
        report = os.path.join(tmp, "song.report.json")
        p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                 "--skeleton", skel_path,
                 "--fill", os.path.join(BASE, "assets", "example_fill.json"),
                 "-o", os.path.join(tmp, "song.abc"),
                 "--report", report,
                 "--validation-out", os.path.join(tmp, "validation.abc"),
                 "--intake", os.path.join(BASE, "assets", "example_intake.json")])
        assert p.returncode == 0, p.stdout + p.stderr
        meta = load(report)["meta"]
        assert meta["waivers"] == waivers
        assert meta["intake_waivers"] == waivers


def test_a_real_test_waiver_reaches_the_inspector():
    with tempfile.TemporaryDirectory() as tmp:
        skel = load(os.path.join(BASE, "assets",
                                 "example_blueprint_skeleton.json"))
        waivers = [{"kind": "test", "name": "tessitura", "why": "a qasida"}]
        skel["meta"]["waivers"] = waivers
        skel["meta"]["intake_waivers"] = waivers
        skel_path = os.path.join(tmp, "skel.json")
        write(skel_path, skel)
        abc = os.path.join(tmp, "song.abc")
        report = os.path.join(tmp, "song.report.json")
        p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                 "--skeleton", skel_path,
                 "--fill", os.path.join(BASE, "assets", "example_fill.json"),
                 "-o", abc, "--report", report,
                 "--validation-out", os.path.join(tmp, "validation.abc"),
                 "--intake", os.path.join(BASE, "assets", "example_intake.json")])
        assert p.returncode == 0, p.stdout + p.stderr
        p = inspect(abc, report, None)
        assert p.returncode == 0, p.stdout + p.stderr
        assert card_rows(p.stdout)["tessitura"]["status"] == "WAIVED"
        assert "a qasida" in p.stdout


def test_a_waived_max_phrase_target_lifts_its_flag():
    """max_phrase_seconds reports as max_phrase_ok; the waiver must match."""
    with tempfile.TemporaryDirectory() as tmp:
        abc, report = copy_good(tmp)
        data = load(report)
        data["meta"]["targets"] = {"max_phrase_seconds": 0}
        data["meta"]["intake_targets"] = {"max_phrase_seconds": 0}
        waiver = {"kind": "target", "name": "max_phrase_seconds",
                  "why": "one long breath is the point"}
        data["meta"]["waivers"] = [waiver]
        data["meta"]["intake_waivers"] = [waiver]
        write(report, data)
        p = inspect(abc, report, None, "--strict")
        assert p.returncode == 0, p.stdout + p.stderr
        assert "WAIVED max_phrase_seconds:" in p.stdout


def test_the_package_gate_refuses_fail_and_accepts_waived():
    import package_out
    with tempfile.TemporaryDirectory() as tmp:
        write(os.path.join(tmp, "craft.json"), {
            "tests": [{"test": "melisma", "status": "fail",
                       "detail": "below target"}]})
        assert package_out.craft_reason(tmp, None) is not None
        write(os.path.join(tmp, "craft.json"), {
            "tests": [{"test": "melisma", "status": "waived",
                       "detail": "below target", "why": "the poem is syllabic"}]})
        assert package_out.craft_reason(tmp, None) is None
