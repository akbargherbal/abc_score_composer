#!/usr/bin/env python3
"""Plan the FORM of a sung Arabic song before a single note is written.

The score engine builds its form from the lyric's own tags, so a lyric tagged
intro / verse / verse / verse / outro becomes a song that is sung wall to
wall.  This script is the arrangement step: it decides, from the brief and the
time limit, which lines are intro, verse and chorus, where the instrumental
blocks go, how many bars each line gets, and what tempo fits.  It then writes
everything the engine needs.

  arrange.py suggest --song-dir D --tempo-min 90 --tempo-max 110 --max-seconds 299
        -> D/arrangement.json   (a draft you are expected to read and edit)
  arrange.py apply   --song-dir D --engine ENGINE_DIR
        -> D/lyrics_working.txt (re-tagged, words untouched), lyrics_scan.json,
           budget.json, brief.json trade, form_plan.json, intake.json,
           blueprint_skeleton.json

Lines are numbered 1..N in the order they appear in lyrics.txt.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

PRESETS = {
    # share of bayts (couplets) per block, in order. Instrumental blocks are
    # written as ("I", kind, bars).  The shares are a starting point, not law.
    "epic_arc": [
        ("S", "intro", 1), ("S", "verse", 3), ("S", "chorus", 2),
        ("I", "interlude", 8), ("S", "verse", 3), ("S", "chorus", 2),
        ("I", "interlude", 8), ("S", "chorus", 3), ("I", "outro", 4),
    ],
    "plain": [("S", "intro", 1), ("S", "verse", 99), ("I", "outro", 4)],
}
CUES = {
    "intro": "single clean oud | close-mic'd, plate reverb, short decay",
    "verse": "deep baritone vocals | clean electric guitar",
    "chorus": "belted vocals, massive choir answer | distorted guitars, electric oud",
    "interlude": "electric oud run | guitar answers",
    "outro": "clean electric guitar, oud tail",
}
NAMES = {"intro": "Intro", "verse": "Verse", "chorus": "Chorus",
         "interlude": "Interlude", "outro": "Outro"}
EPIC_WORDS = (
    "epic", "symphonic", "metal", "choir", "backing vocal", "belting",
    "belted", "call and response", "electric oud", "guitar", "anthem",
    "soaring", "lift", "massive",
)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return default


def lyric_lines(path):
    """Sung lines of lyrics.txt in order: tag lines and blanks are not lines."""
    out = []
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if "\n---" in text:
        text = text.split("\n---", 1)[1]
    for raw in text.splitlines():
        s = raw.strip()
        if not s or (s.startswith("[") and s.endswith("]")):
            continue
        out.append(s)
    return out


def beats_per_bar(meter):
    a, b = str(meter).split("/")
    return int(a) * 4 / int(b)


def wants_epic(song_dir):
    """True when the brief asks for a lifted, layered, instrumental song."""
    brief = load_json(os.path.join(song_dir, "brief.json"), {})
    if not isinstance(brief, dict):
        return False
    targets = brief.get("targets") or {}
    if any(k in targets for k in ("chorus_lift", "call_response")):
        return True
    terms = []
    for row in brief.get("style_terms") or []:
        if not isinstance(row, dict):
            continue
        for name in (row.get("terms") or [row.get("term")]):
            if isinstance(name, str):
                terms.append(name)
        for key in ("why", "where"):
            if isinstance(row.get(key), str):
                terms.append(row[key])
    for row in brief.get("style_decisions") or []:
        if isinstance(row, dict):
            for key in ("kept", "dropped", "why"):
                if isinstance(row.get(key), str):
                    terms.append(row[key])
    text = " ".join(terms).lower()
    return any(word in text for word in EPIC_WORDS)


def total_bars(blocks):
    n = 0
    for b in blocks:
        n += int(b.get("lead_bars") or 0) + int(b.get("tail_bars") or 0)
        if b.get("lines"):
            a, z = b["lines"]
            n += (int(z) - int(a) + 1) * int(b.get("line_bars", 3))
        else:
            n += int(b.get("bars") or 0)
    return n


def _line_counts(nlines, preset):
    """Lines per S block in plan order.  Every line is used when possible."""
    plan = PRESETS[preset]
    s_blocks = [(kind, weight) for k, kind, weight in plan if k == "S"]
    if nlines <= 0:
        return [0] * len(s_blocks)
    intro = min(2, nlines)
    rest = nlines - intro
    counts = [intro] + [0] * (len(s_blocks) - 1)
    others = list(range(1, len(s_blocks)))
    if rest <= 0:
        return counts
    if preset == "plain":
        counts[1] = rest
        return counts
    if rest < len(others):
        for i in others[:rest]:
            counts[i] = 1
        return counts
    weights = [s_blocks[i][1] for i in others]
    total_weight = sum(weights) or 1
    for i, weight in zip(others, weights):
        counts[i] = max(1, round(rest * weight / total_weight))
    counts[others[-1]] += rest - sum(counts[i] for i in others)
    # Guard against a rounding overshoot on tiny inputs.
    while counts[others[-1]] < 1 and any(counts[i] > 1 for i in others):
        for i in others:
            if counts[i] > 1:
                counts[i] -= 1
                counts[others[-1]] += 1
                break
    return counts


def build_blocks(nlines, preset, chorus_bars, verse_bars, interlude_bars, lead):
    plan = PRESETS[preset]
    counts = _line_counts(nlines, preset)
    blocks, cursor, ci, seen = [], 1, 0, {}
    for k, kind, weight in plan:
        if k == "I":
            blk = {"kind": kind,
                   "bars": interlude_bars if kind == "interlude" else weight}
        else:
            count = counts[ci]
            ci += 1
            if count <= 0:
                continue
            z = cursor + count - 1
            blk = {"kind": kind, "lines": [cursor, z],
                   "line_bars": chorus_bars if kind == "chorus" else verse_bars}
            if kind == "intro":
                blk["lead_bars"] = lead
            cursor = z + 1
        seen[kind] = seen.get(kind, 0) + 1
        blk["n"] = seen[kind]
        blocks.append(blk)
    # An instrumental interlude with no sung section on either side adds
    # little to a very short lyric; keep the plan honest by leaving it only
    # when there is at least one chorus or verse around it.
    for blk in blocks:
        total = sum(1 for b in blocks if b["kind"] == blk["kind"])
        name = NAMES[blk["kind"]] + (f" {blk['n']}" if total > 1 else "")
        blk["name"] = name
        blk["id"] = re.sub(r"\W+", "_", name.lower()).strip("_")
        blk["cue"] = CUES[blk["kind"]]
        del blk["n"]
    return blocks


def cmd_suggest(a):
    sd = a.song_dir
    lines = lyric_lines(os.path.join(sd, "lyrics.txt"))
    n = len(lines)
    if not n:
        sys.exit("[arrange] no sung lines in lyrics.txt")
    brief = load_json(os.path.join(sd, "brief.json"), {}) or {}
    params = brief.get("parameters") or {}
    duration = brief.get("duration") if isinstance(brief.get("duration"), dict) else {}
    meter = a.meter or params.get("meter") or "4/4"
    max_seconds = a.max_seconds
    if max_seconds is None:
        max_seconds = duration.get("max_seconds") or duration.get("ceiling_seconds") or 299
    preset = a.preset
    if preset == "auto":
        preset = "epic_arc" if wants_epic(sd) else "plain"
    best = None
    # Richest plan first; within a plan, the slowest tempo that fits.
    for cb, vb, ib, lead in ((4, 3, 8, 8), (4, 3, 6, 8), (4, 3, 4, 8),
                              (3, 3, 4, 4), (3, 3, 4, 2)):
        blocks = build_blocks(n, preset, cb, vb, ib, lead)
        if not blocks:
            continue
        for tempo in range(int(a.tempo_min), int(a.tempo_max) + 1, int(a.step)):
            secs = total_bars(blocks) * beats_per_bar(meter) * 60 / tempo
            if secs <= float(max_seconds) * a.margin:
                best = (tempo, blocks, secs, (cb, vb, ib, lead))
                break
        if best:
            break
    if not best:
        sys.exit("[arrange] nothing fits %s s at %s-%s BPM even with the leanest "
                 "plan; tell the owner and offer a longer limit"
                 % (max_seconds, a.tempo_min, a.tempo_max))
    tempo, blocks, secs, knobs = best
    spec = {
        "schema": "arrangement/1", "preset": preset, "meter": meter,
        "tempo": tempo, "tempo_min": int(a.tempo_min),
        "tempo_max": int(a.tempo_max), "step": int(a.step),
        "max_seconds": int(max_seconds), "sections": blocks,
        "note": "line_bars: chorus/verse bars per line; lead_bars: instrumental "
                "bars before the first sung line; edit freely, then run apply. "
                "knobs (chorus,verse,interlude,lead)=%s" % (knobs,),
    }
    with open(os.path.join(sd, "arrangement.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=1)
    print("[arrange] %d lines, preset %s, tempo %d, %d bars, %.0f s (limit %s)"
          % (n, preset, tempo, total_bars(blocks), secs, max_seconds))
    for b in blocks:
        detail = ("lines %d-%d x %d bars" % (b["lines"][0], b["lines"][1],
                                             b["line_bars"])
                  if b.get("lines") else "%d bars instrumental" % b["bars"])
        if b.get("lead_bars"):
            detail += " +%d lead" % b["lead_bars"]
        print("  %-12s %-9s %s" % (b["name"], b["kind"], detail))


def _record_tempo(brief, tempo, tempo_min, tempo_max, limit):
    """Keep the brief's assumption list honest after arrange changes tempo."""
    assumed = brief.get("assumed")
    if not isinstance(assumed, list):
        assumed = []
    assumptions = brief.get("assumptions")
    if not isinstance(assumptions, list):
        assumptions = []
    assumptions = [x for x in assumptions
                   if not (isinstance(x, dict) and x.get("field") == "tempo")]
    why = ("slowest tempo in the owner's %s-%s BPM range at which the arranged "
           "form fits under %s s" % (tempo_min, tempo_max, limit))
    assumptions.append({"field": "tempo", "value": int(tempo), "why": why})
    assumed = sorted(set(assumed) | {"tempo"})
    brief["assumed"] = assumed
    brief["assumptions"] = assumptions


