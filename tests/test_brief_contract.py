#!/usr/bin/env python3
"""0.3.1 W3: brief.json is a contract, not prose."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(BASE, "scripts", "paper.py")

VALID = {
    "schema": "brief/1",
    "parameters": {"key": "Dm", "maqam": "kurd", "meter": "4/4", "tempo": 80},
    "duration": {"min_seconds": 210, "max_seconds": 270,
                 "ceiling_seconds": 300, "natural_seconds": 240,
                 "bar_budget": 90},
    "assumed": ["maqam"],
    "assumptions": [
        {"field": "maqam", "value": "kurd",
         "why": "the style names Maqam Kurd"}
    ],
    "lines": [
        {"id": "B1", "role": "spine", "text": "the warning"},
        {"id": "B2", "role": "example", "text": "one line"},
    ],
    "style_decisions": [
        {"kept": "oud", "dropped": "choir", "why": "space for the voice"}
    ],
}


def run(args, cwd=BASE):
    return subprocess.run([sys.executable, PAPER, *args], cwd=cwd,
                          capture_output=True, text=True)


def write_brief(tmp, data):
    path = os.path.join(tmp, "brief.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    return path


def check(tmp, *extra):
    return run(["check-brief", tmp, *extra])


def test_valid_unattended_brief_passes():
    with tempfile.TemporaryDirectory() as tmp:
        write_brief(tmp, VALID)
        p = check(tmp, "--require-parameters", "--require-duration")
        assert p.returncode == 0, p.stderr
        assert "[brief] ok" in p.stdout


def test_metre_is_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["parameters"]["metre"] = data["parameters"].pop("meter")
        write_brief(tmp, data)
        p = check(tmp, "--require-parameters")
        assert p.returncode == 1
        assert "metre" in p.stderr and "meter" in p.stderr


def test_string_style_decisions_is_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["style_decisions"] = ["kept oud", "dropped choir"]
        write_brief(tmp, data)
        p = check(tmp, "--require-parameters")
        assert p.returncode == 1
        assert "style_decisions" in p.stderr


def test_missing_parameter_passes_only_without_the_flag():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        del data["parameters"]["tempo"]
        data["assumed"] = []
        data["assumptions"] = []
        write_brief(tmp, data)
        assert check(tmp).returncode == 0
        p = check(tmp, "--require-parameters")
        assert p.returncode == 1
        assert "missing parameter: tempo" in p.stderr


def test_bad_tempo_values_are_rejected():
    for tempo in ("80", 10, 999, True):
        with tempfile.TemporaryDirectory() as tmp:
            data = json.loads(json.dumps(VALID))
            data["parameters"]["tempo"] = tempo
            write_brief(tmp, data)
            p = check(tmp)
            assert p.returncode == 1, tempo
            assert "tempo" in p.stderr


def test_bad_meter_is_rejected():
    for meter in ("4", "four/four", "4/0"):
        with tempfile.TemporaryDirectory() as tmp:
            data = json.loads(json.dumps(VALID))
            data["parameters"]["meter"] = meter
            write_brief(tmp, data)
            p = check(tmp)
            assert p.returncode == 1, meter
            assert "meter" in p.stderr


def test_bad_duration_is_rejected():
    bad = [
        "3:30-4:30",
        {"min_seconds": 210},
        {"min_seconds": 210, "max_seconds": 270},
        {"min_seconds": 210, "max_seconds": 270, "ceiling_seconds": 265},
        {"min_seconds": 210, "max_seconds": 270, "ceiling_seconds": 300,
         "allow_long": ""},
        {"min_seconds": 210, "max_seconds": 270, "target": 240},
        {"min_seconds": "210", "max_seconds": 270, "ceiling_seconds": 300},
        {"min_seconds": 10, "max_seconds": 270, "ceiling_seconds": 300},
        {"min_seconds": 300, "max_seconds": 270, "ceiling_seconds": 300},
        {"min_seconds": True, "max_seconds": 270, "ceiling_seconds": 300},
    ]
    for duration in bad:
        with tempfile.TemporaryDirectory() as tmp:
            data = json.loads(json.dumps(VALID))
            data["duration"] = duration
            write_brief(tmp, data)
            p = check(tmp)
            assert p.returncode == 1, duration
            assert "duration" in p.stderr


def test_a_wish_above_the_ceiling_needs_a_recorded_reason():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["duration"].update({"min_seconds": 270, "max_seconds": 420,
                                 "ceiling_seconds": 265,
                                 "natural_seconds": 188})
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "above the owner ceiling 265 s" in p.stderr
        p = check(tmp, "--allow-long", "the owner asked for a long tarab intro")
        assert p.returncode == 0, p.stderr
        saved = json.load(open(os.path.join(tmp, "brief.json"),
                               encoding="utf-8"))
        assert saved["duration"]["allow_long"] == (
            "the owner asked for a long tarab intro")
        assert check(tmp).returncode == 0


def test_an_empty_allow_long_reason_is_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["duration"].update({"min_seconds": 270, "max_seconds": 420,
                                 "ceiling_seconds": 265})
        write_brief(tmp, data)
        p = check(tmp, "--allow-long", "  ")
        assert p.returncode == 1
        assert "needs a reason" in p.stderr


def test_duration_is_optional():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        del data["duration"]
        write_brief(tmp, data)
        p = check(tmp, "--require-parameters")
        assert p.returncode == 0, p.stderr
        p = check(tmp, "--require-parameters", "--require-duration")
        assert p.returncode == 1
        assert "missing duration" in p.stderr


def test_non_contiguous_ids_and_bad_roles_are_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["lines"][1]["id"] = "B3"
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "id must be B2" in p.stderr

    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["lines"][0]["role"] = "chorus"
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "role" in p.stderr


def test_a_spine_is_required():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["lines"][0]["role"] = "example"
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "spine" in p.stderr


def test_assumed_needs_a_matching_assumption():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["assumed"] = ["maqam", "tempo"]
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "tempo" in p.stderr

    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["assumptions"][0]["value"] = "hijaz"
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "value does not match" in p.stderr


def test_render_brief_writes_only_one_page_and_marks_assumed():
    with tempfile.TemporaryDirectory() as tmp:
        write_brief(tmp, VALID)
        p = run(["render-brief", tmp])
        assert p.returncode == 0, p.stderr
        assert os.path.isfile(os.path.join(tmp, "brief.md"))
        for name in ("shape.md", "record.md", "read_back.md"):
            assert not os.path.exists(os.path.join(tmp, name)), name
        text = open(os.path.join(tmp, "brief.md"), encoding="utf-8").read()
        assert "**Maqam:** kurd (assumed: the style names Maqam Kurd)" in text
        assert "**Duration:** 3:30-4:30 (210-270 s)" in text
        assert "**Ceiling:** 5:00 (300 s) owner maximum" in text
        assert "natural pace 4:00" in text
        assert "**B1** (spine): the warning" in text


def test_set_param_writes_all_four():
    with tempfile.TemporaryDirectory() as tmp:
        write_brief(tmp, {"schema": "brief/1", "parameters": {},
                          "lines": [{"id": "B1", "role": "spine",
                                     "text": "x"}],
                          "style_decisions": []})
        p = run(["set-param", tmp, "key=Dm", "maqam=kurd", "meter=4/4",
                 "tempo=80"])
        assert p.returncode == 0, p.stderr
        data = json.load(open(os.path.join(tmp, "brief.json"),
                              encoding="utf-8"))
        assert data["parameters"] == {"key": "Dm", "maqam": "kurd",
                                      "meter": "4/4", "tempo": 80}


def test_set_param_keeps_built_skeleton_meta_in_step():
    with tempfile.TemporaryDirectory() as tmp:
        write_brief(tmp, {"schema": "brief/1",
                          "parameters": {"key": "Dm", "maqam": "kurd",
                                         "meter": "4/4", "tempo": 80},
                          "lines": [{"id": "B1", "role": "spine",
                                     "text": "x"}],
                          "style_decisions": []})
        skel = os.path.join(tmp, "blueprint_skeleton.json")
        with open(skel, "w", encoding="utf-8") as f:
            json.dump({"meta": {"key": "Dm", "maqam": "kurd",
                                  "meter": "4/4", "tempo": 80},
                       "sections": []}, f)
        p = run(["set-param", tmp, "key=F"])
        assert p.returncode == 0, p.stderr
        data = json.load(open(skel, encoding="utf-8"))
        assert data["meta"]["key"] == "F"
        assert data["meta"]["maqam"] == "kurd"


def test_check_brief_rejects_a_tempo_that_cannot_fit_the_budget():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["duration"]["ceiling_seconds"] = 265
        data["duration"]["max_seconds"] = 265
        data["parameters"]["tempo"] = 104
        write_brief(tmp, data)
        with open(os.path.join(tmp, "budget.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"schema": "budget/1", "bars_needed": 120,
                       "ceiling_seconds": 265}, f)
        p = check(tmp)
        assert p.returncode == 1
        assert "tempo 104 BPM does not fit 120 bars in 265 s" in p.stderr
        assert "song_budget.py" in p.stderr

        data["parameters"]["tempo"] = 109
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 0, p.stderr


def test_check_brief_does_not_check_fit_without_a_budget():
    with tempfile.TemporaryDirectory() as tmp:
        write_brief(tmp, VALID)
        p = check(tmp, "--require-parameters")
        assert p.returncode == 0, p.stderr


def test_brief_ceiling_above_budget_ceiling_fails():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["duration"]["ceiling_seconds"] = 320
        data["duration"]["max_seconds"] = 300
        write_brief(tmp, data)
        with open(os.path.join(tmp, "budget.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"schema": "budget/1", "bars_needed": 90,
                       "ceiling_seconds": 300,
                       "reference_window": {"max_seconds": 250,
                                            "role": "informational_reference"}}, f)
        p = check(tmp)
        assert p.returncode == 1
        assert "does not match the budget ceiling 300 s" in p.stderr

        data["duration"]["ceiling_seconds"] = 300
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 0, p.stderr


def test_brief_duration_numbers_are_ordered():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["duration"].update({"min_seconds": 300, "max_seconds": 300,
                                 "ceiling_seconds": 300})
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "min_seconds must be less than max_seconds" in p.stderr


def test_source_style_phrases_must_each_have_a_ledger_row():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["spine"] = "the song keeps one promise"
        data["style_terms"] = [{"term": "melismatic", "status": "kept",
                                "target": "melisma", "why": "named"}]
        data["targets"] = {"melisma": 1.2}
        write_brief(tmp, data)
        with open(os.path.join(tmp, "style.txt"), "w",
                  encoding="utf-8") as f:
            f.write("Maqam Kurd, 4/4, 90-110 BPM, melismatic, big choir")
        p = check(tmp, "--require-style")
        assert p.returncode == 1
        assert "big choir" in p.stderr
        data["style_terms"].append({
            "term": "big choir", "status": "adapted",
            "why": "the second voice answers"})
        write_brief(tmp, data)
        p = check(tmp, "--require-style")
        assert p.returncode == 0, p.stderr


def test_style_text_requires_a_non_empty_ledger():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["style_terms"] = []
        write_brief(tmp, data)
        with open(os.path.join(tmp, "style.txt"), "w",
                  encoding="utf-8") as f:
            f.write("melismatic")
        p = check(tmp)
        assert p.returncode == 1
        assert "style_terms" in p.stderr


def test_scheduled_section_must_exist_in_form_plan():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["style_terms"] = [
            {"term": "symphonic metal", "status": "scheduled",
             "where": "verse_9", "why": "the band enters"}]
        write_brief(tmp, data)
        with open(os.path.join(tmp, "form_plan.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"schema": "form_plan/1", "sections": [
                {"id": "verse_1", "name": "Verse 1", "kind": "verse",
                 "bars": 4}]}, f)
        p = check(tmp)
        assert p.returncode == 1
        assert "verse_9" in p.stderr
        data["style_terms"][0]["where"] = "verse_1"
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 0, p.stderr


def test_anchored_line_id_must_exist_in_scan():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["lines"][0]["anchor"] = "verse_1.L9"
        write_brief(tmp, data)
        with open(os.path.join(tmp, "lyrics_scan.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"schema": "lyrics_scan/1", "lines": [
                {"id": "verse_1.L1", "est_bars": 4}]}, f)
        p = check(tmp)
        assert p.returncode == 1
        assert "verse_1.L9" in p.stderr
        data["lines"][0]["anchor"] = "verse_1.L1"
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 0, p.stderr


def test_every_ledger_row_needs_where_or_why_and_meter_assumption():
    with tempfile.TemporaryDirectory() as tmp:
        data = json.loads(json.dumps(VALID))
        data["style_terms"] = [{"term": "melismatic", "status": "kept",
                                "target": "melisma"}]
        data["targets"] = {"melisma": 1.2}
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "where or why" in p.stderr
        data = json.loads(json.dumps(VALID))
        data["style_terms"] = [{"term": "melismatic", "status": "kept",
                                "target": "melisma", "why": "named"}]
        data["targets"] = {"melisma": 1.2}
        data["assumed"] = ["maqam", "meter"]
        data["assumptions"] = [
            {"field": "maqam", "value": "kurd", "why": "the style names it"}]
        write_brief(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "meter" in p.stderr
