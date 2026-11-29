#!/usr/bin/env python3
"""Measure a folder of ABC scores against the lyrics, and write the target profile.

The corpus profile answers "what does a SheetSage2 transcription look like?".
It has no lyrics and mixes every style, so it cannot answer "how fast should a
line of these words be sung?".  This script measures the files that do carry
the target shape (the owner's LoRA transcriptions) and writes a small,
provisional profile the intake and inspector can read.

It reports per file: meter, tempo, sung seconds per lyric line, syllables per
second of the sung span, notes per second, notes per syllable, long-note share
(1+ beat, ties merged), whole-song rhythm variety, longest unbroken vocal run,
and total minutes.

Usage:
    python3 scripts/measure_targets.py \
        --abc-dir /path/to/transcriptions \
        --lyrics lyrics.txt \
        --exclude '*_agent_*.abc' \
        --out assets/target_profile.json
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import statistics
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from abc_common import parse_abc  # noqa: E402
from craft_checks import rhythm_variety_ratio  # noqa: E402
from intake_lyrics import HEADER_RE, syllabify_line  # noqa: E402

# A lyrics file may carry the score it was transcribed from after the words.
# Stop at the first ABC header or "SCORE n:" marker.
STOP_RE = re.compile(r"^\s*(?:X:|SCORE\b|%|V:|M:|L:|Q:|K:)", re.I)
SEPARATOR_RE = re.compile(r"^[-—–_.…\s]+$")
ELLIPSIS_RE = re.compile(r"(?:\.{2,}|…)\s*$")

LONG_NOTE_BEATS = 1.0
RUN_BREAK_BEATS = 0.5


def read_text(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().replace("\r\n", "\n").replace("\r", "\n")


def count_lyrics(path: str | None) -> dict | None:
    """Count lyric lines and syllables, ignoring headers and any trailing ABC."""
    if not path:
        return None
    lines = 0
    syllables = 0
    for raw in read_text(path).split("\n"):
        line = raw.strip()
        if not line:
            continue
        if STOP_RE.match(line):
            break
        if HEADER_RE.match(line) or SEPARATOR_RE.match(line):
            continue
        text = ELLIPSIS_RE.sub("", line).strip()
        if not text:
            continue
        tokens, _count, _estimated = syllabify_line(text)
        lines += 1
        syllables += len(tokens)
    return {"file": os.path.basename(path), "lines": lines, "syllables": syllables}


def _event_span(v_bars: list[dict]) -> tuple[float, int, int, float]:
    """Return (sung span beats, note count, long-note count, longest run beats)."""
    position = 0.0
    first = None
    last = None
    notes = 0
    long_notes = 0
    run = 0.0
    best_run = 0.0
    for bar in v_bars:
        for ev in bar["events"]:
            dur = float(ev["dur"])
            if ev["type"] == "note":
                if first is None:
                    first = position
                last = position + dur
                notes += 1
                if dur >= LONG_NOTE_BEATS:
                    long_notes += 1
                run += dur
                best_run = max(best_run, run)
            else:
                if dur >= RUN_BREAK_BEATS:
                    run = 0.0
                else:
                    run += dur
            position += dur
    span = (last - first) if first is not None and last is not None else 0.0
    return span, notes, long_notes, best_run


def measure_abc(path: str, lyrics: dict | None) -> dict:
    parsed = parse_abc(path)
    header = parsed["header"]
    voices = parsed["voices"]
    v_bars = voices.get("Vocal")
    if not v_bars:
        v_bars = next(iter(voices.values()), [])
    tempo = int(header["Q"]) or 90
    meter = f"{header['M'][0]}/{header['M'][1]}"
    total_beats = sum(float(bar.get("beats", 0)) for bar in v_bars)
    total_seconds = total_beats * 60.0 / tempo
    span_beats, notes, long_notes, run_beats = _event_span(v_bars)
    span_seconds = span_beats * 60.0 / tempo
    note_count = max(1, notes)
    row = {
        "file": os.path.basename(path),
        "meter": meter,
        "tempo": tempo,
        "bars": len(v_bars),
        "sung_span_seconds": round(span_seconds, 2),
        "notes_per_second": round(notes / span_seconds, 3) if span_seconds else None,
        "long_note_share": round(long_notes / note_count, 3),
        "rhythm_variety": rhythm_variety_ratio(v_bars),
        "longest_run_seconds": round(run_beats * 60.0 / tempo, 2),
        "total_seconds": round(total_seconds, 2),
        "total_minutes": round(total_seconds / 60.0, 2),
        "note_count": notes,
    }
    if lyrics and lyrics.get("lines") and lyrics.get("syllables"):
        row["seconds_per_lyric_line"] = round(span_seconds / lyrics["lines"], 2)
        row["syllables_per_second"] = round(lyrics["syllables"] / span_seconds, 3)
        row["notes_per_syllable"] = round(notes / lyrics["syllables"], 3)
    else:
        row["seconds_per_lyric_line"] = None
        row["syllables_per_second"] = None
        row["notes_per_syllable"] = None
    return row


def _summary(values: list[float]) -> dict:
    vals = [v for v in values if v is not None]
    if not vals:
        return {"min": None, "max": None, "median": None}
    return {
        "min": round(min(vals), 3),
        "max": round(max(vals), 3),
        "median": round(statistics.median(vals), 3),
    }


def _mode(values: list[str]) -> str | None:
    if not values:
        return None
    counts: dict[str, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return max(sorted(counts), key=lambda k: counts[k])


def build_profile(rows: list[dict], lyrics: dict | None) -> dict:
    included = [r for r in rows if r.get("included_in_profile")]
    metrics = {}
    for key in (
        "seconds_per_lyric_line",
        "syllables_per_second",
        "notes_per_second",
        "notes_per_syllable",
        "long_note_share",
        "rhythm_variety",
        "longest_run_seconds",
        "total_minutes",
    ):
        summary = _summary([r.get(key) for r in included])
        summary["values"] = {r["file"]: r.get(key) for r in included}
        metrics[key] = summary

    syl = metrics["syllables_per_second"]
    sec = metrics["seconds_per_lyric_line"]
    long_share = metrics["long_note_share"]
    variety = metrics["rhythm_variety"]
    tempo_values = [r["tempo"] for r in included]
    meters = [r["meter"] for r in included]

    # Wide provisional bands.  Four files are thin evidence, so the margins are
    # deliberately generous; regenerate this file when more transcriptions
    # arrive.  No value below is copied from a single fixture.
    bands = {
        "syllables_per_second": {
            "min": round(max(0.5, (syl["min"] or 0.0) * 0.85), 2),
            "max": round((syl["max"] or 0.0) * 1.25, 2),
            "why": "LoRA range widened 15% down and 25% up for a four-file sample; "
                   "the agent's 1.22 syl/s falls below it.",
        },
        "seconds_per_lyric_line": {
            "min": round((sec["min"] or 0.0) * 0.92, 2),
            "max": round((sec["max"] or 0.0) * 1.07, 2),
            "why": "Sung span divided by lyric-line count; widened 8% down and 7% up.",
        },
        "long_note_share_max": {
            "max": round(max(0.10, (long_share["max"] or 0.0) * 2.0), 2),
            "why": "A ceiling, not a floor.  The LoRA files hold 0-3% of notes; "
                   "the corpus has about 7%; the agent's score has 61%.  The "
                   "0.10 floor keeps a two-file sample from setting a ceiling "
                   "below the corpus.",
        },
        "rhythm_variety_min": {
            "min": round((variety["min"] or 0.0) * 0.85, 2),
            "why": "Whole-song distinct bar rhythms / sung bars, widened 15% down. "
                   "The denominator is sung bars, so 2/4 and 4/4 files compare.",
        },
    }

    return {
        "schema": "target_profile/1",
        "version": "0.2.5",
        "status": "provisional",
        "why": "Calibrated on the owner's four SheetSage2 LoRA transcriptions, "
               "not on the all-style lyric-less corpus.  The corpus still sets "
               "structural statistics; the target profile sets pace, long-note "
               "share, and rhythm variety.  Four files are thin evidence, so "
               "every band is wide and provisional.  Regenerate with "
               "scripts/measure_targets.py when more transcriptions are added.",
        "source": [r["file"] for r in included],
        "lyrics": lyrics,
        "defaults": {
            "meter": _mode(meters),
            "tempo": int(round(statistics.median(tempo_values))) if tempo_values else 90,
            "bars_per_shatr": 4,
            "short_line_syllables": 8,
        },
        "metrics": metrics,
        "bands": bands,
        "files": rows,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--abc-dir", required=True, help="folder of .abc files")
    ap.add_argument("--lyrics", default=None, help="lyrics file (line/syllable count)")
    ap.add_argument("-o", "--out", default=None,
                    help="write target_profile.json here (default: print only)")
    ap.add_argument("--exclude", action="append", default=[],
                    help="fnmatch pattern of files to measure but exclude from the "
                         "profile (repeatable)")
    ap.add_argument("--json", action="store_true", help="print the profile JSON")
    ap.add_argument("--pretty", action="store_true")
    args = ap.parse_args()

    if not os.path.isdir(args.abc_dir):
        print(f"not a folder: {args.abc_dir}", file=sys.stderr)
        return 2
    lyrics = count_lyrics(args.lyrics)
    paths = sorted(
        os.path.join(args.abc_dir, name)
        for name in os.listdir(args.abc_dir)
        if name.lower().endswith(".abc")
    )
    if not paths:
        print(f"no .abc files in {args.abc_dir}", file=sys.stderr)
        return 2

    rows = []
    for path in paths:
        row = measure_abc(path, lyrics)
        row["included_in_profile"] = not any(
            fnmatch.fnmatch(row["file"], pat) for pat in args.exclude
        )
        rows.append(row)
    profile = build_profile(rows, lyrics)

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(profile, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")

    if args.json:
        print(json.dumps(profile, ensure_ascii=False,
                         indent=2 if args.pretty else None, sort_keys=True))
        return 0

    print(f"{'file':34s} {'meter':>5s} {'bpm':>4s} {'s/line':>6s} "
          f"{'syl/s':>6s} {'note/s':>6s} {'n/syl':>6s} {'long%':>6s} "
          f"{'var':>5s} {'run s':>6s} {'min':>5s}")
    for row in rows:
        mark = " " if row["included_in_profile"] else "*"
        print(f"{mark}{row['file']:33s} {row['meter']:>5s} {row['tempo']:4d} "
              f"{_fmt(row['seconds_per_lyric_line'], 6)} "
              f"{_fmt(row['syllables_per_second'], 6)} "
              f"{_fmt(row['notes_per_second'], 6)} "
              f"{_fmt(row['notes_per_syllable'], 6)} "
              f"{_fmt(row['long_note_share'] * 100, 6, '.0f')} "
              f"{_fmt(row['rhythm_variety'], 5, '.2f')} "
              f"{_fmt(row['longest_run_seconds'], 6)} "
              f"{_fmt(row['total_minutes'], 5, '.2f')}")
    print("* measured but excluded from the profile")
    if lyrics:
        print(f"LYRICS {lyrics['lines']} lines, {lyrics['syllables']} syllables")
    bands = profile["bands"]
    print(f"BANDS pace {bands['syllables_per_second']['min']}-"
          f"{bands['syllables_per_second']['max']} syl/s  "
          f"line {bands['seconds_per_lyric_line']['min']}-"
          f"{bands['seconds_per_lyric_line']['max']} s  "
          f"long-note max {bands['long_note_share_max']['max']}  "
          f"rhythm variety min {bands['rhythm_variety_min']['min']}")
    if args.out:
        print(f"WROTE {args.out}")
    return 0


def _fmt(value, width: int, spec: str = ".2f") -> str:
    if value is None:
        return f"{'n/a':>{width}s}"
    if spec == ".0f":
        return f"{value:{spec}d}" if isinstance(value, int) else f"{value:{spec}}"
    return f"{value:{spec}}"


if __name__ == "__main__":
    raise SystemExit(main())
