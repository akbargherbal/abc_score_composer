#!/usr/bin/env python3
"""W1: paper.py owns the four artifacts, their pages and the citation check."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(BASE, "scripts", "paper.py")


def run(args, cwd=BASE):
    return subprocess.run([sys.executable, PAPER] + args,
                          capture_output=True, text=True, cwd=cwd)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class PaperTests(unittest.TestCase):
    def test_init_creates_a_new_folder(self):
        parent = tempfile.mkdtemp(prefix="paper_parent_")
        song = os.path.join(parent, "new_song")
        p = run(["init", song])
        self.assertEqual(p.returncode, 0, p.stderr)
        for name in ("brief.json", "shape.json", "record.json",
                     "read_back.json"):
            self.assertTrue(os.path.exists(os.path.join(song, name)), name)

    def build(self):
        song = tempfile.mkdtemp(prefix="paper_")
        self.assertEqual(run(["init", song]).returncode, 0)
        brief = [
            ("The song warns once, then returns.", "spine", None),
            ("The warning is a single line.", "example", "one line"),
            ("No warm greeting; the first word is a warning.", "exclusion",
             None),
        ]
        for text, role, checkable in brief:
            args = ["add", "brief", text, "--role", role,
                    "--song-dir", song]
            if checkable:
                args += ["--checkable", checkable]
            self.assertEqual(run(args).returncode, 0)
        for sec in (
            {"section": "Warning", "id": "warning", "bars": 8,
             "kind": "intro", "sounds": "voice,oud", "job": "state the warning"},
            {"section": "Return", "id": "return", "bars": 8,
             "kind": "chorus", "sounds": "voice,oud,ins",
             "job": "answer the warning"},
        ):
            args = ["add", "shape", "--song-dir", song]
            for key, value in sec.items():
                args += [f"--{key.replace('_', '-')}", str(value)]
            self.assertEqual(run(args).returncode, 0, args)
        self.assertEqual(run(["add", "shape", "--relation",
                              "the return answers the opening",
                              "--song-dir", song]).returncode, 0)
        for anchor, bar, change in (("opening", 1, None), ("peak", 9, None),
                                    ("return", 13, "tail")):
            args = ["add", "shape", "--anchor", anchor, "--bar", str(bar),
                    "--song-dir", song]
            if change:
                args += ["--change", change]
            self.assertEqual(run(args).returncode, 0)
        self.assertEqual(run(["form-plan", song, "--apply"]).returncode, 0)
        self.assertEqual(run(["add", "record", "--bar", "9",
                              "--what", "oud drops out under the voice",
                              "--serves", "R1", "--alternative",
                              "keep the oud", "--song-dir", song]).returncode, 0)
        answers = [
            ("stop", "voice stops at bar 8", 8),
            ("height", "median rises five semitones", 9),
            ("return", "the chorus returns with a new tail", 13),
            ("second_line", "the oud answers the voice", 5),
            ("peak", "the barest bar, voice alone", 9),
        ]
        for question, text, bar in answers:
            self.assertEqual(run(["add", "readback", "--question", question,
                                  "--text", text, "--bar", str(bar),
                                  "--song-dir", song]).returncode, 0)
        save(os.path.join(song, "song.report.json"), {"bars": 16})
        return song

    def test_render_and_check_pass(self):
        song = self.build()
        p = run(["render", song])
        self.assertEqual(p.returncode, 0, p.stderr)
        for name in ("brief.md", "shape.md", "record.md", "read_back.md"):
            path = os.path.join(song, name)
            self.assertTrue(os.path.exists(path), name)
        self.assertIn("The song warns once", open(
            os.path.join(song, "brief.md"), encoding="utf-8").read())
        self.assertIn("**R1:**", open(
            os.path.join(song, "shape.md"), encoding="utf-8").read())
        self.assertIn("| 9 |", open(
            os.path.join(song, "record.md"), encoding="utf-8").read())
        self.assertIn("**Peak**", open(
            os.path.join(song, "read_back.md"), encoding="utf-8").read())

        p = run(["check", song])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("[check] ok", p.stdout)

    def test_form_plan_carries_structure_only(self):
        song = self.build()
        plan = load(os.path.join(song, "form_plan.json"))
        self.assertEqual(plan["schema"], "form_plan/1")
        self.assertEqual([s["id"] for s in plan["sections"]],
                         ["warning", "return"])
        self.assertEqual([s["bars"] for s in plan["sections"]], [8, 8])
        text = json.dumps(plan).lower()
        self.assertNotIn("density", text)
        self.assertNotIn("intensity", text)

    def test_a_three_entry_record_is_enough(self):
        song = self.build()
        for bar, what in ((1, "the voice enters alone"), (13, "the tail returns")):
            p = run(["add", "record", "--bar", str(bar), "--what", what,
                     "--serves", "-", "--alternative", "start with the oud",
                     "--song-dir", song])
            self.assertEqual(p.returncode, 0, p.stderr)
        p = run(["render", song])
        self.assertEqual(p.returncode, 0, p.stderr)
        page = open(os.path.join(song, "record.md"), encoding="utf-8").read()
        self.assertIn("the voice enters alone", page)
        self.assertIn("the tail returns", page)
        p = run(["check", song])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_missing_brief_citation_fails(self):
        song = self.build()
        path = os.path.join(song, "record.json")
        record = load(path)
        record["entries"][0]["serves"] = "B99"
        save(path, record)
        p = run(["check", song])
        self.assertEqual(p.returncode, 1)
        self.assertIn("B99 is not in brief.json", p.stderr)

    def test_missing_relation_citation_fails(self):
        song = self.build()
        path = os.path.join(song, "record.json")
        record = load(path)
        record["entries"][0]["serves"] = "R9"
        save(path, record)
        p = run(["check", song])
        self.assertEqual(p.returncode, 1)
        self.assertIn("R9 is not in", p.stderr)

    def test_bar_outside_report_fails(self):
        song = self.build()
        path = os.path.join(song, "record.json")
        record = load(path)
        record["entries"][0]["bar"] = 999
        save(path, record)
        p = run(["check", song])
        self.assertEqual(p.returncode, 1)
        self.assertIn("bar 999 is outside 1..16", p.stderr)

    def test_plan_order_mismatch_fails(self):
        song = self.build()
        path = os.path.join(song, "form_plan.json")
        plan = load(path)
        plan["sections"][0]["id"], plan["sections"][1]["id"] = (
            plan["sections"][1]["id"], plan["sections"][0]["id"])
        save(path, plan)
        p = run(["check", song])
        self.assertEqual(p.returncode, 1)
        self.assertIn("form plan section 1", p.stderr)

    def test_four_readback_rows_fail(self):
        song = self.build()
        path = os.path.join(song, "read_back.json")
        data = load(path)
        data["answers"] = [a for a in data["answers"]
                           if a["question"] != "peak"]
        save(path, data)
        p = run(["check", song])
        self.assertEqual(p.returncode, 1)
        self.assertIn("read-back missing peak", p.stderr)

    def test_admission_is_valid_and_empty_answer_fails(self):
        song = self.build()
        path = os.path.join(song, "read_back.json")
        data = load(path)
        data["answers"][0]["bar"] = None
        save(path, data)
        self.assertEqual(run(["check", song]).returncode, 0)
        data["answers"][0]["text"] = "  "
        save(path, data)
        p = run(["check", song])
        self.assertEqual(p.returncode, 1)
        self.assertIn("empty answer", p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
