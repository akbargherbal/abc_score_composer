"""Shared helpers: syllable -> word mapping and fill.json duration reading."""
import json, re, unicodedata
from fractions import Fraction

MARKS = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")


def norm(s):
    s = unicodedata.normalize("NFC", s or "")
    s = MARKS.sub("", s).replace("\u0671", "\u0627")   # alif wasla -> alif
    s = s.replace("\u0623", "\u0627").replace("\u0625", "\u0627").replace("\u0622", "\u0627")
    return re.sub(r"\s+", "", s)


def word_final_flags(text, syllables):
    """True for each syllable that ends a word; None if the map is unsafe."""
    words = [norm(w) for w in text.split() if norm(w)]
    toks = [norm(t) for t in syllables]
    if "".join(words) != "".join(toks):
        return None
    flags, wi, pos = [], 0, 0
    for t in toks:
        pos += len(t)
        end = pos == len(words[wi])
        flags.append(end)
        if end:
            wi += 1
            pos = 0
    return flags if wi == len(words) else None


def to_beats(x):
    x = x.strip()
    return Fraction(x) if "/" in x else Fraction(x).limit_denominator(64)


def parse_syl_ref(ref):
    m = re.match(r"@([\w.]+):(\d+)-(\d+)$", ref or "")
    return (m.group(1), int(m.group(2)), int(m.group(3))) if m else None


def bar_events(voc):
    """-> list of ('n', beats) per sung group, ('r', beats) per rest, in order."""
    if voc is None or voc == "rest":
        return [("r", None)]
    ev, depth, cur = [], 0, ""
    for ch in voc.strip() + " ":
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch.isspace() and depth == 0:
            if cur:
                ev.append(cur)
            cur = ""
        else:
            cur += ch
    out = []
    for t in ev:
        if t.startswith("r:"):
            out.append(("r", to_beats(t[2:])))
        elif t.startswith("("):
            total = sum(to_beats(p.split(":")[1]) for p in t.strip("()").split())
            out.append(("n", total))
        else:
            out.append(("n", to_beats(t.split(":")[1])))
    return out


def line_profiles(fill_path, intake_path):
    """Per line id: list of syllable durations and rests with positions.
    Returns {line_id: {'durs': [Fraction], 'rests_after': {syl_idx: beats}}}."""
    fill = json.load(open(fill_path))["fill"]
    prof = {}
    for sec, rows in fill.items():
        for row in rows:
            if isinstance(row, dict):
                voc, syl = row.get("voc"), row.get("syl")
            else:
                voc = row[0]
                syl = row[3] if len(row) > 3 else None
            ref = parse_syl_ref(syl)
            if not ref:
                continue
            lid, a, b = ref
            p = prof.setdefault(lid, {"durs": [], "rests_after": {}})
            idx = len(p["durs"])
            for kind, d in bar_events(voc):
                if kind == "n":
                    p["durs"].append(d)
                    idx = len(p["durs"])
                else:
                    p["rests_after"][idx - 1] = p["rests_after"].get(idx - 1, 0) + (d or 0)
    return prof
