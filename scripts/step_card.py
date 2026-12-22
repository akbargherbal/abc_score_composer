#!/usr/bin/env python3
"""Print one compact runtime contract card for an abc-score-writer stage.

Usage:
    step_card.py brief
    step_card.py arrange
    step_card.py melody
    step_card.py second_voice
    step_card.py validate
    step_card.py package
    step_card.py list

Cards are the runtime contract. Reference pages are for maintainers. Each card
is at most 3,500 characters, names the accepted keys and values, and shows one
valid JSON example where a JSON file is written. No script reads these cards.

Stdlib only.
"""

from __future__ import annotations

import argparse
import sys

MAX_CHARS = 3500

CARDS = {
    "brief": """BRIEF CARD (interpreter writes brief.json)
First run save_lyrics.py, intake_lyrics.py --scan, song_budget.py. Copy the
budget's ceiling_seconds, natural_seconds and bar_budget. Write brief.json:
{
  "schema": "brief/1",
  "mode": "delivery",
  "parameters": {"key": "Dm", "maqam": "kurd", "meter": "2/4", "tempo": 80},
  "duration": {"ceiling_seconds": 300, "natural_seconds": 240, "bar_budget": 90},
  "assumed": ["maqam"],
  "assumptions": [{"field": "maqam", "value": "kurd", "why": "style names Kurd"}],
  "lines": [{"id": "B1", "role": "spine", "text": "first line"}],
  "spine": "one sentence the song cannot spend",
  "style_terms": [{"term": "tender", "status": "adapted", "target": "ins_under_vocal", "why": "oud answers voice"}],
  "targets": {},
  "waivers": [],
  "style_decisions": []
}
REQUIRED: schema=brief/1; mode delivery|full_review; parameters has exactly
key, maqam, meter, tempo (never metre); duration has ceiling_seconds,
natural_seconds, bar_budget; lines non-empty with ids B1..Bn in order, roles
spine|exclusion|example, at least one spine; spine non-empty; style_terms names
every style phrase with term (or terms), status kept|adapted|scheduled|dropped,
target, where, why, replaced_by; assumed fields all appear in assumptions with
field, value, why; max_seconds <= ceiling_seconds.
ERRORS: [brief] line N: id must be B1; missing style term; assumed has no reason;
duration ceiling does not match budget.json.
NEXT: python3 <skill>/scripts/paper.py check-brief <song-dir>
  --require-parameters --require-duration --require-style
""",
    "arrange": """ARRANGE CARD (composer writes arrangement.json)
Run arrange.py options --song-dir D --tempo-min MIN --tempo-max MAX
--max-seconds MAX (add --meter 2/4 or 4/4 if the brief lacks one). It writes
arrangement_options.json and picks nothing. Choose from the fit table, then
write arrangement.json:
{
  "meter": "2/4",
  "tempo": 80,
  "tempo_min": 72,
  "tempo_max": 96,
  "step": 1,
  "max_seconds": 300,
  "sections": [
    {"id": "verse_1", "name": "Verse 1", "kind": "verse", "cue": "baritone",
     "lines": [1, 2], "line_bars": {"verse_1.L1": 4, "verse_1.L2": 4},
     "answer_bars": {"verse_1.L1": 1}}
  ]
}
REQUIRED: meter N/D; tempo inside range; sections each have id, name, kind,
cue; sung sections have lines [first,last] and line_bars keyed by every line id
(a single integer line_bars is refused); instrumental sections have bars; id
matches the scan section key; optional answer_bars map line id -> full bars;
if a line is below its floor add trade {"kind":"shorter_line","reason":"...",
"line_bars":{...},"cost":{"beats_per_syllable":...}}. Prefer no trade.
Then run arrange.py apply --song-dir D --engine <skill-folder>.
ERRORS: line_bars must be a map; section id does not match scan; line below
floor without trade; missing cue/kind; tempo outside range.
NEXT: python3 <skill>/scripts/arrange.py apply --song-dir D --engine <skill>
""",
    "melody": """MELODY CARD (composer writes melody.json)
Run sketch_melody.py --song-dir D for the compact options card; show the
melody craft cards once. Write melody.json (schema melody/2):
{
  "schema": "melody/2",
  "rhythm_cells": {
    "half_line": "3/4 3/4 1/2 | 3/4 3/4 1/2",
    "breath_line": "1 1/2 1/2 1 | 1/2 1/2 r:1"
  },
  "lines": {
    "verse_1.L1": {"rhythm": "half_line", "pitches": ["1", "2", "b3", "2", "1", "5-"]},
    "verse_1.L2": {"rhythm": "breath_line", "pitches": ["5-", "4", ["3", "2"], "1"]}
  }
}
FIELDS: schema=melody/2; rhythm_cells name -> string with one duration per sung
pitch group, bars split by |, rests as r:<beats>; each bar sums to the meter;
lines maps every line id to rhythm (cell name) and pitches (one pitch per
scanned syllable; nested list is a melisma; more melisma pitches than
quarter-beat units fails). Degrees come from the maqam table; no A/B/C labels,
no default note length, breath or ending. Write rests explicitly.
Then run author_fill.py --skeleton D/blueprint_skeleton.json --melody
D/melody.json --intake D/intake.json --out D/fill.json.
ERRORS: [bad_fill] duration mismatch (line, bar, expected vs actual); unknown
line id; bar sum wrong; pitch count mismatch; melisma too long.
NEXT: fix melody.json and rerun author_fill.py.
""",
    "second_voice": """SECOND VOICE CARD (composer writes ins.json)
Show the second-voice craft card once. Write ins.json (schema ins/2):
{
  "schema": "ins/2",
  "cells": {
    "answer": "5- 4 | 3 2",
    "turn": "1 2 | b3 2"
  },
  "sections": {
    "verse_1": {"cell": "answer", "on": "line_ends", "density": 2, "rest_bars": 1},
    "interlude_1": {"cell": "turn", "on": "all", "density": 3},
    "chorus_1": {"cell": "answer", "on": "vocal_gaps", "density": 2, "gap_min": 1, "gap_max": 3}
  }
}
FIELDS: schema=ins/2; cells map name -> bar string, at least two cells, each 1
to 8 bars; sections map skeleton section id -> rule (or list of rules), each
with cell, on all|instrumental|line_ends|line_heads|none|vocal_gaps, density
1-4, optional rest_bars, optional gap_min/gap_max beats for vocal_gaps; on
vocal_gaps answers only inside an explicit vocal rest span and never over a
sung syllable; each rule names a cell; bar sums match the meter; pitch spelling
follows the maqam; the outro leaves its final rest.
Run write_ins.py --song-dir D.
ERRORS: unknown cell; unknown section; bad on; bar sum; maqam; outro rest.
NEXT: fix ins.json and rerun write_ins.py --song-dir D.
""",
    "validate": """VALIDATE CARD (compile, inspect and repair)
Run:
  python3 <skill>/scripts/compile_abc.py --skeleton D/blueprint_skeleton.json
    --fill D/fill.json --intake D/intake.json -o D/song.abc
    --report D/song.report.json --validation D/song.validation.abc --strict
  python3 <skill>/scripts/validate_and_inspect.py D/song.abc
    --report D/song.report.json --validation D/song.validation.abc --strict
The inspector writes compact report.json (ok, errors, bars, file_bars, leaps,
observations, style_audit, audit HARD rows, review_questions). Fix every
mechanical error named by the compact error block (file, where, expected,
actual, rerun): edit only the named data file and rerun the named command.
Never edit a generated script or song.abc. Same error at most twice, then
return one failure line. report-only rows are questions, not gates: craft,
style, prosody, mirror, observations, review_questions and folded audit HARD
rows never block packaging and never reopen a step; do not re-edit notes to
raise a numeric row. Errors come as one compact block; a failed validator
writes no output file and prints at most five errors. A hard pass is the stop
signal: when compile, validation and verify pass, package and stop.
ERRORS: bar sum; syllable count; pitch spelling/maqam; unresolved @line; bad
meter; native format; missing voice; overlapping voices; abc2midi warning.
NEXT: the last line says `next: package` or `next: fix <file> ...`.
""",
    "package": """PACKAGE CARD (package and verify delivery)
Run:
  python3 <skill>/scripts/corpus_use.py init D
  python3 <skill>/scripts/package_out.py --song-dir D -o D/out.zip
  python3 <skill>/scripts/song_state.py verify D
Report the absolute out.zip path in one short paragraph.
FILES: out.zip carries the fixed slots including 09_song.abc, 12_report.json
and 15_trace.jsonl with a sha256 manifest; local history stays in 16_work/ and
is omitted unless --include-history; host logs, status.json and RUN.md stay
outside the zip. provenance.json is [] when nothing was reused.
GATES: package_out.py reruns the lyric and brief gates and refuses missing
required files; report.json must say ok with no errors; verify re-hashes every
zip member, compares packed score/report with the folder copies and checks the
trace manifest. Report-only craft/style rows never block packaging. Passing
mechanics is not acceptance.
ERRORS: missing slot; brief gate; lyric gate; report not ok; hash mismatch;
zip differs from folder.
NEXT: python3 <skill>/scripts/song_state.py done D --out-zip D/out.zip
""",
}


def card(name: str) -> str:
    text = CARDS[name].rstrip() + "\n"
    if len(text) > MAX_CHARS:
        raise SystemExit(f"[card] {name} is {len(text)} chars; limit is {MAX_CHARS}")
    return text


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="step_card.py")
    ap.add_argument("name", choices=sorted(CARDS) + ["list"])
    args = ap.parse_args(argv)
    if args.name == "list":
        print(" ".join(sorted(CARDS)))
        return 0
    sys.stdout.write(card(args.name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
