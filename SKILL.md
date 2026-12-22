---
name: abc-score-writer
metadata:
  version: "0.3.24"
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

Runtime reading is small: `SKILL.md`, the song folder, and
`python3 <skill>/scripts/step_card.py <brief|arrange|melody|second_voice|validate|package>`.
Each card is the contract for that stage. Do not read `references/` or
`scripts/` during a normal run; reference pages are for maintainers. Command
output is capped at 4,000 characters; full detail stays in the named report
file. Do not pass `--verbose` or `--json` in a normal run.

Every song lives in one folder. Run in order.

1. Save the source words verbatim:
   `python3 <skill>/scripts/save_lyrics.py <song-dir> --from <song-dir>/input.txt`.
   Never retype `lyrics.txt`.

2. Scan the working words, check the room table, write `brief.json`:

   ```bash
   python3 <skill>/scripts/intake_lyrics.py --scan <song-dir>/lyrics_working.txt \
     -o <song-dir>/lyrics_scan.json
   python3 <skill>/scripts/song_budget.py --lyrics <song-dir>/lyrics.txt \
     --scan <song-dir>/lyrics_scan.json --tempo <owner-tempo> \
     --meter <owner-meter> --max-seconds <owner-max-seconds> \
     --tempo-min <owner-min> --tempo-max <owner-max> --step 1 \
     --out <song-dir>/budget.json
   ```

   Use the owner's numbers (e.g. 2/4, 72 BPM, 60–150). The interpreter owns
   this first room table and writes `brief.json`: `parameters` (`key`, `maqam`,
   `meter`, `tempo`), `duration` (`min_seconds`, `max_seconds`,
   `ceiling_seconds`, `natural_seconds`, `bar_budget`), `spine`, `lines` (`id`,
   `role`, `text`), `targets`, `style_terms` rows (`term`/`terms`, `status`
   kept/adapted/scheduled/dropped, `target`, `where`, `why`, `replaced_by`;
   name every `style.txt` phrase, never mark `kept` to pass a gate),
   `assumed` (a list of field names) and `assumptions` (`field`, `value`,
   `why`; give `maqam`/`key` a musical reason from poem and style).
   Choose meter/tempo from poem and style (2/4 normal, 4/4 valid; `meter`,
   never `metre`). `ceiling_seconds` is the one hard ceiling; a failed fit
   prints one `TRADE` card: widen range, longer ceiling, or priced lines.

3. `arrange.py options` writes the fit table; it picks no default:

   ```bash
   python3 <skill>/scripts/arrange.py options --song-dir <song-dir> \
     --tempo-min <owner-min> --tempo-max <owner-max> \
     --max-seconds <owner-max-seconds>
   ```

   If running before a finished brief, pass `--meter 2/4` (or `4/4`).
   `arrangement_options.json` lists `poem`, `poem_interludes`, `poem_breath`
   and `--air-policy couplet|line` prices full-bar `answer_bars` after lines;
   pick the one policy/form the song needs. Default is compact; `--full` writes
   the complete option dump.
   Show the form cards once:
   `python3 <skill>/scripts/craft_cards.py show meter_tempo_choice small_chorus_lift breath_and_answer`.
   Write `arrangement.json`: `sections` (`id`, `name`, `kind`, `cue`, `lines`
   as `[first,last]` + `line_bars` map keyed by every line id, optional
   `answer_bars` map, or `bars`), `meter`, `tempo`, `tempo_min`, `tempo_max`,
   `step`, `max_seconds`. A line below its floor needs `"trade": {"kind":
   "shorter_line", "reason": "...", "line_bars": {...}, "cost":
   {"beats_per_syllable": ...}}`; prefer no trade. The section `id` must match
   the scan key derived from the section name. Then:

   ```bash
   python3 <skill>/scripts/arrange.py apply --song-dir <song-dir> --engine <skill-folder>
   ```

   `apply` validates, re-tags `lyrics_working.txt`, writes `form_plan.json`,
   updates `budget.json`, `intake.json`, `blueprint_skeleton.json`, trade and
   tempo; update `style_terms`/targets so scheduled sections use the arranged
   ids. The interpreter sets the starting tempo from the budget; `apply` may
   fit it inside the owner's range and records the change in assumptions.
   Fallback: `intake_lyrics.py ... --default-form`.

