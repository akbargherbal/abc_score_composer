#!/usr/bin/env python3
"""Read blueprint_skeleton.json, output a fill.json grid with rests per bar.

Usage:
    python3 scaffold_fill.py blueprint_skeleton.json > fill.json.template

Every bar carries ``voc: rest``; the ``syl`` range gives its exact syllable
target.  Replace the rest with the vocal line.  ``same_as`` sections are
omitted because they are filled through their source.
"""

from __future__ import annotations

import json
import sys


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
        if not sid or sec.get("same_as"):
            # A same_as section is filled through its source; a fill must not
            # carry it.
            continue
        fill["fill"][sid] = []
        for bar in sec.get("bars") or []:
            syl = bar.get("syl", "")
            fill["fill"][sid].append({
                "voc": "rest",
                "ins": "rest",
                "syl": syl,
            })

    json.dump(fill, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())