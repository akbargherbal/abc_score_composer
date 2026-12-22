---
name: abc-score-writer
metadata:
  version: "0.3.25"
description: >-
  Compose a two-voice Arabic song from lyrics and deliver the ABC score,
  validation report and zip package. Use when asked to write or package a
  lyric-driven song, melody or .abc score. Not for SheetSage2 transcription
  or audio.
---

# ABC Score Writer

Compose one sung bayt at a time, not a scale walked up and down. You choose;
Python counts, expands and packages. Never hand-write ABC or edit `song.abc`.
Dialect: `references/score_standards.md`.

Roles: the model chooses; Python counts, budgets, formats, checks. Craft cards are advice, not gates or templates.
The word mirror prints before writing; no target; blocks nothing. Python
cannot hear.

<!-- environment:start -->
The `song` agent owns the unattended run; this is the composer’s loop at
`.opencode/skills/abc-score-writer`. Run scripts as
`python3 <skill>/scripts/paper.py ...`.
<!-- environment:end -->

## Default loop

Runtime reading: `SKILL.md`, the song folder, and
`python3 <skill>/scripts/step_card.py <brief|arrange|melody|second_voice|validate|package>`.
Each card is the stage contract; reference pages and script source are for
maintainers. Output is capped at 4,000 characters; full detail stays in the
named report. Omit `--verbose` and `--json` in a normal run.

Every song lives in one folder. Run in order.

1. Save the source words verbatim. Copy the owner's paste into
   `<song-dir>/input.txt` once (or use the supplied file), then
   `python3 <skill>/scripts/save_lyrics.py <song-dir> --from <song-dir>/input.txt`.
   Never retype, rebuild or paraphrase the words, in `input.txt` or
   `lyrics.txt`.

2. Scan the working words, read the scan/budget summaries (a `TRADE`
   card means adjust before writing), write `brief.json`:

   ```bash
   python3 <skill>/scripts/intake_lyrics.py --scan <song-dir>/lyrics_working.txt \
     -o <song-dir>/lyrics_scan.json
   python3 <skill>/scripts/song_budget.py --lyrics <song-dir>/lyrics.txt \
     --scan <song-dir>/lyrics_scan.json --tempo <owner-tempo> \
     --meter <owner-meter> --max-seconds <owner-max-seconds> \
     --tempo-min <owner-min> --tempo-max <owner-max> --step 1 \
     --out <song-dir>/budget.json
   ```

   Use the owner's numbers (e.g. 2/4, 72 BPM). The interpreter writes
   `brief.json`: `parameters` (`key`, `maqam`,
   `meter`, `tempo`), `duration` (`min_seconds`, `max_seconds`,
   `ceiling_seconds`, `natural_seconds`, `bar_budget`), `spine`, `lines` (`id`,
   `role`, `text`), `targets`, `style_terms` rows (`term`/`terms`, `status`
   kept/adapted/scheduled/dropped, `target`, `where`, `why`, `replaced_by`;
   name every `style.txt` phrase, never mark `kept` to pass a gate),
   `assumed` (field names) and `assumptions` (`field`, `value`,
   `why`; give `maqam`/`key` a musical reason from poem and style).
   Choose meter/tempo from poem and style (2/4 normal, 4/4 valid; `meter`,
   never `metre`). If the owner gives only a ceiling, choose meter, tempo and
   range and record each in `assumed`/`assumptions`. `ceiling_seconds` is the
   one hard ceiling; a failed fit prints one `TRADE` card: widen range, longer
   ceiling, or priced lines. After writing `brief.json`, run
   `python3 <skill>/scripts/paper.py check-brief <song-dir> --require-parameters --require-duration --require-style`;
   it is required before arranging and packaging reruns it.

3. `arrange.py options` writes the fit table; it picks no default:

   ```bash
   python3 <skill>/scripts/arrange.py options --song-dir <song-dir> \
     --tempo-min <owner-min> --tempo-max <owner-max> \
     --max-seconds <owner-max-seconds>
   ```

   Before a finished brief, pass `--meter 2/4` or `4/4`.
   `arrangement_options.json` lists `poem`, `poem_interludes`, `poem_breath`
   and `--air-policy couplet|line` prices full-bar `answer_bars` after lines;
   pick one policy/form. Default is compact; `--full` dumps all.
   Show the form cards once:
   `python3 <skill>/scripts/craft_cards.py show meter_tempo_choice small_chorus_lift breath_and_answer`.
   Pick one fit row, then write `arrangement.json` with:

   ```bash
   python3 <skill>/scripts/arrange.py sections --song-dir <song-dir> \
     --form <form> --design <design>
   ```

   `sections` writes the file with section ids from the scan (a second chorus
   is `chorus_2`). Edit only tempo or a trade reason. `trade` is top-level,
   never inside a section; prefer no trade. Then:

   ```bash
   python3 <skill>/scripts/arrange.py apply --song-dir <song-dir> --engine <skill-folder>
   ```

   `apply` validates, re-tags `lyrics_working.txt`, writes `form_plan.json`,
   updates `budget.json`, `intake.json`, `blueprint_skeleton.json`, trade and
   tempo; update `style_terms`/targets for arranged ids. The interpreter sets
   the starting tempo; `apply` may fit it inside the owner's range and records
   the change in assumptions.
   Fallback: `intake_lyrics.py ... --default-form`.

