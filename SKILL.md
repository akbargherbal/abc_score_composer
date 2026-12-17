---
name: abc-score-writer
version: "0.3.11"
description: >-
  Compose a complete two-voice Arabic song score from a lyrics-and-style
  brief. The model writes the pitch list; deterministic Python tools handle
  notation, bar sums, syllable alignment, maqam spelling and abc2midi
  validation. Use when the owner asks for a score, melody, song or .abc file.
  Full review adds the paper artifacts on request. Do NOT use for editing an
  existing SheetSage2 transcription or for audio rendering.
---

# ABC Score Writer

Compose one sung bayt at a time, not a scale walked up and down. You write
pitches; Python owns counts, bars, notation and packaging. Never hand-write
ABC and never edit `song.abc`.

<!-- environment:start -->
The `song` agent owns the unattended run; this is the composer’s loop.
The skill lives at `.opencode/skills/abc-score-writer`. Run its scripts with
`python3 <skill>/scripts/paper.py ...`.
<!-- environment:end -->

## Default loop

Every song lives in one folder. Run the steps in order.

1. Save the source words verbatim, with the working copy:

   ```bash
   python3 <skill>/scripts/save_lyrics.py <song-dir> --from <song-dir>/input.txt
   ```

   Never type or retype `lyrics.txt`. Edit only `lyrics_working.txt`.

2. Scan the working words, check the room table, then write the compact
   `brief.json`:

   ```bash
   python3 <skill>/scripts/intake_lyrics.py --scan <song-dir>/lyrics_working.txt \
     -o <song-dir>/lyrics_scan.json
   python3 <skill>/scripts/song_budget.py --lyrics <song-dir>/lyrics.txt \
     --scan <song-dir>/lyrics_scan.json --tempo 104 --meter 4/4 \
     --tempo-min 90 --tempo-max 115 --step 1 \
     --out <song-dir>/budget.json
   ```

   `brief.json` carries `parameters` (`key`, `maqam`, `meter`, `tempo`), the
   `duration` block and the style ledger. The metre key is `meter`, never
   `metre`. `duration.min_seconds` and `max_seconds` appear only when the owner
   gave a length; never invent them. `ceiling_seconds` is the hard maximum.
   The budget card marks the slowest fitting tempo. If the chosen tempo does
   not fit, one `TRADE` card names all three choices: widen the range, accept
   a longer ceiling, or accept shorter lines with their bars and cost. Record
   the trade; never cut a line silently.

3. Build the skeleton with the arrangement step. `arrange.py` plans the form
   from the brief (chorus lift, call/response, choir, band or plain), the lyric
   and the limit; it never invents words:

   ```bash
   python3 <skill>/scripts/arrange.py suggest --song-dir <song-dir> \
     --tempo-min 90 --tempo-max 115 --max-seconds 299
   # read/edit <song-dir>/arrangement.json if needed, then:
   python3 <skill>/scripts/arrange.py apply --song-dir <song-dir> --engine <skill>
   ```

   `apply` re-tags only `lyrics_working.txt`, checks the words, scans, writes
   `form_plan.json`, `budget.json`, `intake.json` and `blueprint_skeleton.json`,
   records the tempo and any `shorter_line` trade, and updates the brief. Update
   `style_terms` rows and targets to name the arranged sections. The fallback
   `intake_lyrics.py --in <song-dir>/lyrics_working.txt -o
   <song-dir>/intake.json --skeleton <song-dir>/blueprint_skeleton.json
   --default-form --brief <song-dir>/brief.json` is only for a lyric-tag form.
   The skeleton owns the bars and `@line:a-b`. Details:
   `references/arrangement.md`.

4. Draft the melody with `sketch_melody.py --song-dir <song-dir>` (register
   arc, cadence, maqam, tarab turns; prints a contour table), then overwrite
   any line in `melody.json` (`schema: "melody/1"`) where the phrase should
   say something: one pitch per scanned syllable for every line. A nested list
   is one syllable sung with a melisma; an optional line `rhythm` is `A`
   balanced, `B` reciting or `C` lifted:

   ```json
   {"schema": "melody/1", "lines": {
     "verse_1.L1": {"rhythm": "A",
       "pitches": ["1", "2", "b3", "2", "1", "5-"]}}}
   ```

