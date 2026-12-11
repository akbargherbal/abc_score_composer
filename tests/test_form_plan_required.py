#!/usr/bin/env python3
"""0.3.0 W3: intake needs a form plan, and the scan mode is words only."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
PROMPT = os.path.join(BASE, "tests", "prompts", "short_kurd.txt")
INTAKE = os.path.join(SCRIPTS, "intake_lyrics.py")
sys.path.insert(0, os.path.join(BASE, "tests"))
from support.plan_from_headers import write_plan_from_path  # noqa: E402
from test_intake_kinds import make_fill  # noqa: E402


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_brief(tmp, **params):
    path = os.path.join(tmp, "brief.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"schema": "brief/1", "parameters": params,
                   "lines": [], "style_decisions": []}, f)
    return path


class FormPlanRequiredTests(unittest.TestCase):
    def test_missing_plan_exits_one_with_the_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = run([INTAKE, "--in", PROMPT,
                     "-o", os.path.join(tmp, "intake.json"),
                     "--skeleton", os.path.join(tmp, "skel.json")])
            self.assertEqual(p.returncode, 1)
            self.assertEqual(p.stderr.strip(),
                             "[no_form_plan] intake needs a form plan; the "
                             "lyric headers do not decide the form")
            self.assertFalse(os.path.exists(os.path.join(tmp, "intake.json")))

    def test_scan_writes_a_word_table_and_nothing_else(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "lyrics_scan.json")
            p = run([INTAKE, "--scan", PROMPT, "-o", out])
            self.assertEqual(p.returncode, 0, p.stderr)
            data = load(out)
            self.assertEqual(data["schema"], "lyrics_scan/1")
            self.assertNotIn("sections", data)
            self.assertNotIn("skeleton", data)
            self.assertNotIn("meta", data)
            self.assertEqual(data["totals"]["lines"], 4)
            for line in data["lines"]:
                for key in ("id", "section", "text", "role", "bayt",
                            "syllables", "syllable_count", "letters",
                            "estimated", "est_bars", "bar_range", "seconds"):
                    self.assertIn(key, line)
                self.assertNotIn("ch", line)
                self.assertEqual(len(line["bar_range"]), 2)
                self.assertEqual(len(line["seconds"]), 2)

    def test_brief_parameters_supply_the_build_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = write_plan_from_path(PROMPT,
                                        os.path.join(tmp, "plan.json"))
            brief = write_brief(tmp, key="Gm", maqam="kurd", meter="2/4",
                                tempo=72)
            skel = os.path.join(tmp, "skel.json")
            p = run([INTAKE, "--in", PROMPT, "-o",
                     os.path.join(tmp, "intake.json"),
                     "--skeleton", skel, "--form-plan", plan,
                     "--brief", brief])
            self.assertEqual(p.returncode, 0, p.stderr)
            meta = load(skel)["meta"]
            self.assertEqual(meta["key"], "Gm")
            self.assertEqual(meta["maqam"], "kurd")
            self.assertEqual(meta["meter"], "2/4")
            self.assertEqual(meta["tempo"], 72)
            self.assertNotIn("tempo_placeholder", meta)

    def test_free_text_style_no_longer_sets_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            prompt = os.path.join(tmp, "prompt.txt")
            with open(PROMPT, encoding="utf-8") as f:
                text = f.read()
            with open(prompt, "w", encoding="utf-8") as f:
                f.write("Hijaz, 160 BPM, 6/8\n" + text)
            plan = write_plan_from_path(prompt,
                                        os.path.join(tmp, "plan.json"))
            skel = os.path.join(tmp, "skel.json")
            p = run([INTAKE, "--in", prompt, "-o",
                     os.path.join(tmp, "intake.json"),
                     "--skeleton", skel, "--form-plan", plan])
            self.assertEqual(p.returncode, 0, p.stderr)
            meta = load(skel)["meta"]
            self.assertEqual(meta["key"], "Dm")
            self.assertEqual(meta["meter"], "4/4")
            self.assertEqual(meta["tempo"], 80)
            self.assertNotIn("maqam", meta)
            self.assertTrue(meta["tempo_placeholder"])

    def test_skeleton_has_no_chords_and_compiles_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = write_plan_from_path(PROMPT,
                                        os.path.join(tmp, "plan.json"))
            brief = write_brief(tmp, key="Dm", maqam="kurd", meter="2/4",
                                tempo=74)
            skel_path = os.path.join(tmp, "skel.json")
            intake = os.path.join(tmp, "intake.json")
            p = run([INTAKE, "--in", PROMPT, "-o", intake,
                     "--skeleton", skel_path, "--form-plan", plan,
                     "--brief", brief])
            self.assertEqual(p.returncode, 0, p.stderr)
            skel = load(skel_path)
            for sec in skel["sections"]:
                for bar in sec.get("bars") or []:
                    self.assertNotIn("ch", bar)
                for ref in sec.get("syl") or []:
                    self.assertTrue(ref.startswith("@"))
            fill_path = os.path.join(tmp, "fill.json")
            with open(fill_path, "w", encoding="utf-8") as f:
                json.dump(make_fill(skel), f)
            abc = os.path.join(tmp, "song.abc")
            p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                     "--skeleton", skel_path, "--fill", fill_path,
                     "-o", abc, "--intake", intake, "--strict"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            with open(abc, encoding="utf-8") as f:
                music = f.read()
            self.assertIsNone(re.search(r'"[A-G][^"]*"(?=[A-GzZ^_=])', music))
            self.assertNotIn("bad_chord", p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
