#!/usr/bin/env python3
"""0.2.4 W3: target provenance and tamper evidence."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(BASE, "tests"))
from abc_common import DEFAULT_TARGETS, targets_edited  # noqa: E402
from support.plan_from_headers import write_plan_from_path  # noqa: E402


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=BASE)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class TargetTests(unittest.TestCase):
    def _compile_and_inspect(self, meta_edit=None):
        tmp = tempfile.mkdtemp(prefix="abc_targets_")
        fill = load(os.path.join(ASSETS, "example_fill.json"))
        if meta_edit:
            fill["meta"] = {"targets": meta_edit}
        fill_path = os.path.join(tmp, "fill.json")
        with open(fill_path, "w", encoding="utf-8") as f:
            json.dump(fill, f)
        abc = os.path.join(tmp, "song.abc")
        rep = os.path.join(tmp, "song.report.json")
        val = os.path.join(tmp, "song.validation.abc")
        p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                 "--skeleton", os.path.join(ASSETS, "example_blueprint_skeleton.json"),
                 "--fill", fill_path, "-o", abc, "--report", rep,
                 "--validation-out", val,
                 "--intake", os.path.join(ASSETS, "example_intake.json"),
                 "--strict"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc,
                 "--report", rep, "--validation", val, "--json"])
        return json.loads(p.stdout), load(rep)

    def test_default_has_no_melisma_target(self):
        self.assertNotIn("melisma", DEFAULT_TARGETS)
        data, report = self._compile_and_inspect()
        self.assertNotIn("melisma", report["meta"]["targets"])
        self.assertFalse(any("melisma" in f and "target" in f for f in data["flags"]))
        self.assertIsNotNone(data["melisma"])  # still computed and visible

    def test_intake_skeleton_uses_no_default_targets(self):
        tmp = tempfile.mkdtemp(prefix="abc_targets_")
        skel = os.path.join(tmp, "skel.json")
        prompt = os.path.join(ASSETS, "example_prompt.txt")
        plan = write_plan_from_path(prompt, os.path.join(tmp, "plan.json"))
        p = run([os.path.join(SCRIPTS, "intake_lyrics.py"),
                 "--in", prompt,
                 "-o", os.path.join(tmp, "intake.json"), "--skeleton", skel,
                 "--form-plan", plan])
        self.assertEqual(p.returncode, 0, p.stderr)
        meta = load(skel)["meta"]
        self.assertEqual(meta["targets"], {})
        self.assertNotIn("vocal_range", meta)

    def test_unedited_run_has_no_target_edited(self):
        data, _ = self._compile_and_inspect()
        self.assertEqual(data["targets_edited"], [])
        self.assertFalse(any(f.startswith("TARGET edited") for f in data["flags"]))

    def test_edited_max_phrase_is_flagged_and_honoured(self):
        data, _ = self._compile_and_inspect({"max_phrase_seconds": 14})
        self.assertIn("TARGET edited: max_phrase_seconds none -> 14",
                      data["flags"])
        self.assertEqual(data["targets_edited"],
                         [{"key": "max_phrase_seconds", "default": None,
                           "value": 14}])

    def test_explicit_melisma_is_flagged_as_edit_but_not_below(self):
        data, _ = self._compile_and_inspect({"melisma": 5.0})
        self.assertIn("TARGET edited: melisma none -> 5.0", data["flags"])
        self.assertFalse(any(f.startswith("melisma ") and "< target" in f
                             for f in data["flags"]))

    def test_helper_ignores_craft_switch(self):
        self.assertEqual(targets_edited({"craft": True, **DEFAULT_TARGETS}), [])

    def test_intake_snapshot_is_not_an_edit(self):
        snapshot = {**DEFAULT_TARGETS, "ins_under_vocal": 0.12}
        self.assertEqual(targets_edited(dict(snapshot), snapshot), [])
        self.assertEqual(targets_edited(dict(snapshot)), [
            {"key": "ins_under_vocal", "default": None, "value": 0.12}])

    def test_edited_intake_target_is_flagged(self):
        snapshot = {**DEFAULT_TARGETS, "ins_under_vocal": 0.12}
        edited = {**snapshot, "ins_under_vocal": 0.5}
        self.assertEqual(targets_edited(edited, snapshot), [
            {"key": "ins_under_vocal", "default": 0.12, "value": 0.5}])

    def test_added_and_deleted_targets_are_flagged(self):
        snapshot = {**DEFAULT_TARGETS, "ins_under_vocal": 0.12}
        added = {**snapshot, "mystery": 1}
        self.assertEqual(targets_edited(added, snapshot), [
            {"key": "mystery", "default": None, "value": 1}])
        deleted = {k: v for k, v in snapshot.items() if k != "ins_under_vocal"}
        self.assertEqual(targets_edited(deleted, snapshot), [
            {"key": "ins_under_vocal", "default": 0.12, "value": None}])

    def test_vocal_forward_no_longer_writes_a_taste_target(self):
        tmp = tempfile.mkdtemp(prefix="abc_targets_")
        prompt = os.path.join(tmp, "prompt.txt")
        with open(os.path.join(ASSETS, "example_prompt.txt"), encoding="utf-8") as f:
            text = f.read()
        with open(prompt, "w", encoding="utf-8") as f:
            f.write("vocal-forward mix\n" + text)
        skel = os.path.join(tmp, "skel.json")
        plan = write_plan_from_path(prompt, os.path.join(tmp, "plan.json"))
        p = run([os.path.join(SCRIPTS, "intake_lyrics.py"),
                 "--in", prompt, "-o", os.path.join(tmp, "intake.json"),
                 "--skeleton", skel, "--form-plan", plan])
        self.assertEqual(p.returncode, 0, p.stderr)
        data = load(skel)
        self.assertNotIn("ins_under_vocal", data["meta"]["targets"])
        self.assertEqual(data["meta"]["intake_targets"], data["meta"]["targets"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
