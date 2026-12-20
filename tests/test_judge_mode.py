"""0.3.17 W6: judge mode honesty and non-gating state recording."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(BASE, "scripts", "song_state.py")


def state(*args):
    return subprocess.run([sys.executable, STATE, *args], cwd=BASE,
                          capture_output=True, text=True)


def make_delivery(tmp):
    brief = {
        "schema": "brief/1",
        "parameters": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                       "tempo": 80},
        "assumed": [], "assumptions": [],
        "lines": [{"id": "B1", "role": "spine", "text": "the warning"}],
        "style_decisions": [],
    }
    with open(os.path.join(tmp, "brief.json"), "w", encoding="utf-8") as f:
        json.dump(brief, f)
    with open(os.path.join(tmp, "plan.json"), "w", encoding="utf-8") as f:
        f.write("{}")
    with open(os.path.join(tmp, "craft.json"), "w", encoding="utf-8") as f:
        json.dump({"schema": "craft/1",
                   "tests": [{"test": "phrasing", "status": "pass"}],
                   "summary": {"pass": 1, "below": 0, "waived": 0}}, f)
    with open(os.path.join(tmp, "report.json"), "w", encoding="utf-8") as f:
        json.dump({"schema": "report/1", "ok": True, "errors": []}, f)
    with open(os.path.join(tmp, "song.abc"), "w", encoding="utf-8") as f:
        f.write("X:1\n")
    out = os.path.join(tmp, "out.zip")
    import zipfile
    manifest = []
    with zipfile.ZipFile(out, "w") as z:
        for name, src in (("09_song.abc", "song.abc"),
                          ("12_report.json", "report.json")):
            raw = open(os.path.join(tmp, src), "rb").read()
            z.writestr(name, raw)
            manifest.append({"schema": "trace/1", "file": name,
                             "role": "slot", "bytes": len(raw),
                             "sha256": hashlib.sha256(raw).hexdigest()})
        trace_lines = [{"schema": "trace/1", "tool": "test",
                        "mode": "delivery"}] + manifest
        z.writestr("15_trace.jsonl", "\n".join(
            json.dumps(row, sort_keys=True) for row in trace_lines) + "\n")
    return out


def test_self_review_page_mode_is_inferred_and_never_changes_zip():
    with tempfile.TemporaryDirectory() as tmp:
        assert state("start", tmp).returncode == 0
        out = make_delivery(tmp)
        assert state("verify", tmp).returncode == 0
        before = hashlib.sha256(open(out, "rb").read()).hexdigest()
        page = os.path.join(tmp, "judge.md")
        with open(page, "w", encoding="utf-8") as f:
            f.write("# Judge: test\n\n**Review mode:** self-review (same agent)\n")
        p = state("judge", tmp, "--outcome", "ok", "--path", page)
        assert p.returncode == 0, p.stderr
        status = json.load(open(os.path.join(tmp, "status.json"),
                                encoding="utf-8"))
        assert status["judge"]["judge_mode"] == "self-review"
        run_md = open(os.path.join(tmp, "RUN.md"), encoding="utf-8").read()
        assert "**Judge mode:** self-review" in run_md
        assert state("done", tmp, "--out-zip", out).returncode == 0
        assert hashlib.sha256(open(out, "rb").read()).hexdigest() == before


def test_explicit_independent_mode_is_recorded_and_failure_never_blocks_done():
    with tempfile.TemporaryDirectory() as tmp:
        assert state("start", tmp).returncode == 0
        out = make_delivery(tmp)
        p = state("judge", tmp, "--outcome", "failed", "--mode", "independent",
                  "--error", "judge timed out")
        assert p.returncode == 0, p.stderr
        status = json.load(open(os.path.join(tmp, "status.json"),
                                encoding="utf-8"))
        assert status["judge"]["judge_mode"] == "independent"
        assert status["judge"]["outcome"] == "failed"
        run_md = open(os.path.join(tmp, "RUN.md"), encoding="utf-8").read()
        assert "**Judge mode:** independent" in run_md
        assert state("done", tmp, "--out-zip", out).returncode == 0


def test_song_flow_asks_for_independent_mode_and_skill_warns_single_agent():
    song = open(os.path.join(BASE, "agents", "song.md"), encoding="utf-8").read()
    assert "--mode independent" in song
    assert "Review mode:** independent" in song
    skill = open(os.path.join(BASE, "SKILL.md"), encoding="utf-8").read()
    assert "**Review mode:** self-review (same agent)" in skill
    assert "Never call it independent" in skill
