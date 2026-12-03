#!/usr/bin/env python3
"""Read-only verifier for PLAN_v0.2.13.md.

Historical: this checks the 0.2.13 release only. Do not use it as 0.2.14
acceptance; Stage 5 still asserts VERSION == 0.2.13.

Usage (from the repo root):
    python3 verify_plan.py --stage 0
    python3 verify_plan.py --stage 1
    python3 verify_plan.py --stage 2
    python3 verify_plan.py --stage 3a
    python3 verify_plan.py --stage 5
    python3 verify_plan.py --stage all

Each stage also runs every earlier stage (cumulative), so a later stage cannot
pass if an earlier one regressed.  Nothing is written to the repo.  Exit code
is 0 only when every check in scope is PASS (SKIP does not fail).

Options:
    --fixtures DIR    folder holding good/ and weak/ (default tests/fixtures)
    --originals DIR   folder holding the files as the user attached them
                      (good_abc/*.abc, score.abc, med/*/v028_claude_0N_song.abc);
                      if given, fixtures must be byte-identical to them.
    --base REV        git revision the plan started from (default e9fbba8)
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

GOOD = ["s00"] + [f"g{i:02d}" for i in range(1, 16)]          # 16 must-pass scores
WEAK = [f"a{i:02d}" for i in range(1, 7)]                      # 6 weak agent scores (v0.2.8)
RESULTS: list[tuple[str, str, str]] = []


def rec(status: str, name: str, detail: str = "") -> None:
    RESULTS.append((status, name, detail))
    print(f"{status:4} {name}" + (f"  -- {detail}" if detail else ""))


def check(cond: bool, name: str, detail: str = "") -> bool:
    rec("PASS" if cond else "FAIL", name, "" if cond else detail)
    return cond


def sh(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def fixture_path(fx: str, label: str) -> str:
    sub = "good" if label in GOOD else "weak"
    return os.path.join(fx, sub, f"{label}.abc")


def inspect(path: str) -> dict:
    plain = sh([sys.executable, "scripts/validate_and_inspect.py", path, "--json"])
    strict = sh([sys.executable, "scripts/validate_and_inspect.py", path, "--json", "--strict"])
    card = sh([sys.executable, "scripts/validate_and_inspect.py", path])
    try:
        data = json.loads(plain.stdout)
    except Exception:
        data = {}
    data["_rc"], data["_rc_strict"] = plain.returncode, strict.returncode
    data["_card"] = card.stdout
    return data


def git_show_json(base: str, path: str):
    r = sh(["git", "show", f"{base}:{path}"])
    return json.loads(r.stdout) if r.returncode == 0 else None


# --------------------------------------------------------------------------
# Stage 0: fixtures in place, nothing else changed, tests still green
# --------------------------------------------------------------------------
def stage0(a) -> None:
    print("\n== Stage 0: fixtures and baseline ==")
    missing = [l for l in GOOD + WEAK if not os.path.isfile(fixture_path(a.fixtures, l))]
    check(not missing, "S0.1 all 16 good + 6 weak fixture files exist", f"missing: {missing}")
    check(os.path.isfile(os.path.join(a.fixtures, "FIXTURES.md")), "S0.2 FIXTURES.md exists")
    if a.originals:
        gdir = sorted(glob.glob(os.path.join(a.originals, "good_abc", "*.abc")))
        pairs = [("s00", os.path.join(a.originals, "score.abc"))]
        pairs += [(f"g{i:02d}", p) for i, p in enumerate(gdir, 1)]
        pairs += [(f"a{os.path.basename(p).split('_')[2]}", p)
                  for p in sorted(glob.glob(os.path.join(a.originals, "med", "*", "*.abc")))]
        bad = []
        for lab, src in pairs:
            dst = fixture_path(a.fixtures, lab)
            if not (os.path.isfile(src) and os.path.isfile(dst)):
                bad.append(lab); continue
            if hashlib.sha256(open(src, "rb").read()).digest() != hashlib.sha256(open(dst, "rb").read()).digest():
                bad.append(lab)
        check(len(pairs) == 22 and not bad, "S0.3 fixtures are byte-identical to the attached originals",
              f"differ/missing: {bad}; pairs found={len(pairs)}")
    else:
        rec("SKIP", "S0.3 byte-identical check", "no --originals given")
    # nothing outside tests/fixtures changed in stage 0 (only meaningful before stage 1 starts)
    r = sh(["git", "diff", "--name-only", a.base])
    changed = [p for p in r.stdout.split() if p]
    rec("INFO", "S0.4 files changed vs base (stage 0 should touch only tests/fixtures/)", ", ".join(changed) or "none")


def run_tests(name: str, expect_min: int = 170) -> None:
    r = sh([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-q"])
    tail = (r.stderr or r.stdout).strip().splitlines()
    ran = next((l for l in tail if l.startswith("Ran ")), "")
    ok = any(l.startswith("OK") for l in tail)
    m = re.search(r"Ran (\d+) tests", ran)
    n = int(m.group(1)) if m else 0
    check(ok and n >= expect_min, name, f"{ran!r}, ok={ok}; last lines: {tail[-3:]}")


# --------------------------------------------------------------------------
# Stage 1: false alarms removed on the 16 good scores
# --------------------------------------------------------------------------
def stage1(a) -> None:
    print("\n== Stage 1: false alarms ==")
    craft_src = open("scripts/craft_checks.py", encoding="utf-8").read() if os.path.isfile("scripts/craft_checks.py") else ""
    th = json.load(open("assets/craft_thresholds.json", encoding="utf-8")).get("thresholds", {})
    check("long_note_seconds" in th and "long_note_beats" not in th,
          "S1.1a craft_thresholds.json uses long_note_seconds (not long_note_beats)", f"keys: {sorted(th)}")
    check(abs(float(th.get("long_note_seconds", 0)) - 1.0) < 1e-9, "S1.1b long_note_seconds == 1.0",
          f"value: {th.get('long_note_seconds')}")
    check("long_note_beats" not in craft_src, "S1.1c scripts/craft_checks.py no longer uses long_note_beats")
    check("held for a beat" not in craft_src, "S1.1d flag text no longer says 'held for a beat'")
    base_th = (git_show_json(a.base, "assets/craft_thresholds.json") or {}).get("thresholds", {})
    changed = sorted(k for k in set(base_th) | set(th) if base_th.get(k) != th.get(k))
    check(changed in ([], ["long_note_beats", "long_note_seconds"]),
          "S1.1e only the long-note key changed in craft_thresholds.json (no threshold nudging)", f"changed: {changed}")
    # line lengths / verse bars only judged with a compiler report
    check(not re.search(r"if bad_lengths and \(compiler_report or unusual\)", craft_src),
          "S1.2 line-length flag no longer fires without a compiler report")
    check(re.search(r"verse has .*not whole bayts", craft_src) is None
          or "compiler_report" in craft_src.split("not whole bayts")[0][-400:],
          "S1.3 verse-bar flag is gated on a compiler report")
    # target bands untouched in stage 1
    tp, tp0 = json.load(open("assets/target_profile.json", encoding="utf-8")), git_show_json(a.base, "assets/target_profile.json")
    if a.stage_n == 1:
        check(tp.get("bands") == (tp0 or {}).get("bands"), "S1.4 assets/target_profile.json bands unchanged in stage 1")
    # docs
    skill = open("SKILL.md", encoding="utf-8").read()
    check("Patch the\nform first" not in skill and "Patch the form first" not in skill,
          "S1.5a SKILL.md no longer says 'Patch the form first'")
    metrics_md = open("references/metrics.md", encoding="utf-8").read()
    check("long_note_seconds" in metrics_md and "long_note_beats" not in metrics_md,
          "S1.5b references/metrics.md documents long_note_seconds")
    # the binding constraint, per file
    fx = a.fixtures
    long_shares = {}
    for lab in GOOD:
        p = fixture_path(fx, lab)
        if not os.path.isfile(p):
            rec("FAIL", f"S1.6 {lab} fixture present"); continue
        d = inspect(p)
        card = d.get("_card", "")
        lines = card.splitlines()
        probs = []
        if d["_rc"] != 0 or d["_rc_strict"] != 0: probs.append(f"exit plain={d['_rc']} strict={d['_rc_strict']}")
        if not d.get("ok"): probs.append("ok is false")
        am = d.get("abc2midi") or {}
        if am.get("errors") or am.get("warnings"): probs.append("abc2midi errors/warnings")
        for key in ("craft", "variety_flags", "pace_flags", "target_deltas", "flags", "errors", "warnings"):
            val = d["craft"]["flags"] if key == "craft" else d.get(key)
            if val: probs.append(f"{key}: {len(val)} item(s) e.g. {str(val[0])[:70]}")
        first = lines[0] if lines else ""
        if not ("CRAFT OK" in first and "TARGET matches profile" in first):
            probs.append("card first line is not 'CRAFT OK | TARGET matches profile'")
        for ln in lines[1:]:
            if re.match(r"(CRAFT|TARGET|VARIETY|PACE) \(info\)|TARGET |DURATION|CRAFT FLAGS|TARGET FLAGS|VARIETY FLAGS|PACE ", ln):
                probs.append(f"style line on card: {ln[:60]}")
        long_shares[lab] = (d.get("craft", {}).get("metrics") or {}).get("long_note_share")
        check(not probs, f"S1.6 {lab} exits 0 (plain+strict) with a clean card", "; ".join(probs))
    vals = [v for v in long_shares.values() if v is not None]
    if vals:
        check(max(vals) <= 0.10, "S1.7 long-note share (seconds) <= 10% on all 16 good scores",
              f"max={max(vals):.3f}")
    # weak scores must still be detectable (step and repeat deltas present)
    for lab in WEAK:
        p = fixture_path(fx, lab)
        if not os.path.isfile(p):
            rec("FAIL", f"S1.8 {lab} fixture present"); continue
        d = inspect(p)
        td = " | ".join(d.get("target_deltas") or [])
        check(td.count("step ") >= 1 and td.count("repeat ") >= 1,
              f"S1.8 weak {lab} still shows both step and repeat deltas", f"deltas: {td[:120]}")
    # gate tests exist and the whole suite is green
    check(os.path.isfile("tests/test_must_pass_set.py"), "S1.9 tests/test_must_pass_set.py exists")
    run_tests("S1.10 full unittest suite green (>=170 tests)")


# --------------------------------------------------------------------------
# Stage 2: detect the real defect
# --------------------------------------------------------------------------
def stage2(a) -> None:
    print("\n== Stage 2: separation on step/repeat ==")
    g = {l: inspect(fixture_path(a.fixtures, l)) for l in GOOD if os.path.isfile(fixture_path(a.fixtures, l))}
    w = {l: inspect(fixture_path(a.fixtures, l)) for l in WEAK if os.path.isfile(fixture_path(a.fixtures, l))}
    if len(g) != 16 or len(w) != 6:
        rec("FAIL", "S2.0 fixtures present", f"good={len(g)} weak={len(w)}"); return
    gstep_max = max(d["step_ratio"] for d in g.values()); wstep_min = min(d["step_ratio"] for d in w.values())
    grep_min = min(d["repeat_ratio"] for d in g.values()); wrep_max = max(d["repeat_ratio"] for d in w.values())
    rec("INFO", "S2.1 measured gap", f"step good max {gstep_max:.3f} < weak min {wstep_min:.3f}; "
        f"repeat weak max {wrep_max:.3f} < good min {grep_min:.3f}")
    check(gstep_max < wstep_min and wrep_max < grep_min, "S2.2 the two groups do not overlap on step or repeat")
    bands = json.load(open("assets/target_profile.json", encoding="utf-8")).get("bands", {})
    sm = (bands.get("step_ratio_max") or {}).get("max"); rm = (bands.get("repeat_ratio_min") or {}).get("min")
    check(sm is not None and gstep_max < sm < wstep_min, "S2.3 step_ratio_max lies strictly inside the gap", f"value={sm}")
    check(rm is not None and wrep_max < rm < grep_min, "S2.4 repeat_ratio_min lies strictly inside the gap", f"value={rm}")
    # only step_ratio_max may change vs base (repeat_ratio_min 0.25 already sits inside the gap)
    b0 = (git_show_json(a.base, "assets/target_profile.json") or {}).get("bands", {})
    diff = sorted(k for k in set(b0) | set(bands) if b0.get(k) != bands.get(k))
    check(diff == ["step_ratio_max"],
          "S2.5 the only band changed in target_profile.json is step_ratio_max", f"changed: {diff}")
    why = (bands.get("step_ratio_max") or {}).get("why", "")
    check("fixture" in why.lower() and len(why) > 40,
          "S2.6 step_ratio_max 'why' text records its fixture provenance", why[:80])
    mid = round((gstep_max + wstep_min) / 2, 2)
    check(sm is not None and abs(sm - mid) < 1e-9,
          "S2.6b step_ratio_max equals the gap midpoint (rounded to 2 dp), not a hand-picked value",
          f"value={sm}, midpoint={mid}")
    # per-file classification via target_deltas
    bad_good = [l for l, d in g.items() if any(x.startswith(("step ", "repeat ")) for x in d.get("target_deltas") or [])]
    bad_weak = [l for l, d in w.items() if not (any(x.startswith("step ") for x in d.get("target_deltas") or [])
                                                 and any(x.startswith("repeat ") for x in d.get("target_deltas") or []))]
    check(not bad_good, "S2.7 no good score shows a step or repeat delta", f"{bad_good}")
    check(not bad_weak, "S2.8 every weak score shows both a step and a repeat delta", f"{bad_weak}")
    # tests
    check(os.path.isfile("tests/test_separation.py"), "S2.9 tests/test_separation.py exists")
    rr = open("tests/test_roundtrip.py", encoding="utf-8").read()
    m = re.search(r"def test_craft_separates_good_from_bad_fixtures.*?(?=\n    def |\nclass )", rr, re.S)
    body = m.group(0) if m else ""
    check("07-score.txt" not in body and "not whole bayts" not in body,
          "S2.10 old separation test no longer depends on retired fixtures 07/11/16 or the verse-bar flag")
    run_tests("S2.11 full unittest suite green")


# --------------------------------------------------------------------------
# Stage 3A: design document only (no code)
# --------------------------------------------------------------------------
def stage3a(a) -> None:
    print("\n== Stage 3A: line-length range design doc ==")
    p = "docs/design_line_length_range.md"
    if not os.path.isfile(p):
        rec("FAIL", "S3A.1 docs/design_line_length_range.md exists"); return
    txt = open(p, encoding="utf-8").read().lower()
    for head in ("current behaviour", "proposed behaviour", "who counts the bars", "validation of lengths",
                 "verse and section totals", "craft check changes", "tests that will change",
                 "must-pass set impact", "open questions for the user"):
        check(head in txt, f"S3A.2 design doc has a '{head}' section")
    r = sh(["git", "diff", "--name-only", a.base, "--", "scripts"])
    rec("INFO", "S3A.3 scripts changed since base (stage 3A itself must add no code)", ", ".join(r.stdout.split()) or "none")


# --------------------------------------------------------------------------
# Stage 5: release packaging
# --------------------------------------------------------------------------
def stage5(a) -> None:
    print("\n== Stage 5: release ==")
    ver = open("VERSION").read().strip()
    check(ver == "0.2.13", "S5.1 VERSION is 0.2.13", ver)
    cl = open("CHANGELOG.md", encoding="utf-8").read()
    check(cl.lstrip().splitlines()[2].startswith("## 0.2.13") if len(cl.lstrip().splitlines()) > 2 else False,
          "S5.2 CHANGELOG top entry is 0.2.13")
    for need in ("long_note_seconds", "Test changes", "actionable"):
        check(need in cl.split("## 0.2.12")[0], f"S5.3 0.2.13 changelog mentions '{need}'")
    z, s = "dist/abc-score-writer-0.2.13.zip", "dist/abc-score-writer-0.2.13.skill"
    ok = os.path.isfile(z) and os.path.isfile(s)
    check(ok, "S5.4 dist .zip and .skill exist")
    if ok:
        check(hashlib.sha256(open(z, "rb").read()).digest() == hashlib.sha256(open(s, "rb").read()).digest(),
              "S5.5 .zip and .skill are byte-identical")
        new = set(re.findall(r"abc-score-writer/\S+", sh(["unzip", "-l", s]).stdout))
        old = set(re.findall(r"abc-score-writer/\S+", sh(["unzip", "-l", "dist/abc-score-writer-0.2.12.skill"]).stdout))
        missing = sorted(old - new)
        check(not missing, "S5.6 package contains every file the 0.2.12 package had", f"missing: {missing[:5]}")


# --------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["0", "1", "2", "3a", "5", "all"])
    ap.add_argument("--fixtures", default="tests/fixtures")
    ap.add_argument("--originals", default=None)
    ap.add_argument("--base", default="e9fbba8")
    a = ap.parse_args()
    order = ["0", "1", "2", "3a", "5"]
    a.stage_n = 99 if a.stage == "all" else (3 if a.stage == "3a" else int(a.stage))
    upto = order if a.stage == "all" else order[: order.index(a.stage) + 1]
    fns = {"0": stage0, "1": stage1, "2": stage2, "3a": stage3a, "5": stage5}
    for s in upto:
        fns[s](a)
    fails = [r for r in RESULTS if r[0] == "FAIL"]
    print(f"\nSUMMARY: {sum(r[0]=='PASS' for r in RESULTS)} PASS, {len(fails)} FAIL, "
          f"{sum(r[0]=='SKIP' for r in RESULTS)} SKIP")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
