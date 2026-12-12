#!/usr/bin/env python3
"""Turn lyric-line degree strings into a Fill JSON skeleton.

Input is a small JSON object mapping an intake line id to one `voc` string::

    {"verse_1.L1": "1:.5 b2:.5 1:1", "verse_1.L2": "b3:1 2:1"}

The script finds the skeleton bars that own each line through its ``@line``
``syl`` references, cuts the string at the bar lines, and writes one
``[voc, ins]`` row per bar in section order.  It is a mechanical helper, not a
composer: it does not choose pitches.

Usage::

    python3 scripts/author_fill.py --skeleton blueprint_skeleton.json \\
        --lines lines.json --out fill.json [--merge old_fill.json] \\
        [--derive-syl --intake intake.json]

``--merge`` keeps the existing ``ins``/``ch``/``syl`` and meta, replacing only
the ``voc`` cells for the supplied lines.  ``--derive-syl`` counts the sung
groups the agent actually wrote in each bar and rewrites the bar's ``syl``
range from them; the line's total must equal the intake syllable count, so the
compiler's ``syl_mismatch`` gate still has the last word.  ``--breath`` is a
legacy opt-in that reserves a trailing breath; the compiler inserts the breath
for a planned line end, so do not pass it by default.
A note that crosses a bar line is an error naming the bar; a bar that carries
two lyric lines is out of scope for v1 and points to hand-written rows.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compile_abc import bar_beats, parse_meter  # noqa: E402

LINE_RE = re.compile(r"@([^:\s]+):")


class FillError(Exception):
    pass


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dur_of(token: str) -> Fraction:
    text = token.strip()
    if text.startswith("r:"):
        text = text[2:]
    elif text.startswith("(") and text.endswith(")"):
        parts = text[1:-1].split()
        return sum((dur_of(p) for p in parts), Fraction(0))
    else:
        text = text.rsplit(":", 1)[-1]
    text = text.rstrip("~")
    if "/" in text:
        a, b = text.split("/", 1)
        return Fraction(int(a), int(b))
    return Fraction(text).limit_denominator(64)


def split_units(text: str) -> list[str]:
    """Split on spaces outside parentheses; keep groups as one unit."""
    units: list[str] = []
    buf: list[str] = []
    depth = 0
    for ch in text or "":
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch.isspace() and depth == 0:
            if buf:
                units.append("".join(buf))
                buf = []
            continue
        buf.append(ch)
    if buf:
        units.append("".join(buf))
    return units


def fmt_beats(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def line_bars(skeleton: dict) -> dict[str, list[tuple[str, int, int]]]:
    """Map line id to (section id, bar index, bar beats), in skeleton order."""
    out: dict[str, list[tuple[str, int, int]]] = {}
    for sec in skeleton.get("sections") or []:
        sec_meter = parse_meter(sec.get("meter") or skeleton["meta"].get("meter", "4/4"))
        for bi, bar in enumerate(sec.get("bars") or []):
            syl = bar.get("syl")
            if not syl:
                continue
            refs = LINE_RE.findall(str(syl))
            if not refs:
                raise FillError(
                    f"{sec['id']} bar {bi + 1} has literal syl; accepted: "
                    f"@line references from intake, not literal syllables")
            ids = list(dict.fromkeys(refs))
            if len(ids) > 1:
                raise FillError(
                    f"{sec['id']} bar {bi + 1} carries lines {', '.join(ids)}; "
                    f"hand-write this row")
            meter = parse_meter(bar["meter"]) if bar.get("meter") else sec_meter
            out.setdefault(ids[0], []).append(
                (sec["id"], bi, int(bar_beats(meter))))
    return out


def _cut_line_plain(text: str, bars: list[tuple[str, int, int]],
                   breath: int = 0) -> list[str]:
    units = split_units(text)
    if not units:
        raise FillError("empty voc line")
    out = [[] for _ in bars]
    bi = 0
    pos = Fraction(0)
    for unit in units:
        dur = dur_of(unit)
        if dur <= 0:
            out[bi].append(unit)
            continue
        while dur > 0:
            if bi >= len(bars):
                raise FillError(
                    f"line needs more than {len(bars)} bars; the last note "
                    f"falls after {bars[-1][0]} bar {bars[-1][1] + 1}")
            cap = Fraction(bars[bi][2])
            room = cap - pos
            if dur <= room:
                out[bi].append(unit)
                pos += dur
                dur = Fraction(0)
                if pos == cap:
                    bi += 1
                    pos = Fraction(0)
                break
            if unit.startswith("r:"):
                # Rests are safe to split at a bar line.
                out[bi].append("r:" + fmt_beats(room))
                dur -= room
                bi += 1
                pos = Fraction(0)
                continue
            raise FillError(
                f"note crosses {bars[bi][0]} bar {bars[bi][1] + 1}; "
                f"accepted: shorten it or split it with ~")
    if bi < len(bars) and pos:
        raise FillError(
            f"{bars[bi][0]} bar {bars[bi][1] + 1} is short by "
            f"{fmt_beats(Fraction(bars[bi][2]) - pos)} beats")
    if bi < len(bars):
        raise FillError(
            f"line stops before {bars[bi][0]} bar {bars[bi][1] + 1}")
    if breath:
        last = len(out) - 1
        cap = Fraction(bars[last][2])
        required = min(Fraction(breath), cap / 2)
        trailing = Fraction(0)
        for unit in reversed(out[last]):
            if unit.startswith("r:"):
                trailing += dur_of(unit)
            else:
                break
        if trailing < required:
            need = required - trailing
            missing = need
            # Shorten a trailing simple note to make room.
            for i in range(len(out[last]) - 1, -1, -1):
                unit = out[last][i]
                if unit.startswith("r:"):
                    continue
                if unit.startswith("("):
                    raise FillError(
                        f"{bars[last][0]} bar {bars[last][1] + 1} ends in a "
                        f"group; split the last note or drop --breath")
                token, dur_text = unit.rsplit(":", 1)
                have = dur_of(unit)
                room = dur_of(unit) - Fraction(1, 4)
                take = min(need, room)
                if take <= 0:
                    continue
                new = have - take
                out[last][i] = f"{token}:{fmt_beats(new)}"
                need -= take
                if need <= 0:
                    break
            if need > 0:
                raise FillError(
                    f"{bars[last][0]} bar {bars[last][1] + 1} has no room for "
                    f"a {fmt_beats(required)}-beat breath")
            out[last].append("r:" + fmt_beats(missing if trailing else required))
        total = sum((dur_of(u) for u in out[last]), Fraction(0))
        if total < cap:
            out[last].append("r:" + fmt_beats(cap - total))
    return [" ".join(units) if units else "rest" for units in out]


def cut_bar_groups(text: str, bars: list[tuple[str, int, int]],
                   breath: int = 0) -> list[str]:
    """Cut a ``|``-delimited line into exactly one cell per skeleton bar.

    The delimiter is a bar boundary, not a note.  Every group must fill its
    own bar; a missing, empty or extra group is an error naming the bar.
    """
    parts = [part.strip() for part in text.split("|")]
    if len(parts) != len(bars):
        raise FillError(
            f"bar groups: {len(parts)} group(s) for {len(bars)} bars; "
            f"put one | between bars and fill every bar")
    out: list[str] = []
    for i, part in enumerate(parts):
        sec, bi, _beats = bars[i]
        if not part:
            raise FillError(f"bar group {i + 1} ({sec} bar {bi + 1}) is empty")
        try:
            cell = _cut_line_plain(
                part, [bars[i]], breath if i == len(parts) - 1 else 0)
        except FillError as exc:
            raise FillError(
                f"bar group {i + 1} ({sec} bar {bi + 1}): {exc}") from exc
        out.extend(cell)
    return out


def cut_line(text: str, bars: list[tuple[str, int, int]],
             breath: int = 0) -> list[str]:
    """Cut one line into bar cells, with optional ``|`` bar boundaries."""
    if "|" in text:
        return cut_bar_groups(text, bars, breath)
    return _cut_line_plain(text, bars, breath)


def sung_groups(cell: str) -> int:
    """Count the syllable groups a bar's voc string actually sings."""
    return sum(1 for unit in split_units(cell)
               if unit != "rest" and not unit.startswith("r:")
               and unit != "|")


