#!/usr/bin/env python3
"""0.2.17 R3: every runtime failure starts with a bracketed tag."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
SKELETON = os.path.join(ASSETS, "example_blueprint_skeleton.json")
FILL = os.path.join(ASSETS, "example_fill.json")
INTAKE = os.path.join(ASSETS, "example_intake.json")
TAG_RE = r"^\s*\[[a-z_]+\]"


def run(args, cwd=BASE):
    return subprocess.run([sys.executable] + args, capture_output=True,
                          text=True, cwd=cwd)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def bad_fill(tmp):
    fill = load(FILL)
    fill["fill"]["intro"][0] = ["1:1", "rest"]
    path = os.path.join(tmp, "bad_fill.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(fill, f)
    return path


def error_lines_after(text, label):
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.startswith(label):
            start = index + 1
            break
    if start is None:
        return []
    out = []
    for line in lines[start:]:
        if line and not line.startswith(" ") and not line.startswith("\t"):
            break
        if line.strip():
            out.append(line)
    return out


class ErrorTagTests(unittest.TestCase):
    def test_compile_json_and_check_lines_are_tagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            fill = bad_fill(tmp)
            p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                     "--skeleton", SKELETON, "--fill", fill,
                     "--check", "--json"])
            self.assertEqual(p.returncode, 1)
            data = json.loads(p.stdout)
            self.assertTrue(data["errors"])
            for err in data["errors"]:
                self.assertRegex(err["msg"], TAG_RE)

            p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                     "--skeleton", SKELETON, "--fill", fill, "--check"])
            self.assertEqual(p.returncode, 1)
            lines = [line for line in error_lines_after(p.stdout, "CHECK FAILED")
                     if not line.strip().startswith(("...", "warn "))]
            self.assertTrue(lines)
            for line in lines:
                self.assertRegex(line, TAG_RE)

    def test_inspector_errors_are_tagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            abc = os.path.join(tmp, "bad.abc")
            with open(abc, "w", encoding="utf-8") as f:
                f.write("X:1\nM:4/4\nL:1/16\nK:Dm\nV: Vocal\nD16|\n"
                        "V: Ins\nD8|\n")
            p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"), abc])
            self.assertNotEqual(p.returncode, 0)
            lines = error_lines_after(p.stdout, "ERRORS")
            self.assertTrue(lines)
            for line in lines:
                self.assertRegex(line, TAG_RE)

    def test_author_fill_errors_are_tagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            lines = os.path.join(tmp, "lines.json")
            with open(lines, "w", encoding="utf-8") as f:
                json.dump({"verse_1.L1": "1:3 1:1 1:2 1:2"}, f)
            p = run([os.path.join(SCRIPTS, "author_fill.py"),
                     "--skeleton", SKELETON, "--lines", lines,
                     "--out", os.path.join(tmp, "fill.json"),
                     "--merge", FILL])
            self.assertNotEqual(p.returncode, 0)
            self.assertRegex(p.stderr.strip(), TAG_RE)

    def test_intake_errors_are_tagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = run([os.path.join(SCRIPTS, "intake_lyrics.py"),
                     "--in", os.path.join(BASE, "tests", "sample_prompt.txt"),
                     "-o", os.path.join(tmp, "intake.json"),
                     "--progression", "Hm"])
            self.assertEqual(p.returncode, 2)
            self.assertRegex(p.stderr.strip(), r"^\[bad_chord\]")

    def test_package_error_is_tagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = run([os.path.join(SCRIPTS, "package_out.py"),
                     "-o", os.path.join(tmp, "out.zip")])
            self.assertNotEqual(p.returncode, 0)
            self.assertRegex(p.stderr.strip(), r"^\[missing_file\]")

    def test_source_match_error_is_tagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            lonely = os.path.join(tmp, "novelty_check.py")
            shutil.copy(os.path.join(SCRIPTS, "novelty_check.py"), lonely)
            p = run([lonely, os.path.join(ASSETS, "example_song.abc"),
                     "--bank", os.path.join(ASSETS,
                                            "corpus_fingerprints.bin")])
            self.assertNotEqual(p.returncode, 0)
            self.assertRegex(p.stderr.strip(), r"^\[source_match\]")

    def test_success_output_has_no_failure_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = run([os.path.join(SCRIPTS, "compile_abc.py"),
                     "--skeleton", SKELETON, "--fill", FILL,
                     "--intake", INTAKE, "--check"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            for marker in ("[bad_", "[missing_", "[internal]"):
                self.assertNotIn(marker, p.stdout + p.stderr)

            p = run([os.path.join(SCRIPTS, "validate_and_inspect.py"),
                     os.path.join(ASSETS, "example_song.abc")])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            for marker in ("[bad_", "[missing_", "[internal]"):
                self.assertNotIn(marker, p.stdout + p.stderr)

            files = {}
            for name in ("intake.json", "blueprint_skeleton.json",
                         "fill.json", "song.abc", "song.report.json",
                         "song.validation.abc"):
                path = os.path.join(tmp, name)
                with open(path, "w", encoding="utf-8") as f:
                    f.write("x")
                files[name] = path
            p = run([os.path.join(SCRIPTS, "package_out.py"),
                     "--intake", files["intake.json"],
                     "--skeleton", files["blueprint_skeleton.json"],
                     "--fill", files["fill.json"],
                     "--abc", files["song.abc"],
                     "--report", files["song.report.json"],
                     "--validation", files["song.validation.abc"],
                     "-o", os.path.join(tmp, "out.zip")])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertNotIn("[missing_", p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main()
