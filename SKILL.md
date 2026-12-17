---
name: abc-score-writer
version: "0.3.10"
description: >-
  Compose a complete two-voice Arabic song score from a brief and a shape.
  The model writes the music; deterministic Python tools handle notation,
  bar sums, syllable alignment, maqam spelling and abc2midi validation. Use
  when the owner asks for a score, melody, song or .abc file through the
  brief, shape and paper loop. Do NOT use for editing an existing
  SheetSage2 transcription or for audio rendering.
---

# ABC Score Writer

Compose one sung bayt at a time, not a scale walked up and down. You write the
music. Python checks the notation. Never hand-write ABC and never edit
`song.abc`.

<!-- environment:start -->
The `song` agent owns the unattended run; this is the composer’s loop.
The skill lives at `.opencode/skills/abc-score-writer`. Run its scripts with
`python3 <skill>/scripts/paper.py ...`.
<!-- environment:end -->

The loop, in order. Every accepted value is in `references/inputs.md`.

1. `intake_lyrics.py --scan` — words to `lyrics_scan.json`.
2. `song_budget.py` — the room table and the tempo ceiling.
3. `brief.json` — parameters, duration, spine and style ledger.
4. `paper.py form-plan` — the bar budget per section.
5. `paper.py plan`, then `fill.json` — the music.
6. `validate_and_inspect.py --strict` — the card and `craft.json`.
7. `package_out.py` — `out.zip`.

Every song lives in one folder. `package_out.py` is the authority on what the
package needs:

- required: `lyrics.txt`, `source.json`, `lyrics_working.txt`, `brief.json`, `brief.md`,
  `shape.json`, `shape.md`, `form_plan.json`, `lyrics_scan.json`, `intake.json`,
  `blueprint_skeleton.json`, `fill.json`, `song.abc`, `song.report.json`,
  `song.validation.abc`, `record.json`, `record.md`, `read_back.json`,
  `read_back.md`, `provenance.json`.
- optional in the package: `plan.json`, `craft.json`.
- optional helpers, skipped without a note: `rhythm_menu.json`,
  `scaffold_fill.py`, `novelty_check.py`, `corpus_use.py`.

`provenance.json` is required; its value may be `[]` when nothing was reused.
Any other file in the folder, such as `budget.json`, travels in `16_work/`.

An unattended run also keeps `input.txt`, `style.txt`, `status.json` and
`RUN.md` there. The composer reads only `brief.json` and `lyrics.txt`.

`paper.py` owns the four owner pages: `brief.md`, `shape.md`, `record.md`,
`read_back.md`. Schema: `references/paper.md`.

## 1. Brief

Run the scan, then the room table, then write the brief. If
`lyrics_working.txt` is missing, copy `lyrics.txt` to it first; the scan reads
the working layout. In one unattended or claude.ai conversation you are also
the interpreter: choose the tempo from the room table, inside the owner's
range, before the brief, and record the reason in `assumptions`. After the
brief is written the tempo is fixed.

```bash
python3 <skill>/scripts/intake_lyrics.py --scan <song-dir>/lyrics_working.txt \
  -o <song-dir>/lyrics_scan.json
python3 <skill>/scripts/song_budget.py --lyrics <song-dir>/lyrics.txt \
  --scan <song-dir>/lyrics_scan.json --tempo 104 --meter 4/4 \
  --tempo-min 90 --tempo-max 115 --step 1 \
  --out <song-dir>/budget.json
```

The card prints the letters, the natural length, the ceiling, the bar budget
and one row per tempo: bars, seconds, fit, syllables per bar and beats per
syllable. `beats/syllable` is the room a syllable has; it is the honest answer
to whether the style can be melismatic. The table always holds the scan's
`bars_needed`; it has no planned-bar option. The slowest fitting tempo is
marked and named as `recommended_tempo`. If the chosen tempo does not fit,
the script exits 2 and names the slowest fitting tempo or says to widen the
range. If no tempo in the range fits, widen the range and record in
`assumptions` the old range, new range, chosen tempo and reason. The ceiling
is the hard maximum; a shorter song is normal. Never cut a line's bars to fit
the ceiling.

