#!/usr/bin/env python3
"""0.2.14: keep the SKILL.md frontmatter version in step with VERSION."""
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
        got = re.search(r'^version:\s*"?([^"\n]+)"?\s*$', front, re.M).group(1).strip()
        self.assertEqual(got, version)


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
