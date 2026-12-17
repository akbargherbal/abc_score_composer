#!/usr/bin/env python3
"""Draft melody.json (melody/1) for every sung line, shaped by the arrangement.

What it guarantees: one pitch per scanned syllable, every degree inside the
maqam, a register arc (intro low, verses mid, each chorus higher than the
verse before it, the last chorus highest), sadr lines that end open and ajuz
lines that close on the tonic, heavy syllables that hold a pitch, repeated
notes for reciting, and a share of two-note tarab turns on long vowels.

What it does not do: write good music.  It is a sketch to hear the form with.
Read the printed contour table, then overwrite lines in melody.json by hand
wherever a phrase should say something specific.  Pitches use the engine's
degree notation: '1' = tonic in octave 4, '+'/'-' shift an octave.
"""
import argparse, hashlib, json, os

MAQAM = {
    "kurd": ["1", "b2", "b3", "4", "5", "b6", "b7"],
    "bayati": ["1", "b2", "b3", "4", "5", "b6", "b7"],
    "nahawand": ["1", "2", "b3", "4", "5", "b6", "b7"],
    "hijaz": ["1", "b2", "3", "4", "5", "b6", "b7"],
    "rast": ["1", "2", "3", "4", "5", "6", "b7"],
    "ajam": ["1", "2", "3", "4", "5", "6", "7"],
    "saba": ["1", "b2", "b3", "b5", "5", "b6", "b7"],
    "huzam": ["1", "b2", "3", "4", "5", "b6", "7"],
}
OPEN = {"kurd": [1, 2, 4], "bayati": [1, 2, 4], "nahawand": [2, 4], "hijaz": [1, 4],
        "rast": [2, 4], "ajam": [2, 4], "saba": [1, 4], "huzam": [1, 4]}
LO_IDX, HI_IDX = -4, 11          # G3 .. A5 in D; keeps clear of the engine's range edges


def tok(maqam, i):
    sc = MAQAM[maqam]
    o, d = divmod(i, 7)
    return sc[d] + ("+" * o if o > 0 else "-" * (-o))