def set_row_syl(row, syl: str) -> None:
    """Write a syl override into a fill row without dropping its other cells."""
    if isinstance(row, dict):
        row["syl"] = syl
        return
    voc = row[0] if row else "rest"
    ins = row[1] if len(row) > 1 else "rest"
    ch = row[2] if len(row) >= 4 else None
    row[:] = [voc, ins, ch, syl]


def derive_line_syl(line_id: str, cells: list[str], expected: int) -> list[str]:
    """Turn per-bar group counts into ``@line:a-b`` ranges for one line."""
    counts = [sung_groups(cell) for cell in cells]
    total = sum(counts)
    if total != expected:
        raise FillError(
            f"{line_id} has {total} sung groups but the intake line has "
            f"{expected} syllables")
    ranges = []
    position = 1
    for count in counts:
        if count:
            ranges.append(f"@{line_id}:{position}-{position + count - 1}")
            position += count
        else:
            ranges.append("")
    return ranges


def apply_rhythm(text: str, slots: list[dict], line_id: str) -> str:
    """Put the plan's beats under a degree-only line.

    Each space-separated unit is one slot.  A parenthesised group ``(2/b3)``
    sings two pitches on one slot and splits that slot's beats evenly, the same
    way the compiler reads a group.
    """
    units = split_units(text)
    if len(units) != len(slots):
        raise FillError(
            f"{line_id} has {len(units)} pitches but the rhythm plan has "
            f"{len(slots)} slots")
    out: list[str] = []
    for index, (unit, slot) in enumerate(zip(units, slots), start=1):
        beat = Fraction(str(slot["beats"]))
        if unit.startswith("(") and unit.endswith(")"):
            pitches = unit[1:-1].replace("/", " ").split()
            if len(pitches) != 2:
                raise FillError(
                    f"{line_id} slot {index}: a group holds two pitches")
            half = fmt_beats(beat / 2)
            out.append(f"({pitches[0]}:{half} {pitches[1]}:{half})")
        else:
            out.append(f"{unit}:{fmt_beats(beat)}")
    return " ".join(out)


