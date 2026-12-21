"""0.3.19 W4: report-only review block and questions before packaging."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
VALIDATE = os.path.join(SCRIPTS, "validate_and_inspect.py")
PACKAGE = os.path.join(SCRIPTS, "package_out.py")
CORPUS = os.path.join(SCRIPTS, "corpus_use.py")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(BASE, "tests"))
from test_arrangement import (  # noqa: E402
    ANTARA, ARRANGE, AUTHOR, COMPILE, WRITE_INS, make_song,
    write_arrangement_choice, write_ins_fixture, write_melody_fixture,
)
import validate_and_inspect as vi  # noqa: E402


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def note_bar(midis, beats=4):
    events = []
    for midi in midis:
        events.append({"type": "note", "midi": midi, "dur": 1.0})
        beats -= 1.0
    if beats > 0:
        events.append({"type": "rest", "dur": beats})
    return {"events": events, "beats": 4.0}


def test_review_helpers_flag_the_expected_four_questions():
    # L1 bars 1-2 has repeats and a leap; L2 bars 5-6 is a pure step-walk.
    v_bars = [
        note_bar([60, 60, 67, 67]),
        note_bar([67, 67]),
        note_bar([]),
        note_bar([]),
        note_bar([60, 62, 64, 65]),
        note_bar([64, 62]),
    ]
    line_map = [
        {"line": "L1", "start_bar": 1, "end_bar": 2},
        {"line": "L2", "start_bar": 5, "end_bar": 6},
    ]
    mel = vi.melodic_review(v_bars, line_map)
    assert mel["step_walk_lines"] == ["L2"]
    assert mel["within_line"]["moves"] > 0
    assert mel["within_line"]["max_leap"] == 7

    i_bars = [note_bar([60, 62, 64, 65]), note_bar([60, 62, 64, 65]),
              note_bar([]), note_bar([65, 64, 62, 60])]
    inst = vi.instrument_review(i_bars)
    assert inst["active_bars"] == 3
    assert inst["distinct_bars"] == 2
    assert inst["most_repeated_count"] == 2
    assert round(inst["most_repeated_share"], 3) == 0.667
    assert inst["longest_active_run"] == 2

    air = vi.air_review(line_map, {"M": (4, 4), "Q": 100}, 10)
    assert air["gaps_bars"] == [2]
    assert air["median_line_gap_bars"] == 2.0
    assert air["median_line_gap_s"] == 4.8

    final = vi.final_line_review(v_bars, line_map, {"M": (4, 4), "Q": 100}, 9)
    assert final["line"] == "L2"
    assert final["peak_in_last_line"] is False
    assert final["global_peak_bar"] == 1

    review = {
        "melodic": mel,
        "instrument": inst,
        "air": air,
        "final": final,
    }
    questions = vi.feel_review_questions(
        review,
        [{"lines": ["intro.L1", "verse_1.L1"], "similarity": 0.1}],
        {"actual_seconds": 100, "ceiling_seconds": 300},
        [{"terms": ["microtonal ornaments"], "status": "dropped"}],
    )
    text = "\n".join(questions)
    assert "Ceiling use is 33%" in text
    assert "Returning line similarity is low" in text
    assert "step-walk" not in text  # helper wording says "no repeated note"
    assert "no repeated note or leap" in text
    assert "of active instrument bars repeat one bar" in text
    assert "highest vocal note is at bar 1" in text
    assert "style row(s) are dropped" in text
    assert review["ceiling"]["ceiling_use_pct"] == 33.3


def test_compact_report_and_validation_carry_review_questions_without_gating():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp, ANTARA, max_seconds=600)
        p = run([ARRANGE, "options", "--song-dir", song,
                 "--tempo-min", "90", "--tempo-max", "110",
                 "--max-seconds", "600"])
        assert p.returncode == 0, p.stdout + p.stderr
        write_arrangement_choice(song)
        p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
        assert p.returncode == 0, p.stdout + p.stderr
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
        p = run([COMPILE, "--skeleton",
                 os.path.join(song, "blueprint_skeleton.json"),
                 "--fill", os.path.join(song, "fill.json"),
                 "--intake", os.path.join(song, "intake.json"),
                 "-o", os.path.join(song, "song.abc"),
                 "--report", os.path.join(song, "song.report.json"),
                 "--validation-out", os.path.join(song, "song.validation.abc"),
                 "--strict"])
        assert p.returncode == 0, p.stdout + p.stderr
        p = run([VALIDATE, os.path.join(song, "song.abc"),
                 "--report", os.path.join(song, "song.report.json"),
                 "--validation", os.path.join(song, "song.validation.abc"),
                 "--abc2midi", "none", "--strict"])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "REVIEW (questions, not gates)" in p.stdout
        report = load(os.path.join(song, "report.json"))
        assert report["ok"] is True
        review = report["review"]
        assert review and review["ceiling"]["ceiling_use_pct"] < 85.0
        for key in ("melodic", "instrument", "air", "final"):
            assert key in review
        questions = report["review_questions"]
        assert any("Ceiling use is" in q for q in questions)
        # The compact report is still a normal delivery report.
        p = run([CORPUS, "init", song])
        assert p.returncode == 0, p.stdout + p.stderr
        p = run([PACKAGE, "--song-dir", song,
                 "-o", os.path.join(song, "out.zip")])
        assert p.returncode == 0, p.stdout + p.stderr
        assert os.path.isfile(os.path.join(song, "out.zip"))
        # Validation prints the questions and keeps them in JSON, without failing.
        p = run([VALIDATE, os.path.join(song, "song.abc"),
                 "--report", os.path.join(song, "song.report.json"),
                 "--validation", os.path.join(song, "song.validation.abc"),
                 "--max-seconds", "600", "--maqam", "kurd",
                 "--abc2midi", "none", "--strict"])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "Ceiling use is" in p.stdout
        p = run([VALIDATE, os.path.join(song, "song.abc"),
                 "--report", os.path.join(song, "song.report.json"),
                 "--max-seconds", "600", "--maqam", "kurd", "--json"])
        assert p.returncode == 0, p.stdout + p.stderr
        data = json.loads(p.stdout)
        assert data["review_questions"]
        assert any("Ceiling use is" in q for q in data["review_questions"])
