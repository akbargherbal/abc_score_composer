#!/usr/bin/env python3
"""Write the second voice (electric oud / guitar) into fill.json.

The engine leaves every instrument bar as a rest, which is how a song ends up
as a voice with nothing around it.  This script gives each bar a job:

  lead-in / tail   a short oud taqsim that states the maqam and lands on the
                   dominant (lead-in) or the tonic (tail)
  interlude        the instrumental showpiece: gallop riff, 16th-note runs up
                   and down the maqam, a sequence, then a cadence
  sung bars        sparse by design: an ANSWER figure in the last bar of each
                   line (call and response), plus rhythm-guitar gallop bars that
                   thicken from verse 1 to the last chorus

All notes are scale indices turned into the engine's degree notation, so the
parts stay inside the maqam.  Every bar sums to the bar length exactly.
Run after author_fill.py and before compile_abc.py.  Idempotent.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from sketch_melody import tok, MAQAM


def fmt(beats):
    s = ("%g" % beats)
    return s[1:] if s.startswith("0.") else s


def bar(m, notes):
    total = sum(b for _, b in notes)
    assert abs(total - 4) < 1e-9, notes
    return " ".join("%s:%s" % (tok(m, i), fmt(b)) for i, b in notes)


# ---- bar patterns: each returns [(scale_index, beats)] summing to 4 ----------
def gallop(b, accent=1):
    g = [(b, .5), (b, .25), (b, .25)]
    return g * 3 + [(b + accent, .5), (b, .25), (b, .25)]

def run_updown(b):
    return [(b + k, .25) for k in range(8)] + [(b + 7 - k, .25) for k in range(8)]

def run_long(b):
    return [(b + k, .25) for k in range(16)]

def answer(b):
    return [(b + 2, .5), (b + 3, .5), (b + 2, .5), (b + 1, .5), (b, 1), (b + 1, .5), (b, .5)]

def seq_up(b):
    return [(b, .25), (b + 1, .25), (b + 2, .25), (b + 1, .25), (b + 1, .25), (b + 2, .25), (b + 3, .25), (b + 2, .25),
            (b + 2, .25), (b + 3, .25), (b + 4, .25), (b + 3, .25), (b + 3, .5), (b + 4, .5)]

def held(b, hi=0):
    return [(b + hi, 3), (b + hi + 1, .5), (b + hi, .5)]

def cadence(b):
    return [(b + 1, .5), (b, .5), (b - 1, .5), (b, .5), (b, 2)]

def turn_hold(b):
    return [(b, 1.5), (b + 1, .5), (b, .5), (b - 1, .5), (b, 1)]

def climb(b):
    return [(b, 1), (b + 1, .5), (b + 2, .5), (b + 3, 1), (b + 2, .5), (b + 3, .5)]

def top_hold(b):
    return [(b + 4, 2.5), (b + 5, .5), (b + 4, .5), (b + 3, .5)]


def taqsim(n, m, tail=False):
    """n bars of unmetered-feeling oud: state, climb, run, settle."""
    seq = [turn_hold(0), climb(0), answer(1), run_updown(0), seq_up(1), run_long(-1), answer(2)]
    out = []
    for k in range(n - 1):
        out.append(seq[k % len(seq)] if n > 4 else [turn_hold(0), climb(0), answer(1), seq_up(0)][k % 4])
    out.append(cadence(0) if tail else [(4, 1), (3, .5), (2, .5), (4, 2)])   # lead-in lands on the dominant
    return [bar(m, x) for x in out]


def interlude(n, m, ordinal):
    heavy = [gallop(-7), gallop(-7, 1), run_updown(0), run_updown(1), seq_up(1), seq_up(2), run_long(2), cadence(-7 + 7)]
    swell = [gallop(-7), gallop(-7, 1), gallop(-7), gallop(-6, 1), run_long(0), run_updown(3), run_long(4), top_hold(3)]
    base = heavy if ordinal == 1 else swell
    return [bar(m, base[k % len(base)]) for k in range(n)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--song-dir", required=True)
    a = ap.parse_args()
    sd = a.song_dir
    sk = json.load(open(os.path.join(sd, "blueprint_skeleton.json"), encoding="utf-8"))
    fp = os.path.join(sd, "fill.json")
    fill = json.load(open(fp, encoding="utf-8"))
    brief = json.load(open(os.path.join(sd, "brief.json"), encoding="utf-8"))
    m = (brief["parameters"].get("maqam") or "kurd").lower()
    if m not in MAQAM:
        sys.exit("[ins] unknown maqam %s" % m)
    meter = str(brief["parameters"].get("meter") or "4/4")
    if meter != "4/4":
        sys.exit("[ins] bar patterns are written for 4/4; adapt the patterns for %s" % meter)
    chor = [s["id"] for s in sk["sections"] if s["kind"] == "chorus"]
    verses = [s["id"] for s in sk["sections"] if s["kind"] == "verse"]
    inters = [s["id"] for s in sk["sections"] if s["kind"] == "interlude"]
    stats = {}
    for sec in sk["sections"]:
        sid, kind, bars = sec["id"], sec["kind"], sec["bars"]
        rows = fill["fill"].get(sid)
        if rows is None:
            continue
        syl = [(b.get("syl") or "") for b in bars]
        n = len(syl)
        first = next((i for i, s in enumerate(syl) if s), n)
        last = max((i for i, s in enumerate(syl) if s), default=-1)
        ins = ["rest"] * n
        # instrumental blocks
        if kind == "interlude" or (first == n):
            if kind == "interlude":
                ins = interlude(n, m, inters.index(sid) + 1)
            elif kind == "outro":
                # End on a full-bar rest so the compiler does not append an
                # extra rest bar after the planned form.
                if n >= 2:
                    ins = taqsim(n - 1, m, tail=True) + ["rest"]
                else:
                    ins = ["rest"]
            else:
                ins = taqsim(n, m, tail=False)
        else:
            if first > 0:
                ins[:first] = taqsim(first, m)
            if last < n - 1:
                ins[last + 1:] = taqsim(n - last - 1, m, tail=True)
            # sung bars: answers at the end of each line, thicker as the song builds
            if kind in ("chorus",):
                level = 3 + (1 if sid == chor[-1] else 0)
            elif kind == "verse":
                level = 1 + (1 if verses.index(sid) >= 1 else 0)
            else:
                level = 0
            line_of = [re.match(r"@([\w.]+):", s).group(1) if re.match(r"@([\w.]+):", s) else None for s in syl]
            for ln in dict.fromkeys(x for x in line_of if x):
                idx = [i for i, x in enumerate(line_of) if x == ln]
                lastbar = idx[-1]
                lift = 0 if kind in ("intro", "verse") else 2
                ins[lastbar] = bar(m, run_long(lift) if (level == 4 and ln == line_of[last]) else answer(-3 + lift))
                if level >= 2 and len(idx) >= 3:
                    # verse 2 and chorus 1-2: one gallop bar per line; the last chorus is the wall of sound
                    for i in (idx[1:-1] if level >= 4 else idx[1:2]):
                        ins[i] = bar(m, gallop(-7, 1 if (i - idx[0]) % 2 else 0))
        for i, row in enumerate(rows):
            row[1] = ins[i]
        stats[sid] = sum(1 for x in ins if x != "rest")
    json.dump(fill, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tot = sum(len(r) for r in fill["fill"].values())
    print("[ins] wrote instrument bars:", ", ".join("%s %d/%d" % (k, v, len(fill["fill"][k])) for k, v in stats.items()))

if __name__ == "__main__":
    main()