4. Write the melody and rhythm. `sketch_melody.py --song-dir <song-dir>`
   prints the compact options card only (degrees, boxes, prosody weights, word
   ends, breaths, cell example, return advice); it writes no `melody.json` and
   prints no cards. A box counts syllables, not a rhythm. Write each bar's
   durations from its own words: stressed syllables and word endings may take
   more time; a rest of 1-3 quarter beats may sit at any word end. Show the
   melody cards once:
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
   `[phrase review]` and `[mirror]`. Read them; keep the hook, vary the tail.
   Revise `melody.json` and rerun if a real problem appears. `--check` is an
   optional draft preview; no separate dry-run pass is needed.

5. Write the second voice, compile and inspect. Show the second-voice card:
   `python3 <skill>/scripts/craft_cards.py show second_voice_character`.
   Write `ins.json` (`schema: "ins/2"`): `cells` (at least two, 1-8 bars) and
   `sections` rules (`cell`, `on`: `all`, `instrumental`, `line_ends`,
   `line_heads`, `none`, `vocal_gaps`; `density` 1–4; optional `rest_bars`;
   `gap_min`/`gap_max` for `vocal_gaps`). `write_ins.py` checks maqam, bar
   sums and outro rest; `--dry-run` is an optional placement preview. Run:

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

   `validate_and_inspect.py` writes compact `report.json` (leaps, observations,
   `bars`, `file_bars`, `style_audit`, `audit` HARD rows and
   `review_questions`). Fix hard errors from compile/validation. Read the
   `audit` HARD rows (duration, maqam, final tonic; report-only, same policy
   as before) and the `review_questions`; questions, not gates. If one points
   to a real problem, reopen the owning step; otherwise leave it. Do not
   re-edit notes to raise a numeric row; craft and style rows are owner
   mirrors. No report row blocks packaging.

6. Write `provenance.json` (`corpus_use.py init <song-dir>` writes `[]`;
   `import`/`record --out` appends), then
   `python3 <skill>/scripts/package_out.py --song-dir <song-dir> -o <song-dir>/out.zip`
   and report its absolute path. `package_out.py` reruns the word and brief
   gates; local history stays out of the zip unless `--include-history` is
   requested. Passing mechanics is not acceptance.

## Worked half-line

`verse_1.L1` owns two 2/4 bars. `melody.json` uses a named cell:
`{"schema":"melody/2","rhythm_cells":{"half_line":"3/4 3/4 1/2 | 3/4 3/4 1/2"},"lines":{"verse_1.L1":{"rhythm":"half_line","pitches":["1","2","b3","2","1","5-"]}}}`.
`author_fill.py` writes:

`{"fill":{"verse_1":[["1:3/4 2:3/4 b3:1/2","rest",null,"@verse_1.L1:1-3"],["2:3/4 1:3/4 5-:1/2","rest",null,"@verse_1.L1:4-6"]]}}`

Each bar sums to 2 beats. Prosody reports weights, free fallback and
heavy syllables; it is a report, never a gate; never add notes to raise a
melisma number. `references/vocal_craft.md`.

## Gates

Mechanical facts block delivery: fix the source, then rerun the tool. Craft,
style, behavior, prosody and reference rows are reports; `below` never blocks
`--strict` or packaging, no report row blocks packaging, and the mirror report
never blocks delivery. Gate list: `references/gates.md`.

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
- Craft cards are advisory; there is no decision-record file.
- `source.json` owns saved words; `provenance.json` records reuse;
  source material may be copied, adapted, recorded.
- Stdlib only. `abc2midi` is optional: present gates notation; absent prints
  `NOTATION not checked (abc2midi missing)`.

**References:** `references/package.md`, `references/arrangement.md`,
`references/inputs.md`, `references/paper.md`, `references/vocal_craft.md`,
`references/metrics.md`, `references/blueprint_schema.md`, `references/maqam.md`,
`references/corpus.md`.
