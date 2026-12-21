#!/usr/bin/env python3
"""Word-fit checks (prototype v0): does the rhythm follow the words?

Runs on the artifacts that exist between author_fill.py and compile_abc.py:
  fill.json (durations + @line:a-b syllable refs) and intake.json (text,
  syllables, weights).  Each failing check carries a reason for the composer.

Thresholds are PROVISIONAL guesses grounded in how Arabic verse is sung
(stress and word ends lengthen, breaths fall at word boundaries).  They are
not calibrated on sung data yet.
"""
import json, sys, statistics as st
from wordmap import line_profiles, word_final_flags


def features(fill_path, intake_path):
    intake = json.load(open(intake_path))
    lines = {l["id"]: l for l in intake["lines"]}
    prof = line_profiles(fill_path, intake_path)
    H, Lt, fin, nonfin = [], [], [], []
    inner, inner_ok, lines_with_inner, used = 0, 0, 0, 0
    for lid, p in prof.items():
        L = lines[lid]
        W = L["prosody"]["weights"]
        d = [float(x) for x in p["durs"]]
        if len(d) != len(W):          # melisma or mismatch: skip safely
            continue
        flags = word_final_flags(L["text"], L["syllables"])
        used += 1
        n = len(d)
        for i in range(n - 1):        # the line-final hold is excluded on purpose
            (H if W[i] == "H" else Lt).append(d[i])
            if flags:
                (fin if flags[i] else nonfin).append(d[i])
        had = False
        for i, r in p["rests_after"].items():
            if i >= n - 1 or r <= 0:
                continue
            had = True
            inner += 1
            if flags and flags[i]:
                inner_ok += 1
        lines_with_inner += had
    f = {
        "lines_used": used,
        "weight_ratio": (st.mean(H) / st.mean(Lt)) if H and Lt else 1.0,
        "word_end_ratio": (st.mean(fin) / st.mean(nonfin)) if fin and nonfin else 1.0,
        "lines_with_breath": lines_with_inner / max(1, used),
        "breath_at_word_end": (inner_ok / inner) if inner else 0.0,
    }
    return f


CHECKS = [
    ("weight_ratio", ">=", 1.15,
     "heavy syllables are not longer than light ones: give the stressed syllable of each word more time"),
    ("word_end_ratio", ">=", 1.15,
     "word endings get no more time than word middles: let the last syllable of a word breathe"),
    ("lines_with_breath", ">=", 0.15,
     "no line breathes inside itself: put a short rest at a word boundary (for example at the caesura)"),
    ("breath_at_word_end", ">=", 0.80,
     "rests fall inside words: move each breath to a word boundary"),
]


def judge(f):
    rows = []
    for key, op, th, msg in CHECKS:
        v = f[key]
        ok = v >= th if op == ">=" else v <= th
        rows.append({"check": key, "value": round(v, 3), "rule": f"{op} {th}",
                     "ok": ok, "reason": None if ok else msg})
    return rows


def report(name, fill_path, intake_path):
    rows = judge(features(fill_path, intake_path))
    bad = [r for r in rows if not r["ok"]]
    print(f"\n== {name}: {len(rows) - len(bad)}/{len(rows)} word-fit checks pass")
    for r in rows:
        print(f"  {'ok  ' if r['ok'] else 'FAIL'} {r['check']:<20}{r['value']:<8}{r['rule']}")
    for r in bad:
        print(f"    -> {r['reason']}")
    return rows


if __name__ == "__main__":
    report(sys.argv[1], sys.argv[1], sys.argv[2])
