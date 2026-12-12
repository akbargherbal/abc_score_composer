#!/usr/bin/env python3
"""song_budget.py -- what the words can hold, in seconds and in bars.

The lyric sets the length.  This card derives it and writes it down; it chooses
nothing and judges nothing.  It is read-only apart from its own output file.

The chain, all derived from the lyric on each run:

    Arabic letters -> natural seconds (0.371 s/letter)
                   -> ceiling seconds (p95 envelope, five seconds under)
                   -> bar budget at the brief's tempo and meter
                   -> syllables per bar (estimate)

Nothing here is stored between runs.  A different poem, tempo or meter gives a
different card with no edit.

Usage:
    python3 scripts/song_budget.py --lyrics lyrics.txt --tempo 69 --meter 4/4
    python3 scripts/song_budget.py --lyrics lyrics.txt --tempo 69 --meter 4/4 \
        --out budget.json
    python3 scripts/song_budget.py --lyrics lyrics.txt --scan lyrics_scan.json \
        --tempo 69 --meter 4/4 --bars 96
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lyric_duration import (  # noqa: E402
    BARS_PER_PHRASE, DEFAULT_CAP_QUANTILE, NATURAL_SECONDS_PER_LETTER,
    WINDOW_LETTERS, arabic_letters, bars_for_seconds, beats_per_bar,
    cap_seconds, window, window_status,
)
from prosody_weight import weights  # noqa: E402

SCHEMA = "budget/1"


def read_text(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().replace("\r\n", "\n").replace("\r", "\n")


def clock(seconds: float) -> str:
    """Seconds as ``m:ss`` for the card."""
    total = int(round(float(seconds)))
    return f"{total // 60}:{total % 60:02d}"


def tempo_text(tempo: float) -> str:
    return str(int(tempo)) if float(tempo).is_integer() else f"{tempo:g}"


def scan_bars(scan: dict) -> int:
    """The lyric's form budget: the sum of every line's ``est_bars``."""
    return sum(int(row.get("est_bars") or 0)
               for row in (scan.get("lines") or []))


def scan_syllables(scan: dict) -> int:
    total = (scan.get("totals") or {}).get("syllables")
    if total is not None:
        return int(total)
    return sum(int(row.get("syllables") or row.get("syllable_count") or 0)
               for row in (scan.get("lines") or []))


def tempo_table(scan: dict, ceiling_seconds: float, meter: str,
                tempo_min: float = 90, tempo_max: float = 115,
                step: float = 1, bars: int | None = None) -> list[dict]:
    """One row per tempo: bars, seconds, fit, and the room per syllable.

    ``beats/syllable`` is the honest answer to "is there room for melisma?".
    The first fitting tempo is marked, because that is the cheapest tempo that
    keeps the words inside their ceiling.  ``bars`` answers the question for a
    planned bar count; without it the scan's bar need is used.
    """
    bars = int(bars) if bars is not None else scan_bars(scan)
    syllables = scan_syllables(scan)
    beats = beats_per_bar(meter)
    rows: list[dict] = []
    if not bars or beats <= 0 or step <= 0:
        return rows
    first = None
    tempo = float(tempo_min)
    while tempo <= float(tempo_max) + 1e-9:
        seconds = bars * beats * 60.0 / tempo
        fits = seconds <= float(ceiling_seconds) + 1e-9
        row = {
            "tempo": int(tempo) if float(tempo).is_integer() else round(tempo, 3),
            "bars": bars,
            "seconds": int(round(seconds)),
            "seconds_exact": round(seconds, 1),
            "fits": bool(fits),
            "syllables_per_bar": (round(syllables / bars, 2)
                                  if syllables else None),
            "beats_per_syllable": (round(bars * beats / syllables, 2)
                                   if syllables else None),
            "first": False,
        }
        if fits and first is None:
            first = row["tempo"]
            row["first"] = True
        rows.append(row)
        tempo += float(step)
    return rows


def build(text: str, tempo: float, meter: str,
          quantile: float = DEFAULT_CAP_QUANTILE,
          scan: dict | None = None, tempo_min: float = 90,
          tempo_max: float = 115, step: float = 1,
          table_bars: int | None = None) -> dict:
    """Return the budget for one lyric text.  Pure: it writes nothing."""
    letters = arabic_letters(text)
    status = window_status(letters)
    win = window(letters, quantile)
    natural = cap_seconds(letters)
    ceiling = int(win["max_s"])
    bars = bars_for_seconds(ceiling, tempo, meter)
    tokens, heavy = weights(text)
    syllables = len(tokens)
    warnings: list[str] = []
    if status != "window":
        lo, hi = WINDOW_LETTERS
        warnings.append(
            f"{letters} letters is outside the measured "
            f"{lo}-{hi} range; the ceiling is extrapolated")
    budget = {
        "schema": SCHEMA,
        "letters": letters,
        "tempo": int(tempo) if float(tempo).is_integer() else tempo,
        "meter": str(meter),
        "beats_per_bar": round(beats_per_bar(meter), 3),
        "window_status": status,
        "quantile": float(quantile),
        "seconds_per_letter": NATURAL_SECONDS_PER_LETTER,
        "natural_seconds": int(round(natural)),
        "ceiling_seconds": ceiling,
        "bar_budget": bars,
        "bars_per_phrase": BARS_PER_PHRASE,
        "syllables": syllables,
        "heavy_syllables": sum(1 for value in heavy if value),
        "syllables_per_bar": (round(syllables / bars, 2) if bars else None),
        "warnings": warnings,
        "source": ("lyric_duration: natural cap 0.371 s/letter; "
                   "ceiling = p95 fit minus five seconds"),
    }
    if scan is not None:
        table = tempo_table(scan, ceiling, meter, tempo_min, tempo_max, step,
                            bars=table_bars)
        budget["bars_needed"] = scan_bars(scan)
        budget["table_bars"] = (table[0]["bars"] if table
                                else int(table_bars or budget["bars_needed"]))
        budget["bars_source"] = "planned" if table_bars is not None else "scan"
        budget["scan_syllables"] = scan_syllables(scan)
        budget["tempo_table"] = table
        fitted = [row["tempo"] for row in table if row["fits"]]
        budget["first_fitting_tempo"] = fitted[0] if fitted else None
        budget["tempo_range"] = [tempo_min, tempo_max]
        per = (budget["table_bars"] * beats_per_bar(meter)
               / budget["scan_syllables"]
               if budget["scan_syllables"] else None)
        if per is not None and per < 1.0:
            warnings.append(
                f"{per:.2f} beats per syllable at {budget['table_bars']} bars: "
                "a melismatic style is very tight")
    return budget


def print_card(budget: dict, out: str | None) -> None:
    print(f"[budget] {budget['letters']} letters -> "
          f"natural {round(budget['natural_seconds'])} s "
          f"({clock(budget['natural_seconds'])}) -> "
          f"ceiling {budget['ceiling_seconds']} s "
          f"({clock(budget['ceiling_seconds'])})")
    print(f"[budget] {budget['bar_budget']} bars at "
          f"{tempo_text(budget['tempo'])} BPM in {budget['meter']}, "
          f"rounded to {budget['bars_per_phrase']}-bar phrases")
    if budget["syllables"]:
        print(f"[budget] ~{budget['syllables']} syllables, "
              f"~{budget['syllables_per_bar']} per bar "
              f"(estimate, over the whole budget)")
    for line in budget["warnings"]:
        print(f"[budget] note: {line}")
    table = budget.get("tempo_table") or []
    if table:
        if budget.get("bars_source") == "planned":
            print(f"[budget] room table for {budget['table_bars']} planned "
                  f"bars (the scan asks {budget['bars_needed']})")
        print("tempo  bars  seconds  fits  syl/bar  beats/syl")
        for row in table:
            fits = "yes" if row["fits"] else "no"
            if row.get("first"):
                fits += " *"
            syl = (f"{row['syllables_per_bar']:.2f}"
                   if row.get("syllables_per_bar") is not None else "n/a")
            per = (f"{row['beats_per_syllable']:.2f}"
                   if row.get("beats_per_syllable") is not None else "n/a")
            print(f"{row['tempo']:5} {row['bars']:5} {row['seconds']:7} "
                  f"{fits:>5} {syl:>7} {per:>10}")
        first = budget.get("first_fitting_tempo")
        if first is not None:
            print(f"[budget] first fitting tempo: {first} BPM")
        else:
            lo, hi = budget.get("tempo_range") or ("?", "?")
            print(f"[budget] no tempo in {lo}-{hi} fits the "
                  f"{budget['ceiling_seconds']} s ceiling.")
            print("[budget] keep the range and record a density waiver, or "
                  "leave the range and record why.")
    if out:
        print(f"[budget] wrote {out}")


def write_budget(budget: dict, path: str, lyrics: str) -> None:
    record = {"lyrics": lyrics, **budget}
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Derive a lyric's length ceiling and bar budget.")
    ap.add_argument("--lyrics", required=True, help="lyrics file, tags allowed")
    ap.add_argument("--scan", default=None, metavar="SCAN",
                    help="lyrics_scan.json; adds the tempo room table")
    ap.add_argument("--bars", type=int, default=None, metavar="N",
                    help="answer the room table for N planned bars instead of "
                         "the scan's bar need")
    ap.add_argument("--tempo-min", type=float, default=90,
                    help="first tempo in the room table (default: 90)")
    ap.add_argument("--tempo-max", type=float, default=115,
                    help="last tempo in the room table (default: 115)")
    ap.add_argument("--step", type=float, default=1,
                    help="tempo step in the room table (default: 1)")
    ap.add_argument("--tempo", required=True, type=float,
                    help="the brief's tempo in BPM")
    ap.add_argument("--meter", required=True,
                    help="the brief's meter, e.g. 4/4")
    ap.add_argument("--quantile", type=float, default=DEFAULT_CAP_QUANTILE,
                    choices=[0.9, 0.95, 0.975],
                    help="p95 envelope by default")
    ap.add_argument("-o", "--out", default=None,
                    help="write a budget/1 JSON here (default: print only)")
    args = ap.parse_args(argv)

    if not os.path.isfile(args.lyrics):
        print(f"[bad_lyrics] missing {args.lyrics}", file=sys.stderr)
        return 2
    if args.tempo <= 0:
        print(f"[bad_tempo] {args.tempo:g} BPM is not a tempo", file=sys.stderr)
        return 2
    if beats_per_bar(args.meter) <= 0:
        print(f"[bad_meter] {args.meter} is not a meter", file=sys.stderr)
        return 2
    if args.step <= 0:
        print(f"[bad_step] {args.step:g} is not a step", file=sys.stderr)
        return 2
    if args.bars is not None and args.bars <= 0:
        print(f"[bad_bars] {args.bars} is not a bar count", file=sys.stderr)
        return 2
    if args.bars is not None and not args.scan:
        print("[bad_bars] --bars needs --scan for the room table",
              file=sys.stderr)
        return 2
    if args.tempo_min > args.tempo_max:
        print(f"[bad_range] tempo-min {args.tempo_min:g} is above "
              f"tempo-max {args.tempo_max:g}", file=sys.stderr)
        return 2
    scan = None
    if args.scan:
        if not os.path.isfile(args.scan):
            print(f"[bad_scan] missing {args.scan}", file=sys.stderr)
            return 2
        try:
            scan = json.loads(read_text(args.scan))
        except Exception as exc:
            print(f"[bad_scan] bad scan {args.scan}: {exc}", file=sys.stderr)
            return 2

    text = read_text(args.lyrics)
    budget = build(text, args.tempo, args.meter, float(args.quantile),
                   scan=scan, tempo_min=float(args.tempo_min),
                   tempo_max=float(args.tempo_max), step=float(args.step),
                   table_bars=args.bars)
    if not budget["letters"]:
        print("[bad_lyrics] no Arabic letters in "
              f"{args.lyrics}", file=sys.stderr)
        return 2

    if args.out:
        write_budget(budget, args.out, args.lyrics)
    print_card(budget, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
