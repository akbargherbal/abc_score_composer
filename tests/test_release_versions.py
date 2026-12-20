#!/usr/bin/env python3
"""0.2.14: keep the SKILL.md frontmatter version in step with VERSION."""
import json
import os
import re
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class ReleaseVersionTest(unittest.TestCase):
    def test_frontmatter_matches_VERSION(self):
        with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
            version = f.read().strip()
        with open(os.path.join(BASE, "SKILL.md"), encoding="utf-8") as f:
            text = f.read()
        front = re.match(r"---\n(.*?)\n---", text, re.S).group(1)
        got = re.search(r'^\s+version:\s*"?([^"\n]+)"?\s*$', front,
                        re.M).group(1).strip()
        self.assertEqual(got, version)

    def test_frontmatter_uses_validator_allowed_keys(self):
        with open(os.path.join(BASE, "SKILL.md"), encoding="utf-8") as f:
            text = f.read()
        front = re.match(r"---\n(.*?)\n---", text, re.S).group(1)
        keys = {line.split(":", 1)[0] for line in front.splitlines()
                if line and not line[0].isspace()}
        allowed = {"name", "description", "license", "allowed-tools",
                   "metadata", "compatibility", "disable-model-invocation"}
        self.assertLessEqual(keys, allowed)
        self.assertIn("metadata", keys)
        self.assertNotIn("version", keys)
        self.assertRegex(front, r'(?m)^metadata:\s*$')
        self.assertRegex(front, r'(?m)^\s+version:\s*"?' + re.escape(
            open(os.path.join(BASE, "VERSION"), encoding="utf-8").read()
            .strip()))


    def test_craft_thresholds_version_matches_VERSION(self):
        with open(os.path.join(BASE, "VERSION"), encoding="utf-8") as f:
            version = f.read().strip()
        path = os.path.join(BASE, "assets", "craft_thresholds.json")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["version"], version)

    def test_craft_thresholds_has_no_superseded_policy(self):
        path = os.path.join(BASE, "assets", "craft_thresholds.json")
        text = open(path, encoding="utf-8").read()
        low = text.lower()
        for phrase in ("hard by default", "may waive", "can block a delivery",
                       "0.2.22"):
            self.assertNotIn(phrase, low)
        style = open(os.path.join(BASE, "scripts", "style_targets.py"),
                     encoding="utf-8").read()
        self.assertNotIn("observation-only in 0.3.16", style)

    def test_0316_changelog_names_the_change_and_policy(self):
        with open(os.path.join(BASE, "CHANGELOG.md"), encoding="utf-8") as f:
            text = f.read()
        entry = text.split("## 0.3.16", 1)[1].split("\n## ", 1)[0]
        low = entry.lower()
        for phrase in ("mechanical", "honest observations", "craft cards",
                       "independent", "judge", "no new numeric target",
                       "no taste", "runtime bundle", "source archive"):
            self.assertIn(phrase, low, phrase)


    def test_0317_changelog_names_the_change_and_policy(self):
        with open(os.path.join(BASE, "CHANGELOG.md"), encoding="utf-8") as f:
            text = f.read()
        entry = text.split("## 0.3.17", 1)[1].split("\n## ", 1)[0]
        low = " ".join(entry.lower().split())
        for phrase in ("dry run", "craft record", "poem_breath", "prosody",
                       "style_audit", "self-review", "no new numeric target",
                       "no taste", "runtime bundle", "source archive"):
            self.assertIn(phrase, low, phrase)


if __name__ == "__main__":
    unittest.main()
