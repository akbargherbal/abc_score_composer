#!/usr/bin/env python3
"""0.3.1 W2: one stub run writes status.json and RUN.md."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(BASE, "scripts", "song_state.py")


def run(*args):
    return subprocess.run([sys.executable, STATE, *args], cwd=BASE,
                          capture_output=True, text=True)


def load(tmp):
    with open(os.path.join(tmp, "status.json"), encoding="utf-8") as f:
        return json.load(f)


def make_delivery(tmp, brief=None):
    brief = brief or {
        "schema": "brief/1",
        "parameters": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                       "tempo": 80},
        "assumed": ["maqam"],
        "assumptions": [{"field": "maqam", "value": "kurd",
                         "why": "the style names Maqam Kurd"}],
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
    slots = ["09_song.abc", "12_report.json"]
    if (brief.get("mode") or "delivery") == "full_review":
        for name in ("record.json", "read_back.json"):
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
                f.write("{}")
        for name in ("brief.md", "shape.md", "record.md", "read_back.md"):
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
                f.write("# page\n")
        slots += ["04_plan.json", "10_craft.json"]
    import hashlib
    folder_for = {
        "09_song.abc": "song.abc",
        "12_report.json": "report.json",
        "04_plan.json": "plan.json",
        "10_craft.json": "craft.json",
    }
    manifest = []
    with zipfile.ZipFile(out, "w") as z:
        for name in slots:
            folder_name = folder_for.get(name)
            path = os.path.join(tmp, folder_name) if folder_name else None
            if path and os.path.isfile(path):
                raw = open(path, "rb").read()
            else:
                raw = (b"X:1\n" if name.endswith(".abc") else b"{}")
            z.writestr(name, raw)
            manifest.append({
                "schema": "trace/1", "file": name, "role": "slot",
                "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            })
        trace_lines = [{"schema": "trace/1", "tool": "test",
                        "mode": brief.get("mode") or "delivery"}] + manifest
        z.writestr("15_trace.jsonl", "\n".join(
            json.dumps(row, sort_keys=True) for row in trace_lines) + "\n")
    return out


def test_stub_run_moves_running_to_done():
    with tempfile.TemporaryDirectory() as tmp:
        p = run("start", tmp)
        assert p.returncode == 0, p.stderr
        data = load(tmp)
        assert data["schema"] == "run/1"
        assert data["state"] == "running"
        assert data["stage"] == "interpreter"
        assert data["attempts"] == {"interpreter": 0, "composer": 0}
        assert data["song_dir"] == os.path.abspath(tmp)
        assert os.path.isfile(os.path.join(tmp, "RUN.md"))

        assert run("attempt", tmp, "interpreter").returncode == 0
        assert run("session", tmp, "interpreter", "ses_1").returncode == 0
        assert run("stage", tmp, "composer").returncode == 0
        out = make_delivery(tmp)
        assert run("verify", tmp).returncode == 0
        p = run("done", tmp, "--out-zip", out)
        assert p.returncode == 0, p.stderr

        data = load(tmp)
        assert data["state"] == "done"
        assert data["stage"] == "done"
        assert data["out_zip"] == os.path.abspath(out)
        assert data["interpreter_session"] == "ses_1"
        assert data["attempts"]["interpreter"] == 1
        run_md = open(os.path.join(tmp, "RUN.md"), encoding="utf-8").read()
        assert os.path.abspath(out) in run_md
        assert "**Key:** Dm" in run_md
        assert "**Maqam:** kurd" in run_md
        assert "**Meter:** 4/4" in run_md
        assert "**Tempo:** 80" in run_md
        assert "**Pages:** -" in run_md
        assert "maqam: the style names Maqam Kurd" in run_md


def test_failure_is_one_line_and_stops():
    with tempfile.TemporaryDirectory() as tmp:
        assert run("start", tmp).returncode == 0
        p = run("fail", tmp, "--stage", "interpreter",
                "--error", "brief.json: metre is not a parameter")
        assert p.returncode == 1
        data = load(tmp)
        assert data["state"] == "failed"
        assert data["stage"] == "interpreter"
        assert data["error"] == "brief.json: metre is not a parameter"
        assert "\n" not in data["error"]
        run_md = open(os.path.join(tmp, "RUN.md"), encoding="utf-8").read()
        assert "**State:** failed" in run_md
        assert "brief.json: metre is not a parameter" in run_md


def test_verify_does_not_gate_on_a_craft_below_row():
    with tempfile.TemporaryDirectory() as tmp:
        assert run("start", tmp).returncode == 0
        make_delivery(tmp)
        path = os.path.join(tmp, "craft.json")
        with open(path, encoding="utf-8") as f:
            craft = json.load(f)
        craft["tests"][0]["status"] = "below"
        craft["summary"] = {"pass": 0, "below": 1, "waived": 0}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(craft, f)
        p = run("verify", tmp)
        assert p.returncode == 0, p.stderr


def test_verify_names_the_missing_artifact():
    with tempfile.TemporaryDirectory() as tmp:
        assert run("start", tmp).returncode == 0
        p = run("verify", tmp)
        assert p.returncode == 1
        assert "missing song.abc" in p.stderr


def test_done_refuses_an_incomplete_delivery():
    with tempfile.TemporaryDirectory() as tmp:
        assert run("start", tmp).returncode == 0
        with open(os.path.join(tmp, "song.abc"), "w", encoding="utf-8") as f:
            f.write("X:1\n")
        p = run("done", tmp)
        assert p.returncode == 1
        assert "cannot finish" in p.stderr
        assert load(tmp)["state"] == "running"


def test_verify_full_review_requires_paper_artifacts():
    with tempfile.TemporaryDirectory() as tmp:
        assert run("start", tmp).returncode == 0
        with open(os.path.join(tmp, "brief.json"), "w", encoding="utf-8") as f:
            json.dump({"schema": "brief/1", "mode": "full_review",
                       "parameters": {"key": "Dm", "maqam": "kurd",
                                      "meter": "4/4", "tempo": 80},
                       "lines": [{"id": "B1", "role": "spine",
                                  "text": "the warning"}],
                       "style_decisions": []}, f)
        with open(os.path.join(tmp, "song.abc"), "w", encoding="utf-8") as f:
            f.write("X:1\n")
        with open(os.path.join(tmp, "report.json"), "w", encoding="utf-8") as f:
            json.dump({"schema": "report/1", "ok": True, "errors": []}, f)
        out = os.path.join(tmp, "out.zip")
        import hashlib
        with open(os.path.join(tmp, "rest.json"), "w", encoding="utf-8") as f:
            f.write("{}")
        report_raw = open(os.path.join(tmp, "report.json"), "rb").read()
        slots = {
            "09_song.abc": b"X:1\n",
            "04_plan.json": b"{}",
            "10_craft.json": b"{}",
            "12_report.json": report_raw,
        }
        manifest = [{
            "schema": "trace/1", "file": name, "role": "slot",
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
        } for name, raw in slots.items()]
        with zipfile.ZipFile(out, "w") as z:
            for name, raw in slots.items():
                z.writestr(name, raw)
            z.writestr("15_trace.jsonl", "\n".join(
                json.dumps(row, sort_keys=True) for row in
                [{"schema": "trace/1", "mode": "full_review"}] + manifest) + "\n")
        p = run("verify", tmp)
        assert p.returncode == 1
        assert "missing record.json" in p.stderr
        for name in ("record.json", "read_back.json", "plan.json",
                     "craft.json"):
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
                f.write("{}")
        # Rebuild the archive after the folder files exist, as a package would.
        os.remove(out)
        slots = {
            "09_song.abc": b"X:1\n",
            "04_plan.json": b"{}",
            "10_craft.json": b"{}",
            "12_report.json": report_raw,
        }
        manifest = [{
            "schema": "trace/1", "file": name, "role": "slot",
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
        } for name, raw in slots.items()]
        with zipfile.ZipFile(out, "w") as z:
            for name, raw in slots.items():
                z.writestr(name, raw)
            z.writestr("15_trace.jsonl", "\n".join(
                json.dumps(row, sort_keys=True) for row in
                [{"schema": "trace/1", "mode": "full_review"}] + manifest) + "\n")
        assert run("verify", tmp).returncode == 0


def test_show_reports_the_stage():
    with tempfile.TemporaryDirectory() as tmp:
        assert run("start", tmp).returncode == 0
        p = run("show", tmp)
        assert p.returncode == 0
        assert "running" in p.stdout
        assert "interpreter" in p.stdout


def test_judge_ok_path_is_recorded_beside_out_zip():
    with tempfile.TemporaryDirectory() as tmp:
        assert run("start", tmp).returncode == 0
        out = make_delivery(tmp)
        assert run("verify", tmp).returncode == 0
        page = os.path.join(tmp, "judge.md")
        with open(page, "w", encoding="utf-8") as f:
            f.write("# Judge: song\n")
        p = run("judge", tmp, "--outcome", "ok", "--path", page)
        assert p.returncode == 0, p.stderr
        data = load(tmp)
        assert data["judge"]["outcome"] == "ok"
        assert data["judge"]["path"] == os.path.abspath(page)
        run_md = open(os.path.join(tmp, "RUN.md"), encoding="utf-8").read()
        assert "**Judge:** " + os.path.abspath(page) in run_md
        p = run("done", tmp, "--out-zip", out)
        assert p.returncode == 0, p.stderr
        assert load(tmp)["state"] == "done"


def test_judge_failure_is_recorded_and_delivery_still_finishes():
    with tempfile.TemporaryDirectory() as tmp:
        assert run("start", tmp).returncode == 0
        out = make_delivery(tmp)
        assert run("verify", tmp).returncode == 0
        p = run("judge", tmp, "--outcome", "failed",
                "--error", "judge timed out")
        assert p.returncode == 0, p.stderr
        data = load(tmp)
        assert data["judge"]["outcome"] == "failed"
        assert data["judge"]["error"] == "judge timed out"
        assert "judge timed out" in open(os.path.join(tmp, "RUN.md"),
                                          encoding="utf-8").read()
        p = run("done", tmp, "--out-zip", out)
        assert p.returncode == 0, p.stderr
        assert load(tmp)["state"] == "done"


def test_done_passes_with_no_judge_page_or_judge_record():
    with tempfile.TemporaryDirectory() as tmp:
        assert run("start", tmp).returncode == 0
        out = make_delivery(tmp)
        assert run("verify", tmp).returncode == 0
        assert run("done", tmp, "--out-zip", out).returncode == 0
        assert load(tmp)["judge"] is None


def test_judge_missing_outcome_is_recorded_without_blocking():
    with tempfile.TemporaryDirectory() as tmp:
        assert run("start", tmp).returncode == 0
        out = make_delivery(tmp)
        p = run("judge", tmp, "--outcome", "missing")
        assert p.returncode == 0, p.stderr
        assert load(tmp)["judge"]["outcome"] == "missing"
        assert run("done", tmp, "--out-zip", out).returncode == 0
