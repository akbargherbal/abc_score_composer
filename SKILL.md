---
name: abc-score-writer
version: "0.3.13"
description: >-
  Compose a complete two-voice Arabic song score from a lyrics-and-style
  brief. The model writes the small creative choices (form, melody, rhythm,
  second voice); deterministic Python tools handle counts, bar sums, notation,
  maqam spelling and abc2midi validation. Use when the owner asks for a score,
  melody, song or .abc file. Full review adds paper artifacts on request. Do
  NOT use for editing an existing SheetSage2 transcription or audio rendering.
---

# ABC Score Writer

Compose one sung bayt at a time, not a scale walked up and down. You write
the small choices; Python owns counts, expansion and packaging. Never
hand-write ABC or edit `song.abc`.

<!-- environment:start -->
The `song` agent owns the unattended run; this is the composer’s loop at
`.opencode/skills/abc-score-writer`. Run scripts as
`python3 <skill>/scripts/paper.py ...`.
<!-- environment:end -->

## Default loop

Every song lives in one folder. Run the steps in order.

1. Save the source words verbatim with the working copy:
   `python3 <skill>/scripts/save_lyrics.py <song-dir> --from <song-dir>/input.txt`.
   Never retype `lyrics.txt`; edit `lyrics_working.txt` only.

2. Scan the working words, check the room table, write `brief.json`:

   ```bash
   python3 <skill>/scripts/intake_lyrics.py --scan <song-dir>/lyrics_working.txt \
     -o <song-dir>/lyrics_scan.json
   python3 <skill>/scripts/song_budget.py --lyrics <song-dir>/lyrics.txt \
     --scan <song-dir>/lyrics_scan.json --tempo 104 --meter 4/4 \
     --tempo-min 90 --tempo-max 115 --step 1 \
     --out <song-dir>/budget.json
   ```

   `brief.json` has `parameters` (`key`, `maqam`, `meter`, `tempo`), `duration`
   and the style ledger. The key is `meter`, never `metre`. Use `min_seconds`/
   `max_seconds` only for an owner length; `ceiling_seconds` is the maximum. A
   failed fit prints one `TRADE` card: widen range, longer ceiling, or priced
   shorter lines.

3. Get the computed form and tempo options, then choose. `arrange.py options`
   prints and writes the fit table only; it picks no default form or tempo:

   ```bash
   python3 <skill>/scripts/arrange.py options --song-dir <song-dir> \
     --tempo-min 90 --tempo-max 115 --max-seconds 299
   ```

   Read `arrangement_options.json` (sections, floors, tempos, prices), then
   write `arrangement.json`: `sections` (`id`, `name`, `kind`, `cue`, `lines`
   and per-line `line_bars` map, or `bars`), `meter`, `tempo`, `tempo_min`,
   `tempo_max`, `step`, `max_seconds`. A line below its floor needs
   `"trade": {"kind": "shorter_line", ..., "line_bars": {...}, "cost": ...}`;
   prefer no trade when one fits. Then run:

   ```bash
   python3 <skill>/scripts/arrange.py apply --song-dir <song-dir> --engine <skill>
   ```

   `apply` validates your choice, re-tags `lyrics_working.txt`, checks words,
   scans and writes `form_plan.json`, `budget.json`, `intake.json` and
   `blueprint_skeleton.json`, recording tempo/trade and updating the brief.
   Bad fields stop with the field named. Update `style_terms` and targets to
   name the arranged sections. `intake_lyrics.py --in
   <song-dir>/lyrics_working.txt -o <song-dir>/intake.json --skeleton
   <song-dir>/blueprint_skeleton.json --default-form --brief <song-dir>/brief.json`
   is the literal-tag fallback.

4. Write the melody and rhythm. `sketch_melody.py --song-dir <song-dir>`
   prints an options card only (degrees, syllable counts/bar boxes, cell
   format, register/cadence choices); it writes no `melody.json`. Write
   `melody.json` (`schema: "melody/2"`): named `rhythm_cells` with explicit
   durations and rests/breaths, and one pitch per scanned syllable per line (a
   nested list is a melisma):

   ```json
   {"schema": "melody/2",
    "rhythm_cells": {"verse_a": "3/4 3/4 1/2 | 3/4 3/4 1/2"},
    "lines": {
      "verse_1.L1": {"rhythm": "verse_a",
        "pitches": ["1", "2", "b3", "2", "1", "5-"]}}}
   ```

   A cell gives one duration per sung pitch group, `|` between bars, and
   `r:<beats>` for an explicit rest. A one-bar cell repeats when it fits. No
   `A`/`B`/`C` labels, no default length, breath or ending; a mismatch names
   the line and bar.

