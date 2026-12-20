#!/usr/bin/env python3
"""W2: a style word is a promise with a number, not a mood."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(BASE, "scripts", "paper.py")
INTAKE = os.path.join(BASE, "scripts", "intake_lyrics.py")
AGENTS = os.path.join(BASE, "agents")


def brief():
    return {
        "schema": "brief/1",
        "spine": "a warrior cannot cry for his horse, so the song cries for him",
        "parameters": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                       "tempo": 109},
        "duration": {"min_seconds": 210, "max_seconds": 260,
                     "ceiling_seconds": 265, "natural_seconds": 240,
                     "bar_budget": 120},
        "lines": [{"id": "B1", "role": "spine", "text": "the horse"}],
        "style_terms": [
            {"term": "melismatic", "status": "kept", "target": "melisma",
             "why": "the style names it"},
            {"term": "massive choir", "status": "adapted",
             "target": "call_response",
             "why": "two voices cannot carry a choir; the answer line does"},
            {"term": "symphonic metal", "status": "scheduled",
             "where": "verse_2", "target": "ins_under_vocal",
             "why": "the band belongs to the battle"},
            {"term": "operatic intro", "status": "dropped",
             "why": "the poem opens on a wound", "replaced_by": "a bare oud bar"},
        ],
        "targets": {"melisma": 1.4, "chorus_lift": 3, "ins_under_vocal": 0.5},
        "waivers": [],
        "style_decisions": [],
    }


def run(script, args, cwd=BASE):
    return subprocess.run([sys.executable, script, *args], cwd=cwd,
                          capture_output=True, text=True)


def check(tmp, *extra):
    return run(PAPER, ["check-brief", tmp, *extra])


def write(tmp, data):
    with open(os.path.join(tmp, "brief.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


def test_a_complete_ledger_passes():
    with tempfile.TemporaryDirectory() as tmp:
        write(tmp, brief())
        p = check(tmp, "--require-style", "--require-duration")
        assert p.returncode == 0, p.stderr


def test_a_group_row_covers_several_terms():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["style_terms"] = [
            {"terms": ["massive choir", "symphonic metal"],
             "status": "adapted", "target": "melisma",
             "why": "two voices cannot carry both; one answer line does"},
            {"term": "operatic intro", "status": "dropped",
             "why": "the poem opens on a wound",
             "replaced_by": "a bare oud bar"},
        ]
        write(tmp, data)
        p = check(tmp, "--require-style", "--require-duration")
        assert p.returncode == 0, p.stderr
        assert run(PAPER, ["render", tmp]).returncode == 0
        page = open(os.path.join(tmp, "brief.md"), encoding="utf-8").read()
        assert "massive choir, symphonic metal" in page


def test_a_term_repeated_inside_a_group_fails():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["style_terms"].append({"terms": ["melismatic"], "status": "kept",
                                    "target": "melisma"})
        write(tmp, data)
        p = check(tmp, "--require-style", "--require-duration")
        assert p.returncode == 1
        assert "duplicate term" in p.stderr


def test_an_empty_group_fails():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["style_terms"].append({"terms": [], "status": "dropped",
                                    "why": "no use", "replaced_by": "-"})
        write(tmp, data)
        p = check(tmp, "--require-style", "--require-duration")
        assert p.returncode == 1
        assert "non-empty list" in p.stderr


def test_term_and_terms_together_fail():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["style_terms"].append({"term": "tarab", "terms": ["tarab"],
                                    "status": "adapted",
                                    "target": "melisma", "why": "short"})
        write(tmp, data)
        p = check(tmp, "--require-style", "--require-duration")
        assert p.returncode == 1
        assert "not both" in p.stderr


def test_a_kept_observation_term_needs_no_number():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["targets"].pop("melisma")
        write(tmp, data)
        p = check(tmp, "--require-style", "--require-duration")
        assert p.returncode == 0, p.stderr


def test_adapted_without_a_target_is_valid_when_the_reason_names_the_substitute():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["style_terms"][1] = {
            "term": "massive choir", "status": "adapted",
            "why": "the two-voice answer line carries the choir"}
        write(tmp, data)
        p = check(tmp, "--require-style", "--require-duration")
        assert p.returncode == 0, p.stderr


def test_adapted_without_a_target_still_needs_a_reason():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["style_terms"][1] = {"term": "massive choir", "status": "adapted"}
        write(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "massive choir" in p.stderr
        assert "reason" in p.stderr


def test_adapted_rows_with_and_without_a_target_render_together():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["style_terms"].insert(1, {
            "term": "microtonal", "status": "adapted",
            "why": "the score is 12-tone; the ornament bends toward the quarter"})
        write(tmp, data)
        assert check(tmp, "--require-style", "--require-duration").returncode == 0
        assert run(PAPER, ["render-brief", tmp]).returncode == 0
        page = open(os.path.join(tmp, "brief.md"), encoding="utf-8").read()
        assert "**microtonal** - adapted: the score is 12-tone" in page
        assert "**massive choir** - adapted -> call_response" in page


def test_intake_builds_a_skeleton_from_a_brief_with_a_target_free_adapted_row():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["style_terms"][1] = {
            "term": "massive choir", "status": "adapted",
            "why": "the two-voice answer line carries the choir"}
        write(tmp, data)
        lyrics = os.path.join(tmp, "lyrics.txt")
        with open(lyrics, "w", encoding="utf-8") as f:
            f.write("[Verse 1]\nقال يا حصاني\n")
        plan = os.path.join(tmp, "form_plan.json")
        with open(plan, "w", encoding="utf-8") as f:
            json.dump({"schema": "form_plan/1", "sections": [
                {"id": "verse_1", "name": "Verse 1", "kind": "verse",
                 "source": "verse_1", "bars": 4, "vocal_bars": 4}]}, f)
        intake = os.path.join(tmp, "intake.json")
        skeleton = os.path.join(tmp, "skel.json")
        p = run(INTAKE, ["--in", lyrics, "-o", intake,
                         "--brief", os.path.join(tmp, "brief.json"),
                         "--form-plan", plan, "--skeleton", skeleton])
        assert p.returncode == 0, p.stderr
        meta = json.load(open(skeleton, encoding="utf-8"))["meta"]
        assert meta["targets"] == data["targets"]


def test_a_kept_term_without_a_target_fails():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        del data["style_terms"][0]["target"]
        write(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "kept needs a target" in p.stderr


def test_unknown_target_and_out_of_range_fail():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["targets"]["mystery"] = 1
        write(tmp, data)
        assert check(tmp).returncode == 1
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["targets"]["chorus_lift"] = 50
        write(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "between" in p.stderr


def test_adapted_needs_a_reason_and_scheduled_needs_a_section():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        del data["style_terms"][1]["why"]
        write(tmp, data)
        assert "reason" in check(tmp).stderr
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        del data["style_terms"][2]["where"]
        write(tmp, data)
        assert "section" in check(tmp).stderr


def test_dropped_needs_a_replacement():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        del data["style_terms"][3]["replaced_by"]
        write(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "replaced_by" in p.stderr


def test_a_test_waiver_is_one_of_the_five_and_has_a_reason():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["waivers"] = [{"kind": "test", "name": "beauty",
                            "why": "no"}]
        write(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "name must be one of" in p.stderr
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["waivers"] = [{"kind": "test", "name": "tessitura",
                            "why": " "}]
        write(tmp, data)
        p = check(tmp)
        assert p.returncode == 1
        assert "reason" in p.stderr


def test_a_style_term_cannot_be_waived_instead_of_a_row():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["style_terms"] = []
        write(tmp, data)
        p = check(tmp, "--require-style")
        assert p.returncode == 1
        assert "style_terms" in p.stderr


def test_a_live_brief_needs_the_spine():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        del data["spine"]
        write(tmp, data)
        assert check(tmp).returncode == 0
        p = check(tmp, "--require-style")
        assert p.returncode == 1
        assert "spine" in p.stderr


def test_render_prints_spine_first_and_the_ledger():
    with tempfile.TemporaryDirectory() as tmp:
        write(tmp, brief())
        p = run(PAPER, ["render-brief", tmp])
        assert p.returncode == 0, p.stderr
        text = open(os.path.join(tmp, "brief.md"), encoding="utf-8").read()
        assert text.index("**Spine:**") < text.index("**Key:**")
        assert "## Style ledger" in text
        assert "**melismatic** - kept -> melisma = 1.4" in text
        assert "replaced by a bare oud bar" in text


def test_intake_copies_targets_and_waivers_without_an_edit():
    with tempfile.TemporaryDirectory() as tmp:
        data = brief()
        data["waivers"] = [{"kind": "test", "name": "tessitura",
                            "why": "a qasida stays low"}]
        write(tmp, data)
        lyrics = os.path.join(tmp, "lyrics.txt")
        with open(lyrics, "w", encoding="utf-8") as f:
            f.write("[Verse 1]\nقال يا حصاني\n")
        scan = os.path.join(tmp, "lyrics_scan.json")
        p = run(INTAKE, ["--scan", lyrics, "-o", scan,
                         "--brief", os.path.join(tmp, "brief.json")])
        assert p.returncode == 0, p.stderr
        plan = os.path.join(tmp, "form_plan.json")
        with open(plan, "w", encoding="utf-8") as f:
            json.dump({"schema": "form_plan/1", "sections": [
                {"id": "verse_1", "name": "Verse 1", "kind": "verse",
                 "source": "verse_1", "bars": 4, "vocal_bars": 4}]}, f)
        intake = os.path.join(tmp, "intake.json")
        skeleton = os.path.join(tmp, "skel.json")
        p = run(INTAKE, ["--in", lyrics, "-o", intake,
                         "--brief", os.path.join(tmp, "brief.json"),
                         "--form-plan", plan, "--skeleton", skeleton])
        assert p.returncode == 0, p.stderr
        meta = json.load(open(skeleton, encoding="utf-8"))["meta"]
        assert meta["targets"] == data["targets"]
        assert meta["intake_targets"] == data["targets"]
        assert meta["waivers"] == data["waivers"]
        assert meta["intake_waivers"] == data["waivers"]
        sys.path.insert(0, os.path.join(BASE, "scripts"))
        from abc_common import targets_edited, waivers_edited
        assert targets_edited(meta["targets"], meta["intake_targets"]) == []
        assert waivers_edited(meta["waivers"], meta["intake_waivers"]) == []
        edited = dict(meta["targets"], melisma=2.0)
        assert targets_edited(edited, meta["intake_targets"])
        assert waivers_edited([], meta["intake_waivers"])


def test_the_interpreter_prompt_has_the_negotiation_rules():
    text = open(os.path.join(AGENTS, "interpreter.md"),
                encoding="utf-8").read().lower()
    assert "the words are fixed; the style is negotiable" in text
    assert "false contradiction" in text
    assert "resource conflict" in text
    assert "real contradiction" in text
    assert "schedule before delete" in text
    assert "do not ask the owner" in text
    assert "spine" in text


def test_the_doc_table_matches_the_code_table():
    sys.path.insert(0, os.path.join(BASE, "scripts"))
    from style_targets import TARGETS
    text = open(os.path.join(BASE, "references", "style_targets.md"),
                encoding="utf-8").read()
    for key, row in TARGETS.items():
        assert f"`{key}`" in text, key
        assert row["default"] is None
        assert f"| {row['direction']} |" in text, key
        assert "observation-only" in text
