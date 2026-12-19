#!/usr/bin/env python3
"""0.3.14 W5: leaps, honest call-response, observations and audit wording."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
VALIDATE = os.path.join(SCRIPTS, "validate_and_inspect.py")
AUDIT = os.path.join(SCRIPTS, "audit_score.py")
ASSETS = os.path.join(BASE, "assets")


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def inspect_text(text, *extra, report_obj=None):
    tmp = tempfile.mkdtemp(prefix="abc_honest_")
    abc = os.path.join(tmp, "song.abc")
    with open(abc, "w", encoding="utf-8") as f:
        f.write(text)
    args = [VALIDATE, abc]
    if report_obj is not None:
        rep = os.path.join(tmp, "song.report.json")
        with open(rep, "w", encoding="utf-8") as f:
            json.dump(report_obj, f)
        args += ["--report", rep]
    args += list(extra)
    p = run(args)
    assert p.returncode == 0, p.stdout + p.stderr
    if "--json" in extra:
        return json.loads(p.stdout)
    return p.stdout


SLIP = """X:1
M:4/4
L:1/16
Q:1/4=100
K:Dm
V: Vocal
% verse
D4 D4 D4 c4 | D4 D4 D4 D4 |
V: Ins
z16 | z16 |
"""

STEPWISE = """X:1
M:4/4
L:1/16
Q:1/4=100
K:Dm
V: Vocal
% verse
D4 E4 F4 G4 | A4 G4 F4 E4 | D4 D4 D4 D4 | D4 D4 D4 D4 |
V: Ins
z16 | z16 | z16 | z16 |
"""


def test_known_ten_semitone_slip_reports_line_bar_and_strict_passes():
    data = inspect_text(SLIP, "--json", "--strict")
    leaps = data["leap_report"]
    assert leaps["largest_leap_semitones"] == 10
    assert leaps["leaps_ge_8_count"] >= 1
    assert leaps["suspected_octave_count"] >= 1
    loc = leaps["locations"][0]
    assert loc["bar"] == 1
    assert loc["interval"] == 10
    assert loc["from"] and loc["to"]
    assert loc["suspected_marker"]
    # And with a line map the same helper names the lyric line.
    sys.path.insert(0, SCRIPTS)
    from score_metrics import leap_report
    bars = [{"events": [{"type": "note", "midi": 62, "dur": 1},
                        {"type": "note", "midi": 72, "dur": 1}]}]
    unit = leap_report(bars, tonic_pc=2,
                       line_map=[{"line": "verse_1.L1", "start_bar": 1,
                                  "end_bar": 1}])
    assert unit["locations"][0]["line"] == "verse_1.L1"
    assert unit["locations"][0]["bar"] == 1


def test_stepwise_score_reports_zero_leaps_and_strict_passes():
    data = inspect_text(STEPWISE, "--json", "--strict")
    leaps = data["leap_report"]
    assert leaps["largest_leap_semitones"] == 0
    assert leaps["leaps_ge_8_count"] == 0
    assert leaps["locations"] == []


UNANSWERED_GAP = """X:1
M:4/4
L:1/16
Q:1/4=100
K:Dm
V: Vocal
% verse
D4 D4 z8 | z16 |
V: Ins
z16 | D16 |
"""

ANSWERED_GAP = """X:1
M:4/4
L:1/16
Q:1/4=100
K:Dm
V: Vocal
% verse
D4 D4 z8 | z16 |
V: Ins
z8 D8 | z16 |
"""

NO_GAP = """X:1
M:4/4
L:1/16
Q:1/4=100
K:Dm
V: Vocal
% verse
D16 | D16 |
V: Ins
D16 | D16 |
"""


def test_silent_bar_answer_is_not_a_fake_call_response():
    data = inspect_text(UNANSWERED_GAP, "--json", "--strict")
    assert data["call_response"] == 0.0
    assert data["silent_bar_answer_ratio"] == 1.0


def test_instrument_in_every_gap_gives_one_and_no_gap_is_none():
    answered = inspect_text(ANSWERED_GAP, "--json", "--strict")
    assert answered["call_response"] == 1.0
    none = inspect_text(NO_GAP, "--json", "--strict")
    assert none["call_response"] is None


def test_observations_are_report_only_and_in_compact_json_and_verbose():
    tmp = tempfile.mkdtemp(prefix="abc_obs_")
    abc = os.path.join(tmp, "song.abc")
    report = os.path.join(tmp, "song.report.json")
    p = run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", os.path.join(ASSETS,
                                        "example_blueprint_skeleton.json"),
             "--fill", os.path.join(ASSETS, "example_fill.json"),
             "--intake", os.path.join(ASSETS, "example_intake.json"),
             "-o", abc, "--report", report, "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    compact = os.path.join(tmp, "report.json")
    p = run([VALIDATE, abc, "--report", report, "--compact-out", compact,
             "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    data = json.load(open(compact, encoding="utf-8"))
    obs = data["observations"]
    for key in ("inner_rest_beats", "inner_rest_share",
                "full_bar_vocal_rest_count", "distinct_bar_rhythms",
                "repeated_line_pairs", "second_voice_cells_used",
                "distinct_interlude_blocks", "under_vocal_share"):
        assert key in obs, key
    assert "leap_report" in data
    verbose = run([VALIDATE, abc, "--report", report, "--verbose"]).stdout
    assert "OBSERVATIONS" in verbose
    assert "LEAPS" in verbose


def test_audit_prints_reference_observations_not_a_pass_certificate():
    tmp = tempfile.mkdtemp(prefix="abc_audit_")
    abc = os.path.join(tmp, "song.abc")
    with open(abc, "w", encoding="utf-8") as f:
        f.write("X:1\nM:4/4\nL:1/4\nQ:1/4=100\nK:Dm\n"
                "V:Vocal\nD4 _E4 D4 D4 | D4 D4 _E4 D4 |\n"
                "V:Ins\nD4 D4 D4 D4 | D4 D4 D4 D4 |\n")
    p = run([AUDIT, abc, "--max-seconds", "299", "--maqam", "kurd"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "REFERENCE BANDS (observation, not target)" in p.stdout
    assert "FEEL rows passed" not in p.stdout
    assert "not laws" in p.stdout
    assert "8/8" not in p.stdout
    assert "matched" in p.stdout and "unmatched" in p.stdout


def test_compile_report_carries_a_non_blocking_leap_warning_object():
    tmp = tempfile.mkdtemp(prefix="abc_compile_leap_")
    sk = {"meta": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                   "tempo": 100},
          "sections": [{"id": "v", "kind": "verse", "bars": [
              {"syl": "@v.L1:1-4"}, {"syl": "@v.L1:5-8"}]}]}
    fill = {"fill": {"v": [
        ["1:1 1:1 b7:1 1+:1", "rest", None, "@v.L1:1-4"],
        ["1:1 1:1 1:1 1:1", "rest", None, "@v.L1:5-8"]]}}
    intake = {"lines": [{"id": "v.L1", "section": "v",
                         "syllables": ["a"] * 8, "text": "a b c d e f g h",
                         "role": "sadr", "bayt": 1}]}
    paths = {}
    for name, data in (("sk", sk), ("fill", fill), ("intake", intake)):
        paths[name] = os.path.join(tmp, name + ".json")
        with open(paths[name], "w", encoding="utf-8") as f:
            json.dump(data, f)
    report = os.path.join(tmp, "report.json")
    p = run([os.path.join(SCRIPTS, "compile_abc.py"),
             "--skeleton", paths["sk"], "--fill", paths["fill"],
             "--intake", paths["intake"], "-o", os.path.join(tmp, "song.abc"),
             "--report", report, "--strict"])
    assert p.returncode == 0, p.stdout + p.stderr
    data = json.load(open(report, encoding="utf-8"))
    assert data["leap_report"]["leaps_ge_8_count"] >= 1
    assert data["leap_report"]["locations"][0]["line"] == "v.L1"
    assert any(w.get("code") == "leap_report"
               for w in data.get("warnings") or [])
