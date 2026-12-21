#!/usr/bin/env python3
"""wordmel: word-driven rhythm with more freedom.

Same word rules as word (heavy longer than light, word end longer, breaths at
word boundaries), but each bar may pick any figure that keeps the ranking;
several figures are allowed per pattern, chosen least-used first so bars differ.
Optional --melisma splits some long syllables into two notes (musical ornament).
Writes melody_wordmel.json.
"""
import json, re, sys, itertools, random
from fractions import Fraction
from collections import Counter
from wordmap import word_final_flags, parse_syl_ref

UNIT = Fraction(1, 4)
BAR_UNITS = 8


def fmt(units):
    f = Fraction(units) * UNIT
    return f"{f.numerator}/{f.denominator}"


def group_map(sk):
    out = {}
    for sec in sk["sections"]:
        for b in sec["bars"]:
            r = parse_syl_ref(b.get("syl"))
            if r:
                out.setdefault(r[0], []).append((r[1], r[2]))
    return out


def compositions(total, k):
    for cuts in itertools.combinations(range(1, total), k - 1):
        pts = (0,) + cuts + (total,)
        yield tuple(b - a for a, b in zip(pts, pts[1:]))


def penalty(d, weights, finals):
    """How much this figure violates the word ranking (0 = keeps it)."""
    p = 0
    for i in range(len(d)):
        for j in range(len(d)):
            if weights[i] == "H" and weights[j] == "L" and d[i] < d[j]:
                p += d[j] - d[i]
            if finals[i] and not finals[j] and d[i] < d[j]:
                p += d[j] - d[i]
    return p


def candidates(weights, finals):
    k = len(weights)
    out = []   # (durations tuple, rest_pos, rest_units)
    for comp in compositions(BAR_UNITS, k):
        out.append((comp, None, None))
    for pos in range(k):
        if finals[pos]:
            for r in (1, 2, 3):
                for comp in compositions(BAR_UNITS - r, k):
                    out.append((comp, pos, r))
    return out


def build(melisma=False, seed=3):
    sk = json.load(open("blueprint_skeleton.json"))
    ints = json.load(open("intake.json"))
    lines = {l["id"]: l for l in ints["lines"]}
    gm = group_map(sk)
    rng = random.Random(seed)
    used = Counter()
    cells, ml = {}, {}
    degs = ["1", "2", "1", "3", "2", "1", "2", "1", "5-", "3", "2", "1"]
    np = 0
    for li, lid in enumerate(l["id"] for l in ints["lines"]):
        L = lines[lid]
        W = L["prosody"]["weights"]
        flags = word_final_flags(L["text"], L["syllables"])
        bars = []
        for a, b in gm[lid]:
            idx = list(range(a - 1, b))
            w = [W[i] for i in idx]
            fl = [flags[i] for i in idx]
            cand = candidates(w, fl)
            scored = [(penalty(c[0], w, fl), c) for c in cand]
            best = min(s for s, _ in scored)
            pool = [c for s, c in scored if s <= best]
            def render(c):
                comp, rest_at, rest_len = c
                toks = []
                for j in range(len(comp)):
                    toks.append(fmt(comp[j]))
                    if rest_at == j:
                        toks.append("r:" + fmt(rest_len))
                return " ".join(toks)
            # pick the figure whose rendered bar is used least so far
            pool.sort(key=lambda c: (used[render(c)], rng.random()))
            c = pool[0]
            text = render(c)
            used[text] += 1
            bars.append(text)
        cells[lid] = " | ".join(bars)
        n = len(L["syllables"])
        p = [degs[(np + i) % len(degs)] for i in range(n)]
        if melisma:
            rngm = random.Random(5000 + li)
            for i in range(n - 1):
                if p[i] in ("1", "2", "5-") and rngm.random() < 0.35:
                    p[i] = [p[i], "3" if p[i] != "2" else "1"]
        p[-1] = "1"
        ml[lid] = {"rhythm": lid, "pitches": p}
        np += n
    out = "melody_wordmel_melisma.json" if melisma else "melody_wordmel.json"
    json.dump({"schema": "melody/2", "rhythm_cells": cells, "lines": ml},
              open(out, "w"), ensure_ascii=False, indent=1)
    print("wrote", out, "cells", len(cells))


if __name__ == "__main__":
    build(melisma="--melisma" in sys.argv)
