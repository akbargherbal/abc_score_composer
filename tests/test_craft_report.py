#!/usr/bin/env python3
"""0.3.5 W3: the five ear tests are a report, not a mood.

The reviewed fixture is the point: it must fail the faults the owner heard and
pass what the owner heard as real. A corrected fixture must pass all five.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VALIDATOR = os.path.join(BASE, "scripts", "validate_and_inspect.py")
REVIEW = os.path.join(BASE, "tests", "fixtures", "review_0_3_4")
GOOD = os.path.join(BASE, "tests", "fixtures", "craft_good")
GOOD_ABC = os.path.join(GOOD, "song.abc")
GOOD_REPORT = os.path.join(GOOD, "song.report.json")


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def card_rows(text: str) -> dict[str, dict]:
    rows = {}
    for line in text.splitlines():
        hit = re.match(r"CRAFT\s+(\w+)\s+(PASS|BELOW|WAIVED)\s+(.*)", line)
        if hit:
            rows[hit.group(1)] = {"status": hit.group(2),
                                  "detail": hit.group(3)}
    return rows


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def copy_good(tmp: str) -> tuple[str, str, str]:
    abc = os.path.join(tmp, "song.abc")
    report = os.path.join(tmp, "song.report.json")
    shutil.copy(GOOD_ABC, abc)
    shutil.copy(GOOD_REPORT, report)
    return abc, report, os.path.join(tmp, "craft.json")


def inspect(abc, report, craft=None, *extra):
    args = [VALIDATOR, abc, "--report", report]
    if craft:
        args += ["--craft-out", craft]
    args += list(extra)
    return run(args)


def test_the_reviewed_pack_fails_the_faults_the_owner_heard():
    with tempfile.TemporaryDirectory() as tmp:
        craft = os.path.join(tmp, "craft.json")
        p = inspect(os.path.join(REVIEW, "song.abc"),
                    os.path.join(REVIEW, "song.report.json"), craft)
        assert p.returncode == 0, p.stderr
        assert "NOTATION OK" in p.stdout
        assert "CRAFT not checked" not in p.stdout
        rows = card_rows(p.stdout)
        assert rows["phrasing"]["status"] == "BELOW"
        assert rows["variation"]["status"] == "BELOW"
        assert rows["counterpoint"]["status"] == "BELOW"
        assert rows["tessitura"]["status"] == "PASS"
        assert rows["climax"]["status"] == "PASS"
        assert rows["melisma"]["status"] == "BELOW"
        assert "1.08 notes per syllable" in rows["melisma"]["detail"]
        assert "0.65 distinct bars" in rows["variation"]["detail"]
        assert "3 pass / 4 below / 0 waived" in p.stdout

        data = load(craft)
        assert data["schema"] == "craft/1"
        assert data["checked"] is True
        assert data["summary"] == {"pass": 3, "below": 4, "waived": 0}
        assert {row["test"] for row in data["tests"]} >= {
            "phrasing", "tessitura", "variation", "counterpoint", "climax",
            "melisma", "chorus_lift"}


def test_the_reviewed_pack_reports_below_strict_without_failing():
    p = inspect(os.path.join(REVIEW, "song.abc"),
                os.path.join(REVIEW, "song.report.json"), None, "--strict")
    assert p.returncode == 0, p.stdout + p.stderr
    assert "BELOW" in p.stdout


def test_the_corrected_pack_passes_every_test_and_target():
    with tempfile.TemporaryDirectory() as tmp:
        craft = os.path.join(tmp, "craft.json")
        p = inspect(GOOD_ABC, GOOD_REPORT, craft, "--strict")
        assert p.returncode == 0, p.stdout + p.stderr
        rows = card_rows(p.stdout)
        assert set(rows) >= {"phrasing", "tessitura", "variation",
                             "counterpoint", "climax", "melisma"}
        assert all(row["status"] == "PASS" for row in rows.values())
        assert "1 returning cell(s)" in rows["variation"]["detail"]
        assert "eligible section(s) checked" in rows["counterpoint"]["detail"]
        assert load(craft)["summary"] == {"pass": 7, "below": 0, "waived": 0}


def test_the_good_pack_reports_one_return():
    with tempfile.TemporaryDirectory() as tmp:
        craft = os.path.join(tmp, "craft.json")
        p = inspect(GOOD_ABC, GOOD_REPORT, craft)
        assert p.returncode == 0, p.stdout + p.stderr
        rows = card_rows(p.stdout)
        assert rows["variation"]["status"] == "PASS"
        assert "returning cell(s)" in rows["variation"]["detail"]
        data = load(craft)
        returns = data["read_back"]["return"]["returns"]
        assert returns, "the good fixture needs one returning cell"
        assert any(row.get("tail_changed") or row.get("pitch_changed")
                   for row in returns)


def test_a_pack_without_a_return_fails_variation():
    with tempfile.TemporaryDirectory() as tmp:
        abc, report, craft = copy_good(tmp)
        with open(abc, encoding="utf-8") as f:
            text = f.read()
        # Restore the old chorus rhythm: the returning cell is gone, but the
        # distinct-bar ratio is still high.
        with open(abc, "w", encoding="utf-8") as f:
            f.write(text.replace("c16|c4c12|", "c6c2c8|c6c4c6|", 1))
        p = inspect(abc, report, craft)
        assert p.returncode == 0, p.stdout + p.stderr
        rows = card_rows(p.stdout)
        assert rows["variation"]["status"] == "BELOW"
        assert "0 returning cell(s)" in rows["variation"]["detail"]
        assert "0.98 distinct bars" in rows["variation"]["detail"]


def test_a_bare_abc_says_not_checked_and_does_not_gate():
    p = run([VALIDATOR, os.path.join(BASE, "tests", "fixtures", "good",
                                     "s00.abc"), "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "CRAFT not checked (no report)" in p.stdout
    assert "NOTATION OK" in p.stdout


def test_a_waiver_lifts_one_fail_and_prints_the_reason():
    with tempfile.TemporaryDirectory() as tmp:
        abc, report, craft = copy_good(tmp)
        with open(abc, encoding="utf-8") as f:
            text = f.read()
        # Remove the two full-bar vocal rests: phrasing now fails; the other
        # tests do not depend on those bars.
        with open(abc, "w", encoding="utf-8") as f:
            f.write(text.replace("z16", "G16"))
        data = load(report)
        data["meta"]["waivers"] = [
            {"kind": "test", "name": "phrasing",
             "why": "the owner asked for no stop in the chorus"}]
        data["meta"]["intake_waivers"] = data["meta"]["waivers"]
        write(report, data)

        p = inspect(abc, report, craft, "--strict")
        assert p.returncode == 0, p.stdout + p.stderr
        rows = card_rows(p.stdout)
        assert rows["phrasing"]["status"] == "WAIVED"
        assert "no stop in the chorus" in rows["phrasing"]["detail"]
        row = next(row for row in load(craft)["tests"]
                   if row["test"] == "phrasing")
        assert row["status"] == "waived"
        assert row["why"] == "the owner asked for no stop in the chorus"


def test_an_edited_target_or_waiver_is_reported_not_gated():
    with tempfile.TemporaryDirectory() as tmp:
        abc, report, craft = copy_good(tmp)
        data = load(report)
        data["meta"]["targets"]["melisma"] = 2.0
        write(report, data)
        p = inspect(abc, report, craft, "--strict")
        assert p.returncode == 0, p.stdout + p.stderr
        assert "TARGET edited" in p.stdout

    with tempfile.TemporaryDirectory() as tmp:
        abc, report, craft = copy_good(tmp)
        data = load(report)
        data["meta"]["waivers"] = [
            {"kind": "test", "name": "phrasing", "why": "added later"}]
        write(report, data)
        p = inspect(abc, report, craft, "--strict")
        assert p.returncode == 0, p.stdout + p.stderr
        assert "warrant edited" in p.stdout


def test_changing_leftover_beats_alone_does_not_change_the_craft_gate():
    with tempfile.TemporaryDirectory() as tmp:
        abc, report, craft = copy_good(tmp)
        baseline = inspect(abc, report, craft, "--strict")
        assert baseline.returncode == 0, baseline.stdout + baseline.stderr
        before = load(craft)
        data = load(report)
        for row in data.get("line_map") or []:
            row["leftover_beats"] = 99.0
        write(report, data)
        changed_craft = os.path.join(tmp, "craft2.json")
        p = inspect(abc, report, changed_craft, "--strict")
        assert p.returncode == 0, p.stdout + p.stderr
        after = load(changed_craft)
        assert after["summary"] == before["summary"]
        assert [(row["test"], row["status"]) for row in after["tests"]] == (
            [(row["test"], row["status"]) for row in before["tests"]])


def test_craft_json_is_written_beside_the_report():
    with tempfile.TemporaryDirectory() as tmp:
        craft = os.path.join(tmp, "10_craft.json")
        p = inspect(GOOD_ABC, GOOD_REPORT, craft)
        assert p.returncode == 0, p.stderr
        data = load(craft)
        assert data["summary"]["pass"] == 7
        assert data["abc2midi"]["available"] in (True, False)
