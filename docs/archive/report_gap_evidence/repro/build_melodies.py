#!/usr/bin/env python3
"""Author two melody/2 files on the real pipeline for the poem:
   grid : named cells picked by the bar's syllable count (blind to words)
   word : duration per syllable from prosody weight + word end, spare -> breath
Pitch sequences are identical in both, so the comparison isolates rhythm.
"""
import json, re, sys
from fractions import Fraction
from wordmap import word_final_flags, parse_syl_ref

UNIT = Fraction(1, 4)     # 1 unit = quarter of a beat
BAR_UNITS = 8             # 2/4 bar = 2 beats = 8 units


def fmt(units):
    f = Fraction(units) * UNIT
    return f"{f.numerator}/{f.denominator}"


def group_map(sk):
    """line id -> list of (start_idx, end_idx) per bar in order."""
    out = {}
    for sec in sk["sections"]:
        for b in sec["bars"]:
            r = parse_syl_ref(b.get("syl"))
            if r:
                out.setdefault(r[0], []).append((r[1], r[2]))
    return out


# ---- grid version: one cell per group pattern, picked by count only ----
GRID = {
    (2, 3, 3, 2): "3/2 1/2 | 3/4 3/4 1/2 | 3/4 3/4 1/2 | 1/2 3/2",
    (2, 3, 2, 2): "3/2 1/2 | 3/4 3/4 1/2 | 1 1 | 1/2 3/2",
    (3, 3, 3, 2): "1 1/2 1/2 | 3/4 3/4 1/2 | 3/4 3/4 1/2 | 1/2 3/2",
    (3, 3, 3, 3): "1 1/2 1/2 | 3/4 3/4 1/2 | 3/4 3/4 1/2 | 1/2 1/2 1",
    (4, 3): "1/2 1/2 1/2 1/2 | 1/2 1/2 1",
    (4, 4): "1/2 1/2 1/2 1/2 | 1/2 1/2 1/2 1/2",
    (3, 2): "1 1/2 1/2 | 1/2 3/2",
    (4, 2): "1/2 1/2 1/2 1/2 | 1/2 3/2",
    (2, 2): "3/2 1/2 | 1/2 3/2",
}


def grid_cell(pat):
    # build a cell ordered by count, with first bar opening long
    return GRID.get(pat)


# ---- word version ----
def word_cell(weights, finals, is_last_line):
    """One cell for the whole line: per bar durations in units, spare -> rest."""
    n = len(weights)
    # base duration per syllable from weight and position
    d = []
    for i in range(n):
        v = 2 if weights[i] == "H" else 1
        if finals[i]:
            v += 1
        if i == n - 1:
            v += 2
        d.append(v)
    return d


def pack_bars(weights, finals, groups, cuts):
    """One duration per syllable from weight and word end, like the prototype
    control (gen_variants.word_bar): trim the longest non-final notes until the
    bar fits 8 units, then spend the spare time as a breath at a word end (or on
    the bar's last note).  No proportional rescaling, which flattens stress."""
    raw = word_cell(weights, finals, False)
    bars = []
    for a, b in groups:
        idx = list(range(a - 1, b))
        w = [raw[i] for i in idx]
        fl = [finals[i] for i in idx]
        while sum(w) > BAR_UNITS:
            cand = [j for j in range(len(w)) if w[j] > 1]
            if not cand:
                break
            j = max(cand, key=lambda j: (not fl[j], w[j]))
            w[j] -= 1
        spare = BAR_UNITS - sum(w)
        rest_at = None
        if spare >= 2:
            cand = [j for j in range(len(w)) if fl[j] and j != len(w) - 1]
            if cand:
                rest_at = cand[-1]
                w[-1] += 0
                spare -= 2
        if spare > 0:
            w[-1] += spare
        toks = []
        for j in range(len(w)):
            toks.append(fmt(w[j]))
            if rest_at == j:
                toks.append("r:" + fmt(2))
        bars.append(" ".join(toks))
    return bars


