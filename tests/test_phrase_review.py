"""0.3.19 W2: phrase review in author_fill --check and sketch guidance."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
sys.path.insert(0, os.path.join(BASE, "tests"))
from test_arrangement import (  # noqa: E402
    ANTARA, AUTHOR, SKETCH, make_song, suggest_and_apply,
    write_melody_fixture,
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


def check_cmd(song):
    return run([AUTHOR, "--skeleton",
                os.path.join(song, "blueprint_skeleton.json"),
                "--melody", os.path.join(song, "melody.json"),
                "--intake", os.path.join(song, "intake.json"),
                "--check"])


def test_check_prints_phrase_review_and_flags_without_failing():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp, ANTARA)
        suggest_and_apply(song)
        write_melody_fixture(song)
        scan = load(os.path.join(song, "lyrics_scan.json"))
        n = {row["id"]: len(row["syllables"]) for row in scan["lines"]}
        melody = load(os.path.join(song, "melody.json"))
        lines = melody["lines"]

        # verse_1.L3: a pure step-walk (no repeated note, no leap >= 5 st).
        walk = ["1", "2", "b3", "4", "5", "4", "b3", "2"]
        lines["verse_1.L3"]["pitches"] = [
            walk[i % len(walk)] for i in range(n["verse_1.L3"])]

        # verse_1.L4: repeated note then a real leap (not a step-walk).
        hop = ["1", "1", "5", "5", "1", "1", "5", "5"]
        lines["verse_1.L4"]["pitches"] = [
            hop[i % len(hop)] for i in range(n["verse_1.L4"])]

        # Returning lyric pairs: intro.L1 == verse_1.L1 (same tune), while
        # intro.L2 == verse_1.L2 has a different tune (low similarity).
        lines["verse_1.L1"]["pitches"] = list(lines["verse_1.L1"]["pitches"])
        lines["intro.L1"]["pitches"] = list(lines["verse_1.L1"]["pitches"])
        lines["intro.L2"]["pitches"] = ["1"] * n["intro.L2"]
        lines["verse_1.L2"]["pitches"] = ["5"] * n["verse_1.L2"]
        dump(os.path.join(song, "melody.json"), melody)
        p = check_cmd(song)
        assert p.returncode == 0, p.stdout + p.stderr
        assert "[phrase review]" in p.stdout
        assert "within-line move(s)" in p.stdout
        hit = re.search(r"max (\d+) st", p.stdout)
        assert hit and 0 < int(hit.group(1)) <= 24, p.stdout.splitlines()[0]
        assert "step-walk verse_1.L3" in p.stdout
        assert "step-walk verse_1.L4" not in p.stdout
        assert "return intro.L1 -> verse_1.L1: similarity 1.00" in p.stdout
        assert "return intro.L2 -> verse_1.L2: similarity 0.00" in p.stdout
        assert "return changed too far; keep the hook, vary the tail" in p.stdout
        # The --check rows and the final OK line are still present.
        assert "groups " in p.stdout and "OK" in p.stdout


def test_phrase_review_keeps_the_ok_line_and_writes_no_fill():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp, ANTARA)
        suggest_and_apply(song)
        write_melody_fixture(song)
        p = check_cmd(song)
        assert p.returncode == 0, p.stdout + p.stderr
        assert "[phrase review]" in p.stdout
        assert "melody/2 valid (no file written)" in p.stdout
        assert not os.path.exists(os.path.join(song, "fill.json"))


def test_sketch_prints_phrase_reminder_and_writes_no_melody():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp, ANTARA)
        suggest_and_apply(song)
        p = run([SKETCH, "--song-dir", song])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "phrase reminder" in p.stdout
        assert "write a short hook first" in p.stdout
        assert "keep a returning hook's head" in p.stdout
        assert not os.path.exists(os.path.join(song, "melody.json"))
