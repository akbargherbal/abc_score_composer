#!/usr/bin/env python3
"""0.2.6 W2: a form plan can put the target form into the skeleton."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
FORM = os.path.join(BASE, "tests", "fixtures", "form", "goldfish_form.json")
LYRICS = os.path.join(BASE, "tests", "fixtures", "target", "lyrics_only.txt")
sys.path.insert(0, os.path.join(BASE, "tests"))
from test_intake_kinds import make_fill, _dur, _syl_count  # noqa: E402
from support.plan_from_headers import write_plan_from_path  # noqa: E402


def run(args, check=False):
    p = subprocess.run([sys.executable] + args, capture_output=True,
                       text=True, cwd=BASE)
    if check and p.returncode != 0:
        raise AssertionError(f"{args}\n{p.stdout}\n{p.stderr}")
    return p


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def meter_bars_fill(skeleton):
    """The shared mechanical fill, respecting per-bar meter changes."""
    fill = make_fill(skeleton)
    for sec in skeleton["sections"]:
        rows = fill["fill"][sec["id"]]
        for i, bar in enumerate(sec["bars"]):
            if not bar.get("meter") or not bar.get("syl"):
                continue
            num, den = (int(x) for x in bar["meter"].split("/"))
            beats = num * 4 / den
            n = _syl_count(bar["syl"])
            unit = 0.0625
            while unit * 2 <= beats / n + 1e-9:
                unit *= 2
            durs = [0.0] * n
            remaining = beats
            k = 0
            while remaining > 1e-9:
                durs[k % n] += unit
                remaining -= unit
                k += 1
            rows[i][0] = " ".join(f"1:{_dur(d)}" for d in durs)
    return fill


class FormPlanTests(unittest.TestCase):
    def test_form_plan_reaches_compiler(self):
        tmp = tempfile.mkdtemp(prefix="abc_form_")
        intake = os.path.join(tmp, "intake.json")
        skel = os.path.join(tmp, "skel.json")
        run([os.path.join(SCRIPTS, "intake_lyrics.py"), "--in", LYRICS,
             "-o", intake, "--skeleton", skel, "--form-plan", FORM], check=True)
        skeleton = load(skel)
        lengths = {s["id"]: len(s["bars"]) for s in skeleton["sections"]}
        self.assertEqual(lengths, {"intro": 19, "verse_1": 50, "chorus": 30,
                                   "bridge": 10, "chorus_2": 30})
        intro = skeleton["sections"][0]
        self.assertTrue(all("syl" not in b for b in intro["bars"][:4]))
        bridge = [s for s in skeleton["sections"] if s["id"] == "bridge"][0]
        self.assertEqual(bridge["bars"][4]["meter"], "1/4")

        # The form plan omits the scan's outro, so keep only the lines the
        # skeleton actually carries.
        carried = set()
        for sec in skeleton["sections"]:
            for bar in sec["bars"]:
                for ref in str(bar.get("syl") or "").split():
                    if ref.startswith("@"):
                        carried.add(ref[1:].split(":", 1)[0])
        data = load(intake)
        data["lines"] = [ln for ln in data["lines"] if ln["id"] in carried]
        with open(intake, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        fill = os.path.join(tmp, "fill.json")
        with open(fill, "w", encoding="utf-8") as f:
            json.dump(meter_bars_fill(skeleton), f)
        abc = os.path.join(tmp, "song.abc")
        rep = os.path.join(tmp, "song.report.json")
        p = run([os.path.join(SCRIPTS, "compile_abc.py"), "--skeleton", skel,
                 "--fill", fill, "-o", abc, "--report", rep,
                 "--intake", intake, "--strict"])
        self.assertEqual(p.returncode, 0, p.stdout)
        report = load(rep)
        self.assertEqual(report["bars"], 139)
        self.assertEqual([s["kind"] for s in report["sections"]],
                         ["intro", "verse", "chorus", "bridge", "chorus"])
        text = open(abc, encoding="utf-8").read()
        self.assertIn("M:1/4", text)
        self.assertNotIn("[M:1/4]", text)

        # A recomposed final chorus carries its own lyric lines, not the
        # source chorus's syl references.
        final = [s for s in skeleton["sections"] if s["id"] == "chorus_2"][0]
        refs = " ".join(str(b.get("syl")) for b in final["bars"])
        self.assertIn("@chorus_2.L1", refs)
        self.assertNotIn("@chorus.L1", refs)
        self.assertNotIn("chorus_2.L1", p.stdout)

    def test_intake_prints_target_form_for_reviewer(self):
        tmp = tempfile.mkdtemp(prefix="abc_form_print_")
        out = os.path.join(tmp, "intake.json")
        p = run([os.path.join(SCRIPTS, "intake_lyrics.py"), "--in", LYRICS,
                 "-o", out, "--form-plan", FORM, "--reviewer"])
        self.assertIn("target form (n=1, measured)", p.stdout)
        self.assertIn("intro 17", p.stdout)
        self.assertNotIn("fill only voc/ins", p.stdout)
        default = run([os.path.join(SCRIPTS, "intake_lyrics.py"), "--in",
                       LYRICS, "-o", out, "--form-plan", FORM])
        self.assertNotIn("target form", default.stdout)

    def test_six_bar_verse_compiles(self):
        bp = {
            "meta": {"key": "Dm", "meter": "4/4", "tempo": 84},
            "sections": [{"id": "verse_1", "kind": "verse",
                          "bars": [{"ch": "Dm"} for _ in range(6)]}],
        }
        path = os.path.join(tempfile.mkdtemp(prefix="abc_verse_hint_"), "bp.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(bp, f)
        p = run([os.path.join(SCRIPTS, "compile_abc.py"), path,
                 "-o", os.path.join(os.path.dirname(path), "x.abc")])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn("bad_verse_bars", p.stdout)

    def test_six_bar_interlude_with_syl_compiles(self):
        tmp = tempfile.mkdtemp(prefix="abc_interlude_")
        intake = os.path.join(tmp, "intake.json")
        skeleton = os.path.join(tmp, "skeleton.json")
        prompt = os.path.join(BASE, "tests", "prompts", "short_kurd.txt")
        plan = write_plan_from_path(prompt, os.path.join(tmp, "plan.json"))
        p = run([os.path.join(SCRIPTS, "intake_lyrics.py"),
                 "--in", prompt,
                 "-o", intake, "--skeleton", skeleton, "--form-plan", plan])
        self.assertEqual(p.returncode, 0, p.stderr)
        rows = [
            ("@verse_1.L1:1-4", "1:.5 1:.5 1:.5 1:.5"),
            ("@verse_1.L2:1-4", "1:.5 1:.5 1:.5 1:.5"),
            ("@verse_2.L1:1-3", "1:.5 1:.5 1:1"),
            ("@verse_2.L1:4-5", "1:1 1:1"),
            ("@verse_2.L2:1-3", "1:.5 1:.5 1:1"),
            ("@verse_2.L2:4-5", "1:1 1:1"),
        ]
        bp = {"meta": {"key": "Dm", "meter": "2/4", "tempo": 74},
              "sections": [{"id": "break", "kind": "interlude",
                            "bars": [{"ch": "Dm", "syl": ref,
                                      "voc": voc, "ins": "rest"}
                                     for ref, voc in rows]}]}
        bp_path = os.path.join(tmp, "bp.json")
        with open(bp_path, "w", encoding="utf-8") as f:
            json.dump(bp, f)
        p = run([os.path.join(SCRIPTS, "compile_abc.py"), bp_path,
                 "-o", os.path.join(tmp, "song.abc"), "--intake", intake,
                 "--strict"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn("bad_verse_bars", p.stdout)

    def test_plan_vocal_bars_and_pickup_are_honoured(self):
        tmp = tempfile.mkdtemp(prefix="abc_form_pickup_")
        plan = {"schema": "form_plan/1", "sections": [
            {"id": "intro", "kind": "intro", "source": "intro",
             "instrumental_before": 1, "pickup": 1, "vocal_bars": 10,
             "instrumental_after": 1}]}
        plan_path = os.path.join(tmp, "plan.json")
        with open(plan_path, "w", encoding="utf-8") as f:
            json.dump(plan, f)
        intake = os.path.join(tmp, "intake.json")
        skel = os.path.join(tmp, "skel.json")
        run([os.path.join(SCRIPTS, "intake_lyrics.py"), "--in", LYRICS,
             "-o", intake, "--skeleton", skel, "--form-plan", plan_path],
            check=True)
        sec = load(skel)["sections"][0]
        self.assertEqual(len(sec["bars"]), 13)
        self.assertTrue(all("syl" not in b for b in sec["bars"][:2]))
        self.assertEqual(sum(1 for b in sec["bars"] if "syl" in b), 10)
        self.assertTrue(all("syl" not in b for b in sec["bars"][-1:]))
        data = load(intake)
        self.assertEqual(sum(data["line_bars"].values()), 10)
        self.assertTrue(all(v == 5 for v in data["line_bars"].values()))


REVIEW = os.path.join(BASE, "tests", "fixtures", "review_0_3_4")


def song_with_shape(tmp, tempo, ceiling, shape_sections):
    """A song folder with the reviewed words, brief and a shape."""
    run([os.path.join(SCRIPTS, "paper.py"), "init", tmp], check=True)
    for name in ("lyrics.txt", "lyrics_scan.json"):
        with open(os.path.join(REVIEW, name), encoding="utf-8") as f:
            data = f.read()
        with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
            f.write(data)
    brief = {"schema": "brief/1",
             "parameters": {"key": "Dm", "maqam": "kurd", "meter": "4/4",
                            "tempo": tempo},
             "duration": {"ceiling_seconds": ceiling},
             "lines": [], "style_decisions": []}
    with open(os.path.join(tmp, "brief.json"), "w", encoding="utf-8") as f:
        json.dump(brief, f)
    with open(os.path.join(tmp, "shape.json"), "w", encoding="utf-8") as f:
        json.dump({"schema": "shape/1", "spine": "", "sections": shape_sections,
                   "questions": {}, "answers": []}, f)
    with open(os.path.join(tmp, "read_back.json"), "w", encoding="utf-8") as f:
        json.dump({"schema": "read_back/1", "answers": [
            {"question": q, "text": "not yet measured"}
            for q in ("stop", "height", "return", "second_line", "peak")]}, f)
    return tmp


def reviewed_shape(verse_bars=20, chorus_bars=10):
    return [
        {"id": "verse_1", "name": "Verse 1", "kind": "verse",
         "bars": verse_bars, "vocal_bars": verse_bars},
        {"id": "chorus", "name": "Chorus", "kind": "chorus",
         "bars": chorus_bars, "vocal_bars": chorus_bars},
        {"id": "verse_2", "name": "Verse 2", "kind": "verse",
         "bars": verse_bars, "vocal_bars": verse_bars},
        {"id": "chorus_2", "name": "Chorus 2", "kind": "chorus",
         "bars": chorus_bars, "vocal_bars": chorus_bars},
        {"id": "bridge", "name": "Bridge", "kind": "bridge",
         "bars": 10, "vocal_bars": 10},
        {"id": "outro", "name": "Outro", "kind": "outro",
         "bars": 10, "vocal_bars": 10},
    ]


class FormPlanCeilingTests(unittest.TestCase):
    def test_a_growth_over_the_ceiling_writes_nothing_and_exits_two(self):
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_ceiling_"),
                              104, 265, reviewed_shape())
        before = {name: open(os.path.join(tmp, name), "rb").read()
                  for name in ("shape.json", "brief.json")}
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp,
                 "--apply"])
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertIn("[form-plan] the lyric budget needs 120 bars = 277 s; "
                      "the ceiling is 265 s.", p.stdout)
        self.assertIn("no section was grown", p.stdout)
        self.assertIn("slowest fitting tempo at this ceiling is 109 BPM",
                      p.stdout)
        self.assertIn("widen the range", p.stdout)
        self.assertNotIn("--keep-bars", p.stdout + p.stderr)
        self.assertNotIn("--allow-dense", p.stdout + p.stderr)
        for name, data in before.items():
            self.assertEqual(open(os.path.join(tmp, name), "rb").read(), data)
        self.assertFalse(os.path.exists(os.path.join(tmp, "form_plan.json")))
        # The same chorus words are budgeted, and neither chorus grows.
        self.assertNotIn("chorus:", p.stdout)
        self.assertNotIn("chorus_2:", p.stdout)

    def test_growth_over_the_ceiling_writes_when_allow_long_is_recorded(self):
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_ceiling_long_"),
                              104, 265, reviewed_shape())
        brief_path = os.path.join(tmp, "brief.json")
        brief = load(brief_path)
        brief["duration"]["allow_long"] = "owner accepts the longer version"
        with open(brief_path, "w", encoding="utf-8") as f:
            json.dump(brief, f)
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp,
                 "--apply"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("allowed by allow_long", p.stdout)
        plan = load(os.path.join(tmp, "form_plan.json"))
        self.assertEqual(sum(s["bars"] for s in plan["sections"]), 120)
        shape = load(os.path.join(tmp, "shape.json"))
        bars = {s["id"]: (s["bars"], s["vocal_bars"])
                for s in shape["sections"]}
        self.assertEqual(bars["verse_1"], (40, 40))
        self.assertEqual(bars["verse_2"], (40, 40))

    def test_a_faster_tempo_applies_the_growth(self):
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_ceiling_ok_"),
                              112, 265, reviewed_shape())
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp,
                 "--apply"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("verse_1: vocal_bars 20 -> 40 (+20 bars)", p.stdout)
        self.assertIn("verse_2: vocal_bars 20 -> 40 (+20 bars)", p.stdout)
        self.assertIn("120 bars = 257 s at 112 BPM", p.stdout)
        shape = load(os.path.join(tmp, "shape.json"))
        bars = {s["id"]: (s["bars"], s["vocal_bars"])
                for s in shape["sections"]}
        self.assertEqual(bars["verse_1"], (40, 40))
        self.assertEqual(bars["verse_2"], (40, 40))
        self.assertEqual(bars["chorus"], (10, 10))
        self.assertEqual(bars["chorus_2"], (10, 10))
        plan = load(os.path.join(tmp, "form_plan.json"))
        self.assertEqual(sum(s["bars"] for s in plan["sections"]), 120)

    def test_the_default_dry_run_writes_neither_file(self):
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_dry_"),
                              112, 265, reviewed_shape())
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("dry run: no files written", p.stdout)
        self.assertIn("120 bars = 257 s", p.stdout)
        self.assertFalse(os.path.exists(os.path.join(tmp, "form_plan.json")))
        shape = load(os.path.join(tmp, "shape.json"))
        self.assertEqual(shape["sections"][0]["bars"], 20)

    def test_apply_writes_both_files_and_check_passes(self):
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_apply_"),
                              112, 265, reviewed_shape())
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp,
                 "--apply"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(os.path.exists(os.path.join(tmp, "form_plan.json")))
        shape = load(os.path.join(tmp, "shape.json"))
        self.assertEqual(shape["sections"][0]["vocal_bars"], 40)
        q = run([os.path.join(SCRIPTS, "paper.py"), "check", tmp])
        self.assertEqual(q.returncode, 0, q.stdout + q.stderr)

    def test_a_96_bar_shape_grows_to_120_and_records_every_line(self):
        shape = [
            {"id": "verse_1", "name": "Verse 1", "kind": "verse",
             "bars": 32, "vocal_bars": 32},
            {"id": "chorus", "name": "Chorus", "kind": "chorus",
             "bars": 8, "vocal_bars": 8},
            {"id": "verse_2", "name": "Verse 2", "kind": "verse",
             "bars": 32, "vocal_bars": 32},
            {"id": "chorus_2", "name": "Chorus 2", "kind": "chorus",
             "bars": 8, "vocal_bars": 8},
            {"id": "bridge", "name": "Bridge", "kind": "bridge",
             "bars": 8, "vocal_bars": 8},
            {"id": "outro", "name": "Outro", "kind": "outro",
             "bars": 8, "vocal_bars": 8},
        ]
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_96_grow_"),
                              112, 265, shape)
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp,
                 "--apply"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        plan = load(os.path.join(tmp, "form_plan.json"))
        self.assertEqual(sum(s["bars"] for s in plan["sections"]), 120)
        self.assertEqual(len(plan["line_bars"]), 24)
        self.assertTrue(all(v == 5 for v in plan["line_bars"].values()))
        self.assertNotIn("keep_bars", plan)
        self.assertIn("verse_1: vocal_bars 32 -> 40 (+8 bars)", p.stdout)
        self.assertIn("chorus: vocal_bars 8 -> 10 (+2 bars)", p.stdout)
        shape_out = load(os.path.join(tmp, "shape.json"))
        self.assertTrue(all(s["vocal_bars"] == 5 * len(
            [1 for lid in plan["line_bars"]
             if lid.startswith(s["id"] + ".")])
            for s in shape_out["sections"]))

    def test_keep_bars_on_a_short_shape_exits_two_and_writes_nothing(self):
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_keep_short_"),
                              112, 265, reviewed_shape())
        before = {name: open(os.path.join(tmp, name), "rb").read()
                  for name in ("shape.json", "brief.json")}
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp,
                 "--keep-bars", "3 sung bars + 1 answer bar per line",
                 "--apply"])
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertIn("--keep-bars cannot shorten a lyric line", p.stderr)
        self.assertIn("short in 2 section(s)", p.stderr)
        self.assertIn("verse_1", p.stderr)
        self.assertIn("verse_2", p.stderr)
        for name, data in before.items():
            self.assertEqual(open(os.path.join(tmp, name), "rb").read(), data)
        self.assertFalse(os.path.exists(os.path.join(tmp, "form_plan.json")))

    def test_keep_bars_on_a_sufficient_shape_writes_no_block(self):
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_keep_full_"),
                              112, 265,
                              reviewed_shape(verse_bars=40, chorus_bars=10))
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp,
                 "--keep-bars", "sufficient shape", "--apply"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        plan = load(os.path.join(tmp, "form_plan.json"))
        self.assertNotIn("keep_bars", plan)
        self.assertEqual(sum(s["bars"] for s in plan["sections"]), 120)
        self.assertEqual(len(plan["line_bars"]), 24)
        self.assertTrue(all(v == 5 for v in plan["line_bars"].values()))
        self.assertNotIn("keep-bars", p.stdout)

    def test_keep_bars_dry_run_on_a_short_shape_writes_nothing(self):
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_keep_dry_"),
                              112, 265, reviewed_shape())
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp,
                 "--keep-bars", "keep the short lines"])
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertIn("--keep-bars cannot shorten a lyric line", p.stderr)
        self.assertFalse(os.path.exists(os.path.join(tmp, "form_plan.json")))

    def test_keep_bars_still_refuses_a_written_shape_over_the_ceiling(self):
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_keep_long_"),
                              104, 265,
                              reviewed_shape(verse_bars=50, chorus_bars=10))
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp,
                 "--keep-bars", "keep them", "--apply"])
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertIn("the written shape is 140 bars", p.stdout)
        self.assertNotIn("cut about", p.stdout)
        self.assertIn("--allow-long", p.stdout)
        self.assertFalse(os.path.exists(os.path.join(tmp, "form_plan.json")))

    def test_keep_bars_needs_a_reason(self):
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_keep_blank_"),
                              112, 265, reviewed_shape())
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp,
                 "--keep-bars", " ", "--apply"])
        self.assertEqual(p.returncode, 2)
        self.assertIn("needs a reason", p.stderr)
        self.assertFalse(os.path.exists(os.path.join(tmp, "form_plan.json")))

    def test_an_instrumental_kind_does_not_warn_about_missing_words(self):
        shape = reviewed_shape()
        shape.append({"id": "interlude", "name": "Interlude",
                      "kind": "interlude", "bars": 2, "vocal_bars": 2})
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_interlude_"),
                              112, 265, shape)
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotIn("matches interlude", p.stdout)

    def test_a_vocal_section_with_no_words_still_warns(self):
        shape = reviewed_shape()
        shape.append({"id": "verse_9", "name": "Verse 9", "kind": "verse",
                      "bars": 2, "vocal_bars": 2})
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_nomatch_"),
                              112, 265, shape)
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("matches verse_9", p.stdout)

    def test_same_named_sections_never_share_a_budget(self):
        shape = reviewed_shape(verse_bars=40)
        shape[1]["name"] = "Chorus"
        shape[3]["name"] = "Chorus"
        shape[1]["vocal_bars"] = shape[1]["bars"] = 4
        shape[3]["vocal_bars"] = shape[3]["bars"] = 4
        tmp = song_with_shape(tempfile.mkdtemp(prefix="abc_same_name_"),
                              112, 265, shape)
        p = run([os.path.join(SCRIPTS, "paper.py"), "form-plan", tmp,
                 "--apply"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("chorus: vocal_bars 4 -> 10 (+6 bars)", p.stdout)
        self.assertIn("chorus_2: vocal_bars 4 -> 10 (+6 bars)", p.stdout)
        out = {s["id"]: (s["bars"], s["vocal_bars"])
               for s in load(os.path.join(tmp, "shape.json"))["sections"]}
        self.assertEqual(out["chorus"], (10, 10))
        self.assertEqual(out["chorus_2"], (10, 10))


if __name__ == "__main__":
    unittest.main(verbosity=2)
