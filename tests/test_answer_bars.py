"""0.3.19 W1: arrangement answer_bars and air-policy options."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(BASE, "tests"))
from lyric_duration import duration_clock  # noqa: E402
from test_arrangement import (  # noqa: E402
    ANTARA, ARRANGE, AUTHOR, COMPILE, WRITE_INS, make_song, options_for,
    write_arrangement_choice, write_ins_fixture, write_melody_fixture,
)


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def test_air_policy_options_price_answer_bars_and_ceiling_use():
    for policy, form in (("couplet", "poem_air_couplet"),
                         ("line", "poem_air_line")):
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, ANTARA)
            p = options_for(song, "--air-policy", policy)
            assert p.returncode == 0, p.stdout + p.stderr
            opts = load(os.path.join(song, "arrangement_options.json"))
            assert opts["options"]
            for row in opts["options"]:
                assert row["form"] in (
                    form, "poem_interludes_" + form[5:],
                    "poem_breath_" + form[5:])
                assert row["air_policy"] == policy
                ans_total = 0
                bars_total = 0
                for sec in row["sections"]:
                    if not sec.get("lines"):
                        bars_total += int(sec.get("bars") or 0)
                        continue
                    lb = sec["line_bars"]
                    ab = sec.get("answer_bars") or {}
                    if policy == "line":
                        assert set(ab) == set(lb)
                    else:
                        assert len(ab) == (len(lb) + 1) // 2
                    assert all(v == 1 for v in ab.values())
                    assert set(ab) <= set(lb)
                    ans_total += sum(ab.values())
                    bars_total += (sum(lb.values()) + sum(ab.values())
                                   + int(sec.get("lead_bars") or 0)
                                   + int(sec.get("tail_bars") or 0))
                assert row["answer_bars"] == ans_total
                assert row["total_bars"] == bars_total
                assert row["instrumental_bars"] == bars_total - row["sung_bars"]
                slow_row = next(t for t in row["tempo_table"]
                                if t["tempo"] == row["slowest_fit_bpm"])
                assert row["ceiling_use_pct"] == slow_row["ceiling_use_pct"]
                for t in row["tempo_table"]:
                    clock = duration_clock(row["total_bars"] * 4, t["tempo"],
                                           stop_beats=4)
                    assert t["seconds"] == round(clock["musical_seconds"], 1)
                    assert t["file_seconds"] == clock["file_seconds"]
                    assert t["ceiling_use_pct"] == round(
                        100.0 * clock["file_seconds"] / opts["max_seconds"], 1)
                    assert t["fits"] == (
                        clock["file_seconds"] <= opts["max_seconds"] + 1e-9)
            # a slower tempo uses more of the ceiling than a faster one
            row = opts["options"][0]
            pct = [t["ceiling_use_pct"] for t in row["tempo_table"]]
            assert pct == sorted(pct, reverse=True)


def test_default_options_have_no_answer_bars():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp, ANTARA)
        p = options_for(song)
        assert p.returncode == 0, p.stdout + p.stderr
        opts = load(os.path.join(song, "arrangement_options.json"))
        for row in opts["options"]:
            assert row.get("air_policy") == "none"
            assert row.get("answer_bars") == 0
            for sec in row["sections"]:
                assert "answer_bars" not in sec


def test_answer_bars_reach_form_plan_skeleton_and_compile():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp, ANTARA)
        p = options_for(song, "--air-policy", "couplet")
        assert p.returncode == 0, p.stdout + p.stderr
        write_arrangement_choice(song, form="poem_air_couplet")
        p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "answer bars" in p.stdout
        plan = load(os.path.join(song, "form_plan.json"))
        assert plan["answer_bars"]
        for sec in plan["sections"]:
            if not sec.get("line_bars"):
                continue
            assert sec["vocal_bars"] == sum(sec["line_bars"].values())
            assert sec["bars"] == (sec["vocal_bars"]
                                   + sum(sec.get("answer_bars", {}).values())
                                   + int(sec.get("instrumental_before") or 0)
                                   + int(sec.get("instrumental_after") or 0))
        skel = load(os.path.join(song, "blueprint_skeleton.json"))
        assert skel["answer_bars"] == plan["answer_bars"]
        assert load(os.path.join(song, "lyrics_scan.json"))["answer_bars"] == plan["answer_bars"]
        assert load(os.path.join(song, "budget.json"))["answer_bars"] == plan["answer_bars"]
        by_id = {s["id"]: s for s in skel["sections"]}
        for sec in plan["sections"]:
            bars = by_id[sec["id"]]["bars"]
            assert len(bars) == sec["bars"]
            if not sec.get("line_bars"):
                continue
            answers = sec.get("answer_bars") or {}
            # Count empty bars immediately after each line's last sung bar.
            line_of = {}
            for bi, bar in enumerate(bars):
                text = str(bar.get("syl") or "")
                if text:
                    lid = text.split("@", 1)[1].split(":", 1)[0]
                    line_of.setdefault(lid, []).append(bi)
            expected_answers = set()
            for lid, count in answers.items():
                last = line_of[lid][-1]
                for k in range(1, count + 1):
                    assert not bars[last + k].get("syl")
                    expected_answers.add(last + k)
            # Every empty bar inside the sung span (not the section tail) is a
            # booked answer bar.
            sung_indices = {b for group in line_of.values() for b in group}
            first_sung = min(sung_indices)
            trailing = int(sec.get("instrumental_after") or 0)
            actual_answers = {
                bi for bi in range(first_sung, len(bars) - trailing)
                if not bars[bi].get("syl")}
            assert actual_answers == expected_answers
        write_melody_fixture(song)
        p = run([AUTHOR, "--skeleton",
                 os.path.join(song, "blueprint_skeleton.json"),
                 "--melody", os.path.join(song, "melody.json"),
                 "--intake", os.path.join(song, "intake.json"),
                 "--out", os.path.join(song, "fill.json")])
        assert p.returncode == 0, p.stdout + p.stderr
        write_ins_fixture(song)
        p = run([WRITE_INS, "--song-dir", song])
        assert p.returncode == 0, p.stdout + p.stderr
        fill = load(os.path.join(song, "fill.json"))["fill"]
        answer_used = False
        for sec in plan["sections"]:
            if not sec.get("line_bars") or not sec.get("answer_bars"):
                continue
            bars = by_id[sec["id"]]["bars"]
            rows = fill[sec["id"]]
            for bi, bar in enumerate(bars):
                if not bar.get("syl") and bi > 0 and bars[bi - 1].get("syl"):
                    # an answer bar: vocal is rest and instrument should answer
                    if rows[bi][1] != "rest":
                        answer_used = True
        assert answer_used, "write_ins did not fill any answer bar"
        p = run([COMPILE, "--skeleton",
                 os.path.join(song, "blueprint_skeleton.json"),
                 "--fill", os.path.join(song, "fill.json"),
                 "--intake", os.path.join(song, "intake.json"),
                 "-o", os.path.join(song, "song.abc"),
                 "--report", os.path.join(song, "song.report.json"),
                 "--validation-out", os.path.join(song, "song.validation.abc"),
                 "--strict"])
        assert p.returncode == 0, p.stdout + p.stderr


def test_invalid_answer_bars_fail_naming_the_field_and_write_nothing():
    name = "verse_1.L1"
    cases = [
        ("unknown line", {"verse_1.L99": 1}, "unknown"),
        ("zero", {name: 0}, "positive integer"),
        ("string", {name: "1"}, "positive integer"),
        ("not a dict", [1], "object"),
    ]
    for label, bad, needle in cases:
        with tempfile.TemporaryDirectory() as tmp:
            song = make_song(tmp, ANTARA)
            p = options_for(song)
            assert p.returncode == 0, p.stdout + p.stderr

            def mutate(spec):
                spec["sections"][1]["answer_bars"] = bad

            write_arrangement_choice(song, mutate=mutate)
            p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
            assert p.returncode != 0, label
            assert "answer_bars" in p.stderr and needle in p.stderr, (label, p.stderr)
            assert not os.path.exists(os.path.join(song, "form_plan.json")), label
