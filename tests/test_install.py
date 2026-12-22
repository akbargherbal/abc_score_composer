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
    "assets/example_prompt.txt", "assets/example_intake.json",
    "assets/example_blueprint_skeleton.json", "assets/example_fill.json",
    "assets/example_craft_intake.json",
    "scripts/measure_footprint.py", "scripts/measure_targets.py",
    "scripts/mine_corpus.py", "scripts/build_rhythm_vocab.py",
    "scripts/scaffold_fill.py",
]


def run_install(*args, env=None):
    install_sh = INSTALL
    # If install.sh is not executable (e.g., extracted from zip), run via bash
    if not os.access(install_sh, os.X_OK):
        return subprocess.run(["bash", install_sh, *args], cwd=BASE, capture_output=True,
                              text=True, env=env)
    return subprocess.run([install_sh, *args], cwd=BASE, capture_output=True,
                          text=True, env=env)


def listed_sets():
    p = run_install("--list")
    assert p.returncode == 0, p.stderr
    skill, agents, section = [], [], None
    for line in p.stdout.splitlines():
        line = line.strip()
        if line == "[skill]":
            section = "skill"
        elif line == "[agents]":
            section = "agents"
        elif line:
            (skill if section == "skill" else agents).append(line)
    return skill, agents


def frontmatter(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    front = re.match(r"---\n(.*?)\n---", text, re.S)
    block = front.group(1) if front else ""
    name = re.search(r"^name:\s*(\S+)\s*$", block, re.M)
    version = re.search(
        r'^\s+version:\s*"?([^"\s]+)"?\s*$', block, re.M)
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
            agents = os.path.join(tmp, ".opencode", "agents")
            for name in ("song.md", "interpreter.md", "composer.md"):
                self.assertTrue(os.path.isfile(os.path.join(agents, name)), name)

    def test_missing_project_is_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = os.path.join(tmp, "nested", "song")
            p = run_install("--project", project)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertTrue(os.path.isdir(project))
            dest = os.path.join(project, ".opencode", "skills", SKILL_ID)
            self.assertTrue(os.path.isfile(os.path.join(dest, "SKILL.md")))
            agents = os.path.join(project, ".opencode", "agents")
            self.assertTrue(os.path.isfile(os.path.join(agents, "song.md")))
            self.assertIn("Created", p.stdout)

    def test_project_path_that_is_a_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "file")
            with open(path, "w", encoding="utf-8") as f:
                f.write("not a folder\n")
            p = run_install("--project", path)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("[project] not a directory", p.stderr)

    def test_legacy_and_source_only_files_are_not_shipped(self):
        listed, _agents = listed_sets()
        for rel in ("scripts/scaffold_fill.py", "scripts/build_rhythm_vocab.py",
                    "assets/example_prompt.txt", "assets/example_intake.json",
                    "assets/example_blueprint_skeleton.json",
                    "assets/example_fill.json",
                    "assets/example_craft_intake.json"):
            self.assertNotIn(rel, listed)
        with tempfile.TemporaryDirectory() as tmp:
            p = run_install("--project", tmp)
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = os.path.join(tmp, ".opencode", "skills", SKILL_ID)
            for rel in ("scripts/scaffold_fill.py",
                        "scripts/build_rhythm_vocab.py",
                        "assets/example_prompt.txt",
                        "assets/example_blueprint_skeleton.json"):
                self.assertFalse(os.path.exists(os.path.join(dest, rel)), rel)

    def test_runtime_pack_has_54_skill_files_and_three_agents(self):
        listed, agents = listed_sets()
        self.assertEqual(len(listed), 54, listed)
        self.assertEqual(agents, ["song.md", "interpreter.md", "composer.md"])

    def test_claude_install_uses_the_claude_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = run_install("--project", tmp, "--claude")
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = os.path.join(tmp, ".claude", "skills", SKILL_ID)
            self.assertTrue(os.path.isfile(os.path.join(dest, "SKILL.md")))
            self.assertFalse(os.path.exists(
                os.path.join(tmp, ".opencode", "skills", SKILL_ID)))
            self.assertFalse(os.path.exists(
                os.path.join(tmp, ".opencode", "agents")))
            self.assertIn("OpenCode-only", p.stdout)

    def test_allowlist_matches_the_deployed_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            listed, agents = listed_sets()
            self.assertGreater(len(listed), 20)
            self.assertEqual(agents, ["song.md", "interpreter.md", "composer.md"])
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
            agent_dest = os.path.join(tmp, ".opencode", "agents")
            installed_agents = sorted(os.listdir(agent_dest))
            self.assertEqual(installed_agents, sorted(agents))
            for name in agents:
                with open(os.path.join(BASE, "agents", name), "rb") as f:
                    expected = f.read()
                with open(os.path.join(agent_dest, name), "rb") as f:
                    self.assertEqual(f.read(), expected, name)

    def test_existing_destination_needs_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run_install("--project", tmp).returncode, 0)
            second = run_install("--project", tmp)
            self.assertNotEqual(second.returncode, 0)
            self.assertIn("--force", second.stderr)
            forced = run_install("--project", tmp, "--force")
            self.assertEqual(forced.returncode, 0, forced.stderr)

    def test_force_keeps_an_unrelated_agent(self):
        with tempfile.TemporaryDirectory() as tmp:
            agents = os.path.join(tmp, ".opencode", "agents")
            os.makedirs(agents)
            other = os.path.join(agents, "other.md")
            with open(other, "w", encoding="utf-8") as f:
                f.write("---\ndescription: other\nmode: subagent\n---\n")
            p = run_install("--project", tmp, "--force")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertTrue(os.path.isfile(other))
            song = os.path.join(agents, "song.md")
            with open(os.path.join(BASE, "agents", "song.md"), "rb") as f:
                expected = f.read()
            with open(song, "rb") as f:
                self.assertEqual(f.read(), expected)

    def test_global_uses_home(self):
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, HOME=home)
            p = run_install("--global", env=env)
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = os.path.join(home, ".config", "opencode", "skills", SKILL_ID)
            self.assertTrue(os.path.isfile(os.path.join(dest, "SKILL.md")))
            agents = os.path.join(home, ".config", "opencode", "agents")
            self.assertTrue(os.path.isfile(os.path.join(agents, "song.md")))
            p = run_install("--global", "--claude", env=env)
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = os.path.join(home, ".claude", "skills", SKILL_ID)
            self.assertTrue(os.path.isfile(os.path.join(dest, "SKILL.md")))

    def test_installed_craft_cards_asset_and_tool_work(self):
        listed, _agents = listed_sets()
        self.assertIn("assets/craft_cards.json", listed)
        self.assertIn("scripts/craft_cards.py", listed)
        with tempfile.TemporaryDirectory() as tmp:
            p = run_install("--project", tmp)
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = os.path.join(tmp, ".opencode", "skills", SKILL_ID)
            tool = os.path.join(dest, "scripts", "craft_cards.py")
            self.assertTrue(os.path.isfile(os.path.join(dest, "assets",
                                                        "craft_cards.json")))
            listed_cards = subprocess.run(
                [sys.executable, tool, "list"], cwd=BASE,
                capture_output=True, text=True)
            self.assertEqual(listed_cards.returncode, 0,
                             listed_cards.stdout + listed_cards.stderr)
            self.assertIn("breath_and_answer", listed_cards.stdout)
            shown = subprocess.run(
                [sys.executable, tool, "show", "breath_and_answer"],
                cwd=BASE, capture_output=True, text=True)
            self.assertEqual(shown.returncode, 0,
                             shown.stdout + shown.stderr)
            self.assertIn("CRAFT CARD breath_and_answer", shown.stdout)

    def test_judge_and_audit_are_not_runtime_files(self):
        listed, agents = listed_sets()
        self.assertNotIn("references/judge.md", listed)
        self.assertNotIn("scripts/audit_score.py", listed)
        self.assertNotIn("judge.md", agents)
        with tempfile.TemporaryDirectory() as tmp:
            p = run_install("--project", tmp)
            self.assertEqual(p.returncode, 0, p.stderr)
            dest = os.path.join(tmp, ".opencode", "skills", SKILL_ID)
            self.assertFalse(os.path.exists(os.path.join(dest, "references",
                                                         "judge.md")))
            self.assertFalse(os.path.exists(os.path.join(dest, "scripts",
                                                         "audit_score.py")))
            self.assertFalse(os.path.exists(os.path.join(tmp, ".opencode",
                                                         "agents", "judge.md")))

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


