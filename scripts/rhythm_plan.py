#!/usr/bin/env python3
"""Write the rhythm plan for a skeleton: one cell of durations per bar.

The composer writes pitch; this script writes time.  Every sung bar in the
skeleton already carries a syllable range (``@line:a-b``), so the bar's
syllable count is known before a note exists.  For each bar the plan picks a
cell - a list of durations that sums to the meter - from
``assets/rhythm_cells.json``.

Rules, in order:

* a cell must sum to the bar's beats and must not go below the minimum note;
* the last bar of a line takes a ``held`` cell, so the line ends on a note;
* a heavy syllable is kept off the shortest note where the pool allows it;
* a section's bias picks the tags it may use (intro/outro plain, chorus adds
  syncopation);
* no two adjacent bars of a line share a cell unless the pool is too small.

The choice is deterministic: the same skeleton and lyrics give the same plan.
It is seeded by the line id with ``zlib.crc32``, never ``hash()``.

Output is ``rhythm_plan/1``.  Each line also carries a ``voc`` template with
``x`` in place of every pitch, so ``author_fill.py --rhythm`` can apply the
beats to a degree-only line.

Usage::

    python3 scripts/rhythm_plan.py --skeleton blueprint_skeleton.json \\
        --intake intake.json --out rhythm_plan.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import zlib
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compile_abc import bar_beats, parse_meter  # noqa: E402
from prosody_weight import weights  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CELLS = os.path.join(BASE, "assets", "rhythm_cells.json")
LINE_RE = __import__("re").compile(r"@([^:\s]+):(\d+)-(\d+)")


class PlanError(Exception):
    pass


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def meter_key(meter: str) -> str:
    return str(meter or "4/4").strip()


def beat_span(section: dict, bar: dict, meta: dict) -> Fraction:
    text = bar.get("meter") or section.get("meter") or meta.get("meter", "4/4")
    return Fraction(bar_beats(parse_meter(text)))


def bar_slots(skeleton: dict) -> list[dict]:
    """One record per sung bar, in skeleton order."""
    meta = skeleton.get("meta") or {}
    out: list[dict] = []
    for sec in skeleton.get("sections") or []:
        for bi, bar in enumerate(sec.get("bars") or []):
            syl = bar.get("syl")
            if not syl:
                continue
            hit = LINE_RE.search(str(syl))
            if not hit:
                continue
            line, first, last = hit.group(1), int(hit.group(2)), int(hit.group(3))
            if last < first:
                raise PlanError(f"{sec['id']} bar {bi + 1}: syllable range "
                                f"{first}-{last} is backwards")
            out.append({
                "section": sec["id"],
                "kind": sec.get("kind") or "verse",
                "bar": bi,
                "line": line,
                "first": first,
                "count": last - first + 1,
                "beats": beat_span(sec, bar, meta),
                "meter": meter_key(bar.get("meter") or sec.get("meter")
                                   or meta.get("meter")),
            })
    return out


def group_lines(slots: list[dict]) -> dict[str, list[dict]]:
    lines: dict[str, list[dict]] = {}
    for slot in slots:
        lines.setdefault(slot["line"], []).append(slot)
    for row in lines.values():
        row.sort(key=lambda s: (s["first"], s["bar"]))
    return lines


def syllable_flags(intake: dict, line_id: str, count: int) -> list[bool]:
    for rec in intake.get("lines") or []:
        if rec.get("id") != line_id:
            continue
        text = rec.get("text") or ""
        _tokens, heavy = weights(text)
        if len(heavy) != count:
            return [False] * count
        return heavy
    return [False] * count


def cell_pool(cells: dict, meter: str, count: int) -> list[dict]:
    table = (cells.get("meters") or {}).get(meter)
    if not table:
        raise PlanError(f"[no_cells] no cell table for meter {meter}")
    pool = table.get(str(count))
    if not pool:
        raise PlanError(f"[no_cells] no cell for {count} syllables in {meter}")
    return pool


def beats(value: str) -> Fraction:
    return Fraction(str(value))


def pick_cell(pool: list[dict], slot: dict, heavy: list[bool],
              prev: str | None, tags: list[str], final: bool,
              rules: dict) -> dict:
    """Choose one cell: filters first, then a stable rotation."""
    min_beats = beats(rules.get("min_beats", "1/2"))
    held_min = beats(rules.get("held_min_beats", "3/2"))

    def admissible(cell: dict) -> bool:
        total = sum((beats(d) for d in cell["d"]), Fraction(0))
        if total != slot["beats"]:
            return False
        if any(beats(d) < min_beats for d in cell["d"]):
            return False
        return True

    def score(cell: dict) -> int:
        # A heavy syllable wants more than half a beat where the pool allows it.
        return sum(1 for h, d in zip(heavy, cell["d"]) if h and beats(d) < 1)

    candidates = [c for c in pool if admissible(c)]
    if final:
        held = [c for c in candidates if beats(c["d"][-1]) >= held_min]
        if held:
            candidates = held
    if not candidates:
        raise PlanError(f"[no_cell_fits] {slot['line']} bar {slot['bar'] + 1}: "
                        f"{slot['count']} syllables over {slot['beats']} beats")

    # Tags narrow the pool; an empty result widens it rather than failing.
    tagged = [c for c in candidates
              if any(t in c.get("tags", []) for t in tags)]
    if not tagged:
        tagged = candidates

    weights_by_score: dict[int, list[dict]] = {}
    for cell in tagged:
        weights_by_score.setdefault(score(cell), []).append(cell)
    best = min(weights_by_score)
    pool_now = weights_by_score[best]
    if len(pool_now) < 2:
        pool_now = tagged

    pool_now = sorted(pool_now, key=lambda c: c["id"])
    start = zlib.crc32(slot["line"].encode("utf-8")) % len(pool_now)
    index = (start + slot["bar"]) % len(pool_now)
    cell = pool_now[index]
    if prev and len(pool_now) > 1 and cell["id"] == prev:
        cell = pool_now[(index + 1) % len(pool_now)]
    return cell


def build_plan(skeleton: dict, intake: dict, cells: dict) -> dict:
    slots = bar_slots(skeleton)
    if not slots:
        raise PlanError("[no_bars] the skeleton has no bar with a syllable range")
    lines = group_lines(slots)
    rules = cells.get("rules") or {}
    held_min = beats(rules.get("held_min_beats", "3/2"))
    bias = cells.get("bias") or {}
    meta = skeleton.get("meta") or {}

    out_lines: dict[str, dict] = {}
    sections: dict[str, dict] = {}
    used: set[str] = set()

    for line_id, row in lines.items():
        count = sum(s["count"] for s in row)
        heavy = syllable_flags(intake, line_id, count)
        tags = bias.get(row[0]["kind"], ["plain", "dotted", "sync"])
        plan_slots: list[dict] = []
        chosen: list[str] = []
        prev: str | None = None
        cursor = 0
        for i, slot in enumerate(row):
            pool = cell_pool(cells, slot["meter"], slot["count"])
            final = i == len(row) - 1
            cell = pick_cell(pool, slot, heavy[cursor:cursor + slot["count"]],
                             prev, tags, final, rules)
            prev = cell["id"]
            chosen.append(cell["id"])
            used.add(cell["id"])
            for j, dur in enumerate(cell["d"]):
                plan_slots.append({
                    "bar": slot["bar"],
                    "syl": cursor + j + 1,
                    "beats": str(dur),
                    "heavy": bool(heavy[cursor + j]),
                })
            cursor += slot["count"]
            sec = sections.setdefault(slot["section"],
                                      {"id": slot["section"],
                                       "kind": slot["kind"], "bars": 0,
                                       "cells": [], "held": 0})
            sec["bars"] += 1
            sec["cells"].append(cell["id"])
            if final:
                sec["held"] += 1
        if cursor != count:
            raise PlanError(f"{line_id}: {count} syllables, {cursor} planned")
        out_lines[line_id] = {
            "bars": len(row),
            "syllables": count,
            "cells": chosen,
            "slots": plan_slots,
            "voc": " ".join(f"x:{s['beats']}" for s in plan_slots),
        }


    totals = {
        "lines": len(out_lines),
        "bars": len(slots),
        "syllables": sum(v["syllables"] for v in out_lines.values()),
        "distinct_cells": len(used),
        "held_line_ends": sum(
            1 for v in out_lines.values()
            if beats(v["slots"][-1]["beats"]) >= held_min),
    }
    return {
        "schema": "rhythm_plan/1",
        "meta": {
            "meter": meter_key(meta.get("meter")),
            "tempo": meta.get("tempo"),
            "key": meta.get("key"),
            "maqam": meta.get("maqam"),
            "cells": os.path.relpath(DEFAULT_CELLS, BASE),
        },
        "sections": [sections[k] for k in sections],
        "lines": out_lines,
        "totals": totals,
    }


def summarise(plan: dict) -> list[str]:
    out = []
    for sec in plan["sections"]:
        out.append(f"[rhythm] {sec['id']}: {sec['bars']} bars, "
                   f"{len(set(sec['cells']))} cells, {sec['held']} held")
    t = plan["totals"]
    out.append(f"[rhythm] {t['lines']} lines, {t['bars']} bars, "
               f"{t['distinct_cells']} distinct cells, "
               f"{t['held_line_ends']} held line ends")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--skeleton", required=True)
    ap.add_argument("--intake", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cells", default=DEFAULT_CELLS)
    args = ap.parse_args(argv)

    try:
        skeleton = load_json(args.skeleton)
        intake = load_json(args.intake)
        cells = load_json(args.cells)
    except OSError as exc:
        print(f"[read] {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"[json] {exc}", file=sys.stderr)
        return 2

    try:
        plan = build_plan(skeleton, intake, cells)
    except PlanError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
        f.write("\n")
    for line in summarise(plan):
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