5. Fill, write the second voice, compile, inspect and audit:

   ```bash
   python3 <skill>/scripts/author_fill.py \
     --skeleton <song-dir>/blueprint_skeleton.json \
     --melody <song-dir>/melody.json --intake <song-dir>/intake.json \
     --out <song-dir>/fill.json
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

   `author_fill.py` checks the pitch count against `intake.json`, uses the
   skeleton's per-line bars, consumes `line_plan` inner breaths and `rest:<b>`
   endings, writes `@line:a-b` every bar and fills every bar exactly. It never
   takes bar cuts or note lengths from the model. `write_ins.py` writes the
   oud/guitar second voice into `fill.json`: taqsim lead-in, line answers,
   gallop, full interludes and a final rest bar (4/4). `validate_and_inspect.py`
   writes the compact `report.json`; `audit_score.py` prints HARD/FEEL rows from
   `assets/benchmark_profile.json` as a report (fix HARD rows; FEEL rows are
   advice). Full `song.report.json` and `craft.json` stay for full review.

6. Package and report the absolute path:

   ```bash
   python3 <skill>/scripts/package_out.py --song-dir <song-dir> \
     -o <song-dir>/out.zip
   ```

   Delivery packages only the default slots and one compact `report.json`; it
   writes no owner pages and no formal plan.

The package rules, slot order and full-review requirements live in
`references/package.md`.

## Worked half-line

Line `verse_1.L1` owns two 2/4 bars. The scan and plan print:

```text
verse_1.L1  free  scans=false  HHLHHL | cuts - | rhythm A,B,C  fallback=free
```

`melody.json` for that line is `{"rhythm":"A","pitches":["1","2","b3","2","1","5-"]}`.
`author_fill.py` writes:

```json
{"fill": {"verse_1": [
  ["1:3/4 2:3/4 b3:1/2", "rest", null, "@verse_1.L1:1-3"],
  ["2:3/4 1:3/4 5-:1/2", "rest", null, "@verse_1.L1:4-6"]]}}
```

Each bar sums to 2 beats. The prosody card reports the weight string, any
classical metre and foot cuts, or the free fallback, plus rhythm settings A/B/C.
It is a report for the writer, never a gate. Use it to see foot cuts and
heavy syllables, choose settings by section, and never add notes to raise a
melisma number. More text-setting notes are in `references/vocal_craft.md`.

## Gates

Mechanical facts block delivery: fix the source, then rerun the tool. Craft
rows, style targets, prosody and reference bands are reports; a `below` row
keeps its number and never blocks `--strict` or packaging. The one gate list
and the fixes are in `references/gates.md`.

## Full review

Set `"mode": "full_review"` in `brief.json` or pass `--full-review` to
`package_out.py`. Full review adds the paper artifacts and pages
(`brief.md`, `shape.json`/`shape.md`, `plan.json`, `record.json`/`record.md`,
`read_back.json`/`read_back.md`, `craft.json`, `song.report.json`), runs
`paper.py check`, and accepts `paper.py form-plan`, `paper.py plan` and
`paper.py render`. Those commands stay optional; the default loop never
requires them. Plan values and schemas are in `references/inputs.md` and
`references/paper.md`; fill and skeleton grammar is in
`references/blueprint_schema.md`; measurements are in `references/metrics.md`.

## Ground rules

- The model writes pitch; the tools measure and cut bars. The arrangement owns
  form; the sketch is a draft you may overwrite line by line.
- The brief owns parameters; the form plan owns form. Never edit `song.abc`.
- `write_ins.py` is a fill step, not an afterthought; the second voice must
  play. The audit is a report, not a gate.
- `source.json` owns the saved words and `provenance.json` owns reuse receipts.
- The corpus is source material: copy, adapt and record reuse in `provenance.json`.
- Stdlib only. `abc2midi` is optional: when present it gates notation; when
  absent the card says `NOTATION not checked (abc2midi missing)`. Do not
  install packages; a local host that wants the check follows the README.

**References:** `references/package.md` (slots and delivery),
`references/arrangement.md` (arrangement, sketch, second voice, audit),
`references/inputs.md` (accepted values), `references/paper.md` (full-review
pages), `references/vocal_craft.md` (text-setting), `references/metrics.md`
(measurements), `references/blueprint_schema.md` (skeleton and fill),
`references/maqam.md` (degrees), `references/corpus.md` (source and reuse).
