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
compiler's ``syl_mismatch`` gate still has the last word.  When ``--intake``
carries a ``line_plan``, the helper consumes it: an inner breath becomes a
rest at the planned syllable boundary (keeping a written rest there, otherwise
inserting up to ``max_beats``), and a ``rest:<b>`` ending reserves at least
``b`` trailing rest beats in the line's last bar.  A planned rest with no room
is an error naming the line and bar; it is never dropped.  ``hold`` and
``run`` endings add no forced rest.  ``--breath`` stays legacy and is not the
normal path.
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


def _is_rest(unit: str) -> bool:
    return unit == "rest" or unit.startswith("r:")


def _shorten_note(unit: str, take: Fraction) -> str:
    tie = unit.endswith("~")
    body = unit[:-1] if tie else unit
    if ":" in body:
        head, _ = body.rsplit(":", 1)
    else:
        head = body
    return f"{head}:{fmt_beats(dur_of(unit) - take)}{'~' if tie else ''}"


def _trim_notes(units: list[str], order: list[int], need: Fraction) -> Fraction:
    """Shorten simple notes at ``order`` to free at most ``need`` beats.

    Each shortened note keeps at least 1/4 beat.  Groups are one syllable and
    cannot be shortened.  Returns the beats actually freed.
    """
    taken = Fraction(0)
    for i in order:
        if need <= 0:
            break
        if i < 0 or i >= len(units):
            continue
        unit = units[i]
        if _is_rest(unit) or unit.startswith("("):
            continue
        dur = dur_of(unit)
        room = dur - Fraction(1, 4)
        if room <= 0:
            continue
        take = min(need, room)
        units[i] = _shorten_note(unit, take)
        taken += take
        need -= take
    return taken


def _syllable_positions(units_by_bar: list[list[str]]) -> list[tuple[int, int]]:
    positions: list[tuple[int, int]] = []
    for bi, units in enumerate(units_by_bar):
        for ui, unit in enumerate(units):
            if not _is_rest(unit):
                positions.append((bi, ui))
    return positions


def apply_line_plan(line_id: str, cells: list[str],
                    bars: list[tuple[str, int, int]],
                    plan: dict) -> list[str]:
    """Consume one line's plan without changing the line's own bar box."""
    units_by_bar = [split_units(cell) for cell in cells]
    breaths = sorted(plan.get("inner_breaths") or [],
                     key=lambda item: int(item.get("after_syl") or 0),
                     reverse=True)
    for breath in breaths:
        after = int(breath.get("after_syl") or 0)
        positions = _syllable_positions(units_by_bar)
        if after < 1 or after > len(positions):
            raise FillError(
                f"line plan asks for a breath after syllable {after}; the "
                f"line has {len(positions)} syllables")
        bi, ui = positions[after - 1]
        units = units_by_bar[bi]
        # A written rest at the planned boundary is kept as written.
        if ui + 1 < len(units) and _is_rest(units[ui + 1]):
            continue
        if ui + 1 == len(units) and bi + 1 < len(units_by_bar):
            nxt = units_by_bar[bi + 1]
            if nxt and _is_rest(nxt[0]):
                continue
        want = Fraction(str(breath.get("max_beats", 1.0))).limit_denominator(64)
        order = [ui] + [i for i in range(len(units) - 1, -1, -1) if i != ui]
        taken = _trim_notes(units, order, want)
        if taken <= 0:
            raise FillError(
                f"{bars[bi][0]} bar {bars[bi][1] + 1} has no room for the "
                f"planned breath after syllable {after}")
        units.insert(ui + 1, "r:" + fmt_beats(taken))

    ending = str(plan.get("ending") or "run")
    if ending.startswith("rest:"):
        try:
            required = Fraction(ending.split(":", 1)[1]).limit_denominator(64)
        except ValueError:
            required = Fraction(1, 2)
        if units_by_bar:
            last = units_by_bar[-1]
            cap = Fraction(bars[-1][2])
            trailing = Fraction(0)
            for unit in reversed(last):
                if not _is_rest(unit):
                    break
                trailing += cap if unit == "rest" else dur_of(unit)
            if trailing < required:
                need = required - trailing
                order = list(range(len(last) - 1, -1, -1))
                taken = _trim_notes(last, order, need)
                if taken < need:
                    raise FillError(
                        f"{bars[-1][0]} bar {bars[-1][1] + 1} has no room for "
                        f"the planned ending {ending}")
                last.append("r:" + fmt_beats(need))
    return [" ".join(units) if units else "rest" for units in units_by_bar]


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
    args = ap.parse_args()
    if args.derive_syl and not args.intake:
        ap.error("--derive-syl needs --intake")

    skeleton = load_json(args.skeleton)
    lines = load_json(args.lines)
    intake = load_json(args.intake) if args.intake else None
    intake_lines = ({line["id"]: line for line in (intake or {}).get("lines", [])}
                    if intake else {})
    plan_lines = (((intake or {}).get("line_plan") or {}).get("lines") or {})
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
        try:
            cells = cut_line(str(text), bars, 2 if args.breath else 0)
            plan = plan_lines.get(line_id)
            if plan:
                cells = apply_line_plan(line_id, cells, bars, plan)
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
