#!/usr/bin/env python3
"""0.3.4 W4: a score over the brief's ceiling fails, and names the bars."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPILE = os.path.join(BASE, "scripts", "compile_abc.py")
BARS = 8


def run(args):
    return subprocess.run([sys.executable, COMPILE, *args],
                          capture_output=True, text=True, cwd=BASE)


def write_song(tmp):
    """Eight 4/4 bars at 80 BPM: 24 s of bars and one 3 s stop bar."""
    skeleton = {
        "meta": {"key": "Dm", "maqam": "kurd", "meter": "4/4", "tempo": 80},
        "sections": [{"id": "verse", "kind": "verse",
                      "bars": [{} for _ in range(BARS)]}],
    }
    fill = {"fill": {"verse": [["1:4", "1:4"] for _ in range(BARS)]}}
    paths = {}
    for name, data in (("skeleton", skeleton), ("fill", fill)):
        path = os.path.join(tmp, name + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        paths[name] = path
    return paths


def run_gate(tmp, paths, duration):
    intake = os.path.join(tmp, "intake.json")
    with open(intake, "w", encoding="utf-8") as f:
        json.dump({"duration": duration}, f)
    return run(["--skeleton", paths["skeleton"], "--fill", paths["fill"],
                "--intake", intake, "-o", os.path.join(tmp, "song.abc")])


class DurationGateTests(unittest.TestCase):
    def test_over_the_ceiling_fails_with_the_extra_bars(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_song(tmp)
            p = run_gate(tmp, paths, {"ceiling_seconds": 12})
            self.assertEqual(p.returncode, 1)
            self.assertIn('"duration_over"', p.stdout)
            self.assertIn("27 s", p.stdout)
            self.assertIn("ceiling is 12 s", p.stdout)
            self.assertIn("+15 s", p.stdout)
            self.assertIn("Trim about 4 non-vocal bars", p.stdout)

    def test_a_recorded_reason_is_the_one_way_past(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_song(tmp)
            p = run_gate(tmp, paths, {
                "ceiling_seconds": 12,
                "allow_long": "the owner asked for a long tail",
            })
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_a_longer_ceiling_trade_is_the_new_way_past(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_song(tmp)
            p = run_gate(tmp, paths, {
                "ceiling_seconds": 12,
                "trade": {
                    "kind": "longer_ceiling",
                    "reason": "the owner asked for a long tail",
                    "old": "12 s ceiling",
                    "new": "27 s",
                    "accepted_by": "owner",
                },
            })
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_duration_over_names_the_trade_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_song(tmp)
            p = run_gate(tmp, paths, {"ceiling_seconds": 12})
            self.assertEqual(p.returncode, 1)
            self.assertIn("duration.trade", p.stdout)

    def test_under_the_ceiling_is_silent(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_song(tmp)
            p = run_gate(tmp, paths, {"ceiling_seconds": 40})
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertNotIn("duration_over", p.stdout)

    def test_no_ceiling_means_no_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_song(tmp)
            p = run_gate(tmp, paths, {"min_seconds": 5, "max_seconds": 90})
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_no_script_writes_an_unmeasured_zero(self):
        scripts = os.path.join(BASE, "scripts")
        offenders = []
        for name in sorted(os.listdir(scripts)):
            if not name.endswith(".py"):
                continue
            with open(os.path.join(scripts, name), encoding="utf-8") as f:
                if '"over": 0' in f.read():
                    offenders.append(name)
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
