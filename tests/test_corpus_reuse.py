#!/usr/bin/env python3
"""0.2.23: the corpus is source material, visible and reusable.

These tests are the acceptance tests from docs/CORPUS_REUSE_NOTE.md §5: a score
that reuses or copies corpus material passes, the composer's card has no
discouraging similarity line, and the agent can find the source and record it.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
SKILL = os.path.join(BASE, "SKILL.md")
CORPUS = os.path.join(BASE, "tests", "fixtures", "suno-0100.abc")
INTAKE = os.path.join(SCRIPTS, "intake_lyrics.py")
VALIDATOR = os.path.join(SCRIPTS, "validate_and_inspect.py")
COMPILER = os.path.join(SCRIPTS, "compile_abc.py")
PACKAGER = os.path.join(SCRIPTS, "package_out.py")
CORPUS_TOOL = os.path.join(SCRIPTS, "corpus_use.py")
SKELETON = os.path.join(ASSETS, "example_blueprint_skeleton.json")
FILL = os.path.join(ASSETS, "example_fill.json")
INTAKE_JSON = os.path.join(ASSETS, "example_intake.json")
BANNED = ("not original", "plagiarism", "too close", "avoid",
          "do not copy", "your own setting")
sys.path.insert(0, os.path.join(BASE, "tests"))
from support.plan_from_headers import write_plan_from_path  # noqa: E402
from test_package_out import make_song  # noqa: E402


def run(args, check=False):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True,
                       cwd=BASE)
    if check and p.returncode != 0:
        raise AssertionError(
            f"command failed: {args}\nstdout={p.stdout}\nstderr={p.stderr}")
    return p


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return path


class VisibilityTests(unittest.TestCase):
    def test_skill_names_the_source(self):
        with open(SKILL, encoding="utf-8") as f:
            text = f.read()
        low = text.lower()
        self.assertIn("corpus", low)
        self.assertIn("source material", low)
        self.assertIn("provenance", low)
        self.assertIn("references/corpus.md", text)
        for phrase in BANNED:
            self.assertNotIn(phrase, low)

    def test_references_describe_reuse(self):
        with open(os.path.join(BASE, "references", "corpus.md"),
                  encoding="utf-8") as f:
            text = f.read().lower()
        self.assertIn("## reuse", text)
        self.assertIn("allowed and encouraged", text)
        self.assertNotIn("do not copy", text)

    def test_default_intake_names_corpus_without_seeds(self):
        prompt = os.path.join(BASE, "tests", "prompts", "short_kurd.txt")
        with tempfile.TemporaryDirectory() as tmp:
            plan = write_plan_from_path(prompt, os.path.join(tmp, "plan.json"))
            p = run([INTAKE, "--in", prompt,
                     "-o", os.path.join(tmp, "i.json"),
                     "--skeleton", os.path.join(tmp, "s.json"),
                     "--form-plan", plan], check=True)
            self.assertIn("CORPUS ", p.stdout)
            self.assertNotIn("SEED ", p.stdout)
            self.assertNotIn("target form", p.stdout)
            reviewed = run([INTAKE, "--in", prompt,
                            "-o", os.path.join(tmp, "i2.json"),
                            "--skeleton", os.path.join(tmp, "s2.json"),
                            "--form-plan", plan, "--reviewer",
                            "--seeds", "0"], check=True)
            self.assertNotIn("SEED ", reviewed.stdout)

    def test_seeds_and_target_form_are_reviewer_only(self):
        prompt = os.path.join(BASE, "tests", "prompts", "short_kurd.txt")
        with tempfile.TemporaryDirectory() as tmp:
            plan = write_plan_from_path(prompt, os.path.join(tmp, "plan.json"))
            p = run([INTAKE, "--in", prompt,
                     "-o", os.path.join(tmp, "i.json"),
                     "--skeleton", os.path.join(tmp, "s.json"),
                     "--form-plan", plan, "--reviewer"], check=True)
            self.assertIn("SEED ", p.stdout)
            self.assertIn("target form", p.stdout)


class RetrievalTests(unittest.TestCase):
    def test_list_and_show(self):
        p = run([CORPUS_TOOL, "list", "--mode", "kurd-like", "--beats", "8"],
                check=True)
        self.assertIn("PHRASE P", p.stdout)
        self.assertIn("source=suno-", p.stdout)
        p = run([CORPUS_TOOL, "show", "P001"], check=True)
        self.assertIn("PHRASE P001", p.stdout)
        self.assertIn("1:0.5", p.stdout)

    def test_import_writes_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "provenance.json")
            p = run([CORPUS_TOOL, "import", "P001", "--line", "verse_1.L1",
                     "--out", out], check=True)
            self.assertIn("IMPORT P001", p.stdout)
            data = load(out)
            self.assertEqual(data[0]["line"], "verse_1.L1")
            self.assertEqual(data[0]["kind"], "phrase")
            self.assertEqual(data[0]["source_id"], "suno-0031.abc")

    def test_record_whole_song(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "provenance.json")
            p = run([CORPUS_TOOL, "record", "--kind", "whole-song",
                     "--source-id", "suno-0100.abc", "--source-bars", "1-194",
                     "--line", "song", "--out", out], check=True)
            self.assertIn("RECORD kind=whole-song", p.stdout)
            data = load(out)
            self.assertEqual(data[0]["kind"], "whole-song")
            self.assertEqual(data[0]["source_bars"], "1-194")


class ProvenancePipelineTests(unittest.TestCase):
    def _compile(self, tmp, provenance):
        fill = load(FILL)
        fill.setdefault("meta", {})["provenance"] = provenance
        fill_path = write(os.path.join(tmp, "fill.json"), fill)
        abc = os.path.join(tmp, "song.abc")
        report = os.path.join(tmp, "song.report.json")
        validation = os.path.join(tmp, "song.validation.abc")
        p = run([COMPILER, "--skeleton", SKELETON, "--fill", fill_path,
                 "--intake", INTAKE_JSON, "-o", abc, "--report", report,
                 "--validation-out", validation], check=True)
        self.assertIn("OK", p.stdout)
        return fill_path, abc, report, validation

    def test_provenance_reaches_report_and_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            entry = {"line": "verse_1.L1", "kind": "phrase",
                     "phrase_id": "P001", "source_id": "suno-0031.abc",
                     "source_bars": [63, 64],
                     "adaptation": "kept rhythm; new ending"}
            _fill, _abc, report, _validation = self._compile(tmp, [entry])
            rep = load(report)
            self.assertEqual(rep["provenance"], [entry])
            song = make_song(tmp)
            write(os.path.join(song, "provenance.json"), [entry])
            out = os.path.join(tmp, "out.zip")
            p = run([PACKAGER, "--song-dir", song, "-o", out], check=True)
            self.assertIn("14_provenance.json", p.stdout)
            with zipfile.ZipFile(out) as z:
                self.assertIn("14_provenance.json", z.namelist())
                self.assertEqual(json.loads(z.read("14_provenance.json")),
                                 [entry])

    def test_package_requires_the_provenance_slot(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._compile(tmp, [])
            song = make_song(tmp)
            os.remove(os.path.join(song, "provenance.json"))
            out = os.path.join(tmp, "out.zip")
            p = run([PACKAGER, "--song-dir", song, "-o", out])
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("provenance.json", p.stderr)
            self.assertFalse(os.path.exists(out))


class ReusedMaterialPassesTests(unittest.TestCase):
    def test_reused_phrase_compiles_and_inspects(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "provenance.json")
            run([CORPUS_TOOL, "import", "P001", "--line", "verse_1.L1",
                 "--out", out], check=True)
            prov = load(out)
            fill = load(FILL)
            fill.setdefault("meta", {})["provenance"] = prov
            fill_path = write(os.path.join(tmp, "fill.json"), fill)
            abc = os.path.join(tmp, "song.abc")
            report = os.path.join(tmp, "song.report.json")
            validation = os.path.join(tmp, "song.validation.abc")
            run([COMPILER, "--skeleton", SKELETON, "--fill", fill_path,
                 "--intake", INTAKE_JSON, "-o", abc, "--report", report,
                 "--validation-out", validation], check=True)
            p = run([VALIDATOR, abc, "--report", report,
                     "--validation", validation])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("OK", p.stdout)
            for phrase in BANNED:
                self.assertNotIn(phrase, p.stdout.lower())

    def test_whole_song_copy_passes(self):
        # The corpus fixture is an unmodified source song. Copying it is
        # allowed; provenance is the receipt, never a gate.
        p = run([VALIDATOR, CORPUS, "--strict"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("OK", p.stdout)
        for phrase in BANNED:
            self.assertNotIn(phrase, p.stdout.lower())


class NoDiscouragingLineTests(unittest.TestCase):
    def test_default_and_verbose_have_no_source_match(self):
        for extra in ([], ["--verbose"]):
            p = run([VALIDATOR, CORPUS] + extra, check=True)
            self.assertNotIn("SOURCE MATCH", p.stdout)
            self.assertNotIn("NOVELTY", p.stdout)
            for phrase in BANNED:
                self.assertNotIn(phrase, p.stdout.lower())

    def test_reviewer_view_is_neutral(self):
        p = run([VALIDATOR, CORPUS, "--sources", "--verbose"], check=True)
        self.assertIn("SOURCE MATCH", p.stdout)
        self.assertNotIn("status=", p.stdout)
        self.assertNotIn("actionable", p.stdout)
        self.assertNotIn("NOVELTY", p.stdout)
        for phrase in BANNED:
            self.assertNotIn(phrase, p.stdout.lower())


def test_init_writes_empty_provenance_and_keeps_existing_receipts():
    with tempfile.TemporaryDirectory() as tmp:
        song = os.path.join(tmp, "song")
        os.makedirs(song)
        p = run([CORPUS_TOOL, "init", song], check=True)
        path = os.path.join(song, "provenance.json")
        assert load(path) == []
        entry = [{"line": "verse_1.L1", "kind": "phrase", "phrase_id": "P001",
                  "source_id": "suno-0031.abc", "source_bars": [63, 64],
                  "adaptation": "new ending"}]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(entry, f)
        p = run([CORPUS_TOOL, "init", song], check=True)
        assert load(path) == entry


def test_missing_provenance_error_names_init_fix():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp)
        os.remove(os.path.join(song, "provenance.json"))
        out = os.path.join(tmp, "out.zip")
        p = run([PACKAGER, "--song-dir", song, "-o", out])
        assert p.returncode != 0
        assert "provenance.json" in p.stderr
        assert "corpus_use.py init" in p.stderr
        assert not os.path.exists(out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