4. Write the melody and rhythm. `sketch_melody.py --song-dir <song-dir>`
   prints the options card only (degrees, boxes, prosody, words, breaths, cell
   example, returns); it writes no `melody.json` and no cards. A box counts
   syllables, not rhythm. Write each bar's durations from its own words:
   stressed syllables and word endings may take longer; a 1-3 beat rest may
   sit at any word end. Show the melody cards once:
   `python3 <skill>/scripts/craft_cards.py show bar_rhythm changed_return short_syllabic_values pitch_motion`.
   `rhythm_menu.py` lists corpus shapes by syllable count; memory only.
   Optional: `rhythm_menu.py --skeleton <song-dir>/blueprint_skeleton.json`,
   `sketch_melody.py --song-dir <song-dir> --seeds`.
   Write `melody.json` (`schema: "melody/2"`): `rhythm_cells` map name -> cell
   string (one duration per sung pitch group, `|` between bars, `r:<beats>`
   rest; bars sum to meter); each bar makes its own rhythm; returned lines
   change something; a cell covers the line's bars or a divisor; `lines` map
   line id -> `{"rhythm": cell_name, "pitches": [...]}` (one pitch per scanned
   syllable; nested list = melisma; quarter-beat units split equally, remainder
   first; more melisma pitches than quarter-beat units fails). No `A`/`B`/`C`
   labels or default length, breath or ending. Fill and read the report:

   ```bash
   python3 <skill>/scripts/author_fill.py \
     --skeleton <song-dir>/blueprint_skeleton.json \
     --melody <song-dir>/melody.json --intake <song-dir>/intake.json \
     --out <song-dir>/fill.json
   ```

   `author_fill.py` validates counts, bar sums and cells before writing,
   expands cells, adds no rest, writes `@line:a-b`, and prints report-only
   `[phrase review]` and `[mirror]` before saving. Read them; keep the hook,
   vary the tail. Revise `melody.json` and rerun if a real problem appears;
   this happens before compile, so it is allowed. `--check` is only a
   no-write preview for debugging, not an extra step.

5. Write the second voice, compile and inspect. Show the second-voice card:
   `python3 <skill>/scripts/craft_cards.py show second_voice_character`.
   Write `ins.json` (`schema: "ins/2"`): `cells` (at least two, 1-8 bars
   each) maps names to `degree:beats` strings (`1:1 b3:.5`) or `r:beats`
   rests, never ABC letters; `sections` maps every skeleton section id to a
   rule (`cell`, `on`: `all`, `instrumental`, `line_ends`, `line_heads`,
   `none`, `vocal_gaps`; `density` 1–4; optional `rest_bars`, `gap_min`,
   `gap_max`). `write_ins.py` checks maqam, bar sums and outro rest. Run:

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
   ```

   `compile_abc.py` writes `song.report.json`; `validate_and_inspect.py` writes
   compact `report.json` beside it (leaps, observations, `bars`, `file_bars`,
   `style_audit`, `audit` HARD rows, `review_questions`); both stay.
   Fix each mechanical error: edit that data file and rerun that command.
   Same error at most twice, then return a failure line to `song`
   and stop. `audit` HARD rows (duration, maqam, final tonic),
   `review_questions`, craft and style rows are report-only: never gates,
   never reopen a step. Do not re-edit notes to raise a numeric row. No report
   row blocks packaging. A hard pass stops: when compile, validation and
   verify pass, package and stop.

6. Write `provenance.json` (`corpus_use.py init <song-dir>` writes `[]`;
   `import`/`record --out` appends), then
   `python3 <skill>/scripts/package_out.py --song-dir <song-dir> -o <song-dir>/out.zip`
   and report its absolute path. `package_out.py` reruns word and brief gates;
   local history stays out unless `--include-history`.
   Passing mechanics is not acceptance.

## Worked half-line

`verse_1.L1` owns two 2/4 bars. `melody.json` uses a named cell:
`{"schema":"melody/2","rhythm_cells":{"half_line":"3/4 3/4 1/2 | 3/4 3/4 1/2"},"lines":{"verse_1.L1":{"rhythm":"half_line","pitches":["1","2","b3","2","1","5-"]}}}`.
`author_fill.py` writes:

`{"fill":{"verse_1":[["1:3/4 2:3/4 b3:1/2","rest",null,"@verse_1.L1:1-3"],["2:3/4 1:3/4 5-:1/2","rest",null,"@verse_1.L1:4-6"]]}}`

Each bar sums to 2 beats. Prosody reports weights, free fallback and
heavy syllables; report only, never a gate; never add notes to raise a
melisma number. `references/vocal_craft.md`.

## Gates

Mechanical facts block delivery; fix the source and rerun. Craft, style,
behavior, prosody and reference rows are reports; `below` never blocks
`--strict` or packaging, no report row blocks packaging, and the mirror never
blocks delivery. Gate list: `references/gates.md`.

## Full review

Set `"mode": "full_review"` in `brief.json` or pass `--full-review` to
`package_out.py`; adds owner pages and runs `paper.py check`, `form-plan`,
`plan`, `render`. Schemas: `references/inputs.md`, `references/paper.md`,
`references/blueprint_schema.md`, `references/metrics.md`.

## Ground rules

- You write form/tempo, pitches, named rhythm cells, rests and the second-voice
  map; tools count, expand, format and check. Missing fields stop named.
- Brief owns parameters, form plan owns form; never edit `song.abc`.
- `write_ins.py` expands `ins.json`; the second voice must play. Validation
  reports, craft rows and similarity are reports, not gates.
- `source.json` owns saved words; `provenance.json` records reuse;
  source material may be copied, adapted, recorded.
- Stdlib only. `abc2midi` is optional: present gates notation; absent prints
  `NOTATION not checked (abc2midi missing)`.

**References:** `references/package.md`, `references/arrangement.md`,
`references/maqam.md`, `references/corpus.md`.
