---
name: abc-score-writer
metadata:
  version: "0.3.18"
description: >-
  Compose a two-voice Arabic song from lyrics and deliver the ABC score,
  validation report and zip package. Use when asked to write or package a
  lyric-driven song, melody or .abc score. Not for SheetSage2 transcription
  or audio.
---

# ABC Score Writer

Compose one sung bayt at a time, not a scale walked up and down. You choose;
Python counts, expands and packages. Never hand-write ABC or edit `song.abc`.

Roles: the model chooses and explains the music; Python counts, budgets,
formats and checks; the independent judge reports to the owner after
packaging. Craft cards are expected standards, not gates or templates.

<!-- environment:start -->
The `song` agent owns the unattended run; this is the composer’s loop at
`.opencode/skills/abc-score-writer`. Run scripts as
`python3 <skill>/scripts/paper.py ...`.
<!-- environment:end -->

## Default loop

Every song lives in one folder. Run the steps in order.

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

   Use the owner's numbers; 2/4 at 72 BPM, 60–150 BPM is only an example.
   `paper.py init`/`add brief` create optional paper (`references/paper.md`).
   `brief.json`: `parameters` (`key`, `maqam`, `meter`, `tempo`), `duration`
   (`min_seconds`, `max_seconds`, `ceiling_seconds`, `natural_seconds`,
   `bar_budget`), `spine`, `lines` (`id`, `role`, `text`), `targets`,
   `style_terms` rows (`term`/`terms`, `status` kept/adapted/scheduled/dropped,
   `target`, `where`, `why`, `replaced_by`; four behavior keys are
   observation-only; every row needs `where` or `why`; name every `style.txt`
   phrase honestly, adapting or dropping with what is delivered instead of
   marking `kept` to pass a gate), `assumed` + `assumptions` (`field`,
   `value`, `why`). Choose meter/tempo from poem and style (2/4 normal, 4/4
   valid; use `meter`, never `metre`).
   `ceiling_seconds` is the one hard ceiling; a failed fit prints one `TRADE`
   card: widen range, longer ceiling, or priced lines.

3. Get the form and tempo options, then choose. `arrange.py options`
   writes the fit table only; it picks no default form or tempo:

   ```bash
   python3 <skill>/scripts/arrange.py options --song-dir <song-dir> \
     --tempo-min <owner-min> --tempo-max <owner-max> \
     --max-seconds <owner-max-seconds>
   ```

   Run `craft_cards.py init --song-dir <song-dir>` and `craft_cards.py show meter_tempo_choice small_chorus_lift breath_and_answer`; answer in
   `16_work/craft_decisions.json` before writing or give one departure reason.
   `arrangement_options.json` lists `poem`, `poem_interludes` and
   `poem_breath` (one priced full-bar vocal rest per long verse/chorus); add
   `--air-policy couplet` or `--air-policy line` to price full-bar
   `answer_bars` after every couplet or every lyric line, with
   `ceiling_use_pct` on each tempo row. Write `arrangement.json`: `sections`
   (`id`, `name`, `kind`, `cue`, `lines` as `[first,last]` + `line_bars` map
   keyed by every line id, optional `answer_bars` map for full-bar answers
   after chosen lines, or `bars`), `meter`, `tempo`, `tempo_min`, `tempo_max`,
   `step`, `max_seconds`. A line below its floor needs `"trade": {"kind":
   "shorter_line", "reason": "...", "line_bars": {...}, "cost":
   {"beats_per_syllable": ...}}`; prefer no trade. Then run:

   ```bash
   python3 <skill>/scripts/arrange.py apply --song-dir <song-dir> --engine <skill-folder>
   ```

   `apply` validates, re-tags `lyrics_working.txt`, checks words, scans and
   writes `form_plan.json`, `budget.json`, `intake.json`,
   `blueprint_skeleton.json`, trade and tempo. Update `style_terms`/targets.
   Fallback: `intake_lyrics.py --in <song-dir>/lyrics_working.txt -o
   <song-dir>/intake.json --skeleton <song-dir>/blueprint_skeleton.json
   --default-form`.

4. Write the melody and rhythm. `sketch_melody.py --song-dir <song-dir>`
   prints an options card only: degrees, syllable/bar boxes and prosody
   weights (memory only, not a target), breath opportunities, one `melody/2`
   cell with rests, returned-line advice; writes no `melody.json`. Run
   `craft_cards.py show bar_rhythm changed_return short_syllabic_values pitch_motion`; answer in the record before writing. Optional raw material:
   `rhythm_menu.py --skeleton <song-dir>/blueprint_skeleton.json` and
   `sketch_melody.py --song-dir <song-dir> --seeds` (two labeled seeds; copy,
   bend or ignore). Write `melody.json`
   (`schema: "melody/2"`): `rhythm_cells` map name -> cell string (one
   duration per sung pitch group, `|` between bars, `r:<beats>` rest; every
   bar sums to meter); each bar makes its own rhythm where words allow; a
   returned line changes something; a cell covers the line's bars or a divisor
   of them; `lines` map line id -> `{"rhythm": cell_name, "pitches": [...]}`
   with one pitch per scanned syllable (nested list = melisma; its duration
   splits into equal quarter-beat units, remainder to earlier pitches). No
   `A`/`B`/`C` labels or default length, breath or ending. Dry-run counts
   without writing:
   `python3 <skill>/scripts/author_fill.py --skeleton <song-dir>/blueprint_skeleton.json --melody <song-dir>/melody.json --intake <song-dir>/intake.json --check`.
   Read its report-only `[phrase review]` block: within-line repeat/step/leap
   shares, `step-walk` lines, and similarity of returning lyric lines (keep the
   head/hook, vary the tail). The phrase reminder asks for a short hook first,
   some lines starting with a rest/pickup, a repeated pitch then a leap, and a
   returning hook that stays recognizable.

