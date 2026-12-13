#!/usr/bin/env python3
"""0.3.5 W6: plan.json is committed before the fill and checked against it."""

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

PAPER = os.path.join(SCRIPTS, "paper.py")


def run(args, check=False):
    p = subprocess.run([sys.executable] + args, capture_output=True,
                       text=True, cwd=BASE)
    if check and p.returncode != 0:
        raise AssertionError(f"{args}\n{p.stdout}\n{p.stderr}")
    return p


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def song(tmp, tempo=112, ceiling=265):
    song_with_shape(tmp, tempo, ceiling, reviewed_shape(40))
    run([PAPER, "form-plan", tmp, "--apply"], check=True)
    return tmp


def fill_plan(tmp):
    path = os.path.join(tmp, "plan.json")
    plan = load(path)
    for sec in plan["sections"]:
        sec["mean_pitch"] = 66
    for line in plan["lines"]:
        line["cadence"] = "open"
        line["end_degree"] = "5"
    plan["hook"] = {"bars": [1, 2, 3, 4],
                    "statements": [{"bar": 1, "change": "none"}]}
    plan["climax"] = {"bar": 60, "prepared_by": "verse_2"}
    write(path, plan)
    return plan


def test_plan_writes_every_section_and_line():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        p = run([PAPER, "plan", tmp])
        assert p.returncode == 0, p.stderr
        plan = load(os.path.join(tmp, "plan.json"))
        shape = load(os.path.join(tmp, "shape.json"))
        scan = load(os.path.join(tmp, "lyrics_scan.json"))
        assert plan["schema"] == "plan/1"
        assert [s["id"] for s in plan["sections"]] == [
            s["id"] for s in shape["sections"]]
        assert all(s["mean_pitch"] is None for s in plan["sections"])
        assert [line["id"] for line in plan["lines"]] == [
            row["id"] for row in scan["lines"]]
        assert all(line["cadence"] == "" for line in plan["lines"])
        assert "mean_pitch is optional" in p.stdout


def test_an_empty_template_fails_with_the_missing_fields():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        run([PAPER, "plan", tmp], check=True)
        p = run([PAPER, "check", tmp, "--require-plan"])
        assert p.returncode == 1
        assert "texture is empty" not in p.stderr  # scaffold fills it
        assert "cadence is empty" in p.stderr
        assert "hook.bars is empty" in p.stderr
        assert "climax bar None" in p.stderr


def test_a_plan_with_no_stated_mean_passes_the_schema_check():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        run([PAPER, "plan", tmp], check=True)
        fill_plan(tmp)
        path = os.path.join(tmp, "plan.json")
        plan = load(path)
        for sec in plan["sections"]:
            sec["mean_pitch"] = None
        write(path, plan)
        p = run([PAPER, "check", tmp, "--require-plan"])
        assert p.returncode == 0, p.stderr
        assert "[check] plan ok" in p.stdout


def test_the_schema_check_still_names_a_missing_texture_and_hook():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        run([PAPER, "plan", tmp], check=True)
        fill_plan(tmp)
        path = os.path.join(tmp, "plan.json")
        plan = load(path)
        plan["sections"][0]["texture"] = ""
        plan["sections"][1]["second_voice"] = "hum"
        plan["lines"][0]["cadence"] = ""
        plan["lines"][1]["end_degree"] = "8"
        write(path, plan)
        p = run([PAPER, "check", tmp, "--require-plan"])
        assert p.returncode == 1
        assert "texture is empty" in p.stderr
        assert "second_voice is not" in p.stderr
        assert "cadence is empty" in p.stderr
        assert "is not a degree" in p.stderr


def test_a_filled_plan_passes_the_schema_check():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        run([PAPER, "plan", tmp], check=True)
        fill_plan(tmp)
        p = run([PAPER, "check", tmp, "--require-plan"])
        assert p.returncode == 0, p.stderr
        assert "[check] plan ok" in p.stdout


def test_require_plan_refuses_a_missing_file():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        p = run([PAPER, "check", tmp, "--require-plan"])
        assert p.returncode == 1
        assert "plan.json is required but missing" in p.stderr
        p = run([PAPER, "check", tmp])
        assert p.returncode == 0, p.stderr
        assert "plan ok" not in p.stdout


def test_a_bad_line_id_and_a_bar_outside_the_song_fail():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        run([PAPER, "plan", tmp], check=True)
        plan = fill_plan(tmp)
        plan["lines"][0]["id"] = "verse_9.L1"
        plan["hook"]["bars"] = [121]
        write(os.path.join(tmp, "plan.json"), plan)
        p = run([PAPER, "check", tmp, "--require-plan"])
        assert p.returncode == 1
        assert "is not in lyrics_scan.json" in p.stderr
        assert "outside 1..120" in p.stderr


