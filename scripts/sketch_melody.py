#!/usr/bin/env python3
"""Print the melody options card for ``melody/2``; write no melody file.

The model owns both the pitches and the rhythm.  This card shows the maqam
degrees, each line's syllable count and bar boxes, the named rhythm-cell
format (one duration per sung pitch group, explicit ``r:<beats>`` for rests
and breaths), and a few register/cadence choices to use or ignore.  It does
not pre-fill ``melody.json`` and chooses no contour.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

MAQAM = {
    "kurd": ["1", "b2", "b3", "4", "5", "b6", "b7"],
    "bayati": ["1", "b2", "b3", "4", "5", "b6", "b7"],
    "nahawand": ["1", "2", "b3", "4", "5", "b6", "b7"],
    "hijaz": ["1", "b2", "3", "4", "5", "b6", "b7"],
    "rast": ["1", "2", "3", "4", "5", "6", "b7"],
    "ajam": ["1", "2", "3", "4", "5", "6", "7"],
    "saba": ["1", "b2", "b3", "b5", "5", "b6", "b7"],
    "huzam": ["1", "b2", "3", "4", "5", "b6", "7"],
}
OPEN = {"kurd": [1, 2, 4], "bayati": [1, 2, 4], "nahawand": [2, 4],
        "hijaz": [1, 4], "rast": [2, 4], "ajam": [2, 4], "saba": [1, 4],
        "huzam": [1, 4]}

LINE_RE = re.compile(r"@([^:\s]+):(\d+)-(\d+)")


def line_boxes(skeleton):
    """Map line id to (section id, [syllable counts per bar], section kind)."""
    kinds = {s.get("id"): s.get("kind") for s in skeleton.get("sections") or []}
    boxes = {}
    for sec in skeleton.get("sections") or []:
        if sec.get("same_as"):
            continue
        for bi, bar in enumerate(sec.get("bars") or []):
            text = str(bar.get("syl") or "")
            hits = LINE_RE.findall(text)
            if not hits:
                continue
            lid = hits[0][0]
            count = sum(int(b) - int(a) + 1 for _, a, b in hits
                        if _ == lid)
            boxes.setdefault(lid, {"section": sec.get("id"),
                                   "kind": kinds.get(sec.get("id")),
                                   "bars": []})
            boxes[lid]["bars"].append(count)
    return boxes


def main():
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--song-dir", required=True)
    ap.add_argument("--maqam", default=None)
    a = ap.parse_args()
    sd = a.song_dir
    paths = {name: os.path.join(sd, name) for name in (
        "brief.json", "lyrics_scan.json", "blueprint_skeleton.json",
        "form_plan.json")}
    try:
        brief = json.load(open(paths["brief.json"], encoding="utf-8"))
        scan = json.load(open(paths["lyrics_scan.json"], encoding="utf-8"))
        skeleton = json.load(open(paths["blueprint_skeleton.json"],
                                  encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        sys.exit("[melody] cannot read the song inputs: %s" % exc)
    maqam = (a.maqam or (brief.get("parameters") or {}).get("maqam")
             or "kurd").lower()
    if maqam not in MAQAM:
        sys.exit("[melody] unknown maqam %s; options: %s"
                 % (maqam, ", ".join(sorted(MAQAM))))
    boxes = line_boxes(skeleton)
    print("[melody] options only: no melody.json written. Write schema "
          "melody/2 yourself.")
    print("maqam %s: degrees %s (use + or - for higher/lower octave)"
          % (maqam, " ".join(MAQAM[maqam])))
    print("rhythm cell: durations for each sung pitch group, "
          "'|' between bars, r:<beats> for an explicit rest/breath; "
          "a one-bar cell repeats across the line when it fits every bar")
    print('shape: {"schema":"melody/2","rhythm_cells":{'
          '"my_cell":"1 1/2 1/2 1 | 1 1/2 1/2 1"},'
          '"lines":{"line_id":{"rhythm":"my_cell","pitches":["1","b3"]}}}')
    print("register/cadence options: verse can sit low, chorus can lift; "
          "sadr lines may end open (%s), ajuz lines may close on 1; "
          "your ear decides"
          % ", ".join(str(x) for x in OPEN.get(maqam, [1, 4])))
    print("line boxes:")
    for line in scan.get("lines") or []:
        lid = line.get("id")
        info = boxes.get(lid) or {"section": line.get("section"),
                                  "kind": None, "bars": []}
        n = len(line.get("syllables") or [])
        counts = info["bars"]
        print("  %-14s %-5s %3d syllables  %d bar(s)  boxes: %s"
              % (lid, info.get("kind") or "-", n, len(counts),
                 " | ".join(str(x) for x in counts) if counts else "-"))
    print("Write melody.json with one pitch per syllable and one named rhythm "
          "cell per line; missing choices stop author_fill.py with a named "
          "fix.")


if __name__ == "__main__":
    main()