def load_merge(path: str | None) -> dict:
    if not path:
        return {"meta": {}, "motifs": {}, "fill": {}}
    data = load_json(path)
    out = copy.deepcopy(data)
    out.setdefault("meta", {})
    out.setdefault("motifs", {})
    out.setdefault("fill", {})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--skeleton", required=True)
    ap.add_argument("--lines", required=True,
                    help="JSON {line id: degree string} (voc only)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--merge", default=None,
                    help="keep ins/ch/syl and meta from this Fill")
    ap.add_argument("--breath", action="store_true",
                    help="legacy: reserve the compiler's trailing breath per "
                         "line; the compiler inserts planned line ends")
    ap.add_argument("--derive-syl", action="store_true",
                    help="rewrite each supplied bar's syl range from the sung "
                         "groups actually written (needs --intake)")
    ap.add_argument("--intake", default=None,
                    help="intake.json, required with --derive-syl")
    ap.add_argument("--rhythm", default=None,
                    help="rhythm_plan.json; makes --lines degrees only and "
                         "takes every duration from the plan")
    ap.add_argument("--pitch", action="store_true",
                    help="say out loud that --lines carries degrees, not "
                         "durations (implied by --rhythm)")
    args = ap.parse_args()
    if args.derive_syl and not args.intake:
        ap.error("--derive-syl needs --intake")
    if args.pitch and not args.rhythm:
        ap.error("--pitch needs --rhythm: the plan owns the durations")

    skeleton = load_json(args.skeleton)
    lines = load_json(args.lines)
    rhythm = load_json(args.rhythm) if args.rhythm else None
    intake = load_json(args.intake) if args.intake else None
    intake_lines = ({line["id"]: line for line in (intake or {}).get("lines", [])}
                    if intake else {})
    if not isinstance(lines, dict):
        print("[bad_fill] lines JSON must be an object "
              "{line id: degree string}", file=sys.stderr)
        return 2
    owners = line_bars(skeleton)
    unknown = sorted(set(lines) - set(owners))
    if unknown:
        print(f"[bad_fill] unknown line id(s): {', '.join(unknown)}",
              file=sys.stderr)
        return 2
    fill = load_merge(args.merge)
    missing = sorted(set(owners) - set(lines))
    if missing and not args.merge:
        print(f"[bad_fill] no voc line for {', '.join(missing)}; pass "
              f"--merge or add the line", file=sys.stderr)
        return 2

    for line_id, text in lines.items():
        bars = owners[line_id]
        if rhythm is not None:
            plan_line = (rhythm.get("lines") or {}).get(line_id)
            if plan_line is None:
                print(f"[bad_fill] {line_id}: not in --rhythm", file=sys.stderr)
                return 2
            try:
                text = apply_rhythm(str(text), plan_line.get("slots") or [],
                                    line_id)
            except FillError as exc:
                print(f"[bad_fill] {line_id}: {exc}", file=sys.stderr)
                return 2
        try:
            cells = cut_line(str(text), bars, 2 if args.breath else 0)
        except FillError as exc:
            print(f"[bad_fill] {line_id}: {exc}", file=sys.stderr)
            return 2
        syl_ranges = None
        if args.derive_syl:
            intake_line = intake_lines.get(line_id)
            if intake_line is None:
                print(f"[bad_fill] {line_id}: not in --intake", file=sys.stderr)
                return 2
            try:
                syl_ranges = derive_line_syl(
                    line_id, cells, len(intake_line.get("syllables") or []))
            except FillError as exc:
                print(f"[bad_fill] {line_id}: {exc}", file=sys.stderr)
                return 2
        for index, ((sec_id, bi, _beats), voc) in enumerate(zip(bars, cells)):
            rows = fill["fill"].setdefault(sec_id, [])
            while len(rows) <= bi:
                rows.append(["rest", "rest"])
            row = rows[bi]
            if isinstance(row, dict):
                row["voc"] = voc
            elif isinstance(row, list):
                if row:
                    row[0] = voc
                else:
                    row.extend([voc, "rest"])
            else:
                rows[bi] = [voc, "rest"]
            if syl_ranges is not None:
                set_row_syl(rows[bi], syl_ranges[index])

    # Every skeleton bar needs a row so the compiler sees a complete Fill.
    for sec in skeleton.get("sections") or []:
        if sec.get("same_as"):
            continue
        rows = fill["fill"].get(sec["id"])
        if rows is None:
            rows = fill["fill"][sec["id"]] = []
        while len(rows) < len(sec.get("bars") or []):
            rows.append(["rest", "rest"])

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(fill, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
