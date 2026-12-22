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

Compose one sung bayt at a time, not a scale. You choose; Python counts,
expands, packages. Never hand-write ABC or edit `song.abc`.
Dialect: `references/score_standards.md`.

Roles: the model chooses; Python counts, budgets, formats, checks. Craft cards
advise; not gates or templates. Word mirror prints before writing; no target;
blocks nothing. Python cannot hear.

<!-- environment:start -->
The `song` agent owns the unattended run; this is the composer’s loop at
`.opencode/skills/abc-score-writer`. Run scripts as
`python3 <skill>/scripts/paper.py ...`.
<!-- environment:end -->

## Default loop

Runtime reading: `SKILL.md`, the song folder, and
`python3 <skill>/scripts/step_card.py <brief|arrange|melody|second_voice|validate|package>`.
Cards are the stage contract; references and source are for maintainers.
Output capped at 4,000 chars; full detail in the named report. Omit
`--verbose` and `--json` in normal runs. Every song lives in one folder.

1. Save the words verbatim. Copy the owner's paste to `<song-dir>/input.txt`
   once (or use the supplied file), then
   `python3 <skill>/scripts/save_lyrics.py <song-dir> --from <song-dir>/input.txt`.
   Never retype, rebuild or paraphrase `input.txt` or `lyrics.txt`.

2. Scan, read the scan/budget summaries (`TRADE` means adjust before
   writing), write `brief.json`:

   ```bash
   python3 <skill>/scripts/intake_lyrics.py --scan <song-dir>/lyrics_working.txt \
     -o <song-dir>/lyrics_scan.json
   python3 <skill>/scripts/song_budget.py --lyrics <song-dir>/lyrics.txt \
     --scan <song-dir>/lyrics_scan.json --tempo <owner-tempo> \
     --meter <owner-meter> --max-seconds <owner-max-seconds> \
     --tempo-min <owner-min> --tempo-max <owner-max> --step 1 \
     --out <song-dir>/budget.json
   ```

   The interpreter writes `brief.json`: `parameters` (`key`, `maqam`, `meter`,
   `tempo`), `duration` (`min_seconds`, `max_seconds`, `ceiling_seconds`,
   `natural_seconds`, `bar_budget`), `spine`, `lines` (`id`, `role`, `text`),
   `targets`, `style_terms` rows (status kept/adapted/scheduled/dropped,
   `target`, `where`, `why`, `replaced_by`; name every `style.txt` phrase),
   `assumed`, `assumptions` (`field`, `value`, `why`). Choose meter/tempo
   (2/4 normal, 4/4 valid; `meter`, never `metre`). If only a ceiling is
   given, choose meter, tempo and range and record each in `assumptions`.
   `ceiling_seconds` is the one hard ceiling; a failed fit prints `TRADE`:
   widen range, longer ceiling, or priced lines.
   After `brief.json`, run
   `python3 <skill>/scripts/paper.py check-brief <song-dir> --require-parameters --require-duration --require-style`;
   required before arranging, rerun by packaging.

3. `arrange.py options` writes the fit table; no default:

   ```bash
   python3 <skill>/scripts/arrange.py options --song-dir <song-dir> \
     --tempo-min <owner-min> --tempo-max <owner-max> \
     --max-seconds <owner-max-seconds>
   ```

   Pass `--meter 2/4` or `4/4` before a finished brief. Fit rows count one
   reserved stop bar (`file_seconds`), the same clock as `apply` and the
   compile step. `arrangement_options.json` lists `poem`, `poem_interludes`,
   `poem_breath`, and `--air-policy couplet|line` prices full-bar `answer_bars`;
   pick one policy. Compact default; `--full` all. Form cards once:
   `python3 <skill>/scripts/craft_cards.py show meter_tempo_choice small_chorus_lift breath_and_answer`.
   Choose one fit row, then write `arrangement.json`:

   ```bash
   python3 <skill>/scripts/arrange.py sections --song-dir <song-dir> \
     --form <form> --design <design>
   ```

   `sections` writes scan section ids (a second chorus is `chorus_2`). Edit
   only tempo or a trade reason. It has `meter`, `tempo`,
   `tempo_min`, `tempo_max`, `step`, `max_seconds`, `sections`; sung sections
   have `lines` (`[first,last]`) and `line_bars` keyed by every line id
   (instrumental `bars`). A line below floor needs top-level `trade`:
   `kind: shorter_line`, `reason`, `line_bars`, `cost.beats_per_syllable`;
   prefer none. Then:

   ```bash
   python3 <skill>/scripts/arrange.py apply --song-dir <song-dir> --engine <skill-folder>
   ```

   `apply` validates, re-tags `lyrics_working.txt`, writes `form_plan.json`,
   updates `budget.json`, `intake.json`, `blueprint_skeleton.json`, trade and
   tempo; update `style_terms`/targets for arranged ids. Tempo changes inside
   the owner range go into assumptions. Fallback: `intake_lyrics.py --default-form`.

