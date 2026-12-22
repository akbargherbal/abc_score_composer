#!/usr/bin/env python3
"""Default model-facing stdout is capped at 4,000 characters."""

from __future__ import annotations

import io
import os
import sys
from contextlib import redirect_stdout

from test_e2e_acceptance import BASE, SCRIPTS, build_pipeline, run

sys.path.insert(0, os.path.join(BASE, "scripts"))
from abc_common import OUTPUT_LIMIT, bounded_cli  # noqa: E402


def test_bounded_cli_clips_and_names_the_file():
    def noisy():
        print("x" * 5000)
        return 0

    wrapped = bounded_cli(noisy, "report.json")
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = wrapped()
    assert code == 0
    text = buf.getvalue()
    assert len(text) <= OUTPUT_LIMIT
    assert "[truncated; full: report.json]" in text


def test_every_default_stage_command_is_bounded(tmp_path):
    song = build_pipeline(str(tmp_path))
    root = song["song"]
    commands = [
        [os.path.join(SCRIPTS, "arrange.py"), "options", "--song-dir", root,
         "--tempo-min", "90", "--tempo-max", "130", "--max-seconds", "300"],
        [os.path.join(SCRIPTS, "sketch_melody.py"), "--song-dir", root],
        [os.path.join(SCRIPTS, "author_fill.py"),
         "--skeleton", os.path.join(root, "blueprint_skeleton.json"),
         "--melody", os.path.join(root, "melody.json"),
         "--intake", os.path.join(root, "intake.json"),
         "--out", os.path.join(root, "fill.json")],
        [os.path.join(SCRIPTS, "write_ins.py"), "--song-dir", root],
        [os.path.join(SCRIPTS, "compile_abc.py"),
         "--skeleton", os.path.join(root, "blueprint_skeleton.json"),
         "--fill", os.path.join(root, "fill.json"),
         "--intake", os.path.join(root, "intake.json"),
         "-o", os.path.join(root, "song.abc"),
         "--report", os.path.join(root, "song.report.json"),
         "--validation-out", os.path.join(root, "song.validation.abc"),
         "--strict"],
        [os.path.join(SCRIPTS, "validate_and_inspect.py"),
         os.path.join(root, "song.abc"),
         "--report", os.path.join(root, "song.report.json"),
         "--validation", os.path.join(root, "song.validation.abc"),
         "--compact-out", os.path.join(root, "report.json"), "--strict"],
        [os.path.join(SCRIPTS, "package_out.py"), "--song-dir", root,
         "-o", os.path.join(root, "out.zip")],
        [os.path.join(SCRIPTS, "song_state.py"), "start", root],
        [os.path.join(SCRIPTS, "song_state.py"), "show", root],
    ]
    for cmd in commands:
        p = run(cmd)
        assert p.returncode == 0, (cmd[0], p.stdout, p.stderr)
        assert len(p.stdout) <= OUTPUT_LIMIT, (cmd[0], len(p.stdout))
        if "[truncated" in p.stdout:
            assert "[truncated; full:" in p.stdout


def test_scan_and_budget_print_summaries_and_full_tables_only_when_asked(tmp_path):
    song = build_pipeline(str(tmp_path))
    root = song["song"]
    scan_cmd = [os.path.join(SCRIPTS, "intake_lyrics.py"), "--scan",
                os.path.join(root, "lyrics_working.txt"),
                "-o", os.path.join(root, "lyrics_scan.json")]
    p = run(scan_cmd)
    assert p.returncode == 0, p.stdout + p.stderr
    assert len(p.stdout) <= OUTPUT_LIMIT
    assert "PROSODY summary:" in p.stdout
    assert "full per-line prosody:" in p.stdout
    full = run(scan_cmd + ["--verbose"])
    assert full.returncode == 0, full.stdout + full.stderr
    assert "PROSODY  (report only" in full.stdout
    assert len(full.stdout) > len(p.stdout)

    budget_cmd = [os.path.join(SCRIPTS, "song_budget.py"),
                  "--lyrics", os.path.join(root, "lyrics.txt"),
                  "--scan", os.path.join(root, "lyrics_scan.json"),
                  "--tempo", "123", "--meter", "4/4",
                  "--max-seconds", "300", "--tempo-min", "90",
                  "--tempo-max", "130", "--step", "1",
                  "-o", os.path.join(root, "budget.json")]
    p = run(budget_cmd)
    assert p.returncode == 0, p.stdout + p.stderr
    assert len(p.stdout) <= OUTPUT_LIMIT
    assert "tempo  bars  seconds  fits" not in p.stdout
    assert "full room table:" in p.stdout
    assert "recommended tempo:" in p.stdout or "no tempo in" in p.stdout
    full = run(budget_cmd + ["--verbose"])
    assert full.returncode == 0, full.stdout + full.stderr
    assert "tempo  bars  seconds  fits" in full.stdout