def main():
    sk = json.load(open("blueprint_skeleton.json"))
    ints = json.load(open("intake.json"))
    lines = {l["id"]: l for l in ints["lines"]}
    gm = group_map(sk)
    order = [l["id"] for l in ints["lines"]]

    grid_cells, word_cells = {}, {}
    grid_lines, word_lines = {}, {}
    # identical pitch sequence: simple walk around degrees 1,2,3
    degs = ["1", "2", "1", "3", "2", "1", "2", "1", "5-", "3", "2", "1"]
    np = 0
    for lid in order:
        L = lines[lid]
        pat = tuple(b - a + 1 for a, b in gm[lid])
        cell = grid_cell(pat)
        if not cell:
            raise SystemExit(f"no grid cell for {lid} {pat}")
        grid_cells[pat] = cell
        grid_lines[lid] = {"rhythm": f"pat_{'-'.join(map(str,pat))}", "pitches": []}
        W = L["prosody"]["weights"]
        if len(W) != len(L["syllables"]):
            raise SystemExit(f"{lid} weights {len(W)} != syllables {len(L['syllables'])}")
        flags = word_final_flags(L["text"], L["syllables"])
        if flags is None:
            raise SystemExit(f"word map failed for {lid}")
        bars = pack_bars(W, flags, gm[lid], None)
        word_cells[lid] = " | ".join(bars)
        word_lines[lid] = {"rhythm": lid, "pitches": []}
        n = len(L["syllables"])
        grid_lines[lid]["pitches"] = [degs[(np + i) % len(degs)] for i in range(n)]
        grid_lines[lid]["pitches"][-1] = "1"   # cadence on the tonic
        word_lines[lid]["pitches"] = grid_lines[lid]["pitches"]
        np += n

    # cell names by pattern
    def rename(cells, lines_):
        out_cells, out_lines = {}, {}
        for pat, cell in cells.items():
            out_cells[f"pat_{'-'.join(map(str,pat))}"] = cell
        for lid, v in lines_.items():
            out_lines[lid] = v
        return out_cells, out_lines

    gc, gl = {}, {}
    for lid in order:
        L = lines[lid]
        pat = tuple(b - a + 1 for a, b in gm[lid])
        name = f"pat_{'-'.join(map(str,pat))}"
        gc[name] = grid_cells[pat]
        gl[lid] = grid_lines[lid]

    json.dump({"schema": "melody/2", "rhythm_cells": gc, "lines": gl},
              open("melody_grid.json", "w"), ensure_ascii=False, indent=1)
    json.dump({"schema": "melody/2", "rhythm_cells": word_cells, "lines": word_lines},
              open("melody_word.json", "w"), ensure_ascii=False, indent=1)
    print("grid cells", len(gc), "word cells", len(word_cells), "lines", len(order))


if __name__ == "__main__":
    main()


# ---- varied word version: keep the word rules, allow several figures ----
import itertools, random


def _compositions(total, k):
    for cuts in itertools.combinations(range(1, total), k - 1):
        pts = (0,) + cuts + (total,)
        yield tuple(b - a for a, b in zip(pts, pts[1:]))


def _respects(d, weights, finals):
    for i in range(len(d)):
        for j in range(len(d)):
            if weights[i] == "H" and weights[j] == "L" and d[i] < d[j]:
                return False
            if finals[i] and not finals[j] and d[i] < d[j]:
                return False
    return True


def pack_bars_var(weights, finals, groups, seed):
    rng = random.Random(seed)
    bars = []
    for a, b in groups:
        idx = list(range(a - 1, b))
        w = [weights[i] for i in idx]
        fl = [finals[i] for i in idx]
        k = len(idx)
        cand = []
        # no rest: sing 8 units
        for comp in _compositions(8, k):
            if _respects(comp, w, fl):
                cand.append((comp, None, None))
        # rest of 2 units at a word boundary (non-last) when a word end exists
        for pos in range(k - 1):
            if fl[pos]:
                for comp in _compositions(6, k):
                    if _respects(comp, w, fl):
                        cand.append((comp, pos, 2))
        if not cand:
            base = [8 // k] * k
            base[-1] += 8 - sum(base)
            cand = [(tuple(base), None, None)]
        comp, rest_at, rest_len = rng.choice(cand)
        toks = []
        for j in range(k):
            toks.append(fmt(comp[j]))
            if rest_at == j:
                toks.append("r:" + fmt(rest_len))
        bars.append(" ".join(toks))
    return bars


def build_wordvar():
    sk = json.load(open("blueprint_skeleton.json"))
    ints = json.load(open("intake.json"))
    lines = {l["id"]: l for l in ints["lines"]}
    gm = group_map(sk)
    cells, ml = {}, {}
    degs = ["1", "2", "1", "3", "2", "1", "2", "1", "5-", "3", "2", "1"]
    np = 0
    for li, lid in enumerate(l["id"] for l in ints["lines"]):
        L = lines[lid]
        W = L["prosody"]["weights"]
        flags = word_final_flags(L["text"], L["syllables"])
        bars = pack_bars_var(W, flags, gm[lid], 1000 + li)
        cells[lid] = " | ".join(bars)
        n = len(L["syllables"])
        p = [degs[(np + i) % len(degs)] for i in range(n)]
        p[-1] = "1"
        ml[lid] = {"rhythm": lid, "pitches": p}
        np += n
    json.dump({"schema": "melody/2", "rhythm_cells": cells, "lines": ml},
              open("melody_wordvar.json", "w"), ensure_ascii=False, indent=1)
    print("wordvar cells", len(cells))


if __name__ == "__main__" and "--wordvar" in sys.argv:
    build_wordvar()
