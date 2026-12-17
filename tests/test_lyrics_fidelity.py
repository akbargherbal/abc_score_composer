#!/usr/bin/env python3
"""W2: the lyrics are fixed, the layout is free."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(BASE, "scripts", "check_lyrics.py")

SOURCE = (
    "[Verse 1 | voice]\n"
    "وَلَقَدْ ذَكَرْتُكِ وَالرِّمَاحُ نَوَاهِلٌ\n"
    "مِنِّي وَبِيضُ الْهِنْدِ تَقْطُرُ مِنْ دَمِي\n"
)


def run(source, working):
    d = tempfile.mkdtemp(prefix="lyrics_")
    sp = os.path.join(d, "lyrics.txt")
    wp = os.path.join(d, "lyrics_working.txt")
    with open(sp, "w", encoding="utf-8") as f:
        f.write(source)
    with open(wp, "w", encoding="utf-8") as f:
        f.write(working)
    raw = source.encode("utf-8")
    with open(os.path.join(d, "source.json"), "w", encoding="utf-8") as f:
        json.dump({"schema": "lyrics_source/1",
                   "sha256": hashlib.sha256(raw).hexdigest(),
                   "bytes": len(raw), "source": "test"}, f)
    p = subprocess.run([sys.executable, CHECK, d], capture_output=True,
                       text=True)
    return p, wp


class LyricsFidelityTests(unittest.TestCase):
    def test_bayt_split_into_four_lines_passes(self):
        working = (
            "[Verse 1 | voice]\n"
            "وَلَقَدْ ذَكَرْتُكِ\n"
            "وَالرِّمَاحُ نَوَاهِلٌ\n"
            "مِنِّي وَبِيضُ الْهِنْدِ\n"
            "تَقْطُرُ مِنْ دَمِي\n"
        )
        p, _ = run(SOURCE, working)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("[lyrics] ok", p.stdout)

    def test_missing_working_file_names_the_copy(self):
        d = tempfile.mkdtemp(prefix="lyrics_")
        with open(os.path.join(d, "lyrics.txt"), "w", encoding="utf-8") as f:
            f.write(SOURCE)
        raw = SOURCE.encode("utf-8")
        with open(os.path.join(d, "source.json"), "w", encoding="utf-8") as f:
            json.dump({"schema": "lyrics_source/1",
                       "sha256": hashlib.sha256(raw).hexdigest(),
                       "bytes": len(raw), "source": "test"}, f)
        p = subprocess.run([sys.executable, CHECK, d], capture_output=True,
                           text=True)
        self.assertEqual(p.returncode, 1)
        self.assertIn("copy lyrics.txt to lyrics_working.txt", p.stderr)

    def test_added_instrumental_tag_passes(self):
        working = (
            "[Verse 1 | voice]\n"
            "وَلَقَدْ ذَكَرْتُكِ وَالرِّمَاحُ نَوَاهِلٌ\n"
            "[Instrumental Bridge]\n"
            "مِنِّي وَبِيضُ الْهِنْدِ تَقْطُرُ مِنْ دَمِي\n"
        )
        p, _ = run(SOURCE, working)
        self.assertEqual(p.returncode, 0, p.stderr)

    def test_swapped_halves_fail_at_the_first_moved_word(self):
        working = (
            "[Verse 1 | voice]\n"
            "مِنِّي وَبِيضُ الْهِنْدِ تَقْطُرُ مِنْ دَمِي\n"
            "وَلَقَدْ ذَكَرْتُكِ وَالرِّمَاحُ نَوَاهِلٌ\n"
        )
        p, _ = run(SOURCE, working)
        self.assertEqual(p.returncode, 1)
        self.assertIn("[lyrics_changed] word 1 moved", p.stderr)

    def test_dropped_hemistich_fails(self):
        working = (
            "[Verse 1 | voice]\n"
            "وَلَقَدْ ذَكَرْتُكِ وَالرِّمَاحُ نَوَاهِلٌ\n"
        )
        p, _ = run(SOURCE, working)
        self.assertEqual(p.returncode, 1)
        self.assertIn("dropped", p.stderr)

    def test_one_changed_letter_fails(self):
        working = SOURCE.replace("مِنِّي", "مِنَّا")
        p, _ = run(SOURCE, working)
        self.assertEqual(p.returncode, 1)
        self.assertIn("changed", p.stderr)

    def test_tashkeel_only_passes_but_is_named(self):
        working = (
            "[Verse 1 | voice]\n"
            "ولقد ذكرتك والرماح نواهل\n"
            "مني وبيض الهند تقطر من دمي\n"
        )
        p, wp = run(SOURCE, working)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("[tashkeel_changed] word 1", p.stdout)
        self.assertIn("وَلَقَدْ", p.stdout)
        self.assertIn("ولقد", p.stdout)
        # The tool never rewrites the working file.
        with open(wp, encoding="utf-8") as f:
            self.assertIn("ولقد", f.read())

    def test_letter_forms_stay_distinct(self):
        # A bare alef is not a hamza alef, and alef maqsura is not yeh.
        p, _ = run("أَنَا\n", "انا\n")
        self.assertEqual(p.returncode, 1)
        p, _ = run("عَلَى\n", "علي\n")
        self.assertEqual(p.returncode, 1)

    def test_compiled_validation_uses_the_real_arabic_syllables(self):
        tmp = tempfile.mkdtemp(prefix="lyrics_abc_")
        tokens = ["وَ", "لَ", "قَدْ", "ذَكَرْ", "تُ", "كِ"]
        bp = {
            "meta": {"key": "Dm", "meter": "3/4", "tempo": 80},
            "sections": [{"id": "v", "kind": "verse", "bars": [{
                "voc": " ".join("1:.5" for _ in tokens),
                "ins": "rest", "syl": f"@v.L1:1-{len(tokens)}",
            }]}],
        }
        intake = {"lines": [{
            "id": "v.L1", "section": "v", "role": "sadr", "bayt": 1,
            "text": SOURCE.splitlines()[1].split(" ")[0],
            "syllables": tokens,
        }]}
        bp_path = os.path.join(tmp, "bp.json")
        intake_path = os.path.join(tmp, "intake.json")
        validation = os.path.join(tmp, "validation.abc")
        with open(bp_path, "w", encoding="utf-8") as f:
            json.dump(bp, f)
        with open(intake_path, "w", encoding="utf-8") as f:
            json.dump(intake, f, ensure_ascii=False)
        p = subprocess.run([sys.executable,
                            os.path.join(BASE, "scripts", "compile_abc.py"),
                            bp_path, "--intake", intake_path,
                            "-o", os.path.join(tmp, "song.abc"),
                            "--validation-out", validation],
                           capture_output=True, text=True, cwd=BASE)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        with open(validation, encoding="utf-8") as f:
            words = " ".join(line[2:].strip() for line in f
                             if line.startswith("w:")).split()
        self.assertEqual(words, tokens)
        self.assertNotIn("s1", words)

    def test_punctuation_and_whitespace_are_layout(self):
        p, _ = run(
            "وَلَقَدْ ذَكَرْتُكِ، وَالرِّمَاحُ نَوَاهِلٌ\n",
            "وَلَقَدْ   ذَكَرْتُكِ\nوَالرِّمَاحُ نَوَاهِلٌ!\n")
        self.assertEqual(p.returncode, 0, p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
