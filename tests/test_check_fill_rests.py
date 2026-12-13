#!/usr/bin/env python3
"""0.3.9 W5: `--check-fill` counts timed rests, like the compiler does."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPILER = os.path.join(BASE, "scripts", "compile_abc.py")
SKELETON = {
    "meta": {"key": "Dm", "meter": "4/4", "tempo": 90, "vocal_octave": 0},
    "sections": [{"id": "verse_1", "meter": "4/4",
                  "bars": [{"syl": ""}, {"syl": ""}, {"syl": ""}]}],
}


def write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def prepare(tmp, fill):
    write(os.path.join(tmp, "skel.json"), SKELETON)
    write(os.path.join(tmp, "fill.json"),
          {"fill": {"verse_1": [[voc, "rest"] for voc in fill]}})
    return tmp


def check_fill(tmp):
    return run([COMPILER, "--skeleton", os.path.join(tmp, "skel.json"),
                "--fill", os.path.join(tmp, "fill.json"), "--check-fill"])


def compile_song(tmp):
    return run([COMPILER, "--skeleton", os.path.join(tmp, "skel.json"),
                "--fill", os.path.join(tmp, "fill.json"),
                "-o", os.path.join(tmp, "song.abc")])


def codes(text):
    try:
        data = json.loads(text)
    except ValueError:
        return []
    return [row.get("code") for row in data.get("errors") or []]


def test_a_timed_rest_at_the_end_of_a_bar_is_counted():
    with tempfile.TemporaryDirectory() as tmp:
        prepare(tmp, ["1:2 r:1 r:1", "r:0.5 1:2 r:1.5", "r:1 5:1 1:2"])
        p = check_fill(tmp)
        assert "bar_sum" not in codes(p.stdout), p.stdout


def test_a_short_bar_with_a_rest_is_still_short():
    with tempfile.TemporaryDirectory() as tmp:
        prepare(tmp, ["1:2 r:1", "r:0.5 1:2 r:1.5", "r:1 5:1 1:2"])
        p = check_fill(tmp)
        assert p.returncode == 1
        assert "bar_sum" in codes(p.stdout)
        assert "sum to 3 (need 4)" in p.stdout


def test_the_dry_run_and_the_compiler_agree_on_bar_sums():
    with tempfile.TemporaryDirectory() as tmp:
        prepare(tmp, ["1:2 r:1 r:1", "r:0.5 1:2 r:1.5", "r:1 5:1 1:2"])
        dry = check_fill(tmp)
        real = compile_song(tmp)
        assert "bar_sum" not in codes(dry.stdout)
        assert "bar_sum" not in codes(real.stdout)


def test_a_bare_rest_is_named_not_silently_skipped():
    with tempfile.TemporaryDirectory() as tmp:
        prepare(tmp, ["1:2 r:1 r", "r:0.5 1:2 r:1.5", "r:1 5:1 1:2"])
        p = check_fill(tmp)
        assert p.returncode == 1
        assert "bad_duration" in codes(p.stdout)
        assert "needs a duration" in p.stdout


def test_the_shipped_craft_fill_still_passes_the_dry_run():
    with tempfile.TemporaryDirectory() as tmp:
        p = run([COMPILER,
                 "--skeleton", os.path.join(BASE, "assets",
                                            "example_craft_blueprint_skeleton.json"),
                 "--fill", os.path.join(BASE, "assets",
                                        "example_craft_fill.json"),
                 "--check-fill"])
        assert p.returncode == 0, p.stdout + p.stderr
