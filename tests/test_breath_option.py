"""0.3.17 W3: poem_breath prices a full-bar vocal rest; prosody is memory."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
sys.path.insert(0, os.path.join(BASE, "tests"))
from test_arrangement import (  # noqa: E402
    ANTARA, ARRANGE, AUTHOR, COMPILE, SKETCH, VALIDATE, make_song, options_for,
    write_arrangement_choice, write_ins_fixture, write_melody_fixture,
    WRITE_INS,
)


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def test_poem_breath_option_prices_a_tail_bar_per_long_sung_section():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp, ANTARA)
        p = options_for(song, "--form", "poem_breath")
        assert p.returncode == 0, p.stdout + p.stderr
        opts = load(os.path.join(song, "arrangement_options.json"))
        assert opts["options"]
        for row in opts["options"]:
            assert row["form"] == "poem_breath"
            assert row["breath_bars"] >= 1
            tails = [s for s in row["sections"] if s.get("tail_bars")]
            assert len(tails) == row["breath_bars"]
            for sec in tails:
                assert sec["kind"] in ("verse", "chorus")
                assert sum(sec["line_bars"].values()) >= 8
            for tempo in row["tempo_table"]:
                expected = row["total_bars"] * 4 * 60.0 / tempo["tempo"]
                assert abs(tempo["seconds"] - round(expected, 1)) <= 0.1
                assert tempo["file_seconds"] == round(
                    expected + 4 * 60.0 / tempo["tempo"], 1)


def test_breath_bar_reaches_skeleton_and_compiles_to_a_full_bar_vocal_rest():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp, ANTARA)
        p = options_for(song, "--form", "poem_breath")
        assert p.returncode == 0, p.stdout + p.stderr
        write_arrangement_choice(song, form="poem_breath", tempo=100)
        p = run([ARRANGE, "apply", "--song-dir", song, "--engine", BASE])
        assert p.returncode == 0, p.stdout + p.stderr
        form = load(os.path.join(song, "form_plan.json"))
        assert any(s.get("instrumental_after") for s in form["sections"])
        skel = load(os.path.join(song, "blueprint_skeleton.json"))
        by_id = {s["id"]: s for s in skel["sections"]}
        for sec in form["sections"]:
            assert len(by_id[sec["id"]]["bars"]) == sec["bars"]
        p = run([SKETCH, "--song-dir", song])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "weights:" in p.stdout
        assert "memory only; not a target" in p.stdout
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
                 "--abc2midi", "none", "--json", "--strict"])
        assert p.returncode == 0, p.stdout + p.stderr
        data = json.loads(p.stdout)
        assert data["full_bar_vocal_rest_count"] >= 1
        phrasing = next(r for r in data["craft"]["tests"]
                        if r["test"] == "phrasing")
        assert phrasing["status"] == "pass"
