#!/usr/bin/env python3
"""Read blueprint_skeleton.json, output fill.json template with empty voc/ins per bar.

Usage:
    python3 scaffold_fill.py blueprint_skeleton.json > fill.json.template

The output shows exact syllable target per bar so the composer fills notes manually.
"""

from __future__ import annotations

import json
import sys


def count_syllables(syl_ref: str) -> int:
    """Count syllables from a skeleton `syl` reference string."""
    if not syl_ref:
        return 0
    total = 0
    parts = syl_ref.replace("@", "").split()
    for p in parts:
        if ":" not in p:
            continue
        rng = p.split(":")[-1]
        if "-" not in rng:
            continue
        try:
            a, b = map(int, rng.split("-"))
            total += b - a + 1
        except ValueError:
            continue
    return total


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        skel = json.load(f)

    fill = {"fill": {}}
    for sec in skel.get("sections") or []:
        sid = sec.get("id")
        if not sid:
            continue
        fill["fill"][sid] = []
        for bar in sec.get("bars") or []:
            syl = bar.get("syl", "")
            n_syl = count_syllables(syl)
            fill["fill"][sid].append({
                "voc": f"/* {n_syl} syllables */",
                "ins": "rest",
                "syl": syl,
            })

    json.dump(fill, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())