Read `brief.json`. `parameters` supplies key, maqam, meter and tempo; the key
is `meter`, never `metre`. `duration` carries the owner's range and the card's
`ceiling_seconds`, `natural_seconds` and `bar_budget`. `lines` names what the
words must carry; an `assumed` value carries its reason in `assumptions`. Do
not re-read the raw prompt or infer a build from free text. The song agent
requires all four parameters and a duration block before you start; a manual
flow with no interpreter may choose a missing tempo and write it back.

The brief carries a `spine`: the one sentence the style negotiation cannot
spend. `style_terms` is the ledger: every style word is kept, adapted,
scheduled or dropped, and each row carries its price. One row may cover a
group with `terms: ["...", "..."]` when the words share one fate. `targets`
holds the numbers behind the kept terms; an adapted term may name one, or may
say in its reason what is delivered instead. The table is
`references/style_targets.md`. `waivers` names a test or a declared target the
interpreter waived and why. A style word cannot disappear without a row.
`check-brief --require-style` makes the spine and the ledger mandatory for a
live run.

`paper.py check-brief` rejects a `max_seconds` above `ceiling_seconds`. The one
way past is `--allow-long "reason"`, which records the choice in the brief.

A brief line with an id (`B1`, `B2`, …) is the only citation the record may
use. `paper.py add brief` appends one line at a time.

## 2. Shape

Scan the words before you budget bars:

```bash
python3 <skill>/scripts/paper.py scan-lyrics <song-dir>
```

`lyrics_scan.json` gives each line's `est_bars`: the line's bar floor. A line
may take an extra bar; it may not take fewer. A section's `bars` / `vocal_bars`
must cover the sum. Trust the scan over a guess.

Check the arithmetic before a note: total time = bars × beats ÷ tempo. Start
from the brief's `bar_budget`. `duration.max_seconds` and the derived
`ceiling_seconds` are the wall; `min_seconds` is the owner's wish, and a shorter
song is fine. If the sum cannot fit the ceiling, move the tempo inside the
owner's range or widen the range with a recorded reason; never cut a line's
bars to fit the ceiling. The brief's tempo is fixed once written.

`shape.json` is the page the owner hears:

- section order, names and bar counts;
- `kind` for every section;
- `vocal_bars`, `instrumental_before`, `instrumental_after`;
- `copy_from` / `tag_from_bar` for a repeat or a changed tail;
- `meter_changes` for a metric break;
- `relations` (`R1`, `R2`, …), the things the shape must prove;
- `anchors` for opening, peak and return;
- `cut`, the material deliberately left out.

`paper.py add shape` edits one field at a time; `paper.py render` writes
`shape.md`. Anchors are bars, not adjectives.

## 3. Form plan

The form plan is mandatory. The lyric headers do not decide the form.

```bash
python3 <skill>/scripts/paper.py form-plan <song-dir>          # dry run
python3 <skill>/scripts/paper.py form-plan <song-dir> --apply  # write
```

The dry run reads the shape, re-scans the words, and prints the proposed
growth plus the total bars and seconds. It writes neither `form_plan.json` nor
`shape.json`. Read those lines: they say where your budget was short. Two
choruses with the same name get separate budgets; matching starts from the
section id or source.

The scan's per-line `est_bars` is the line's floor. `form_plan.json` carries
`line_bars`, the bar count for every lyric line. A section short of the sum of
its lines' budgets grows by the exact deficit; a section with extra vocal bars
distributes the surplus across its lines and records each count in `line_bars`.
No line is given fewer bars than its scan budget.

If the proposed growth would push the song past the brief's `ceiling_seconds`,
the command writes neither file and exits 2 naming the bars needed, the seconds
at the brief tempo, the ceiling, and the slowest tempo that fits or the
instruction to widen the range. The tempo is already fixed; do not raise it
here. Return to the brief for a fitting tempo or a longer duration with a
recorded reason: widen the range in `assumptions`, or write
`duration.allow_long` with `check-brief --allow-long "why"`. Never cut a
line's bars to fit the ceiling. If the brief already carries a non-empty
`duration.allow_long`, the growth is written and recorded as today.

