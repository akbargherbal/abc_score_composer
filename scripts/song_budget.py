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


def build(text: str, tempo: float, meter: str,
          quantile: float = DEFAULT_CAP_QUANTILE) -> dict:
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
    return {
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

    text = read_text(args.lyrics)
    budget = build(text, args.tempo, args.meter, float(args.quantile))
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