def test_plan_does_not_overwrite_a_filled_file_without_force():
    with tempfile.TemporaryDirectory() as tmp:
        song(tmp)
        run([PAPER, "plan", tmp], check=True)
        fill_plan(tmp)
        p = run([PAPER, "plan", tmp])
        assert p.returncode == 1
        assert "exists; edit it or use --force" in p.stderr
        assert load(os.path.join(tmp, "plan.json"))["sections"][0][
            "mean_pitch"] == 66


REVIEW = os.path.join(BASE, "tests", "fixtures", "review_0_3_4")
GOOD = os.path.join(BASE, "tests", "fixtures", "craft_good")


def degrees(report):
    from abc_common import degree_to_midi, parse_key
    key = parse_key(report["meta"]["key"])
    tonic = key["tonic_midi"]
    table = {degree_to_midi(d, key)[0] % 12: d
             for d in ("1", "b2", "2", "b3", "3", "4", "b5", "5",
                       "b6", "6", "b7", "7")}
    return {row["line"]: table[row["end_pitch"] % 12]
            for row in report["line_map"]}


def plan_for(directory, means, second="answer", hook=None, climax=None):
    report = load(os.path.join(directory, "song.report.json"))
    deg = degrees(report)
    return {
        "schema": "plan/1",
        "form": "verse chorus bridge outro",
        "sections": [
            {"id": sec["id"], "mean_pitch": means[sec["id"]],
             "texture": "medium", "voices": ["voc", "oud"],
             "second_voice": second}
            for sec in report["sections"]],
        "lines": [
            {"id": f"{row['section']}.{row['line']}",
             "cadence": "open" if row["end_rest"] >= 1 else "closed",
             "end_degree": deg[row["line"]]}
            for row in report["line_map"]],
        "hook": hook or {"bars": [13, 14, 15, 16],
                         "statements": [{"bar": 13, "change": "none"},
                                        {"bar": 19, "change": "tail"}]},
        "climax": climax or {"bar": 30, "prepared_by": "bridge"},
    }


def inspect(directory, plan, *extra):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "plan.json")
        write(path, plan)
        return run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
                    os.path.join(directory, "song.abc"),
                    "--report", os.path.join(directory, "song.report.json"),
                    "--plan", path, *extra])


def test_a_plan_that_overstates_the_verse_lift_fails_with_the_delta():
    with tempfile.TemporaryDirectory() as tmp:
        plan = plan_for(REVIEW, {"intro": None, "verse_1": 66, "verse_2": 70,
                                 "chorus": 72, "chorus_2": 72, "bridge": 69,
                                 "outro": 67})
        p = inspect(REVIEW, plan, "--strict")
        assert p.returncode == 1, p.stdout + p.stderr
        assert "PLAN mean_pitch:verse_2" in p.stdout
        assert "plan 70 vs measured 67.6 (-2.4 st)" in p.stdout


def test_a_corrected_plan_passes_against_the_score():
    with tempfile.TemporaryDirectory() as tmp:
        plan = plan_for(GOOD, {"verse_1": 67, "chorus": 72, "bridge": 69,
                               "outro": 67})
        p = inspect(GOOD, plan, "--strict")
        assert p.returncode == 0, p.stdout + p.stderr
        assert "PLAN OK" in p.stdout


def test_a_plan_without_stated_means_gets_no_mean_pitch_rows():
    with tempfile.TemporaryDirectory() as tmp:
        plan = plan_for(GOOD, {"verse_1": None, "chorus": None,
                               "bridge": None, "outro": None})
        p = inspect(GOOD, plan, "--strict")
        assert p.returncode == 0, p.stdout + p.stderr
        assert "mean_pitch" not in p.stdout
        assert "PLAN OK" in p.stdout


def test_a_stated_mean_still_gets_the_two_semitone_check():
    with tempfile.TemporaryDirectory() as tmp:
        plan = plan_for(GOOD, {"verse_1": 60, "chorus": None,
                               "bridge": None, "outro": None})
        p = inspect(GOOD, plan, "--strict")
        assert p.returncode == 1, p.stdout + p.stderr
        assert "mean_pitch:verse_1" in p.stdout
        assert "plan 60 vs measured" in p.stdout


