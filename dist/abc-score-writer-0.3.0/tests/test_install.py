#!/usr/bin/env python3
"""0.2.17 I: install.sh copies an explicit runtime allowlist.

The destination folder name is the skill ID, so it must stay
``abc-score-writer``.  Development files, tests and release notes must never
reach a user's project.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(BASE, "install.sh")
SMOKE = os.path.join(BASE, "tests", "smoke_deployed.py")
SKILL_ID = "abc-score-writer"

FORBIDDEN = [
    "tests", "docs", "README.md", "CHANGELOG.md", "PROGRESS.md",
    "feedback.md", "VERSION", "investigation", "dist",
    "artifacts_for_v0213", ".git", "__pycache__",
    "assets/corpus_profile.dedup.candidate.json", "assets/PROVENANCE.md",
    "scripts/measure_footprint.py", "scripts/measure_targets.py",
    "scripts/mine_corpus.py",
]


def run_install(*args, env=None):
    install_sh = INSTALL
    # If install.sh is not executable (e.g., extracted from zip), run via bash
    if not os.access(install_sh, os.X_OK):
        return subprocess.run(["bash", install_sh, *args], cwd=BASE, capture_output=True,
                              text=True, env=env)
    return subprocess.run([install_sh, *args], cwd=BASE, capture_output=True,
                          text=True, env=env)


def frontmatter(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    name = re.search(r"^name:\s*(\S+)\s*$", text, re.M)
    version = re.search(r'^version:\s*"?([^"\s]+)"?\s*$', text, re.M)
    return (name.group(1) if name else None,
            version.group(1) if version else None)


class InstallTests(unittest.TestCase):
    def test_project_install_uses_the_skill_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = run_install("--project", tmp)
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = os.path.join(tmp, ".opencode", "skills", SKILL_ID)
            self.assertEqual(os.path.basename(dest), SKILL_ID)
            self.assertTrue(os.path.isfile(os.path.join(dest, "SKILL.md")))
            name, version = frontmatter(os.path.join(dest, "SKILL.md"))
            with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
                repo_version = f.read().strip()
            self.assertEqual(name, SKILL_ID)
            self.assertEqual(version, repo_version)
            self.assertIn(dest, p.stdout)
            self.assertIn("skill ID: " + SKILL_ID, p.stdout)

    def test_claude_install_uses_the_claude_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = run_install("--project", tmp, "--claude")
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = os.path.join(tmp, ".claude", "skills", SKILL_ID)
            self.assertTrue(os.path.isfile(os.path.join(dest, "SKILL.md")))
            self.assertFalse(os.path.exists(
                os.path.join(tmp, ".opencode", "skills", SKILL_ID)))

    def test_allowlist_matches_the_deployed_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = run_install("--list")
            self.assertEqual(p.returncode, 0, p.stderr)
            listed = [line for line in p.stdout.splitlines() if line.strip()]
            self.assertGreater(len(listed), 20)
            dest = os.path.join(tmp, ".opencode", "skills", SKILL_ID)
            p = run_install("--project", tmp)
            self.assertEqual(p.returncode, 0, p.stderr)
            for rel in listed:
                self.assertTrue(os.path.isfile(os.path.join(dest, rel)), rel)

            deployed = []
            for root, dirs, files in os.walk(dest):
                dirs[:] = [d for d in dirs if d != "__pycache__"]
                for name in files:
                    deployed.append(os.path.relpath(os.path.join(root, name),
                                                    dest))
            self.assertEqual(sorted(deployed), sorted(listed))
            for rel in FORBIDDEN:
                self.assertFalse(os.path.exists(os.path.join(dest, rel)), rel)
            self.assertFalse(any("__pycache__" in path for path in deployed))

    def test_existing_destination_needs_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run_install("--project", tmp).returncode, 0)
            second = run_install("--project", tmp)
            self.assertNotEqual(second.returncode, 0)
            self.assertIn("--force", second.stderr)
            forced = run_install("--project", tmp, "--force")
            self.assertEqual(forced.returncode, 0, forced.stderr)

    def test_global_uses_home(self):
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, HOME=home)
            p = run_install("--global", env=env)
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = os.path.join(home, ".config", "opencode", "skills", SKILL_ID)
            self.assertTrue(os.path.isfile(os.path.join(dest, "SKILL.md")))
            p = run_install("--global", "--claude", env=env)
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = os.path.join(home, ".claude", "skills", SKILL_ID)
            self.assertTrue(os.path.isfile(os.path.join(dest, "SKILL.md")))

    def test_deployed_smoke(self):
        if not shutil.which("abc2midi") and not os.environ.get("ABC2MIDI"):
            self.skipTest("abc2midi is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            p = run_install("--project", tmp)
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = os.path.join(tmp, ".opencode", "skills", SKILL_ID)
            smoke = subprocess.run([sys.executable, SMOKE, dest],
                                   cwd=BASE, capture_output=True, text=True)
            self.assertEqual(smoke.returncode, 0,
                             smoke.stdout + smoke.stderr)
            self.assertIn("SMOKE OK", smoke.stdout)


if __name__ == "__main__":
    unittest.main()
