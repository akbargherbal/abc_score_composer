#!/usr/bin/env python3
"""0.3.5 W7: the five read-back answers are measured, not asserted."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
sys.path.insert(0, os.path.join(BASE, "tests"))
from test_form_plan import reviewed_shape, song_with_shape  # noqa: E402
from test_plan import fill_plan  # noqa: E402

PAPER = os.path.join(SCRIPTS, "paper.py")
REVIEW = os.path.join(BASE, "tests", "fixtures", "review_0_3_4")
GOOD = os.path.join(BASE, "tests", "fixtures", "craft_good")
ASSETS = os.path.join(BASE, "assets")
sys.path.insert(0, SCRIPTS)
from craft_checks import read_back_metrics  # noqa: E402
from validate_and_inspect import parse_abc  # noqa: E402


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def song_with_craft(tmp, base=REVIEW):
    song_with_shape(tmp, 112, 265, reviewed_shape(40))
    run([PAPER, "form-plan", tmp, "--apply"])
    run([PAPER, "plan", tmp])
    fill_plan(tmp)
    craft = os.path.join(tmp, "craft.json")
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
             os.path.join(base, "song.abc"),
             "--report", os.path.join(base, "song.report.json"),
             "--craft-out", craft])
    assert p.returncode == 0, p.stderr
    return craft


def test_the_readback_is_written_from_the_measured_craft():
    with tempfile.TemporaryDirectory() as tmp:
        craft = song_with_craft(tmp)
        p = run([PAPER, "measure-readback", tmp, "--craft", craft])
        assert p.returncode == 0, p.stderr
        data = load(os.path.join(tmp, "read_back.json"))
        assert data["measured"] is True
        answers = {a["question"]: a for a in data["answers"]}
        assert set(answers) == {"stop", "height", "return", "second_line",
                                "peak"}
        assert answers["height"]["measured"]["means"]["verse_2"] == 67.6
        assert "+1.4 st" in answers["height"]["text"]
        assert answers["peak"]["measured"]["bar"] == 45
        assert "bar 45" in answers["peak"]["text"]
        assert "READ-BACK stop" in p.stdout
        accounting = answers["stop"]["measured"]["line_accounting"]
        assert accounting
        for row in accounting:
            assert {"line", "syllables", "sung_beats", "box_beats",
                    "leftover_beats"} <= set(row)
            assert abs((row["box_beats"] - row["sung_beats"])
                       - row["leftover_beats"]) < 1e-3


def test_read_back_md_has_the_per_line_table_and_no_breath_claim():
    with tempfile.TemporaryDirectory() as tmp:
        craft = song_with_craft(tmp)
        p = run([PAPER, "measure-readback", tmp, "--craft", craft])
        assert p.returncode == 0, p.stderr
        assert "breath" not in p.stdout.lower()
        assert "end with a rest" not in p.stdout
        p = run([PAPER, "render", tmp])
        assert p.returncode == 0, p.stderr
        with open(os.path.join(tmp, "read_back.md"), encoding="utf-8") as f:
            page = f.read()
        assert "## Per-line accounting" in page
        assert "| Line | Syllables | Sung beats | Box beats | Leftover beats |" in page
        stop = [line for line in page.splitlines() if "**Stop**" in line][0]
        assert "per-line table" in stop
        assert "breath" not in stop.lower()
        assert "end with a rest" not in stop
        data = load(os.path.join(tmp, "read_back.json"))
        stop_answer = [a for a in data["answers"]
                       if a["question"] == "stop"][0]
        assert stop_answer["measured"]["line_accounting"]
        for row in stop_answer["measured"]["line_accounting"]:
            assert {"syllables", "sung_beats", "box_beats",
                    "leftover_beats"} <= set(row)


def test_a_hand_edited_number_fails_the_check():
    with tempfile.TemporaryDirectory() as tmp:
        craft = song_with_craft(tmp)
        run([PAPER, "measure-readback", tmp, "--craft", craft])
        path = os.path.join(tmp, "read_back.json")
        data = load(path)
        for answer in data["answers"]:
            if answer["question"] == "height":
                answer["measured"]["chorus_lift"] = 9.0
        write(path, data)
        p = run([PAPER, "check", tmp, "--craft", craft])
        assert p.returncode == 1
        assert "read-back height does not match" in p.stderr


def test_an_explanation_is_allowed_on_a_fail_and_refused_on_a_pass():
    with tempfile.TemporaryDirectory() as tmp:
        craft = song_with_craft(tmp)
        run([PAPER, "measure-readback", tmp, "--craft", craft])
        path = os.path.join(tmp, "read_back.json")
        data = load(path)
        for answer in data["answers"]:
            if answer["question"] == "stop":
                answer["explain"] = "the style asked for a through line"
            if answer["question"] == "height":
                answer["explain"] = "the chorus is not higher"
        write(path, data)
        p = run([PAPER, "check", tmp, "--craft", craft])
        assert p.returncode == 1
        assert "read-back height: explain is allowed only on a fail" in p.stderr
        for answer in data["answers"]:
            answer.pop("explain", None)
        write(path, data)
        p = run([PAPER, "check", tmp, "--craft", craft])
        assert p.returncode == 0, p.stderr


def test_a_measured_answer_is_labelled_bar_or_measured_not_admission():
    with tempfile.TemporaryDirectory() as tmp:
        craft = song_with_craft(tmp)
        run([PAPER, "measure-readback", tmp, "--craft", craft])
        data = load(os.path.join(tmp, "read_back.json"))
        answers = {a["question"]: a for a in data["answers"]}
        assert answers["peak"]["bar"] == 45
        assert "bar" not in answers["stop"]
        p = run([PAPER, "render", tmp])
        assert p.returncode == 0, p.stderr
        with open(os.path.join(tmp, "read_back.md"), encoding="utf-8") as f:
            page = f.read()
        assert "(admission)" not in page
        peak = [line for line in page.splitlines() if "Peak" in line][0]
        assert "(bar 45)" in peak
        stop = [line for line in page.splitlines() if "Stop" in line][0]
        assert "(measured)" in stop


def test_a_hand_written_answer_with_no_bar_is_still_an_admission():
    with tempfile.TemporaryDirectory() as tmp:
        craft = song_with_craft(tmp)
        run([PAPER, "measure-readback", tmp, "--craft", craft])
        p = run([PAPER, "add", "readback", "--song-dir", tmp,
                 "--question", "stop",
                 "--text", "the voice stops after the last line"])
        assert p.returncode == 0, p.stderr
        run([PAPER, "render", tmp])
        with open(os.path.join(tmp, "read_back.md"), encoding="utf-8") as f:
            page = f.read()
        stop = [line for line in page.splitlines() if "Stop" in line][0]
        assert "(admission)" in stop


def test_the_good_pack_reads_back_as_a_pass():
    with tempfile.TemporaryDirectory() as tmp:
        song_with_shape(tmp, 112, 265, reviewed_shape(40))
        craft = os.path.join(tmp, "craft.json")
        p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
                 os.path.join(GOOD, "song.abc"),
                 "--report", os.path.join(GOOD, "song.report.json"),
                 "--craft-out", craft])
        assert p.returncode == 0
        p = run([PAPER, "measure-readback", tmp, "--craft", craft])
        assert p.returncode == 0, p.stderr
        data = load(os.path.join(tmp, "read_back.json"))
        peak = [a for a in data["answers"] if a["question"] == "peak"][0]
        assert "bar 30" in peak["text"]
        assert "unique" in peak["text"]
        ret = [a for a in data["answers"] if a["question"] == "return"][0]
        assert "returning cell(s)" in ret["text"]
        second = [a for a in data["answers"]
                  if a["question"] == "second_line"][0]
        assert "with an instrument line" in second["text"]


def test_the_shipped_craft_example_reports_per_line_accounting():
    with tempfile.TemporaryDirectory() as tmp:
        abc = os.path.join(tmp, "song.abc")
        report_path = os.path.join(tmp, "song.report.json")
        p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                 "--skeleton", os.path.join(
                     ASSETS, "example_craft_blueprint_skeleton.json"),
                 "--fill", os.path.join(ASSETS, "example_craft_fill.json"),
                 "--intake", os.path.join(ASSETS, "example_craft_intake.json"),
                 "-o", abc, "--report", report_path])
        assert p.returncode == 0, p.stdout + p.stderr
        parsed = parse_abc(abc)
        report = load(report_path)
        sections = [{"label": row.get("id") or row.get("kind"),
                     "start_bar": row.get("start_bar"),
                     "bars": row.get("bars")}
                    for row in report["sections"]]
        measured = read_back_metrics(parsed["voices"].get("Vocal") or [],
                                     parsed["voices"].get("Ins") or [],
                                     sections, report)
        accounting = measured["stop"]["line_accounting"]
        assert measured["stop"]["lines"] == 6
        assert len(accounting) == 6
        by_line = {row["line"]: row for row in accounting}
        for row in report["line_map"]:
            got = by_line[row["line"]]
            assert got["syllables"] == row["syllables"]
            assert got["sung_beats"] == row["sung_beats"]
            assert got["box_beats"] == row["box_beats"]
            assert got["leftover_beats"] == row["leftover_beats"]
            assert abs((got["box_beats"] - got["sung_beats"])
                       - got["leftover_beats"]) < 1e-3
        assert by_line["verse_1.L1"]["leftover_beats"] == 0.75


def test_old_line_map_rows_get_a_fallback_accounting():
    def bar(midi):
        return {"events": ([{"type": "note", "midi": midi, "dur": 1}]
                           if midi is not None else []),
                "beats": 4}

    v_bars = [bar(60), bar(62), bar(64), bar(None)]
    report = {"line_map": [
        {"line": "L1", "section": "verse_1", "start_bar": 1, "bars": 1,
         "lyric_count": 1, "end_bar": 1, "end_rest": 0.0},
        {"line": "L2", "section": "verse_1", "start_bar": 2, "bars": 1,
         "lyric_count": 1, "end_bar": 2, "end_rest": 0.0},
        {"line": "L3", "section": "verse_1", "start_bar": 4, "bars": 1,
         "lyric_count": 0, "end_bar": 4, "end_rest": 0.0},
    ]}
    measured = read_back_metrics(v_bars, [], [{"label": "verse 1",
                                               "start_bar": 1,
                                               "bars": 4}], report)
    accounting = measured["stop"]["line_accounting"]
    assert measured["stop"]["lines"] == 3
    assert len(accounting) == 3
    assert accounting[0]["syllables"] == 1
    assert accounting[0]["sung_beats"] == 1.0
    assert accounting[0]["box_beats"] == 4.0
    assert accounting[0]["leftover_beats"] == 3.0