def rnd(seed):
    h = int(hashlib.sha1(seed.encode()).hexdigest(), 16)
    while True:
        h = (h * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        yield (h >> 33) / (1 << 31)


def nearest(target_set, cur, lo, hi):
    best = None
    for o in range(-1, 3):
        for d in target_set:
            i = d + 7 * o
            if lo <= i <= hi and (best is None or abs(i - cur) < abs(best - cur)):
                best = i
    return best if best is not None else cur


def window(kind, ordinal, total_choruses):
    """(low, high) index window the section lives in: the register arc."""
    if kind == "intro":
        return -3, 4
    if kind == "outro":
        return -3, 4
    if kind == "verse":
        return -2 + min(ordinal - 1, 2), 5 + min(ordinal - 1, 2)
    # chorus: each one lifts; the last one is the peak
    step = ordinal - 1
    hi = min(HI_IDX, 8 + step * 1.5)
    return 2 + step, int(hi)


def line_contour(n, weights, cuts, role, lo, hi, maqam, r, kind):
    span = hi - lo
    # control points: (position 0..1, height 0..1)
    if role == "sadr":
        pts = [(0, 0.25), (0.45, 0.85), (1, 0.55)]
    else:
        pts = [(0, 0.75), (0.30, 1.0), (0.7, 0.45), (1, 0.0)]
    if kind == "chorus":
        pts = [(0, 0.5), (0.35, 1.0), (0.7, 0.8), (1, 0.55 if role == "sadr" else 0.15)]
    jitter = (next(r) - 0.5) * 0.12

    def h(x):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x <= x1:
                t = (x - x0) / (x1 - x0) if x1 > x0 else 0
                return y0 + (y1 - y0) * t
        return pts[-1][1]
    path = [lo + span * max(0, min(1, h(k / max(1, n - 1)) + jitter)) for k in range(n)]
    idx = [int(round(p)) for p in path]
    # heavy syllable right after a cut holds the phrase head: repeat notes, don't wander
    cutset = {c - 1 for c in cuts}
    for k in range(1, n):
        if weights[k] == "L" and weights[k - 1] == "H" and abs(idx[k] - idx[k - 1]) == 1 and next(r) < 0.45:
            idx[k] = idx[k - 1]
        if (k - 1) in cutset and next(r) < 0.5:      # answer figure: leap up a third at the new phrase
            idx[k] = min(hi, idx[k - 1] + 2)
    # step limit so it sings: no leap above a fourth except at the phrase heads
    for k in range(1, n):
        lim = 3 if (k - 1) in cutset else 2
        if abs(idx[k] - idx[k - 1]) > lim:
            idx[k] = idx[k - 1] + lim * (1 if idx[k] > idx[k - 1] else -1)
    # cadence
    if role == "sadr":
        idx[-1] = nearest(OPEN[maqam], idx[-1], lo, hi)
    else:
        idx[-1] = nearest([0], idx[-1], lo, hi)
    idx[-1] = max(LO_IDX, min(HI_IDX, idx[-1]))
    return [max(LO_IDX, min(HI_IDX, i)) for i in idx]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--song-dir", required=True)
    ap.add_argument("--maqam", default=None)
    ap.add_argument("--melisma", type=float, default=0.22, help="share of syllables sung as a 2-note turn")
    ap.add_argument("-o", "--out", default=None)
    a = ap.parse_args()
    sd = a.song_dir
    scan = json.load(open(os.path.join(sd, "lyrics_scan.json"), encoding="utf-8"))
    plan = json.load(open(os.path.join(sd, "form_plan.json"), encoding="utf-8"))
    brief = json.load(open(os.path.join(sd, "brief.json"), encoding="utf-8"))
    maqam = (a.maqam or brief["parameters"].get("maqam") or "kurd").lower()
    kinds = {s["id"]: s["kind"] for s in plan["sections"]}
    order = [s["id"] for s in plan["sections"] if s["kind"] == "chorus"]
    lines, table = {}, []
    sec_lines = {}
    for l in scan["lines"]:
        sec_lines.setdefault(l["section"], []).append(l)
    for sid, ls in sec_lines.items():
        kind = kinds.get(sid, "verse")
        verses = [s["id"] for s in plan["sections"] if s["kind"] == "verse"]
        ordinal = (order.index(sid) + 1) if kind == "chorus" else (verses.index(sid) + 1 if sid in verses else 1)
        lo, hi = window(kind, ordinal, len(order))
        for k, l in enumerate(ls):
            n = len(l["syllables"]); pr = l.get("prosody") or {}
            weights = pr.get("weights") or ""
            if len(weights) != n:
                weights = ("HL" * n)[:n]
            cuts = pr.get("foot_cuts") or [c for c in range(5, n, 5)]
            r = rnd(l["id"] + maqam)
            # same contour seed for every second line of a chorus: the ear gets a returning cell
            if kind == "chorus":
                r = rnd(("chorus-" + l["role"] + str(k % 2)) + maqam)
            idx = line_contour(n, weights, cuts, l["role"], lo, hi, maqam, r, kind)
            want = int(round(a.melisma * n))
            heavy = [j for j in range(n) if weights[j] == "H" and j not in (0,)]
            eligible = heavy or list(range(1, n))
            turns = {n - 1} | set(eligible[:: max(1, len(eligible) // max(1, want))][:max(0, want - 1)])
            pitches = []
            for j, i in enumerate(idx):
                if j in turns:
                    up = min(HI_IDX, i + 1) if i < HI_IDX else i - 1
                    pitches.append([tok(maqam, up), tok(maqam, i)])
                else:
                    pitches.append(tok(maqam, i))
            rhythm = "C" if kind == "chorus" else "A"
            lines[l["id"]] = {"rhythm": rhythm, "pitches": pitches}
            table.append("%-14s %-6s %2d syl  idx %2d..%2d  start %-4s end %-4s" % (
                l["id"], l["role"], n, min(idx), max(idx), tok(maqam, idx[0]), tok(maqam, idx[-1])))
    out = a.out or os.path.join(sd, "melody.json")
    json.dump({"schema": "melody/1", "lines": lines}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(table)); print("[sketch] wrote", out)

if __name__ == "__main__":
    main()
