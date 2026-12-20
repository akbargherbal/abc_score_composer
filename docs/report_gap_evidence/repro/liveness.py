#!/usr/bin/env python3
"""Liveness detector (prototype v0).

Reads a finished ABC score and answers one question the skill cannot answer
today: does this look sung-to-the-words, or stamped from a grid?

It reports patterns, not one score, and every failing check carries a reason
written for the composer, so the result can go back into the loop.

Thresholds are PROVISIONAL: calibrated on ONE labelled pair (REF alive,
AI dead).  They sit between the two values, so they prove only that the
detector can tell this pair apart, not that it generalises.  More labelled
pairs from the owner are the way to tighten them.
"""
import json, sys, statistics as st
from collections import Counter
from an import parse, notes, merge_ties


def phrases(vb):
    ph, cur = [], []
    for sec, t0, items in vb:
        for it in items:
            d, p = it[1], it[2]
            if p is None:
                if d >= 2 and cur:
                    ph.append(cur); cur = []
            else:
                cur.append((sec, d, p))
        if all(i[2] is None for i in items) and cur:
            ph.append(cur); cur = []
    if cur:
        ph.append(cur)
    return [p for p in ph if len(p) >= 2]


def features(path):
    hdr, data = parse(path)
    vb, ib = notes(hdr, data["Vocal"]), notes(hdr, data["Ins"])
    sung = [b for b in vb if any(i[2] is not None for i in b[2])]
    fp = [tuple(i[1] if i[2] is not None else -i[1] for i in b[2]) for b in sung]
    top3 = sum(v for _, v in Counter(fp).most_common(3)) / len(fp)
    ph = phrases(vb)
    flat = [x for p in ph for x in p]
    ivd = [(b[2] - a[2], a[1]) for a, b in zip(flat, flat[1:])]
    g = [tuple(ivd[i:i + 6]) for i in range(len(ivd) - 6)]
    c = Counter(g)
    rep6 = sum(v for v in c.values() if v > 1) / max(1, len(g))
    peak_mid = sum(
        1 for p in ph
        if 0.2 <= [x[2] for x in p].index(max(x[2] for x in p)) / (len(p) - 1) <= 0.8
    ) / len(ph)
    occ = []
    for sec, t0, items in vb:
        for it in items:
            if it[2] is not None:
                if not occ or occ[-1][0] != sec:
                    occ.append([sec, []])
                occ[-1][1].append(it[2])
    arc = st.median(occ[-1][1]) - st.median(occ[0][1])
    ps = [x[2] for x in flat]
    pc = Counter(p % 12 for p in ps)
    top3pc = sum(v for _, v in pc.most_common(3)) / len(ps)
    ifp = [tuple((i[1] if i[2] is not None else -i[1], i[2]) for i in b[2]) for b in ib]
    act = [f for f in ifp if any(x[1] is not None for x in f)]
    ins_distinct = len(set(act)) / len(act) if act else 1.0
    ins_top = Counter(act).most_common(1)[0][1] / len(act) if act else 0.0
    return {
        "bar_rhythm_distinct": len(set(fp)) / len(fp),
        "bar_rhythm_top3": top3,
        "phrase_starts_long": sum(1 for p in ph if p[0][1] >= 4) / len(ph),
        "phrase_ends_long": sum(1 for p in ph if p[-1][1] >= 4) / len(ph),
        "phrase_peak_mid": peak_mid,
        "repeated_6gram": rep6,
        "register_arc": arc,
        "top3_pitchclass": top3pc,
        "ins_distinct": ins_distinct,
        "ins_top_bar_share": ins_top,
    }


# (key, op, threshold, message to the composer)
CHECKS = [
    ("bar_rhythm_distinct", ">=", 0.30,
     "few bars have their own rhythm: write each bar's durations from its own words instead of reusing one cell"),
    ("bar_rhythm_top3", "<=", 0.30,
     "three rhythm templates cover too many bars: vary the cells across lines"),
    ("phrase_starts_long", "<=", 0.35,
     "most phrases open on a held note: open on the words' own stress, with short notes"),
    ("phrase_ends_long", "<=", 0.35,
     "most phrases close on a held note: close some on a quick turn or a repeated tone"),
    ("phrase_peak_mid", ">=", 0.50,
     "phrases do not arch: let the peak fall inside the phrase and the end settle"),
    ("repeated_6gram", "<=", 0.15,
     "melodic fragments repeat across lines: keep the hook, change the rest per line"),
    ("register_arc", ">=", 2,
     "the song ends no higher than it began: build the register toward the last chorus or verse"),
    ("top3_pitchclass", "<=", 0.64,
     "three pitches carry most of the tune: use more of the scale, especially the upper degrees"),
    ("ins_distinct", ">=", 0.50,
     "the second voice repeats the same bars: write answers that follow the vocal gaps"),
    ("ins_top_bar_share", "<=", 0.15,
     "one second-voice bar dominates: vary the accompaniment cell"),
]


def judge(f):
    rows = []
    for key, op, th, msg in CHECKS:
        v = f[key]
        ok = v >= th if op == ">=" else v <= th
        rows.append({"check": key, "value": round(v, 3), "rule": f"{op} {th}", "ok": ok,
                     "reason": None if ok else msg})
    return rows


if __name__ == "__main__":
    paths = [a for a in sys.argv[1:] if not a.startswith("--")]
    for path in paths:
        rows = judge(features(path))
        bad = [r for r in rows if not r["ok"]]
        print(f"\n== {path}: {len(rows) - len(bad)}/{len(rows)} checks pass")
        for r in rows:
            print(f"  {'ok  ' if r['ok'] else 'FAIL'} {r['check']:<22}{r['value']:<8}{r['rule']}")
        for r in bad:
            print(f"    -> {r['reason']}")
        if "--json" in sys.argv:
            print(json.dumps(rows, ensure_ascii=False, indent=1))
