#!/usr/bin/env python3
"""0.3.14 W7: verify checks hashes, packed copies and report status."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
sys.path.insert(0, os.path.join(BASE, "tests"))
from test_package_out import make_delivery_song, run as run_pkg  # noqa: E402

STATE = os.path.join(SCRIPTS, "song_state.py")


def state(*args):
    return subprocess.run([sys.executable, STATE, *args], cwd=BASE,
                          capture_output=True, text=True)


def package(tmp):
    song = make_delivery_song(tmp)
    out = os.path.join(song, "out.zip")
    p = run_pkg(song, out)
    assert p.returncode == 0, p.stderr
    return song, out


def rewrite_zip(path, mutate):
    tmp = path + ".new"
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, "w") as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            data = mutate(info.filename, data)
            if data is None:
                continue
            dst.writestr(info, data)
    os.replace(tmp, path)


def test_untampered_package_verifies_and_done_succeeds():
    with tempfile.TemporaryDirectory() as tmp:
        song, out = package(tmp)
        assert state("start", song).returncode == 0
        p = state("verify", song)
        assert p.returncode == 0, p.stderr
        p = state("done", song, "--out-zip", out)
        assert p.returncode == 0, p.stderr


def test_tampered_member_fails_and_names_the_member():
    with tempfile.TemporaryDirectory() as tmp:
        song, out = package(tmp)
        def tamper(name, data):
            return b"tampered\n" if name == "05_lyrics_scan.json" else data
        rewrite_zip(out, tamper)
        p = state("verify", song)
        assert p.returncode == 1
        assert "05_lyrics_scan.json" in p.stderr
        assert "sha256" in p.stderr
        assert state("done", song, "--out-zip", out).returncode == 1


def test_folder_drift_fails_and_names_the_file():
    with tempfile.TemporaryDirectory() as tmp:
        song, out = package(tmp)
        with open(os.path.join(song, "song.abc"), "w", encoding="utf-8") as f:
            f.write("X:1\nK:C\n")
        p = state("verify", song)
        assert p.returncode == 1
        assert "09_song.abc differs from song.abc" in p.stderr


def test_missing_trace_manifest_fails():
    with tempfile.TemporaryDirectory() as tmp:
        song, out = package(tmp)
        rewrite_zip(out, lambda name, data: None
                    if name == "15_trace.jsonl" else data)
        p = state("verify", song)
        assert p.returncode == 1
        assert "15_trace.jsonl" in p.stderr


def test_failed_report_ok_fails_verify_and_done():
    with tempfile.TemporaryDirectory() as tmp:
        song, out = package(tmp)
        path = os.path.join(song, "report.json")
        data = json.load(open(path, encoding="utf-8"))
        data["ok"] = False
        data["errors"] = ["[bar_sum] bar 1"]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        p = state("verify", song)
        assert p.returncode == 1
        assert "report.json says not ok" in p.stderr


def test_judge_page_beside_out_zip_never_fails_verify_or_done():
    with tempfile.TemporaryDirectory() as tmp:
        song, out = package(tmp)
        assert state("start", song).returncode == 0
        with open(os.path.join(song, "judge.md"), "w", encoding="utf-8") as f:
            f.write("# Judge: song\n")
        p = state("verify", song)
        assert p.returncode == 0, p.stderr
        p = state("done", song, "--out-zip", out)
        assert p.returncode == 0, p.stderr
