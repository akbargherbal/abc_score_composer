# Gate policy

Mechanical facts block delivery. Taste is measured and reported. This page is
the single home of the gate policy; other pages point here.

## Mechanical gates

A gate is closed. Fix the source, then run the tool again. No report, band or
score can accept a gate away.

| Gate | What it checks | Fix |
|---|---|---|
| `bar_sum` | the notes and rests in a bar add up to its metre | rewrite that bar |
| `syl_mismatch` / `no_syl` | every syllable reference resolves, and every bar with words has one | fix the `syl` reference or the line split |
| `grid` | durations fit the `L:1/16` grid (or the declared finer grid) | use a legal duration |
| `range` | the vocal line stays inside a declared `meta.vocal_range` | move the line or remove the declaration |
| `bad_chord` | a `ch` value, when present, is a legal chord | write a legal chord or remove `ch` |
| `bad_motif` / `bad_repeat` / `bad_group` / `bad_tie` | a motif, repeat, group or tie resolves | fix the name or the syntax |
| `bad_meter` / `bad_section` / `bad_fill` / `bad_meta` / `bad_syl` / `bad_duration` | the field has the shape the compiler expects | fix the field |
| `empty_section` / `empty_song` | the score has music | write the missing bars |
| `voice` / `bar_count` | both voices cover the same bars | align the voices |
| `native_format` | the file uses the compiler's two-voice layout | recompile; never hand-edit `song.abc` |
| `abc2midi` | when the binary is present, abc2midi reports no error or warning; when absent the card says `NOTATION not checked (abc2midi missing)` | fix the notation |
| `DURATION unrepresentable` | a duration cannot be written on the grid | change the duration |
| `duration_over` | the finished file is longer than the brief's `duration.ceiling_seconds` | record the chosen trade in `duration.trade` and `duration.allow_long`; never cut a line silently below its scan floor |

`ch` is optional and never required. A chord-free score is clean.

## Words

`save_lyrics.py` saves the owner's words verbatim in `lyrics.txt` and writes
`source.json` with the sha256. The composer edits only `lyrics_working.txt`.
`check_lyrics.py` verifies the hash and compares the working word sequence
with the saved source. Tags, punctuation, line breaks and whitespace are free.
The word sequence is not. A moved, added, dropped or changed word exits 1.
A tashkeel-only difference names the word but exits 0.

## Reports, not gates

These are measured and printed. They never change `ok`, never fail `--strict`,
and never block a package:

- the five craft tests: `phrasing`, `tessitura`, `variation`, `counterpoint`,
  `climax`;
- every declared style target and its `met` / `below` status;
- reference bands, p50s, corpus comparison, variety, pace and target edits;
- prosody weights, metre match and rhythm settings;
- waivers. A recorded waiver is shown as a note; a missing waiver is never a
  failure.

Craft rows use `pass` / `below` and keep their measured value and detail. A
`below` row prints a number and a reason, never a repair order. The numbers
live in `assets/craft_thresholds.json`; the definitions are in
`references/metrics.md`. A bare ABC with no `song.report.json` prints
`CRAFT not checked (no report)`.

## Packaging

`package_out.py` runs the mechanical gates: source words, the compact
`report.json` status, line map / syllable coverage, duration ceiling and
provenance. Delivery requires the short slot list and one `report.json`; it
needs no owner pages or formal plan. A missing fixed-name file, a broken word,
a failed mechanical report or `{}` provenance writes no zip and prints one
line. The slot lists live in `references/package.md`.

`--allow-craft` and `--require-craft` are accepted as no-ops for old callers
and print one deprecation line. They do not change the result.

## Full review

`brief.mode: "full_review"` or `package_out.py --full-review` adds the paper
check and the full paper slots. Paper checks verify citations, section spans,
record bars and read-back answers. They are mechanical checks of the full
review package, not craft gates.
