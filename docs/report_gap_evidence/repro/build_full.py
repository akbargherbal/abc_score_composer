#!/usr/bin/env python3
"""full: wordmel rhythm + composed pitch arcs/register + varied ins cells.

Tests whether every proposed check can pass at once on this poem:
 - word_fit (rhythm from word weights and word ends, breaths at word ends)
 - bar variety (least-used figures, rests at word boundaries)
 - phrase arch (peak inside the phrase), register arc (outro above intro)
 - scale use (top-3 pitch classes under the cap), hook not over-repeated
 - second voice varied (distinct bars, no dominant bar)
"""
import json, itertools, random
from fractions import Fraction
from collections import Counter
from wordmap import word_final_flags, parse_syl_ref
from build_melodies_mel import candidates, penalty, group_map, UNIT, BAR_UNITS, fmt


def build_rhythm():
    sk = json.load(open("blueprint_skeleton.json"))
    ints = json.load(open("intake.json"))
    lines = {l["id"]: l for l in ints["lines"]}
    gm = group_map(sk)
    rng = random.Random(3)
    used = Counter()
    rhythm = {}
    order = [l["id"] for l in ints["lines"]]
    for lid in order:
        L = lines[lid]
        W = L["prosody"]["weights"]
        flags = word_final_flags(L["text"], L["syllables"])
        per_syl = []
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

            pool.sort(key=lambda c: (used[render(c)], rng.random()))
            c = pool[0]
            text = render(c)
            used[text] += 1
            bars.append(text)
            comp, rest_at, rest_len = c
            for j in range(len(comp)):
                per_syl.append([comp[j], rest_len if rest_at == j else None])
        rhythm[lid] = {"bars": bars, "per_syl": per_syl, "section": L["section"]}
    return sk, ints, lines, rhythm, order


# ---- pitch plan ----
SECT = {
    # section: (start base, peak span, end offset)
    "intro":   (1, 2),
    "verse_1": (1, 2),
    "chorus":  (2, 3),
    "verse_2": (2, 3),
    "verse_3": (3, 3),
    "chorus_2": (3, 4),
    "verse_4": (3, 3),
    "outro":   (4, 3),
}


def arch(n, s, p, e):
    """n notes, start s, peak p, end e; peak strictly in the middle."""
    if n == 1:
        return [s]
    if n == 2:
        return [s, p]
    peak_i = (n - 1) // 2
    up = max(1, peak_i)
    down = max(1, n - 1 - peak_i)
    out = []
    for i in range(n):
        if i <= peak_i:
            v = s + round((p - s) * i / up)
        else:
            v = p - round((p - e) * (i - peak_i) / down)
        out.append(max(1, min(7, int(v))))
    return out


def build_full():
    sk, ints, lines, rhythm, order = build_rhythm()
    # global syllable stream in skeleton order is the order of lines and bars
    flat = []          # (lid, syl_idx)
    seg = []
    phrases = []
    for lid in order:
        for i in range(len(rhythm[lid]["per_syl"])):
            flat.append((lid, i))
            seg.append((lid, i))
            rest = rhythm[lid]["per_syl"][i][1]
            if rest is not None and rest >= 2:
                phrases.append(seg)
                seg = []
    if seg:
        phrases.append(seg)

    pitch_of = {}
    for pi, phr in enumerate(phrases):
        n = len(phr)
        sec = rhythm[phr[0][0]]["section"]
        base, span = SECT.get(sec, (2, 3))
        s = max(1, min(6, base + ((pi * 3) % 2)))
        p = min(7, s + span)
        e = max(1, s - (pi % 2))
        notes = arch(n, s, p, e)
        # line-final syllables cadence on 1
        for k, (lid, si) in enumerate(phr):
            pitch_of[(lid, si)] = str(notes[k])
    for lid in order:
        n = len(rhythm[lid]["per_syl"])
        pitch_of[(lid, n - 1)] = "1"

    cells, ml = {}, {}
    for lid in order:
        n = len(rhythm[lid]["per_syl"])
        cells[lid] = " | ".join(rhythm[lid]["bars"])
        ml[lid] = {"rhythm": lid, "pitches": [pitch_of[(lid, i)] for i in range(n)]}
    json.dump({"schema": "melody/2", "rhythm_cells": cells, "lines": ml},
              open("melody_full.json", "w"), ensure_ascii=False, indent=1)
    print("wrote melody_full.json lines", len(ml), "phrases", len(phrases))


# ---- second voice: eight 8-bar cells, one per section, all distinct ----
def build_ins():
    degs = ["1", "2", "3", "4", "5", "6", "7"]
    rng = random.Random(1234)
    seen = set()
    cells = {}
    for ci, name in enumerate(["ca", "cb", "cc", "cd", "ce", "cf", "cg", "ch"]):
        bars = []
        for bi in range(8):
            while True:
                k = rng.choice([2, 3, 3, 4, 4, 5])
            # random positive composition of 8 units into k parts
                cuts = sorted(rng.sample(range(1, 8), k - 1))
                pts = (0,) + tuple(cuts) + (8,)
                comp = [b - a for a, b in zip(pts, pts[1:])]
                start = rng.randint(1, 7)
                p = [str(((start - 1 + i * rng.choice([1, 1, 2])) % 7) + 1)
                     for i in range(k)]
                bar = " ".join(f"{d}:{fmt(u)}" for d, u in zip(p, comp))
                if bar not in seen:
                    seen.add(bar)
                    bars.append(bar)
                    break
        cells[name] = bars
    spec = {
        "schema": "ins/2",
        "cells": cells,
        "sections": {
            "intro": [{"cell": "ca", "on": "all", "density": 2}],
            "verse_1": [{"cell": "cb", "on": "line_ends", "density": 1}],
            "chorus": [{"cell": "cc", "on": "all", "density": 2}],
            "verse_2": [{"cell": "cd", "on": "line_ends", "density": 1}],
            "verse_3": [{"cell": "ce", "on": "line_ends", "density": 1}],
            "chorus_2": [{"cell": "cf", "on": "all", "density": 2}],
            "verse_4": [{"cell": "cg", "on": "line_ends", "density": 1}],
            "outro": [{"cell": "ch", "on": "all", "density": 2, "rest_bars": [8]}],
        },
    }
    json.dump(spec, open("ins_full.json", "w"), ensure_ascii=False, indent=1)
    print("wrote ins_full.json cells", len(cells), "distinct bars", len(seen))


if __name__ == "__main__":
    build_full()
    build_ins()