5. Fill, write the second voice, compile, inspect and audit:

   ```bash
   python3 <skill>/scripts/author_fill.py \
     --skeleton <song-dir>/blueprint_skeleton.json \
     --melody <song-dir>/melody.json --intake <song-dir>/intake.json \
     --out <song-dir>/fill.json
   ```

   `author_fill.py` expands cells, checks counts and bar sums, inserts no rest,
   and writes `@line:a-b`.

   Run `craft_cards.py show second_voice_character`; answer in
   `16_work/craft_decisions.json` before writing or give one departure reason.
   Write `ins.json` (`schema: "ins/2"`): `cells` map of at least two named
   cells (each one to eight bars) and `sections` rules per skeleton section
   (`cell`, `on`: `all`, `instrumental`, `line_ends`, `line_heads`, `none`,
   `vocal_gaps`; `density` 1–4; optional `rest_bars`; for `vocal_gaps`,
   optional `gap_min`/`gap_max` beats to choose gaps by length). Run
   `write_ins.py --dry-run` first to see placement and the instrument
   repetition summary (active bars, distinct bar strings, most repeated
   share). Run:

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
     --max-seconds 300 --maqam <maqam> --brief <song-dir>/brief.json
   ```

   `write_ins.py` checks maqam, bar sums and final outro rest.
   `validate_and_inspect.py` writes compact `report.json` (leaps, observations,
   `bars`, `file_bars`, `style_audit`); `audit_score.py` prints HARD rows and
   observation bands (fix HARD; bands are advice, not laws).

6. Review before packaging. Fix hard mechanical errors from compile and
   `validate_and_inspect.py --strict`. Read the compact report's `review` block
   and `review_questions` and the audit's `REVIEW (questions, not gates)` list:
   ceiling use, line-gap air, returning-line similarity, step-walk lines,
   instrument repetition, final-line peak, dropped style words. They are
   questions, not gates: if one points to a real musical problem, reopen the
   station that owns it; if you leave it alone, say why in an optional plain
   `16_work/revision.md`. Do not re-edit notes just to raise a numeric row;
   craft and style rows are mirrors for the owner and judge. Never blocks
   packaging; no report row is a gate.

7. Write `provenance.json` (`corpus_use.py init <song-dir>` writes `[]`;
   `import`/`record --out` appends), then
   `python3 <skill>/scripts/package_out.py --song-dir <song-dir> -o <song-dir>/out.zip`
   and report its absolute path. After packaging (single-agent/claude.ai),
   use `references/judge.md`; write `judge.md` beside `out.zip` with
   `**Review mode:** self-review (same agent)`. Never call it independent.
   Passing mechanics is not acceptance; never blocks delivery or done, never
   passed to composer.

## Worked half-line

`verse_1.L1` owns two 2/4 bars. `melody.json` uses a named cell:
`{"schema":"melody/2","rhythm_cells":{"half_line":"3/4 3/4 1/2 | 3/4 3/4 1/2"},"lines":{"verse_1.L1":{"rhythm":"half_line","pitches":["1","2","b3","2","1","5-"]}}}`.
`author_fill.py` writes:

`{"fill":{"verse_1":[["1:3/4 2:3/4 b3:1/2","rest",null,"@verse_1.L1:1-3"],["2:3/4 1:3/4 5-:1/2","rest",null,"@verse_1.L1:4-6"]]}}`

Each bar sums to 2 beats. The prosody card reports weights, metre/foot cuts,
free fallback and heavy syllables; it is a report, never a gate; never add
notes to raise a melisma number. `references/vocal_craft.md`.

## Gates

Mechanical facts block delivery: fix the source, then rerun the tool. Craft
rows, style observations, behavior rows, prosody and reference bands are
reports; `below` never blocks `--strict` or packaging. Gate list: `references/gates.md`.

## Full review

Set `"mode": "full_review"` in `brief.json` or pass `--full-review` to
`package_out.py`; it adds `brief.md`, `shape.json`/`shape.md`, `plan.json`,
`record.json`/`record.md`, `read_back.json`/`read_back.md`, `craft.json`,
`song.report.json`, runs `paper.py check`, and accepts `paper.py form-plan`,
`plan`, `render`. Schemas: `references/inputs.md`, `references/paper.md`,
`references/blueprint_schema.md`; measures: `references/metrics.md`.

## Ground rules

- You write form/tempo, pitches, named rhythm cells, rests and second-voice
  cells/map; tools count, expand, format and check. Missing fields stop named.
- Brief owns parameters, form plan owns form; never edit `song.abc`.
- `write_ins.py` expands `ins.json`; the second voice must play. Audit and
  similarity are reports, not gates.
- `source.json` owns saved words; `provenance.json` records reuse receipts;
  source material may be copied, adapted, recorded.
- Stdlib only. `abc2midi` is optional: present gates notation; absent prints
  `NOTATION not checked (abc2midi missing)`.

**References:** `references/package.md` (slots), `references/arrangement.md`
(form, melody, second voice, audit), `references/inputs.md`, `references/paper.md`,
`references/vocal_craft.md`, `references/metrics.md`,
`references/blueprint_schema.md`, `references/maqam.md`, `references/corpus.md`.