5. Fill, write the second voice, compile, inspect and audit:

   ```bash
   python3 <skill>/scripts/author_fill.py \
     --skeleton <song-dir>/blueprint_skeleton.json \
     --melody <song-dir>/melody.json --intake <song-dir>/intake.json \
     --out <song-dir>/fill.json
   ```

   `author_fill.py` expands your cells, checks duration counts against sung
   pitch groups and every bar sum, inserts no rest, and writes `@line:a-b`.

   Write `ins.json` (`schema: "ins/1"`) for the second voice: `motif`,
   `answer`, and one rule per skeleton section (`cell`, `on`, `density`,
   optional `rest_bars`; `on` is `all`, `instrumental`, `line_ends`,
   `line_heads` or `none`). No built-in patterns and no default. Run:

   ```bash
   python3 <skill>/scripts/write_ins.py --song-dir <song-dir>
   python3 <skill>/scripts/compile_abc.py \
     --skeleton <song-dir>/blueprint_skeleton.json \
     --fill <song-dir>/fill.json --intake <song-dir>/intake.json \
     -o <song-dir>/song.abc --report <song-dir>/song.report.json \
     --validation-out <song-dir>/song.validation.abc --strict
   python3 <skill>/scripts/validate_and_inspect.py <song-dir>/song.abc \
     --report <song-dir>/song.report.json \
     --validation <song-dir>/song.validation.abc --strict
   python3 <skill>/scripts/audit_score.py <song-dir>/song.abc \
     --max-seconds 299 --maqam <maqam> --brief <song-dir>/brief.json
   ```

   `write_ins.py` expands `ins.json`, checks maqam, bar sums and the final
   outro rest, and writes only the `ins` cells. Missing/invalid creative fields
   stop with the section/bar named; fill your file, never ask the owner.
   `validate_and_inspect.py` writes compact `report.json`; `audit_score.py`
   prints HARD/FEEL rows from `assets/benchmark_profile.json` (fix HARD; FEEL
   is advice). `song.report.json` and `craft.json` stay for full review.

6. Package and report the absolute path:
   `python3 <skill>/scripts/package_out.py --song-dir <song-dir> -o <song-dir>/out.zip`.

   Delivery packages only the default slots and compact `report.json`; no
   owner pages or formal plan. Slots: `references/package.md`.

## Worked half-line

Line `verse_1.L1` owns two 2/4 bars. The scan prints:
`verse_1.L1 free scans=false HHLHHL | cuts - | rhythm A,B,C fallback=free`.

`melody.json` uses a named cell:
`{"schema":"melody/2","rhythm_cells":{"half_line":"3/4 3/4 1/2 | 3/4 3/4 1/2"},"lines":{"verse_1.L1":{"rhythm":"half_line","pitches":["1","2","b3","2","1","5-"]}}}`.
`author_fill.py` writes:

```json
{"fill": {"verse_1": [
  ["1:3/4 2:3/4 b3:1/2", "rest", null, "@verse_1.L1:1-3"],
  ["2:3/4 1:3/4 5-:1/2", "rest", null, "@verse_1.L1:4-6"]]}}
```

Each bar sums to 2 beats. The prosody card reports weights, metre/foot cuts or
free fallback, and A/B/C settings; it is a report, never a gate. Use it to see
foot cuts and heavy syllables; never add notes to raise a melisma number.
More: `references/vocal_craft.md`.

## Gates

Mechanical facts block delivery: fix the source, then rerun the tool. Craft
rows, style targets, prosody and reference bands are reports; `below` never blocks `--strict` or packaging. One gate list: `references/gates.md`.

## Full review

Set `"mode": "full_review"` in `brief.json` or pass `--full-review` to
`package_out.py`. It adds `brief.md`, `shape.json`/`shape.md`, `plan.json`,
`record.json`/`record.md`, `read_back.json`/`read_back.md`, `craft.json`,
`song.report.json`, runs `paper.py check`, and accepts `paper.py form-plan`,
`plan`, `render` (all optional). Schemas: `references/inputs.md`,
`references/paper.md`, `references/blueprint_schema.md`; measures:
`references/metrics.md`.

## Ground rules

- You write form/tempo, pitches, named rhythm cells and rests, and the
  second-voice motif/map. Tools count, expand, format and check; missing
  creative fields stop with a named fix.
- The brief owns parameters; form plan owns form. Never edit `song.abc`.
- `write_ins.py` expands `ins.json`; the second voice must play. Audit is a
  report, not a gate. Similarity is never a target or a gate.
- `source.json` owns saved words; `provenance.json` owns reuse receipts. The
  corpus is source material: copy, adapt and record reuse.
- Stdlib only. `abc2midi` is optional: when present it gates notation; when
  absent the card says `NOTATION not checked (abc2midi missing)`. Do not
  install packages; a local host that wants the check follows the README.

**References:** `references/package.md` (slots), `references/arrangement.md`
(form, melody, second voice, audit), `references/inputs.md` (values),
`references/paper.md` (full review), `references/vocal_craft.md` (setting),
`references/metrics.md` (measures), `references/blueprint_schema.md` (fill),
`references/maqam.md` (degrees), `references/corpus.md` (reuse).