Once the dry run is right, `--apply` writes `form_plan.json` and mirrors the
delta into `bars` and `shape.json`. It never writes density or intensity;
`paper.py check` proves the plan still matches the shape.

Then commit the musical plan before a note:

```bash
python3 <skill>/scripts/paper.py plan <song-dir>
```

It writes `plan.json` with every section and line. Fill each section's
`texture`, `voices` and `second_voice`; each line's `cadence` and `end_degree`;
the hook and the climax with its `prepared_by`. A section's `mean_pitch` is
optional: state it when you mean it, leave it `null` when you do not.
`paper.py check --require-plan` validates it; `validate_and_inspect.py --plan
plan.json` then measures the score against it.

## 4. Words

`lyrics.txt` is the source. `lyrics_working.txt` is your layout. If the working
file is missing, copy the source to it before the first scan; edit only the
working file. The word sequence is fixed; tags, punctuation, line breaks and
whitespace are free. Rename or add a section tag and split a line, but never
reorder, move, copy, add or delete a word.

```bash
python3 <skill>/scripts/check_lyrics.py <song-dir>
```

Tashkeel is text, not layout. A re-typed mark does not block delivery; the
check names the word and shows both spellings so you can restore it.

`intake_lyrics.py --scan lyrics_working.txt -o lyrics_scan.json` outputs
line ids, syllables, roles, estimated bars, seconds and a `prosody` card
(weights, metre/foot cuts, free fallback, rhythm A/B/C). Its line ids are the
plan's line ids. It builds no form. `est_bars` and counts ignore tempo;
`seconds` use tempo 80 until the brief sets one. Re-run after layout changes;
`form-plan` reads it. `line_plan.py`, run with `--line-plan
plan`, adds a start, breath, ending and rhythm settings per line; foot cuts
guide the breath. Use it for foot cuts and heavy syllables, choose
settings by section, and never add notes to raise a melisma number. It is a
card, never a gate.

