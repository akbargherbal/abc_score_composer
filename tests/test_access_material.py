"""0.3.17 W4: optional examples, phrase seeds and write_ins dry run."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
SKETCH = os.path.join(SCRIPTS, "sketch_melody.py")
WRITE_INS = os.path.join(SCRIPTS, "write_ins.py")
sys.path.insert(0, os.path.join(BASE, "tests"))
from test_arrangement import ANTARA, make_song, suggest_and_apply  # noqa: E402
from test_second_voice import make_song as make_ins_song, write_spec  # noqa: E402


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def test_seeds_are_labeled_capped_and_write_no_melody():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp, ANTARA)
        suggest_and_apply(song)
        p = run([SKETCH, "--song-dir", song, "--seeds"])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "seed material; transcription-level, maqam unverified; adapt or ignore; not a template" in p.stdout
        assert p.stdout.count("  seed P") <= 2
        assert not os.path.exists(os.path.join(song, "melody.json"))


def test_rhythm_menu_and_examples_are_reachable_in_docs():
    skill = open(os.path.join(BASE, "SKILL.md"), encoding="utf-8").read()
    assert "rhythm_menu.py --skeleton" in skill
    assert "--seeds" in skill
    vocal = open(os.path.join(BASE, "references", "vocal_craft.md"),
                 encoding="utf-8").read()
    assert "## Examples (behavior, not templates)" in vocal
    assert "Changed return" in vocal
    assert "Ajam phrase shape" in vocal
    assert "SheetSage2" in vocal
    arrangement = open(os.path.join(BASE, "references", "arrangement.md"),
                       encoding="utf-8").read()
    assert "rhythm_menu.py" in arrangement
    assert "--seeds" in arrangement


def test_write_ins_dry_run_prints_placement_and_writes_nothing():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_ins_song(tmp)
        write_spec(song)
        before = open(os.path.join(song, "fill.json"), encoding="utf-8").read()
        p = run([WRITE_INS, "--song-dir", song, "--dry-run"])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "[dry-run] no file written" in p.stdout
        assert "section intro" in p.stdout
        assert "rule 1: cell 'motif' on 'all'" in p.stdout
        assert "vocal-silent" in p.stdout
        assert open(os.path.join(song, "fill.json"), encoding="utf-8").read() == before
        assert not os.path.exists(os.path.join(
            song, "16_work", "history", "fill.before_ins.json"))
