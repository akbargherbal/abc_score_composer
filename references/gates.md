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
| `bad_chord` | a `ch` value, when present, is one of the 15 native YuE2 chord qualities (`m(maj7)` included; no `9`/`m9`/`maj9`/`5`) | write a legal chord or remove `ch` |
| `bad_motif` / `bad_repeat` / `bad_group` / `bad_tie` | a motif, repeat, group or tie resolves | fix the name or the syntax |
| `bad_meter` / `bad_section` / `bad_fill` / `bad_meta` / `bad_syl` / `bad_duration` | the field has the shape the compiler expects (meter `N/D` with a power-of-two denominator <= 1024; standard key; positive integer tempo; known native section kind) | fix the field |
| `empty_section` / `empty_song` | the score has music | write the missing bars |
| `voice` / `bar_count` | both voices cover the same bars | align the voices |
| `native_format` | the file follows the closed YuE2 native rules: exact header, canonical section labels, native chords, allowed durations, rest/tie rules, key/meter timelines and the pure-rest stop bar (`references/score_standards.md`) | recompile; never hand-edit `song.abc` |
| `abc2midi` | when the binary is present, abc2midi reports no error or warning; when absent the card says `NOTATION not checked (abc2midi missing)` | fix the notation |
| `DURATION unrepresentable` | a duration cannot be written on the grid | change the duration |
| `duration_over` | the finished file is longer than the brief's `duration.ceiling_seconds` (the owner maximum copied from `budget.json`) | record the chosen trade in `duration.trade` and `duration.allow_long`; never cut a line silently below its scan floor |
| `check-brief` | required parameters, duration numbers, brief ceiling matching `budget.json`, style ledger against `style.txt`, scheduled sections in `form_plan.json`, anchored line ids in `lyrics_scan.json`, ledger `where`/`why`, assumptions | fix the named brief field or add the missing ledger row; this is mechanical memory, not style taste |

`ch` is optional and never required. A chord-free score is clean.

## Words

`save_lyrics.py` saves the owner's words verbatim in `lyrics.txt` and writes
`source.json` with the sha256. `input.txt` is the owner's verbatim paste and no
tool edits it; `save_lyrics.py` splits it at one `---` or a recognized section
header and stops without writing if the split is ambiguous. The composer edits
only `lyrics_working.txt`.
`check_lyrics.py` verifies the hash and compares the working word sequence
with the saved source. Tags, punctuation, line breaks and whitespace are free.
The word sequence is not. A moved, added, dropped or changed word exits 1.
A tashkeel-only difference names the word but exits 0.

## Craft standards, advice and definition of done

Mechanical gates block delivery. Craft cards (`assets/craft_cards.json`) are
expected standards: `SKILL.md` and the agent cards call `craft_cards.py show`
once before the file they shape. They are writing advice, not templates or
gates; no decision-record file is required or checked.
`validate_and_inspect.py` prints the folded `audit` HARD rows (duration, maqam
membership, final tonic) and `review_questions` as report-only checks. The
report never blocks packaging or changes `ok`; a report row never blocks `package_out.py`, `verify` or `done`. Passing mechanics is not acceptance.

## Reports, not gates

These are measured and printed. They never change `ok`, never fail `--strict`,
and never block a package:

- the five craft tests: `phrasing`, `tessitura`, `variation`, `counterpoint`,
  `climax`;
- every declared style target and its `met` / `below` status;
- reference bands, audit observations, p50s, corpus comparison, variety, pace
  and target edits;
- leap locations, suspected octave markers, rest/rhythm/repeated-line
  observations, full-bar rest answers and in-bar gap answers;
- the compact report's `audit` HARD rows, `review` block and
  `review_questions`: duration, maqam, final tonic, ceiling use, line-gap air,
  returning-line similarity, step-walk lines, instrument repetition,
  final-line peak and dropped style rows;
- the mirror text printed inside `author_fill.py` (`[mirror]`): observations
  about rhythm reuse, weights, word ends, breaths and register by section,
  each with a place and one question. No total, no target, always report-only,
  never in `ok`, never read by `package_out.py`; no revision file is required;
- prosody weights, metre match and rhythm settings;
- waivers. A recorded waiver is shown as a note; a missing waiver is never a
  failure.

Craft rows use `pass` / `below` and keep their measured value and detail. A
`below` row prints a number and a reason, never a repair order. The numbers
live in `assets/craft_thresholds.json`; the definitions are in
`references/metrics.md`. A bare ABC with no `song.report.json` prints
`CRAFT not checked (no report)`.

## Packaging

`package_out.py` runs the mechanical gates: source words, `paper.py check-brief
<script-dir> --require-parameters --require-duration --require-style`, the
compact `report.json` status, line map / syllable coverage, duration ceiling
and the `provenance.json` slot (`corpus_use.py init <song-dir>` writes `[]`;
content is never judged). Delivery requires the short slot list and one `report.json`;
it needs no owner pages or formal plan. A missing fixed-name file, a broken
word, an incomplete brief, a failed mechanical report or `{}` provenance writes
no zip and prints one line. The trace run line records `gates` (`check_lyrics`,
`check_brief`, `report`). `song_state.py verify` re-hashes every zip member
against `15_trace.jsonl`, compares the packed score and report with the folder
copies, and refuses a report with `ok: false` or errors. History copies live
under `16_work/history/` locally and do not travel in `out.zip` unless
`--include-history` is passed; host logs and `status.json`/`RUN.md` stay outside
the zip. The slot lists live in `references/package.md`.

## Errors, repair and stop

Mechanical failures print one compact error block: file, JSON path or
cell/line, expected, actual and the rerun command. The composer fixes the named
data file (`melody.json`, `ins.json` or `brief.json`), never a generated script
or `song.abc`. A failed validator writes no output file and reports at most
five errors. The same error may be retried at most twice; after that the
composer returns one failure line to `song`, which retries the composer once
and marks the run `failed` with that line. No question is asked.

`validate_and_inspect.py` prints one explicit next line: `next: package` on a
clean pass, or `next: fix <file> ...` on a mechanical failure. When compile,
validation and `song_state.py verify` pass, the composer packages and stops. A
hard pass is the stop signal.

## Review questions, no separate file

After compile and `validate_and_inspect.py`, the composer may read the compact
report's `audit`, `review` and `review_questions` blocks. They are report-only:
never gates, never block packaging, and never reopen a step. Do not re-edit
notes to raise a numeric row. No separate revision file, answer record, mirror
pass or audit run is required.

`--allow-craft` and `--require-craft` are accepted as no-ops for old callers
and print one deprecation line. They do not change the result. The report never
blocks packaging.

## Full review

`brief.mode: "full_review"` or `package_out.py --full-review` adds the paper
check and the full paper slots. Paper checks verify citations, section spans,
record bars and read-back answers. They are mechanical checks of the full
review package, not craft gates.