def test_a_stated_order_still_keeps_its_sign():
    with tempfile.TemporaryDirectory() as tmp:
        # Measured: verse_1 67, bridge 69.2.  The plan claims the other way,
        # and both claims stay inside the two-semitone mean tolerance.
        plan = plan_for(GOOD, {"verse_1": 69, "chorus": None,
                               "bridge": 68, "outro": None})
        p = inspect(GOOD, plan, "--strict")
        assert p.returncode == 1, p.stdout + p.stderr
        assert "order:verse_1:bridge" in p.stdout


def test_a_missing_climax_fails():
    with tempfile.TemporaryDirectory() as tmp:
        plan = plan_for(GOOD, {"verse_1": 67, "chorus": 72, "bridge": 69,
                               "outro": 67},
                        climax={"bar": None, "prepared_by": "bridge"})
        p = inspect(GOOD, plan, "--strict")
        assert p.returncode == 1
        assert "PLAN climax plan has no climax bar" in p.stdout


def test_a_hook_with_two_identical_statements_fails():
    with tempfile.TemporaryDirectory() as tmp:
        plan = plan_for(REVIEW, {"intro": None, "verse_1": 66, "verse_2": 68,
                                 "chorus": 72, "chorus_2": 72, "bridge": 69,
                                 "outro": 67}, second="pedal",
                        hook={"bars": [1, 2, 3, 4],
                              "statements": [{"bar": 1, "change": "none"},
                                             {"bar": 5, "change": "tail"}]})
        p = inspect(REVIEW, plan, "--strict")
        assert p.returncode == 1
        assert "PLAN hook" in p.stdout
        assert "no changed tail" in p.stdout


def test_a_promised_answer_with_no_contour_fails():
    with tempfile.TemporaryDirectory() as tmp:
        plan = plan_for(REVIEW, {"intro": None, "verse_1": 66, "verse_2": 68,
                                 "chorus": 72, "chorus_2": 72, "bridge": 69,
                                 "outro": 67}, second="answer")
        p = inspect(REVIEW, plan, "--strict")
        assert p.returncode == 1
        assert "PLAN second_voice:verse_1 answer has no 3-pitch phrase" in p.stdout


def test_the_plan_result_is_in_the_json():
    with tempfile.TemporaryDirectory() as tmp:
        plan = plan_for(GOOD, {"verse_1": 67, "chorus": 72, "bridge": 69,
                               "outro": 67})
        p = inspect(GOOD, plan, "--json")
        assert p.returncode == 0
        data = json.loads(p.stdout)
        assert data["plan"]["schema"] == "plan_check/1"
        assert data["plan"]["ok"] is True


ASSETS = os.path.join(BASE, "assets")


def compiled_example(tmp):
    """Compile the shipped example and return its folder and report."""
    abc = os.path.join(tmp, "song.abc")
    report = os.path.join(tmp, "song.report.json")
    p = run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", os.path.join(ASSETS, "example_blueprint_skeleton.json"),
             "--fill", os.path.join(ASSETS, "example_fill.json"),
             "--intake", os.path.join(ASSETS, "example_intake.json"),
             "-o", abc, "--report", report])
    assert p.returncode == 0, p.stdout + p.stderr
    return tmp, load(report)


def example_plan(report):
    deg = degrees(report)
    return {
        "schema": "plan/1",
        "form": "example",
        "sections": [],
        "lines": [{"id": row["line"], "cadence": "open",
                   "end_degree": deg[row["line"]]}
                  for row in report["line_map"]],
        "hook": {"bars": [1, 2],
                 "statements": [{"bar": 1, "change": "none"},
                                {"bar": 5, "change": "tail"}]},
        "climax": {"bar": 9, "prepared_by": "verse_1"},
    }


def test_a_dotted_plan_id_finds_its_line_end():
    """The compiler writes verse_1.L1; the lookup must use that id."""
    with tempfile.TemporaryDirectory() as tmp:
        folder, report = compiled_example(tmp)
        plan = example_plan(report)
        assert plan["lines"][0]["id"] == "verse_1.L1"
        p = inspect(folder, plan)
        assert p.returncode == 0, p.stdout + p.stderr
        assert "no line end in the report" not in p.stdout


def test_a_wrong_end_degree_fails_one_dotted_line():
    with tempfile.TemporaryDirectory() as tmp:
        folder, report = compiled_example(tmp)
        plan = example_plan(report)
        lid = plan["lines"][0]["id"]
        plan["lines"][0]["end_degree"] = (
            "1" if plan["lines"][0]["end_degree"] != "1" else "2")
        p = inspect(folder, plan)
        rows = [line for line in p.stdout.splitlines()
                if line.startswith("PLAN line:")]
        assert len(rows) == 1, p.stdout
        assert lid in rows[0]