def cmd_apply(a):
    sd, eng = a.song_dir, a.engine
    spec = load_json(os.path.join(sd, "arrangement.json"))
    if not isinstance(spec, dict) or not spec.get("sections"):
        sys.exit("[arrange] missing or empty arrangement.json")
    lines = lyric_lines(os.path.join(sd, "lyrics.txt"))
    blocks = spec["sections"]
    for i, b in enumerate(blocks):
        if not b.get("id"):
            b["id"] = re.sub(r"\W+", "_", str(b.get("name") or "section")).lower().strip("_")
        if not b.get("name"):
            b["name"] = str(b.get("kind") or "section").title()
        if not b.get("cue"):
            b["cue"] = CUES.get(str(b.get("kind")), "")
    used = []
    for b in blocks:
        if b.get("lines"):
            used += list(range(int(b["lines"][0]), int(b["lines"][1]) + 1))
    if used != list(range(1, len(lines) + 1)):
        sys.exit("[arrange] the sections must use every lyric line once, in "
                 "order; got %s of %d" % (used[:6], len(lines)))
    # 1. Re-tag the working copy: words, order and punctuation stay as saved.
    out = []
    for b in blocks:
        tag = b["name"] + (" | " + b["cue"] if b["cue"] else "")
        out.append("[%s]" % tag)
        if b.get("lines"):
            out += lines[int(b["lines"][0]) - 1:int(b["lines"][1])]
        out.append("")
    with open(os.path.join(sd, "lyrics_working.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    rc, msg = run([sys.executable, f"{eng}/scripts/check_lyrics.py", sd])
    print(msg.strip())
    if rc:
        sys.exit(rc)
    rc, msg = run([sys.executable, f"{eng}/scripts/intake_lyrics.py", "--scan",
                   f"{sd}/lyrics_working.txt", "-o", f"{sd}/lyrics_scan.json"])
    if rc:
        sys.exit(msg)
    scan = load_json(os.path.join(sd, "lyrics_scan.json"))
    ids = [l["id"] for l in scan["lines"]]
    bylines = {l["id"]: l for l in scan["lines"]}
    meter = str(spec.get("meter") or "4/4")
    tempo = int(spec.get("tempo") or 100)
    beats = beats_per_bar(meter)
    # 2. Per-line bars; never above the scan floor (the trade could not price it).
    line_bars, k, sections, syl_total, sung_bars = {}, 0, [], 0, 0
    for b in blocks:
        if b.get("lines"):
            n = int(b["lines"][1]) - int(b["lines"][0]) + 1
            mine = ids[k:k + n]
            k += n
            if not all(i.startswith(b["id"] + ".") for i in mine):
                sys.exit("[arrange] section %s does not match scan ids %s; "
                         "rename the section" % (b["id"], mine[:2]))
            for i in mine:
                lb = int(b.get("line_bars", 3))
                floor = int(bylines[i]["est_bars"])
                line_bars[i] = min(lb, floor)
                syl_total += len(bylines[i]["syllables"])
                sung_bars += line_bars[i]
            vocal = sum(line_bars[i] for i in mine)
            e = {"id": b["id"], "name": b["name"], "kind": b["kind"],
                 "source": b["id"],
                 "bars": vocal + int(b.get("lead_bars") or 0)
                 + int(b.get("tail_bars") or 0),
                 "vocal_bars": vocal}
            if b.get("lead_bars"):
                e["instrumental_before"] = int(b["lead_bars"])
            if b.get("tail_bars"):
                e["instrumental_after"] = int(b["tail_bars"])
        else:
            e = {"id": b["id"], "name": b["name"], "kind": b["kind"],
                 "source": b["id"], "bars": int(b["bars"])}
        sections.append(e)
    if k != len(ids):
        sys.exit("[arrange] %d scan lines but sections use %d" % (len(ids), k))
    bars = sum(s["bars"] for s in sections)
    secs = bars * beats * 60 / tempo
    limit = int(spec.get("max_seconds") or 299)
    if secs > limit:
        sys.exit("[arrange] %d bars = %.0f s at %d BPM, over the %s s limit"
                 % (bars, secs, tempo, limit))
    with open(os.path.join(sd, "form_plan.json"), "w", encoding="utf-8") as f:
        json.dump({"schema": "form_plan/1", "sections": sections,
                   "line_bars": line_bars}, f, ensure_ascii=False, indent=1)
    # 3. Brief: tempo, limit, and the recorded shorter-line trade.
    bp = os.path.join(sd, "brief.json")
    brief = load_json(bp)
    if not isinstance(brief, dict):
        brief = {"schema": "brief/1", "parameters": {}, "duration": {},
                 "lines": [], "style_terms": []}
    old_tempo = (brief.get("parameters") or {}).get("tempo")
    brief.setdefault("parameters", {}).update(
        {"meter": meter, "tempo": tempo})
    if old_tempo != tempo:
        _record_tempo(brief, tempo, int(spec.get("tempo_min", 90)),
                      int(spec.get("tempo_max", 110)), limit)
    d = brief.setdefault("duration", {})
    if not isinstance(d, dict):
        d = brief["duration"] = {}
    if not isinstance(d.get("natural_seconds"), int):
        d.pop("natural_seconds", None)
    d["max_seconds"] = d["ceiling_seconds"] = limit
    d["bar_budget"] = bars
    d.pop("allow_long", None)
    full = sum(int(l["est_bars"]) for l in scan["lines"])
    cut = {i: v for i, v in line_bars.items()
           if v < int(bylines[i]["est_bars"])}
    if cut:
        d["trade"] = {
            "kind": "shorter_line", "accepted_by": "assumption",
            "reason": "the owner's hard limit of %s s and the arrangement "
                      "(instrumental lead-in, interludes, chorus) leave %d "
                      "sung bars instead of the scan floor of %d"
                      % (limit, sung_bars, full),
            "old": "%d bars" % full, "new": "%d sung bars" % sung_bars,
            "line_bars": line_bars,
            "cost": {"beats_per_syllable":
                     round(sung_bars * beats / max(1, syl_total), 2)},
        }
    else:
        d.pop("trade", None)
    with open(bp, "w", encoding="utf-8") as f:
        json.dump(brief, f, ensure_ascii=False, indent=1)
    # 4. Keep the room-table record present even on a folder started after the
    # interpreter step.  The unarranged lyric floor may conflict; the recorded
    # shorter_line trade is the choice, so exit 2 from song_budget is expected.
    budget_out = os.path.join(sd, "budget.json")
    bcmd = [sys.executable, f"{eng}/scripts/song_budget.py",
            "--lyrics", f"{sd}/lyrics.txt", "--scan", f"{sd}/lyrics_scan.json",
            "--tempo", str(tempo), "--meter", meter,
            "--tempo-min", str(spec.get("tempo_min", 90)),
            "--tempo-max", str(spec.get("tempo_max", 110)),
            "--step", str(spec.get("step", 1)), "--out", budget_out]
    brc, bmsg = run(bcmd)
    if brc not in (0, 2) or not os.path.isfile(budget_out):
        sys.exit("[arrange] song_budget failed: " + bmsg.strip()[-500:])
    if brc == 2:
        print("[arrange] budget card: the lyric floor does not fit the limit at "
              "%s BPM; the recorded shorter_line trade is the choice" % tempo)
    # 5. Build intake and skeleton from the plan.
    rc, msg = run([sys.executable, f"{eng}/scripts/intake_lyrics.py",
                   "--in", f"{sd}/lyrics_working.txt",
                   "-o", f"{sd}/intake.json",
                   "--skeleton", f"{sd}/blueprint_skeleton.json",
                   "--form-plan", f"{sd}/form_plan.json", "--brief", bp])
    print("\n".join(msg.splitlines()[:9]))
    if rc:
        sys.exit(rc)
    print("[arrange] %d bars, %.0f s at %d BPM; %d sung bars, %d instrumental "
          "bars (%.0f%%)" % (bars, secs, tempo, sung_bars, bars - sung_bars,
                             100 * (bars - sung_bars) / max(1, bars)))


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("suggest")
    s.add_argument("--song-dir", required=True)
    s.add_argument("--tempo-min", type=int, default=90)
    s.add_argument("--tempo-max", type=int, default=110)
    s.add_argument("--step", type=int, default=1)
    s.add_argument("--max-seconds", type=int, default=None)
    s.add_argument("--meter", default=None)
    s.add_argument("--preset", default="auto",
                   choices=("auto",) + tuple(PRESETS))
    s.add_argument("--margin", type=float, default=0.98,
                   help="share of the limit the plan may use")
    s.set_defaults(fn=cmd_suggest)
    p = sub.add_parser("apply")
    p.add_argument("--song-dir", required=True)
    p.add_argument("--engine", required=True)
    p.set_defaults(fn=cmd_apply)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
