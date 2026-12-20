"""0.3.17 W1: compile, validate and audit report bars and file_bars alike."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
GOLDEN = os.path.join(BASE, "tests", "fixtures", "golden_0_2_8", "form")


def run(args):
    return subprocess.run([sys.executable, *args], capture_output=True,
                          text=True, cwd=BASE)


def test_compile_validate_audit_agree_on_musical_and_written_bars():
    with tempfile.TemporaryDirectory() as tmp:
        abc = os.path.join(tmp, "song.abc")
        rep = os.path.join(tmp, "song.report.json")
        val = os.path.join(tmp, "song.validation.abc")
        p = run([os.path.join(SCRIPTS, "compile_abc.py"), "--skeleton",
                 os.path.join(GOLDEN, "skeleton.json"), "--fill",
                 os.path.join(GOLDEN, "fill.json"), "--intake",
                 os.path.join(GOLDEN, "intake.json"), "-o", abc,
                 "--report", rep, "--validation-out", val, "--strict"])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "132 bars (133 written)" in p.stdout
        comp = json.load(open(rep, encoding="utf-8"))
        v = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc,
                 "--report", rep, "--abc2midi", "none", "--json"])
        vdata = json.loads(v.stdout)
        a = run([os.path.join(SCRIPTS, "audit_score.py"), abc,
                 "--maqam", "kurd", "--json"])
        adata = json.loads(a.stdout)[0]
        assert (comp["bars"], comp["file_bars"]) == (132, 133)
        assert (vdata["bars"], vdata["file_bars"]) == (132, 133)
        assert (adata["bars"], adata["file_bars"]) == (132, 133)
        assert vdata["native"]["stop_bar_trimmed"] is True
        # Compact report carries the same two fields.
        assert vdata["bars"] + 1 == vdata["file_bars"]


def test_arrange_apply_names_a_bad_engine_path():
    with tempfile.TemporaryDirectory() as tmp:
        song = os.path.join(tmp, "song")
        os.makedirs(song)
        with open(os.path.join(song, "arrangement.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"sections": []}, f)
        p = run([os.path.join(SCRIPTS, "arrange.py"), "apply",
                 "--song-dir", song, "--engine", tmp])
        assert p.returncode != 0
        assert "--engine must be the skill folder" in (
            p.stderr + p.stdout)
