#!/usr/bin/env python3
"""Audit one or more two-voice ABC scores against the arrangement standard.

  audit_score.py song.abc [other.abc ...] [--max-seconds 299] [--maqam kurd]
                 [--brief brief.json] [--profile PATH] [--json]

Prints one column per score so a new score can be set beside a reference.
HARD rows (duration, maqam, tonic) describe the brief's core promises.
REFERENCE BANDS rows are observations, never targets or a quality verdict:
instrumental breathing room, a real lift into the chorus, an instrument that
plays more than rests, a vocal that is not one long legato line.  Bands come
from assets/benchmark_profile.json; read them as provisional reference
observations, not laws (a tender ballad should fail some of them on purpose).
The audit is a report tool; package_out.py does not read it.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score_metrics import (  # noqa: E402
    bars_from_simple_events, call_response as measure_call_response,
)

SETS = {  # pitch classes above the tonic
    "kurd": {0, 1, 3, 5, 7, 8, 10}, "bayati": {0, 1, 3, 5, 7, 8, 10},
    "nahawand": {0, 2, 3, 5, 7, 8, 10}, "hijaz": {0, 1, 4, 5, 7, 8, 10},
    "rast": {0, 2, 4, 5, 7, 9, 10}, "ajam": {0, 2, 4, 5, 7, 9, 11},
    "saba": {0, 1, 3, 4, 6, 8, 10}, "huzam": {0, 1, 4, 5, 7, 8, 11}}
SIGNATURE = {
    "Dm": {"B": -1}, "Gm": {"B": -1, "E": -1}, "Am": {},
    "Em": {"F": 1}, "Cm": {"B": -1, "E": -1, "A": -1},
    "Bm": {"F": 1, "C": 1}, "Fm": {"B": -1, "E": -1, "A": -1, "D": -1},
    "C": {}, "F": {"B": -1}, "Bb": {"B": -1, "E": -1},
}
BASE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
NOTE = re.compile(
    r"(?P<m>M:(\d+)/(\d+))|(?P<acc>[_^=]*)(?P<n>[A-Ga-g])(?P<o>[,']*)"
    r"(?P<len>\d*(?:/\d+|/)?)|(?P<z>[zZ])(?P<zl>\d*(?:/\d+|/)?)|(?P<bar>\|)")

DEFAULT_PROFILE = {
    "schema": "benchmark_profile/1",
    "hard": {
        "duration_margin": 0.995,
        "maqam_min_pct": 98.0,
        "flat2_min_pct": 4.0,
        "natural2_max_pct": 2.0,
    },
    "feel": {
        "chorus_lift_min_st": 3.0,
        "interludes_min": 2,
        "instrumental_share_pct": [12.0, 40.0],
        "avg_vocal_note_beats_max": 0.8,
        "instrument_range_min_semitones": 24,
        "instrument_pitch_classes_min": 6,
        "interlude_instrument_notes_min": 40,
        "instrument_under_vocal_max_pct": 60.0,
    },
}


def frac(s):
    if not s:
        return 1.0
    if s == "/":
        return 0.5
    if "/" in s:
        a, b = s.split("/")
        return (float(a) if a else 1) / (float(b) if b else 2)
    return float(s)


def load_profile(path=None):
    """Load the benchmark profile; fall back to the documented defaults."""
    candidate = path or os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "assets", "benchmark_profile.json")
    profile = {}
    if os.path.isfile(candidate):
        with open(candidate, encoding="utf-8") as f:
            profile = json.load(f)
    elif path:
        raise SystemExit(f"[audit] missing profile {path}")
    out = {"schema": DEFAULT_PROFILE["schema"],
           "hard": dict(DEFAULT_PROFILE["hard"]),
           "feel": dict(DEFAULT_PROFILE["feel"])}
    for group in ("hard", "feel"):
        out[group].update(profile.get(group) or {})
    return out


def parse(path):
    text = open(path, encoding="utf-8").read().replace("\r", "")
    tempo, key, L, meter = 100, "Dm", 1 / 16, 4.0
    voice, section = None, "?"
    bars = {"Vocal": 0, "Ins": 0}
    vnotes = {"Vocal": [], "Ins": []}
    accs = {}
    for raw in text.split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("%"):
            section = line[1:].strip().split()[0]
            continue
        if line.startswith("Q:"):
            tempo = int(re.search(r"=(\d+)", line).group(1))
            continue
        if line.startswith("K:"):
            key = line[2:].strip().split()[0]
            continue
        if line.startswith("L:"):
            a, b = line[2:].split("/")
            L = int(a) / int(b)
            continue
        if line.startswith("V:"):
            voice = line[2:].split()[0]
            continue
        if re.match(r"^[A-Za-z]:", line) and not line.startswith("M:"):
            continue
        sig = SIGNATURE.get(key, {})
        accs = {}
        for m in NOTE.finditer(line):
            if m.group("m"):
                meter = int(m.group(2)) * 4 / int(m.group(3))
                continue
            if m.group("bar"):
                accs = {}
                bars[voice] += 1
                continue
            if m.group("z"):
                d = frac(m.group("zl")) * L * 4
                if m.group("z") == "Z":
                    k = int(m.group("zl") or 1)
                    d = k * meter
                    bars[voice] += k - 1  # the bar line after Z adds the last
                vnotes[voice].append((section, bars[voice], None, d))
                continue
            n = m.group("n")
            letter = n.upper()
            oc = (4 + (0 if n.isupper() else 1)
                  + m.group("o").count("'") - m.group("o").count(","))
            key_ = (letter, oc)
            if m.group("acc"):
                accs[key_] = m.group("acc").count("^") - m.group("acc").count("_")
            alt = accs.get(key_, sig.get(letter, 0))
            midi = 12 * (oc + 1) + BASE[letter] + alt
            vnotes[voice].append(
                (section, bars[voice], midi, frac(m.group("len")) * L * 4))
    return {"tempo": tempo, "key": key, "notes": vnotes, "bars": bars}


def stats(path, maqam, max_s):
    p = parse(path)
    tonic = BASE[p["key"][0]] + (-1 if p["key"][1:2] == "b" else 0)
    voc, ins = p["notes"]["Vocal"], p["notes"]["Ins"]
    beats = sum(d for *_, d in voc) or sum(d for *_, d in ins)
    secs = beats * 60 / p["tempo"]
    sung = [(s, b, m, d) for s, b, m, d in voc if m is not None]
    pcs = [(m - tonic) % 12 for _, _, m, _ in sung]
    allowed = SETS.get(maqam, SETS["kurd"])
    in_set = sum(1 for x in pcs if x in allowed) / max(1, len(pcs))
    flat2 = sum(1 for x in pcs if x == 1) / max(1, len(pcs))
    nat2 = sum(1 for x in pcs if x == 2) / max(1, len(pcs))
    sections = {}
    for s, _b, m, _d in sung:
        sections.setdefault(s, []).append(m)

    def kind_of(name):
        low = str(name or "").lower()
        for kind in ("verse", "chorus", "intro", "outro", "interlude",
                     "bridge", "pre-chorus"):
            if low == kind or low.startswith(kind + "_") or low.startswith(kind + " "):
                return kind
        return low

    def mean(kind):
        v = [m for s, ms in sections.items() if kind_of(s) == kind for m in ms]
        return sum(v) / len(v) if v else None

    mv, mc = mean("verse"), mean("chorus")
    vb = {b for _, b, m, _ in sung}
    insb = {b for _, b, m, _ in ins if m is not None}
    total_bars = max(p["bars"]["Vocal"], p["bars"]["Ins"])
    sung_bars = len(vb)
    under = len(vb & insb) / max(1, sung_bars)
    cr = measure_call_response(bars_from_simple_events(voc),
                               bars_from_simple_events(ins))
    ipc = {(m - tonic) % 12 for _, _, m, _ in ins if m is not None}
    imidi = [m for _, _, m, _ in ins if m is not None]
    inter_ins = sum(1 for s, _b, m, _d in ins
                    if kind_of(s) == "interlude" and m is not None)
    nsec = {k: 0 for k in ("chorus", "interlude", "verse")}
    order = []
    for s, *_ in voc:
        if not order or order[-1] != s:
            order.append(s)
    for s in order:
        kind = kind_of(s)
        if kind in nsec:
            nsec[kind] += 1
    last = sung[-1][2] if sung else None
    return {
        "file": os.path.basename(path), "tempo": p["tempo"],
        "seconds": round(secs), "bars": total_bars,
        "vocal_notes": len(sung),
        "avg_note_beats": round(
            sum(d for *_, d in sung) / max(1, len(sung)), 2),
        "vocal_range": ((min(m for _, _, m, _ in sung),
                         max(m for _, _, m, _ in sung)) if sung else None),
        "in_maqam": round(in_set * 100, 1),
        "flat2_pct": round(flat2 * 100, 1),
        "natural2_pct": round(nat2 * 100, 1),
        "instr_bar_share": round(100 * (1 - sung_bars / max(1, total_bars)), 1),
        "chorus_lift": (None if (mv is None or mc is None)
                        else round(mc - mv, 1)),
        "n_chorus": nsec["chorus"], "n_interlude": nsec["interlude"],
        "ins_range": (min(imidi), max(imidi)) if imidi else None,
        "ins_pcs": len(ipc), "ins_under_vocal": round(under, 2),
        "interlude_ins_notes": inter_ins,
        "ends_on_tonic": last is not None and (last - tonic) % 12 == 0,
        "call_response": (round(cr["call_response"], 3)
                          if cr["call_response"] is not None else None),
        "silent_bar_answer_ratio": cr["silent_bar_answer_ratio"],
        "_maqam": maqam,
    }


def rows(s, max_s, profile):
    hard = profile["hard"]
    feel = profile["feel"]
    R = []
    R.append(("HARD", "duration <= limit (with margin)",
              s["seconds"] <= max_s * float(hard["duration_margin"]),
              "%d s of %s s" % (s["seconds"], max_s)))
    maqam = s["_maqam"]
    ok_mode = s["in_maqam"] >= float(hard["maqam_min_pct"])
    if maqam in ("kurd", "bayati", "hijaz", "saba", "huzam"):
        ok_mode = ok_mode and s["flat2_pct"] >= float(hard["flat2_min_pct"])
    if maqam in ("kurd", "bayati"):
        ok_mode = ok_mode and s["natural2_pct"] <= float(hard["natural2_max_pct"])
    R.append(("HARD",
              "vocal stays in %s (flat 2nd present, no natural 2nd)" % maqam,
              ok_mode, "%.1f%% in set, b2 %.1f%%, nat2 %.1f%%"
              % (s["in_maqam"], s["flat2_pct"], s["natural2_pct"])))
    R.append(("HARD", "ends on the tonic", s["ends_on_tonic"], ""))
    lift_min = float(feel["chorus_lift_min_st"])
    R.append(("FEEL", "has a chorus that lifts >= %g st" % lift_min,
              (s["chorus_lift"] or 0) >= lift_min,
              "lift %s st, %d chorus section(s)"
              % (s["chorus_lift"], s["n_chorus"])))
    interludes_min = int(feel["interludes_min"])
    R.append(("FEEL", ">= %d instrumental interludes" % interludes_min,
              s["n_interlude"] >= interludes_min,
              "%d interlude(s)" % s["n_interlude"]))
    share = feel["instrumental_share_pct"]
    lo, hi = float(share[0]), float(share[1])
    R.append(("FEEL", "instrumental share %g-%g%%" % (lo, hi),
              lo <= s["instr_bar_share"] <= hi,
              "%.0f%% of bars" % s["instr_bar_share"]))
    note_max = float(feel["avg_vocal_note_beats_max"])
    R.append(("FEEL", "vocal moves (avg note <= %g beat)" % note_max,
              s["avg_note_beats"] <= note_max,
              "%.2f beats" % s["avg_note_beats"]))
    range_min = int(feel["instrument_range_min_semitones"])
    R.append(("FEEL", "instrument range >= %d st" % range_min,
              bool(s["ins_range"])
              and s["ins_range"][1] - s["ins_range"][0] >= range_min,
              "%s" % (s["ins_range"],)))
    pcs_min = int(feel["instrument_pitch_classes_min"])
    R.append(("FEEL", "instrument uses >= %d scale tones" % pcs_min,
              s["ins_pcs"] >= pcs_min,
              "%d pitch classes" % s["ins_pcs"]))
    notes_min = int(feel["interlude_instrument_notes_min"])
    R.append(("FEEL", "instrument plays in the interludes (>= %d notes)"
              % notes_min, s["interlude_ins_notes"] >= notes_min,
              "%d notes" % s["interlude_ins_notes"]))
    under_max = float(feel["instrument_under_vocal_max_pct"])
    R.append(("FEEL", "instrument under vocal <= %g%%" % under_max,
              s["ins_under_vocal"] * 100 <= under_max,
              "%.0f%%" % (100 * s["ins_under_vocal"])))
    return R


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("abc", nargs="+")
    ap.add_argument("--max-seconds", type=float, default=300)
    ap.add_argument("--maqam", default="kurd")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--brief", default=None)
    ap.add_argument("--profile", default=None)
    a = ap.parse_args()
    profile = load_profile(a.profile)
    S = [stats(f, a.maqam.lower(), a.max_seconds) for f in a.abc]
    if a.json:
        print(json.dumps(S, indent=1, default=str))
        return 0
    R = [rows(s, a.max_seconds, profile) for s in S]
    w = 26
    print("%-52s" % "" + "".join("%-*s" % (w, s["file"][:w - 2]) for s in S))
    for i in range(len(R[0])):
        kind = R[0][i][0]
        label = "REF" if kind == "FEEL" else kind
        line = "%-5s %-46s" % (label, R[0][i][1][:46])
        for r in R:
            line += "%-*s" % (
                w, ("PASS " if r[i][2] else "FAIL ") + r[i][3][:w - 7])
        print(line)
    hard_fail = any(not r[2] for rr in R for r in rr if r[0] == "HARD")
    print("\nREFERENCE BANDS (observation, not target):")
    for k, s in enumerate(S):
        matched, unmatched = [], []
        for r in R[k]:
            if r[0] != "FEEL":
                continue
            (matched if r[2] else unmatched).append(r[1])
        line = (f"  {s['file']}: matched {len(matched)}; "
                f"unmatched {len(unmatched)}")
        if unmatched:
            line += " (" + "; ".join(unmatched) + ")"
        print(line)
    print("Reference bands are provisional observations from the reference "
          "study, not laws or a quality verdict.")
    if a.brief and os.path.exists(a.brief):
        try:
            with open(a.brief, encoding="utf-8") as f:
                b = json.load(f)
        except (OSError, json.JSONDecodeError):
            b = {}
        weak = []
        for t in b.get("style_terms", []):
            if not isinstance(t, dict):
                continue
            names = t.get("terms") or [t.get("term")]
            names = [str(n) for n in names if n]
            status = t.get("status")
            if status == "dropped":
                tail = t.get("replaced_by") or "no replacement"
                weak.append("%s (dropped; replaced by %s)"
                            % (", ".join(names), tail))
            elif status in ("adapted", "scheduled") and not t.get("why"):
                weak.append("%s (%s; no reason)" % (", ".join(names), status))
        if weak:
            print("STYLE words with no recorded delivery: " + "; ".join(weak))
    return 1 if hard_fail else 0


if __name__ == "__main__":
    sys.exit(main())
