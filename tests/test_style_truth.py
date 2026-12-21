"""0.3.17 W5: style claims sit beside measurements; numbers are owner mirrors."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
VALIDATOR = os.path.join(SCRIPTS, "validate_and_inspect.py")
PAPER = os.path.join(SCRIPTS, "paper.py")
GOOD = os.path.join(BASE, "tests", "fixtures", "craft_good")
sys.path.insert(0, os.path.join(BASE, "tests"))
from test_package_out import make_delivery_song, run as run_pkg  # noqa: E402


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def test_style_audit_places_rows_beside_measured_behavior_without_gating():
    with tempfile.TemporaryDirectory() as tmp:
        abc = os.path.join(tmp, "song.abc")
        rep = os.path.join(tmp, "song.report.json")
        shutil.copy(os.path.join(GOOD, "song.abc"), abc)
        shutil.copy(os.path.join(GOOD, "song.report.json"), rep)
        with open(os.path.join(tmp, "brief.json"), "w", encoding="utf-8") as f:
            json.dump({
                "schema": "brief/1", "mode": "delivery",
                "parameters": {"key": "Dm", "maqam": "kurd",
                               "meter": "2/4", "tempo": 80},
                "targets": {"melisma": 1.4},
                "style_terms": [
                    {"term": "melismatic", "status": "kept",
                     "target": "melisma"},
                    {"term": "massive choir", "status": "kept",
                     "target": "chorus_lift"},
                    {"term": "microtonal", "status": "dropped",
                     "why": "the score is 12-tone",
                     "replaced_by": "Ajam ornaments"},
                    {"term": "tender", "status": "adapted",
                     "why": "sparse answer line"},
                ]}, f)
        compact = os.path.join(tmp, "report.json")
        p = run([VALIDATOR, abc, "--report", rep, "--compact-out", compact,
                 "--abc2midi", "none", "--json", "--strict"])
        assert p.returncode == 0, p.stdout + p.stderr
        data = json.load(open(compact, encoding="utf-8"))
        assert data["ok"] is True and data["errors"] == []
        audit = data["style_audit"]
        assert len(audit) == 4
        rows = {tuple(r["terms"]): r for r in audit}
        mel = rows[("melismatic",)]
        assert mel["status"] == "kept" and mel["declared_target"] == "melisma"
        assert mel["declared_value"] == 1.4
        assert isinstance(mel["measured"]["melisma_rate"], float)
        assert "chorus_lift" in mel["measured"]
        assert "call_response" in mel["measured"]
        assert "ins_under_vocal" in mel["measured"]
        assert rows[("massive choir",)].get("claim_note") == "kept_non_notatable"
        assert "claim_note" not in rows[("microtonal",)]
        assert "style_audit_summary" in data
        assert "4 style row(s)" in data["style_audit_summary"]


def test_composer_card_hides_threshold_numbers_but_keeps_counts():
    p = run([VALIDATOR, os.path.join(GOOD, "song.abc"),
             "--report", os.path.join(GOOD, "song.report.json"),
             "--abc2midi", "none"])
    assert p.returncode == 0, p.stdout + p.stderr
    assert "CRAFT" in p.stdout
    assert "(target" not in p.stdout.lower()
    j = run([VALIDATOR, os.path.join(GOOD, "song.abc"),
             "--report", os.path.join(GOOD, "song.report.json"),
             "--abc2midi", "none", "--json"])
    data = json.loads(j.stdout)
    assert any("target" in str(row.get("detail", "")).lower()
               for row in data["craft"]["tests"])


def test_honest_dropped_and_adapted_rows_pass_check_brief_and_kept_does_not_gate_package():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_delivery_song(tmp)
        with open(os.path.join(song, "style.txt"), "w", encoding="utf-8") as f:
            f.write("massive choir, microtonal, melismatic")
        brief = json.load(open(os.path.join(song, "brief.json"), encoding="utf-8"))
        # Missing the two new phrases fails the coverage gate.
        p = run([PAPER, "check-brief", song, "--require-parameters",
                 "--require-duration", "--require-style"])
        assert p.returncode != 0
        assert "massive choir" in (p.stderr + p.stdout)
        brief["style_terms"] = [
            {"term": "melismatic", "status": "adapted", "target": "melisma",
             "why": "short turns carry the ornament"},
            {"term": "massive choir", "status": "kept",
             "target": "ins_under_vocal",
             "why": "the answer line substitutes for the choir"},
            {"term": "microtonal", "status": "dropped",
             "why": "the score is 12-tone", "replaced_by": "Ajam ornaments"},
        ]
        with open(os.path.join(song, "brief.json"), "w", encoding="utf-8") as f:
            json.dump(brief, f, ensure_ascii=False, indent=2)
        p = run([PAPER, "check-brief", song, "--require-parameters",
                 "--require-duration", "--require-style"])
        assert p.returncode == 0, p.stdout + p.stderr
        report = json.load(open(os.path.join(song, "report.json"), encoding="utf-8"))
        report["style_audit"] = [{"terms": ["massive choir"], "status": "kept",
                                  "claim_note": "kept_non_notatable"}]
        with open(os.path.join(song, "report.json"), "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        out = os.path.join(tmp, "out.zip")
        p = run_pkg(song, out)
        assert p.returncode == 0, p.stderr
        assert os.path.isfile(out)


def test_docs_call_numbers_mirrors_not_composer_goals():
    skill = " ".join(open(os.path.join(BASE, "SKILL.md"),
                          encoding="utf-8").read().split()).lower()
    assert "three passes" not in skill
    assert "do not re-edit notes to raise a numeric row" in skill
    metrics = " ".join(open(os.path.join(BASE, "references", "metrics.md"),
                            encoding="utf-8").read().split())
    assert "owner/reference mirrors" in metrics
    assert "not composer writing goals" in metrics
    package = open(os.path.join(BASE, "references", "package.md"),
                   encoding="utf-8").read()
    assert "style_audit" in package and "kept_non_notatable" in package
