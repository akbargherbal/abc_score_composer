#!/usr/bin/env python3
"""build_rhythm_vocab.py -- turn the phrase bank into a bar-rhythm vocabulary.

The phrase bank holds 48 real phrases, 8 or 16 beats each.  This tool cuts each
phrase at the bar lines of a meter and keeps only the note values: the pitches
are dropped.  A phrase whose notes cross a bar line is left out and counted;
no note is split and no bar is invented.

The result is a menu of real bar rhythms, grouped by meter and by the number of
syllables in the bar.  It is material, not a target: the composer may copy a
shape, bend it, or ignore it.

Usage:
    python3 scripts/build_rhythm_vocab.py
    python3 scripts/build_rhythm_vocab.py --meters 4/4,2/4 --out /tmp/v.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lyric_duration import beats_per_bar  # noqa: E402

SCHEMA = "rhythm_vocab/1"
BANK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "assets", "phrase_bank.json")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "assets", "rhythm_vocab.json")
DEFAULT_METERS = "4/4,2/4"
EPS = 1e-6


def num(value: float) -> str:
    """3.0 -> '3', 0.5 -> '0.5'."""
    return f"{value:g}"


def parse_phrase(text: str) -> list[tuple[float, bool]]:
    """Return ``(beats, is_rest)`` for every token in a ``degree:beats`` line."""
    out: list[tuple[float, bool]] = []
    for raw in str(text).split():
        if raw == "~":
            continue
        rest = raw.startswith("r:")
        body = raw[2:] if rest else raw.rsplit(":", 1)[-1]
        body = body.rstrip("~")
        try:
            value = float(body)
        except ValueError as exc:
            raise SystemExit(f"[bad_phrase] {raw!r} is not a duration") from exc
        if value <= 0:
            raise SystemExit(f"[bad_phrase] {raw!r} is not a positive duration")
        out.append((value, rest))
    return out


def cut_bars(tokens: list[tuple[float, bool]],
             bar: float) -> list[list[tuple[float, bool]]] | None:
    """Cut a phrase at its bar lines, or None when a note crosses one."""
    bars: list[list[tuple[float, bool]]] = []
    current: list[tuple[float, bool]] = []
    acc = 0.0
    for value, rest in tokens:
        acc = round(acc + value, 6)
        if acc > bar + EPS:
            return None
        current.append((value, rest))
        if abs(acc - bar) <= EPS:
            bars.append(current)
            current = []
            acc = 0.0
    if current:
        return None
    return bars


def rhythm_text(bar: list[tuple[float, bool]]) -> str:
    return " ".join(("r:" if rest else "") + num(value)
                    for value, rest in bar)


def build_meter(phrases: list[dict], meter: str) -> dict:
    bar = beats_per_bar(meter)
    counts: Counter = Counter()
    sources: dict = defaultdict(set)
    skipped: list[str] = []
    used = 0
    sung_bars = 0
    for phrase in phrases:
        bars = cut_bars(parse_phrase(phrase["phrase"]), bar)
        if bars is None:
            skipped.append(str(phrase.get("id")))
            continue
        used += 1
        for one in bars:
            syllables = sum(1 for _value, rest in one if not rest)
            if not syllables:
                continue
            key = (syllables, rhythm_text(one))
            counts[key] += 1
            sources[key].add(str(phrase.get("id")))
            sung_bars += 1
    shapes = [
        {
            "syllables": syllables,
            "beats": round(bar, 3),
            "count": count,
            "rhythm": rhythm,
            "sources": sorted(sources[(syllables, rhythm)]),
        }
        for (syllables, rhythm), count in counts.items()
    ]
    shapes.sort(key=lambda row: (row["syllables"], -row["count"],
                                 row["rhythm"]))
    return {
        "meter": meter,
        "bar_beats": round(bar, 3),
        "phrases": used,
        "skipped": len(skipped),
        "skipped_ids": skipped,
        "sung_bars": sung_bars,
        "shapes": shapes,
    }


def build(bank: dict, meters: list[str]) -> dict:
    phrases = bank.get("phrases") or []
    blocks = {meter: build_meter(phrases, meter) for meter in meters}
    empty = {meter: block["skipped"]
             for meter, block in blocks.items() if not block["shapes"]}
    kept = {meter: block for meter, block in blocks.items()
            if block["shapes"]}
    return {
        "schema": SCHEMA,
        "generated_from": {
            "bank": "assets/phrase_bank.json",
            "bank_schema": bank.get("schema"),
            "method": ("cut each phrase at the meter's bar lines; drop the "
                       "pitches; leave out a phrase whose note crosses a bar"),
        },
        "counts": {
            "phrases": len(phrases),
            "empty_meters": empty,
            "meters": {meter: {
                "phrases": block["phrases"],
                "skipped": block["skipped"],
                "sung_bars": block["sung_bars"],
                "shapes": len(block["shapes"]),
            } for meter, block in kept.items()},
        },
        "meters": kept,
    }


def print_card(vocab: dict, out: str) -> None:
    for meter, block in vocab["meters"].items():
        print(f"[vocab] {meter}: {block['phrases']} phrases, "
              f"{block['skipped']} skipped, {block['sung_bars']} bars, "
              f"{len(block['shapes'])} shapes")
    for meter, skipped in (vocab["counts"].get("empty_meters") or {}).items():
        print(f"[vocab] {meter}: no phrase fits whole bars "
              f"({skipped} skipped); left out")
    print(f"[vocab] wrote {out}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Build the bar-rhythm vocabulary from the phrase bank.")
    ap.add_argument("--bank", default=BANK, help="phrase_bank.json")
    ap.add_argument("--meters", default=DEFAULT_METERS,
                    help=f"comma-separated meters (default: {DEFAULT_METERS})")
    ap.add_argument("-o", "--out", default=OUT,
                    help="write rhythm_vocab.json here")
    args = ap.parse_args(argv)

    if not os.path.isfile(args.bank):
        print(f"[bad_bank] missing {args.bank}", file=sys.stderr)
        return 2
    meters = [item.strip() for item in str(args.meters).split(",")
              if item.strip()]
    if not meters:
        print("[bad_meters] no meters given", file=sys.stderr)
        return 2
    for meter in meters:
        if beats_per_bar(meter) <= 0:
            print(f"[bad_meters] {meter} is not a meter", file=sys.stderr)
            return 2
    try:
        with open(args.bank, encoding="utf-8") as f:
            bank = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[bad_bank] {args.bank}: {exc}", file=sys.stderr)
        return 2
    if not isinstance(bank, dict) or not bank.get("phrases"):
        print(f"[bad_bank] {args.bank} has no phrases", file=sys.stderr)
        return 2

    vocab = build(bank, meters)
    folder = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(folder, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(vocab, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print_card(vocab, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
