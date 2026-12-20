#!/usr/bin/env python3
"""0.3.14 W9: deterministic end-to-end acceptance on the 28-line Antara fixture."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
sys.path.insert(0, os.path.join(BASE, "tests"))
ANTARA = os.path.join(BASE, "tests", "fixtures", "antara_lyrics.txt")
STYLE = "Maqam Kurd, 4/4, 123 BPM, melismatic, call and response"


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def dur_text(units: int) -> str:
    n, d = units, 4
    from math import gcd
    g = gcd(n, d)
    n, d = n // g, d // g
    return str(n) if d == 1 else f"{n}/{d}"


def bar_tokens(count: int, beats: int, inner_rest: bool) -> str:
    units = int(round(beats * 4))
    rest_units = 0
    if inner_rest:
        rest_units = 4  # one quarter-note beat
        units -= rest_units
    base, rem = divmod(units, count)
    notes = [dur_text(base + (1 if i < rem else 0)) for i in range(count)]
    if inner_rest:
        return " ".join(notes[:1] + [f"r:{dur_text(rest_units)}"] + notes[1:])
    return " ".join(notes)


def boxes_from_skeleton(sk):
    boxes = {}
    for sec in sk.get("sections") or []:
        if sec.get("same_as"):
            continue
        for bi, bar in enumerate(sec.get("bars") or []):
            text = str(bar.get("syl") or "")
            hits = re.findall(r"@([^:\s]+):(\d+)-(\d+)", text)
            if not hits:
                continue
            lid = hits[0][0]
            count = sum(int(z) - int(x) + 1 for name, x, z in hits
                        if name == lid)
            boxes.setdefault(lid, []).append((sec["id"], bi, count))
    return boxes


def build_pipeline(tmp):
    song = os.path.join(tmp, "song")
    os.makedirs(song)
    with open(ANTARA, encoding="utf-8") as f:
        lyrics = f.read()
    paste = STYLE + "\n\n---\n\n" + lyrics
    with open(os.path.join(song, "input.txt"), "w", encoding="utf-8") as f:
        f.write(paste)
    p = run([os.path.join(SCRIPTS, "save_lyrics.py"), song,
             "--from", os.path.join(song, "input.txt")])
    assert p.returncode == 0, p.stdout + p.stderr
    p = run([os.path.join(SCRIPTS, "intake_lyrics.py"), "--scan",
             os.path.join(song, "lyrics_working.txt"), "-o",
             os.path.join(song, "lyrics_scan.json")])
    assert p.returncode == 0, p.stdout + p.stderr
    budget_path = os.path.join(song, "budget.json")
    p = run([os.path.join(SCRIPTS, "song_budget.py"),
             "--lyrics", os.path.join(song, "lyrics.txt"),
             "--scan", os.path.join(song, "lyrics_scan.json"),
             "--tempo", "123", "--meter", "4/4", "--max-seconds", "300",
             "--tempo-min", "90", "--tempo-max", "130", "--step", "1",
             "-o", budget_path])
    assert p.returncode == 0, p.stdout + p.stderr
    budget = load(budget_path)
    brief = {
        "schema": "brief/1", "mode": "delivery",
        "parameters": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                       "tempo": 123},
        "duration": {
            "min_seconds": 240, "max_seconds": 300, "ceiling_seconds": 300,
            "natural_seconds": budget["natural_seconds"],
            "bar_budget": budget["bar_budget"]},
        "assumed": ["key", "maqam", "meter", "tempo"],
        "assumptions": [
            {"field": "key", "value": "Dm", "why": "kurd on D"},
            {"field": "maqam", "value": "kurd", "why": "the style names it"},
            {"field": "meter", "value": "4/4", "why": "four-beat drive"},
            {"field": "tempo", "value": 123, "why": "fits the owner maximum"},
        ],
        "lines": [{"id": "B1", "role": "spine",
                   "text": "the rider keeps the promise"}],
        "spine": "the rider keeps his word to the end",
        "style_terms": [
            {"term": "melismatic", "status": "adapted",
             "why": "the vocal line carries turns and melismas"},
            {"term": "call and response", "status": "adapted",
             "why": "the second voice answers line ends and vocal gaps"},
        ],
        "targets": {}, "waivers": [], "style_decisions": [],
    }
    dump(os.path.join(song, "brief.json"), brief)
    p = run([os.path.join(SCRIPTS, "paper.py"), "check-brief", song,
             "--require-parameters", "--require-duration", "--require-style"])
    assert p.returncode == 0, p.stdout + p.stderr

    # 0.3.16: both 2/4 and 4/4 options are accepted; meter is never silent.
    options_seen = {}
    for meter in ("2/4", "4/4"):
        p = run([os.path.join(SCRIPTS, "arrange.py"), "options",
                 "--song-dir", song, "--tempo-min", "90",
                 "--tempo-max", "130", "--max-seconds", "300",
                 "--meter", meter, "--form", "poem_interludes"])
        assert p.returncode == 0, p.stdout + p.stderr
        seen = load(os.path.join(song, "arrangement_options.json"))
        assert seen["meter"] == meter, meter
        assert seen["options"], meter
        options_seen[meter] = len(seen["options"])
    p = run([os.path.join(SCRIPTS, "arrange.py"), "options",
             "--song-dir", song, "--tempo-min", "90", "--tempo-max", "130",
             "--max-seconds", "300"])
    assert p.returncode == 0, p.stdout + p.stderr
    opts = load(os.path.join(song, "arrangement_options.json"))
    no_trade = [o for o in opts["options"]
                if o["form"] == "poem_interludes"
                and not o["requires_trade"]
                and o["instrumental_bars"] > 0]
    assert no_trade
    chosen = next((o for o in no_trade if o["total_bars"] == 152),
                  no_trade[0])
    spec = {
        "schema": "arrangement/1", "form": chosen["form"],
        "meter": opts["meter"], "tempo": 123,
        "tempo_min": opts["tempo_min"], "tempo_max": opts["tempo_max"],
        "step": opts["step"], "max_seconds": opts["max_seconds"],
        "sections": json.loads(json.dumps(chosen["sections"])),
        "note": "Deterministic acceptance: no-trade fit at 123 BPM.",
    }
    dump(os.path.join(song, "arrangement.json"), spec)
    p = run([os.path.join(SCRIPTS, "arrange.py"), "apply",
             "--song-dir", song, "--engine", BASE])
    assert p.returncode == 0, p.stdout + p.stderr
    form = load(os.path.join(song, "form_plan.json"))
    assert 5 in set(form["line_bars"].values()), form["line_bars"]
    p = run([os.path.join(SCRIPTS, "craft_cards.py"), "init",
             "--song-dir", song])
    assert p.returncode == 0, p.stdout + p.stderr
    cards_record = load(os.path.join(song, "16_work",
                                     "craft_decisions.json"))
    assert len(cards_record["answers"]) == 8
    p = run([os.path.join(SCRIPTS, "craft_cards.py"), "show",
             "breath_and_answer", "second_voice_character",
             "meter_tempo_choice", "small_chorus_lift"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert p.stdout.count("CRAFT CARD ") >= 4
    p = run([os.path.join(SCRIPTS, "sketch_melody.py"),
             "--song-dir", song])
    assert p.returncode == 0, p.stdout + p.stderr
    # 0.3.17: the breath card is shown before arrangement, not again here.
    assert "CRAFT CARD breath_and_answer" not in p.stdout
    assert "CRAFT CARD bar_rhythm" in p.stdout
    assert "CRAFT CARD second_voice_character" not in p.stdout
    assert "weights:" in p.stdout and "memory only; not a target" in p.stdout
    p = run([os.path.join(SCRIPTS, "sketch_melody.py"),
             "--song-dir", song, "--seeds"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "not a template" in p.stdout
    decisions = {
        "answers": [
            {"card": "breath_and_answer",
             "question": "Where does the singer take one full-bar breath, and what short phrase answers it?",
             "answer": "A rest inside the vocal cell leaves room for the short answer cell.",
             "where": "verse sections; melody.json and ins.json"},
            {"card": "meter_tempo_choice",
             "question": "What meter and tempo does this poem ask for; why not the first menu row?",
             "answer": "4/4 at 123 BPM fits the owner ceiling without a trade.",
             "where": "arrangement.json"},
        ],
        "deviations": [
            {"card": "bar_rhythm",
             "reason": "the deterministic fixture repeats its cell so the strict acceptance stays stable"}],
    }
    dump(os.path.join(song, "16_work", "craft_decisions.json"), decisions)
    sk = load(os.path.join(song, "blueprint_skeleton.json"))
    skel_bars = {sec["id"]: sec.get("bars") or [] for sec in sk["sections"]}
    boxes = boxes_from_skeleton(sk)
    scan = load(os.path.join(song, "lyrics_scan.json"))
    meter_num, meter_den = str(sk["meta"].get("meter") or "4/4").split("/")
    beats = int(meter_num) * 4 / int(meter_den)
    cells, cell_for, melody_lines = {}, {}, {}
    palette = ["1", "b2", "b3", "4", "5", "4", "b3", "b2"]
    for li, line in enumerate(scan["lines"]):
        lid = line["id"]
        entries = boxes.get(lid) or []
        key = tuple(c for _s, _b, c in entries)
        if key not in cell_for:
            name = f"cell_{len(cell_for) + 1}"
            cell_for[key] = name
            parts = []
            for idx, count in enumerate(key):
                parts.append(bar_tokens(count, int(round(beats)),
                                        idx == 0 and count >= 2))
            cells[name] = " | ".join(parts)
        n = len(line.get("syllables") or [])
        pitches = [palette[(j + li) % len(palette)] for j in range(n)]
        if li == len(scan["lines"]) - 1:
            pitches[-1] = "1"
        melody_lines[lid] = {"rhythm": cell_for[key], "pitches": pitches}
    dump(os.path.join(song, "melody.json"), {
        "schema": "melody/2", "rhythm_cells": cells,
        "lines": melody_lines})
    p = run([os.path.join(SCRIPTS, "author_fill.py"),
             "--skeleton", os.path.join(song, "blueprint_skeleton.json"),
             "--melody", os.path.join(song, "melody.json"),
             "--intake", os.path.join(song, "intake.json"), "--check"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "no file written" in p.stdout
    assert not os.path.exists(os.path.join(song, "fill.json"))
    p = run([os.path.join(SCRIPTS, "author_fill.py"),
             "--skeleton", os.path.join(song, "blueprint_skeleton.json"),
             "--melody", os.path.join(song, "melody.json"),
             "--intake", os.path.join(song, "intake.json"),
             "--out", os.path.join(song, "fill.json")])
    assert p.returncode == 0, p.stdout + p.stderr

    ins_sections = {}
    inter = 0
    for sec in sk["sections"]:
        sid = sec["id"]
        bars = skel_bars.get(sid) or []
        kind = sec.get("kind")
        if kind == "interlude":
            inter += 1
            ins_sections[sid] = [{
                "cell": "motif" if inter == 1 else "answer",
                "on": "all", "density": 4}]
        elif kind == "outro":
            ins_sections[sid] = [{
                "cell": "motif", "on": "all", "density": 4,
                "rest_bars": [len(bars)]}]
        elif kind == "intro":
            ins_sections[sid] = [
                {"cell": "motif", "on": "instrumental", "density": 4},
                {"cell": "answer", "on": "line_ends", "density": 1}]
        else:
            ins_sections[sid] = [
                {"cell": "answer", "on": "line_ends", "density": 1},
                {"cell": "turn", "on": "vocal_gaps", "density": 2}]
    dump(os.path.join(song, "ins.json"), {
        "schema": "ins/2",
        "cells": {
            "motif": ["1:1 b2:1 b3:1 4:1", "5:1 b6:1 b7:1 1+:1"],
            "answer": ["b3:1 4:1 5:1 4:1"],
            "turn": ["5:.5 b6:.5"],
        },
        "sections": ins_sections,
    })
    before_ins = open(os.path.join(song, "fill.json"), encoding="utf-8").read()
    p = run([os.path.join(SCRIPTS, "write_ins.py"), "--song-dir", song,
             "--dry-run"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "[dry-run] no file written" in p.stdout
    assert open(os.path.join(song, "fill.json"), encoding="utf-8").read() == before_ins
    p = run([os.path.join(SCRIPTS, "write_ins.py"), "--song-dir", song])
    assert p.returncode == 0, p.stdout + p.stderr
    p = run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", os.path.join(song, "blueprint_skeleton.json"),
             "--fill", os.path.join(song, "fill.json"),
             "--intake", os.path.join(song, "intake.json"),
             "-o", os.path.join(song, "song.abc"),
             "--report", os.path.join(song, "song.report.json"),
             "--validation-out", os.path.join(song, "song.validation.abc"),
             "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
             os.path.join(song, "song.abc"),
             "--report", os.path.join(song, "song.report.json"),
             "--validation", os.path.join(song, "song.validation.abc"),
             "--compact-out", os.path.join(song, "report.json"), "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    report = load(os.path.join(song, "report.json"))
    assert report["ok"] is True
    assert report["lines"]["matched"] and report["syllables"]["matched"]
    assert report["lines"]["score"] == 28
    assert report["syllables"]["score"] == 385
    assert "leap_report" in report and "observations" in report
    assert "vocal_gaps" not in report  # observation rows stay plain numbers
    assert "behavior" in report and "call_response_breakdown" in report
    breakdown = report["call_response_breakdown"]
    for key in ("full_bar_rest_count", "full_bar_rest_answered",
                "full_bar_answer_ratio", "in_bar_gap_count",
                "in_bar_gap_answered", "in_bar_gap_answer_ratio"):
        assert key in breakdown, key
    assert breakdown["full_bar_rest_count"] > 0
    assert breakdown["full_bar_rest_answered"] > 0
    assert report["behavior"]["distinct_bar_rhythms"] >= 1
    assert report["behavior"]["onsets_per_beat"] > 0
    p = run([os.path.join(SCRIPTS, "audit_score.py"),
             os.path.join(song, "song.abc"), "--max-seconds", "300",
             "--maqam", "kurd", "--brief", os.path.join(song, "brief.json")])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "OBSERVATIONS (not targets)" in p.stdout
    assert "REFERENCE BANDS" not in p.stdout
    with open(os.path.join(song, "16_work", "revision.md"), "w",
              encoding="utf-8") as f:
        f.write("# Revision\n\nRead the compact report and audit observations. "
                "Kept the melody and second voice; no row is a gate.\n")
    dump(os.path.join(song, "provenance.json"), [])
    p = run([os.path.join(SCRIPTS, "package_out.py"), "--song-dir", song,
             "-o", os.path.join(song, "out.zip")])
    assert p.returncode == 0, p.stdout + p.stderr
    with zipfile.ZipFile(os.path.join(song, "out.zip")) as z:
        names = set(z.namelist())
    assert "16_work/ins.json" in names
    assert "16_work/revision.md" in names
    assert "16_work/craft_decisions.json" in names
    assert "16_work/history/fill.before_ins.json" in names
    assert "judge.md" not in names
    assert "16_work/judge.md" not in names
    p = run([os.path.join(SCRIPTS, "song_state.py"), "start", song])
    assert p.returncode == 0, p.stderr
    p = run([os.path.join(SCRIPTS, "song_state.py"), "verify", song])
    assert p.returncode == 0, p.stderr
    # The read-only judge writes judge.md beside out.zip; it never enters it.
    from test_judge_contract import GOOD_PAGE, check_page
    check_page(GOOD_PAGE)
    judge_page = os.path.join(song, "judge.md")
    with open(judge_page, "w", encoding="utf-8") as f:
        f.write(GOOD_PAGE)
    with zipfile.ZipFile(os.path.join(song, "out.zip")) as z:
        assert "judge.md" not in z.namelist()
        assert "16_work/judge.md" not in z.namelist()
    p = run([os.path.join(SCRIPTS, "song_state.py"), "judge", song,
             "--outcome", "ok", "--path", judge_page])
    assert p.returncode == 0, p.stderr
    p = run([os.path.join(SCRIPTS, "song_state.py"), "verify", song])
    assert p.returncode == 0, p.stderr
    # A tampered copy must fail verify and name the member.
    tampered = os.path.join(tmp, "tampered.zip")
    with zipfile.ZipFile(os.path.join(song, "out.zip")) as src, \
            zipfile.ZipFile(tampered, "w") as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename == "05_lyrics_scan.json":
                data = b"{}\n"
            dst.writestr(info, data)
    p = run([os.path.join(SCRIPTS, "song_state.py"), "verify", song,
             "--out-zip", tampered])
    assert p.returncode == 1
    assert "05_lyrics_scan.json" in p.stderr
    p = run([os.path.join(SCRIPTS, "song_state.py"), "done", song,
             "--out-zip", os.path.join(song, "out.zip")])
    assert p.returncode == 0, p.stderr
    audit_json = run([os.path.join(SCRIPTS, "audit_score.py"),
                      os.path.join(song, "song.abc"),
                      "--max-seconds", "300", "--maqam", "kurd", "--json"])
    audit_data = json.loads(audit_json.stdout)[0]
    status = load(os.path.join(song, "status.json"))
    return {
        "bars": report["bars"],
        "file_bars": report.get("file_bars"),
        "style_audit_rows": len(report.get("style_audit") or []),
        "judge_mode": status.get("judge", {}).get("judge_mode"),
        "seconds": report["duration"]["actual_seconds"],
        "file_seconds": report["duration"].get("file_seconds"),
        "lines": report["lines"]["score"],
        "syllables": report["syllables"]["score"],
        "meter": report.get("meter") or brief["parameters"]["meter"],
        "tempo": report.get("tempo") or brief["parameters"]["tempo"],
        "options_2_4": options_seen["2/4"],
        "options_4_4": options_seen["4/4"],
        "leap_report": report["leap_report"],
        "observations": report["observations"],
        "behavior": report["behavior"],
        "call_response_breakdown": breakdown,
        "craft_decisions_in_zip": "16_work/craft_decisions.json" in names,
        "judge_page_beside_zip": os.path.isfile(judge_page),
        "judge_in_zip": "judge.md" in names,
        "judge_status": status.get("judge"),
        "audit_seconds": audit_data.get("seconds"),
        "tampered_fails": True,
        "done_state": status.get("state"),
        "song": song,
    }


def test_deterministic_acceptance_0316():
    with tempfile.TemporaryDirectory() as tmp:
        got = build_pipeline(tmp)
        assert got["bars"] > 100
        assert got["lines"] == 28
        assert got["syllables"] == 385
        assert got["seconds"] <= 300
        assert got["leap_report"]["largest_leap_semitones"] >= 0
        assert abs(float(got["audit_seconds"])
                   - float(got["file_seconds"])) <= 1.0
        assert got["options_2_4"] > 0 and got["options_4_4"] > 0
        assert got["meter"] == "4/4"
        assert got["craft_decisions_in_zip"] is True
        assert got["judge_page_beside_zip"] is True
        assert got["judge_in_zip"] is False
        assert got["judge_status"]["outcome"] == "ok"
        assert got["done_state"] == "done"
        assert got["call_response_breakdown"]["full_bar_rest_count"] > 0
        assert got["call_response_breakdown"]["full_bar_rest_answered"] > 0
        assert got["behavior"]["distinct_bar_rhythms"] >= 1
        assert got["tampered_fails"] is True


def test_deterministic_acceptance_0317():
    with tempfile.TemporaryDirectory() as tmp:
        got = build_pipeline(tmp)
        assert got["bars"] > 100
        assert got["file_bars"] == got["bars"] + 1
        assert got["style_audit_rows"] >= 1
        assert got["lines"] == 28 and got["syllables"] == 385
        assert got["seconds"] <= 300
        assert got["judge_status"]["outcome"] == "ok"
        assert got["judge_mode"] == "self-review"
        assert got["done_state"] == "done"
        assert got["judge_in_zip"] is False
        assert got["tampered_fails"] is True


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(build_pipeline(tmp), indent=1))
