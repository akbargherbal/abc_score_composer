#!/usr/bin/env python3
"""0.3.16 W3: one owner ceiling and no hidden margin in audit."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
VALIDATE = os.path.join(SCRIPTS, "validate_and_inspect.py")
COMPILE = os.path.join(SCRIPTS, "compile_abc.py")
sys.path.insert(0, SCRIPTS)
from arrange import _tempo_rows  # noqa: E402


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def abc_for(seconds):
    body = ["C |" for _ in range(int(seconds))]
    notes = "\n".join(body)
    return ("X:1\nM:1/4\nL:1/4\nQ:1/4=60\nK:C\n"
            "V: Vocal\n" + notes + "\nV: Ins\n" + notes + "\n")


def audit_seconds(seconds, limit=300):
    with tempfile.TemporaryDirectory() as tmp:
        abc = os.path.join(tmp, "song.abc")
        with open(abc, "w", encoding="utf-8") as f:
            f.write(abc_for(seconds))
        return run([VALIDATE, abc, "--max-seconds", str(limit),
                    "--maqam", "ajam"])


def test_299_seconds_fits_a_300_second_owner_ceiling():
    p = audit_seconds(299)
    assert p.returncode == 0, p.stdout + p.stderr
    assert "299.0 s of 300.0" in p.stdout
    assert "299.0 s of 299.0" not in p.stdout


def test_300_seconds_fits_and_301_reports_named_hard_row():
    p = audit_seconds(300)
    assert p.returncode == 0, p.stdout + p.stderr
    p = audit_seconds(301)
    assert p.returncode == 0, p.stdout + p.stderr
    assert "duration <= owner limit" in p.stdout
    assert "301.0 s of 300.0" in p.stdout
    assert "FAIL" in p.stdout


def test_validation_audit_has_no_hidden_margin_constant():
    profile = os.path.join(BASE, "assets", "benchmark_profile.json")
    import json
    data = json.load(open(profile, encoding="utf-8"))
    assert data["hard"]["duration_margin"] == 1.0


def test_arrange_fit_rejects_300_musical_seconds_at_144_bpm_under_300():
    rows = _tempo_rows(180, 4, 144, 145, 1, 300)
    first, second = rows
    assert first["tempo"] == 144
    assert first["seconds"] == 300.0
    assert first["file_seconds"] == 301.7
    assert first["fits"] is False
    assert second["tempo"] == 145
    assert second["file_seconds"] == 299.6
    assert second["fits"] is True


def test_compile_uses_the_same_file_clock_at_the_boundary():
    def compile_at(tempo):
        with tempfile.TemporaryDirectory() as tmp:
            skeleton = {
                "meta": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                         "tempo": tempo},
                "sections": [{"id": "verse", "kind": "verse",
                              "bars": [{} for _ in range(180)]}],
            }
            fill = {"fill": {"verse": [["1:4", "1:4"] for _ in range(180)]}}
            paths = {}
            for name, data in (("skeleton", skeleton), ("fill", fill)):
                path = os.path.join(tmp, name + ".json")
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False)
                paths[name] = path
            intake = os.path.join(tmp, "intake.json")
            with open(intake, "w", encoding="utf-8") as f:
                json.dump({"duration": {"ceiling_seconds": 300}}, f)
            report = os.path.join(tmp, "song.report.json")
            p = run([COMPILE, "--skeleton", paths["skeleton"],
                     "--fill", paths["fill"], "--intake", intake,
                     "-o", os.path.join(tmp, "song.abc"),
                     "--report", report])
            data = None
            if os.path.isfile(report):
                with open(report, encoding="utf-8") as f:
                    data = json.load(f)
            return p, data

    p, _ = compile_at(144)
    assert p.returncode == 1
    assert '"duration_over"' in p.stdout
    p, data = compile_at(145)
    assert p.returncode == 0, p.stdout + p.stderr
    assert data["duration"]["file_seconds"] == 299.6
    assert data["native"]["stop_bars"] == 1