Intake spreads a section's vocal bars over its lines by the plan's
`line_bars` (or the scan's `est_bars` for an older plan). It records each
line's count in `intake.json` under `line_bars` and builds the skeleton's
`@line` ranges from that count; a 5-bar line keeps five bars. If a line is
given fewer bars than its budget, or the form has fewer vocal bars than the
sum of its line budgets, intake prints the line and budget, writes the
skeleton for inspection, and exits 1. Fix the form plan and rerun. There is no
density waiver; `--strict-density` is still accepted as a compatibility no-op.
Reserving an answer bar on top of the scan budget is not built in this
release.

## 5. Write

Build the mechanical skeleton, then write the music.

Five ear tests will judge the score, and every one is a hard gate under
`--strict`. Write toward them from the first bar; `references/gates.md` has the
full list and the fix for each.

- phrasing: every sung verse or chorus of 8+ bars stops for a full bar;
- tessitura: the chorus lifts by 3 st, or the last section moves 2 st from the
  first;
- variation: 0.28 distinct bar patterns, 3 cadence types, one returning cell
  with a changed tail or pitch;
- counterpoint: every non-final sung section of 8+ bars has a 3-pitch
  instrument phrase;
- climax: one unique peak, 2 st above the next bar or prepared by a thinning
  bar.

Natural length:

```bash
python3 <skill>/scripts/paper.py form-plan <song-dir> --apply
python3 <skill>/scripts/intake_lyrics.py --in lyrics_working.txt \
  -o intake.json --skeleton blueprint_skeleton.json \
  --form-plan form_plan.json --brief brief.json --line-plan plan
```

Intake writes `line_bars` for every line and the skeleton carries the same
number of `@line` bars; a short form exits 1 and there is no density waiver.
The tempo is the brief's, and it stays.

Change the skeleton's meter, bars and `syl` freely; there are no default
targets or `ch` keys.

`fill.json` takes `voc` and `ins` rows in `degree:beats` grammar
(`references/blueprint_schema.md`). One motif can carry an instrumental line.
The bar’s `syl` range gives its syllable count; it is not always 3, 4 or 2.
Write one degree string per line in `lines.json`, then cut it into bars:

```bash
python3 <skill>/scripts/author_fill.py --skeleton blueprint_skeleton.json \
  --lines lines.json --out fill.json --derive-syl --intake intake.json
```

`author_fill.py` cuts each string using the skeleton's per-line bars. One
degree string per line is the rule: a 5-bar line needs five bar cells, a
string that stops before its last bar is an error naming the missing bar, and
a hand-written generator must read the skeleton's bars rather than hardcode a
fixed bar count. This is a 5-bar line, one cell per owned bar:

```json
{"verse_1.L1": "1:1 2:1 | 1:1 2:1 | 1:1 2:1 | 1:1 2:1 | 1:1 2:1"}
```

When `--intake` carries a `line_plan`, `author_fill.py` consumes it. A planned
inner breath becomes a rest at the planned syllable boundary (a written rest
there is kept as written; otherwise insert up to `max_beats`). A `rest:<b>`
ending reserves at least `b` trailing rest beats in the line's last bar;
`hold` and `run` endings add no forced rest. A planned rest the bar has no
room for is an error naming the line and bar; it is never dropped. `--breath`
stays as a legacy flag and is not the normal path.

Write `ins` once. If only the vocal changes, re-run with
`--merge old_fill.json`: it keeps `ins`, `ch`, `syl` and meta and replaces the
`voc` of the lines you pass.

Optional: `scaffold_fill.py blueprint_skeleton.json` writes a blank per-bar
grid. Check with `compile_abc.py ... --check-fill` before a full compile.
Hand-write a bar only to override it.

When a bar needs a model, open `assets/example_craft_fill.json`: it is a small
score that passes all five ear tests, keeps a returning cell with a changed
tail, and ends each sung section on a full-bar answer. The shipped
`assets/example_fill.json` teaches the grammar only.

Before you cut a line into bars, you can look at the shapes the corpus uses at
this meter and syllable count. This step is optional; nothing in the loop
requires the file.

```bash
python3 <skill>/scripts/rhythm_menu.py --skeleton blueprint_skeleton.json \
  --out rhythm_menu.json
```

`rhythm_menu.json` lists, for every sung bar, the real bar rhythms from the
corpus with the same syllable count, most common first. Copy one, bend it, or
ignore it; nothing scores the result. The card also prints how many corpus bars
use that count. A count the corpus barely uses is still shown, with its count,
and never blocked.

Durations are quarter-note beats; use grid fractions `1/8`, `1/4`,
`1/2`, `3/4`, `1`, `3/2`. A decimal rounds to 1/64, so `3 × .33` is `63/64`
and the bar is short. `1/3` and `1/11` are exact but off-grid; use a tie or the
nearest grid value.

While you write, answer these five questions. Each is a rule, not a review
note:

1. **Stop.** End each line with a rest or a hold. The ear hears a line end only
   when the voice stops.
2. **Height.** Give sections different medians, peaks or density. If nothing
   is higher, nothing is a chorus.
3. **Return.** State a cell, then change its tail. A repeated opening is
   recognition; an identical repeat is a photocopy.
4. **Second line.** Leave bars where the oud speaks alone. An instrument under
   every syllable is a carpet, not a conversation.
5. **Peak.** Put the peak where the shape says. A peak the listener cannot
   find is not a peak.

Then subtract: remove notes that only decorate. Keep the bayt.

Override `syl` when the words ask for it. A repeated chorus follows its
source bar for bar unless the shape asks for a new tail; `--recompose` or
`"recompose": true` gives it its own bars.

If you reuse a phrase-bank shape, list and import it with
`scripts/corpus_use.py`. Optional when you reuse nothing; put the receipt in
`provenance.json`. Details are in `references/corpus.md`.

## 6. Inspect

```bash
python3 <skill>/scripts/compile_abc.py --skeleton blueprint_skeleton.json \
  --fill fill.json -o song.abc --intake intake.json \
  --report song.report.json --validation-out song.validation.abc --strict
python3 <skill>/scripts/validate_and_inspect.py song.abc \
  --report song.report.json --validation song.validation.abc \
  --craft-out craft.json --plan plan.json --strict
```

`craft.json` is the measured craft report — phrasing, tessitura, variation,
counterpoint, climax — and the read-back source.
Variation is a hard gate: distinct bar patterns >= 0.28, 3 cadence types, and
at least one returning cell with a changed tail or pitch.
`--plan plan.json` measures the score against its committed numbers.
`novelty_check.py song.abc` is an optional source-match receipt, never a gate.
Save each pass under `16_work/`.

The default card and `--verbose` are technical: bar count, errors, sections,
evidence. `--reviewer` adds corpus bands, p50s and the target comparison;
bands never gate a score.

Fix every hard gate in `references/gates.md`: the inspector’s `voice`,
`bar_count`, `native_format` and any `abc2midi` error/warning. Everything else
is a report. Do not invent a target.

Change the smallest unit — one bar, one motif, one reference — then recompile.
Never patch `song.abc`.

## 7. Read-back and record, then deliver

The loop is numbered: compile -> craft report and plan check -> revise the
named unit -> recompile, up to three passes. Do not package after a craft
`FAIL`, or after an unwaived target failure, unless the interpreter waived it
in the brief with a reason.

Run the measured read-back:

```bash
python3 <skill>/scripts/paper.py measure-readback <song-dir> --craft craft.json
```

It writes the five answers from §5 with the measured numbers and one sentence
each. The stop answer carries a per-line table with the fields `syllables`,
`sung_beats`, `box_beats` and `leftover_beats`. It is a mirror for the
reviewer, never a gate or a target, and a leftover is not called a breath. Add
`explain` only to a failed answer. `record.json` names the bars the owner can
check, and what you kept and dropped. The minimum is one entry at
each anchor the shape names (opening, peak, return); `serves` may be `-`, and
more is optional. Render and check:

```bash
python3 <skill>/scripts/paper.py render <song-dir>
python3 <skill>/scripts/paper.py check <song-dir> --craft craft.json
python3 <skill>/scripts/check_lyrics.py <song-dir>
```

`validate_and_inspect.py --contour` prints a low/mid/high sparkline and
`--matrix` a same/different block. Both are reviewer views, never gates.

Package after the last clean check:

```bash
python3 <skill>/scripts/package_out.py --song-dir <song-dir> -o <song-dir>/out.zip
```

The archive uses the fixed slot order. `14_provenance.json` is the reuse
ledger: a list from `corpus_use.py`, or `[]` when nothing was reused. A `{}`
there is refused. `15_trace.jsonl` names every packaged file with its size and
sha256, plus the skill version and the input hashes; `16_work/` carries every
file you wrote that is not a slot, your own scripts included. Present the
absolute path of `out.zip`. Do not rezip after a report.

## Corpus and reuse

The corpus is source material: copy, adapt, remix and reuse it. Intake no
longer prints seeds or p50s by default; `--reviewer` shows them. Record reuse
with `scripts/corpus_use.py`; details: `references/corpus.md`.

## Ground rules

- The model writes pitch; the tools measure and cut bars.
- The brief owns parameters; the shape owns form.
- Never hand-write or edit `song.abc`.
- Stdlib only. `abc2midi` is optional: when present it gates notation; when
  absent the card says `NOTATION not checked (abc2midi missing)`. Do not
  install packages; a local host that wants the check follows the README in
  the repository.

**References:** `references/inputs.md` (every accepted plan and fill value),
`references/paper.md` (the four artifacts and the brief schema),
`references/gates.md` (hard gates), `references/vocal_craft.md` (craft),
`references/metrics.md` (measurements), `references/blueprint_schema.md` (fill
and form schema), `references/maqam.md` (degrees), `references/corpus.md`
(source and reuse), `assets/` (examples).