class RuntimeImportClosureTests(unittest.TestCase):
    def test_every_local_import_of_a_runtime_script_is_in_the_allowlist(self):
        import ast
        listed, _agents = listed_sets()
        allow_scripts = {os.path.basename(path) for path in listed
                         if path.startswith("scripts/")}
        all_scripts = {name for name in os.listdir(os.path.join(BASE, "scripts"))
                       if name.endswith(".py")}
        missing = {}
        for name in sorted(allow_scripts):
            path = os.path.join(BASE, "scripts", name)
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read(), filename=path)
            for node in ast.walk(tree):
                modules = []
                if isinstance(node, ast.Import):
                    modules = [alias.name.split(".")[0]
                               for alias in node.names]
                elif (isinstance(node, ast.ImportFrom) and node.level == 0
                      and node.module):
                    modules = [node.module.split(".")[0]]
                for module in modules:
                    local = module + ".py"
                    if local in all_scripts and local not in allow_scripts:
                        missing.setdefault(name, set()).add(local)
        self.assertEqual(missing, {})

    def test_every_asset_used_by_a_runtime_script_is_allowlisted(self):
        listed, _agents = listed_sets()
        allow_assets = {path for path in listed if path.startswith("assets/")}
        missing = set()
        for rel in listed:
            if not rel.startswith("scripts/") or not rel.endswith(".py"):
                continue
            text = open(os.path.join(BASE, rel), encoding="utf-8").read()
            for match in re.finditer(
                    r'["\']assets/([A-Za-z0-9_.\-]+)["\']', text):
                name = match.group(1)
                if os.path.isfile(os.path.join(BASE, "assets", name)):
                    if "assets/" + name not in allow_assets:
                        missing.add((rel, "assets/" + name))
            for match in re.finditer(
                    r'join\(\s*BASE\s*,\s*["\']assets["\']\s*,\s*'
                    r'["\']([A-Za-z0-9_.\-]+)["\']\s*\)', text):
                name = match.group(1)
                if os.path.isfile(os.path.join(BASE, "assets", name)):
                    if "assets/" + name not in allow_assets:
                        missing.add((rel, "assets/" + name))
        self.assertEqual(sorted(missing), [])

    def test_score_metrics_is_installed_for_every_runtime_script(self):
        listed, _agents = listed_sets()
        self.assertIn("scripts/score_metrics.py", listed)
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run_install("--project", tmp).returncode, 0)
            path = os.path.join(tmp, ".opencode", "skills", SKILL_ID,
                                "scripts", "score_metrics.py")
            self.assertTrue(os.path.isfile(path))