4. Write the melody. `sketch_melody.py --song-dir <song-dir>` prints the
   options card only (degrees, boxes, prosody, words, breaths, cell example,
   returns); it writes no `melody.json` or cards. A box counts syllables,
   not rhythm. Write bar durations from the words; stressed syllables may take
   longer; a 1-3 beat rest may sit at any word end. Melody cards once:
   `python3 <skill>/scripts/craft_cards.py show bar_rhythm changed_return short_syllabic_values pitch_motion`.
   Optional `rhythm_menu.py --skeleton <song-dir>/blueprint_skeleton.json` and
   `sketch_melody.py --song-dir <song-dir> --seeds` (`rhythm_menu.py` is memory only).
   Write `melody.json` (`schema: "melody/2"`): `rhythm_cells` maps name -> cell
   string (one duration per sung pitch group, `|` between bars, `r:<beats>`
   rest; bars sum to meter); each bar makes its own rhythm; returned lines
   change something; a cell covers the line's bars or a divisor. `lines` maps
   line id -> `{"rhythm": cell_name, "pitches": [...]}` (quoted JSON strings
   like `"1"`; one pitch per scanned syllable; nested list = melisma; extra
   melisma pitches over quarter-beat units fail). No `A`/`B`/`C` labels or
   default length, breath or ending. Fill and read the report:

   ```bash
   python3 <skill>/scripts/author_fill.py \
     --skeleton <song-dir>/blueprint_skeleton.json \
     --melody <song-dir>/melody.json --intake <song-dir>/intake.json \
     --out <song-dir>/fill.json
   ```

   `author_fill.py` validates counts, bar sums and cells, expands cells, adds
   no rest, writes `@line:a-b`, and prints report-only `[phrase review]` and
   `[mirror]` before saving. Read them; keep the hook, vary the tail. Revise
   `melody.json` before compile if needed. `--check` is a no-write debug
   preview, not an extra step.

5. Write the second voice, compile and inspect. Card:
   `python3 <skill>/scripts/craft_cards.py show second_voice_character`.
   Write `ins.json` (`schema: "ins/2"`): `cells` (at least two, 1-8 bars
   each) maps names to `degree:beats` strings (`1:1 b3:.5`) or `r:beats`
   rests, never ABC letters; `sections` maps every skeleton section id to a
   rule (`cell`, `on`: `all`, `instrumental`, `line_ends`, `line_heads`,
   `none`, `vocal_gaps`; `density` 1–4; optional `rest_bars`, `gap_min`,
   `gap_max`). `write_ins.py` checks maqam, bar sums, outro rest. Run:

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

   `compile_abc.py` writes `song.report.json`; `validate_and_inspect.py`
   writes compact `report.json` beside it (leaps, `bars`, `file_bars`,
   `style_audit`, `audit` HARD rows, `review_questions`). Fix each mechanical
   error in that data file and rerun that command. Same
   error at most twice, then return a failure line to `song` and stop. `audit`
   HARD rows, `review_questions`, craft and style rows are report-only: never
   gates; after a hard pass they never reopen a step. Never edit notes to
   raise a numeric row. No report row blocks packaging. A hard pass stops: when
   compile, validation and verify pass, package and stop.

6. Write `provenance.json` (`corpus_use.py init <song-dir>` writes `[]`;
   `import`/`record --out` appends), then
   `python3 <skill>/scripts/package_out.py --song-dir <song-dir> -o <song-dir>/out.zip`
   and report its absolute path. It reruns word and brief gates; history stays
   out unless `--include-history`.
   Passing mechanics is not acceptance.

## Worked half-line

`verse_1.L1` owns two 2/4 bars. `melody.json` uses a named cell:
`{"schema":"melody/2","rhythm_cells":{"half_line":"3/4 3/4 1/2 | 3/4 3/4 1/2"},"lines":{"verse_1.L1":{"rhythm":"half_line","pitches":["1","2","b3","2","1","5-"]}}}`.
`author_fill.py` writes both bars.

Each bar sums to 2 beats. Prosody reports weights, free fallback and heavy syllables;
report only, never a gate; never add notes to raise a melisma number.
`references/vocal_craft.md`.

## Gates

Mechanical facts block delivery; fix source and rerun. Craft, style, behavior,
prosody and reference rows are reports; `below` never blocks `--strict` or
packaging, no report row blocks packaging, mirror never blocks. Gate list:
`references/gates.md`.

## Full review

Set `"mode": "full_review"` in `brief.json` or pass `--full-review` to
`package_out.py`; adds owner pages and runs `paper.py check`, `form-plan`,
`plan`, `render`. Schemas: `references/inputs.md`, `references/paper.md`,
`references/blueprint_schema.md`, `references/metrics.md`.

## Ground rules

- You write form/tempo, pitches, named rhythm cells, rests and the second-voice
  map; tools count, expand, format and check. Missing fields stop named.
- Brief owns parameters, form plan owns form; never edit `song.abc`.
- `write_ins.py` expands `ins.json`; the second voice must play. Validation,
  craft and similarity rows are reports, not gates.
- `source.json` owns saved words; `provenance.json` records reuse; source
  may be copied, adapted, recorded.
- Stdlib only. `abc2midi` is optional: present gates notation; absent prints
  `NOTATION not checked (abc2midi missing)`.

**References:** `references/package.md`, `references/arrangement.md`,
`references/maqam.md`, `references/corpus.md`.
