# Arrangement: form, melody options, second voice and audit

The default loop keeps arithmetic and checking in code and the small creative
choices in the model. The lyric tags are where the words were, not the shape
the song must take.

| Tool | Input | Output |
|---|---|---|
| `arrange.py options` | `lyrics.txt`, `brief.json`, time limit | `arrangement_options.json`: fit table and options; no choice is made |
| model writes `arrangement.json` | options table, brief, lyric lines | chosen form, tempo, per-line `line_bars` map per section and cues, optional shorter-line trade |
| `arrange.py apply` | `arrangement.json`, `lyrics.txt`, `brief.json` | re-tagged `lyrics_working.txt`, `lyrics_scan.json`, `budget.json`, updated `brief.json`, `form_plan.json`, `intake.json`, `blueprint_skeleton.json` |
| `sketch_melody.py` | `lyrics_scan.json`, `blueprint_skeleton.json`, `brief.json` | printed options card only; writes no `melody.json` |
| model writes `melody.json` | card, blank boxes | `melody/2`: pitches, named rhythm cells, explicit rests |
| `author_fill.py` | skeleton, `melody.json`, intake | exact vocal bar cells in `fill.json` |
| model writes `ins.json` | skeleton, brief | `ins/1`: motif, answer, one rule per section |
| `write_ins.py` | `ins.json`, skeleton, `fill.json`, brief | the `ins` cells of `fill.json` |
| `audit_score.py` | one or more `.abc` files and `assets/benchmark_profile.json` | HARD/FEEL table; optional `--json` and `--brief` |

## Arrange: options then model choice

```bash
python3 scripts/arrange.py options --song-dir song \
  --tempo-min 90 --tempo-max 110 --max-seconds 299
# read song/arrangement_options.json; write song/arrangement.json yourself
python3 scripts/arrange.py apply --song-dir song --engine .
```

`options` computes every fitting preset/knob combination and the slowest
fitting tempo for each. It writes `arrangement_options.json` with line floors,
candidate sections, tempos, bar counts, durations and priced shorter-line
trades. It writes no `arrangement.json` and selects no default. Use `--preset`
as a filter (`all` is the default, or one of `plain`, `epic_arc`).

The model writes `arrangement.json`. It may pick one option or write another
valid section map and tempo inside the shown range. Every sung section needs
`id`, `name`, `kind`, `cue`, `lines` and a `line_bars` object mapping every
line id in that section to its own bar count; an instrumental section needs
`bars`. The top level needs `meter`, `tempo`, `tempo_min`, `tempo_max`,
`max_seconds` and `step`. A section-wide integer `line_bars` is refused.
If any line in a `line_bars` map is below `line_floors`, include the explicit
trade naming every cut line and its cost:

```json
"trade": {"kind": "shorter_line", "reason": "the model chose shorter chorus lines for this poem",
          "line_bars": {"chorus_1.L1": 4, "chorus_1.L2": 4},
          "cost": {"beats_per_syllable": 1.02}}
```

`apply` refuses a missing choice, a tempo outside the stated range, a gap or
reorder of lyric lines, a missing section field, or a shorter line without that
trade. It writes the form plan, budget, intake and skeleton, re-tags only the
working copy, checks the words, and records any tempo assumption and the exact
`shorter_line` bars and cost. `intake_lyrics.py --default-form` stays as the
literal-tag fallback.

### `arrangement.json`

```json
{"schema": "arrangement/1", "preset": "epic_arc", "meter": "4/4",
 "tempo": 104, "tempo_min": 90, "tempo_max": 110, "step": 1,
 "max_seconds": 299,
 "sections": [
   {"kind": "intro", "name": "Intro", "id": "intro",
    "lines": [1, 2], "line_bars": {"intro.L1": 5, "intro.L2": 5},
    "lead_bars": 4,
    "cue": "single clean oud | close-mic'd, plate reverb, short decay"},
   {"kind": "chorus", "name": "Chorus 1", "id": "chorus_1",
    "lines": [9, 12],
    "line_bars": {"chorus_1.L1": 4, "chorus_1.L2": 4},
    "cue": "..."},
   {"kind": "interlude", "name": "Interlude 1", "id": "interlude_1",
    "bars": 4, "cue": "..."}]}
```

- `lines` is a 1-based inclusive pair of sung lyric lines. Every lyric line
  must appear once, in order; `apply` refuses a gap or a reorder.
- `line_bars` is an object keyed by line id, one positive integer per line in
  the section, with exact coverage and no unknown ids. A value below the scan
  floor needs the explicit `trade` with `line_bars` naming that line and its
  cost; `apply` keeps the chosen bars, never clips them silently, and records
  the exact bars and beats-per-syllable cost.
- `lead_bars` / `tail_bars` add instrumental bars to a sung section; `bars`
  sizes an instrumental section. The section `id` must match the scan's section
  key (for example `chorus_1.L1`), or `apply` names the mismatch.
- `apply` re-tags only `lyrics_working.txt`; `lyrics.txt` and `source.json`
  are never touched, and `check_lyrics.py` must pass.

### Length and the brief

`apply` writes `parameters.meter` and `parameters.tempo`, records the tempo in
`assumptions` when it changed, and puts the arranged form's bars in
`duration.bar_budget`. The owner's maximum is the one hard ceiling, stored in
`budget.json` as `ceiling_seconds` and copied to the brief's `max_seconds` and
`ceiling_seconds`; the lyric-derived window is an informational reference.
`arrange.py apply` regenerates `budget.json` with the hard ceiling and the
arranged `line_bars`, and records a shorter-line trade with the exact line bars
and `cost.beats_per_syllable`. `paper.py check-brief` recomputes from the scan,
refuses a brief ceiling higher than `budget.json`, and validates the trade.

After `apply`, update `brief.json` style rows so `scheduled` and `adapted`
rows name the real arranged sections and the declared targets match what the
arrangement can deliver. `audit_score.py --brief` prints a `STYLE` warning for
a dropped word or a row with no recorded delivery. `check-brief` stays the
validator.

## Melody options, pitches and rhythm cells

```bash
python3 scripts/sketch_melody.py --song-dir song
```

The card prints the maqam degrees, each line's syllable count and bar boxes,
the `melody/2` shape, and register/cadence choices to use or ignore. It writes
no `melody.json` and picks no contour. The model writes `melody.json`:

```json
{"schema": "melody/2",
 "rhythm_cells": {
   "verse_a": "3/4 3/4 1/2 | 3/4 3/4 1/2",
   "chorus_a": "1/2 1/2 1/2 1/2 | 1/2 1/2 1/2 1/2"},
 "lines": {
   "verse_1.L1": {"rhythm": "verse_a",
     "pitches": ["1", "2", "b3", ["4", "3"], "2", "1"]}}}
```

- A cell is a bar-separated list of durations. Each duration is one sung pitch
  group, including a melisma group; `r:<beats>` is an explicit rest or breath.
- A one-bar cell repeats across the line when it fits every bar; a multi-bar
  cell needs the same number of bars or a divisor of the line's bars.
- `author_fill.py` checks the pitch count against the intake syllables, the
  duration count against each bar's sung groups, and every bar sum. It inserts
  no rest, breath, ending or note length. A mismatch names the line, bar and
  required count; fix your cell or line map and rerun.
- Old `melody/1` files with `A`/`B`/`C` labels are refused; there is no silent
  conversion. The scan prosody card and `line_plan` remain advice, not hidden
  defaults.

## Second voice: `ins.json`

Write `ins.json` (`schema: "ins/1"`) after `author_fill.py`:

```json
{"schema": "ins/1",
 "motif": ["5:1 b6:.5 5:.5 4:1 b3:1"],
 "answer": ["b3:.5 4:.5 5:1 4:.5 b3:.5 b3:1"],
 "sections": {
   "intro": [
     {"cell": "motif", "on": "instrumental", "density": 4},
     {"cell": "answer", "on": "line_ends", "density": 1}],
   "verse_1": {"cell": "answer", "on": "line_ends", "density": 1},
   "interlude_1": {"cell": "motif", "on": "all", "density": 4},
   "outro": {"cell": "motif", "on": "all", "density": 4,
             "rest_bars": [12]}}}
```

- `motif` and `answer` are one or more bars of `degree:beats` tokens (or
  `r:<beats>` rests). Every bar must sum to the meter's bar length and every
  degree must be in the brief's maqam.
- `sections` needs one entry for every skeleton section id. An entry is a rule
  or a non-empty list of rules. Each rule needs `cell` (`motif` or `answer`),
  `on` (`all`, `instrumental`, `line_ends`, `line_heads` or `none`) and
  `density` (1-4: eligible bars in each four-bar block for `all`/`instrumental`,
  or consecutive bars at each line edge). Optional `rest_bars` are 1-based bar
  numbers left as full-bar rests.
- `write_ins.py` expands the cells into the selected bars, checks maqam
  degrees, exact bar sums, every section covered and the final outro rest bar,
  then writes only the `ins` cells of `fill.json`. It has no built-in pattern
  library. A missing file/section, unknown cell or mode, bad degree, bad sum or
  non-rest final outro bar exits non-zero naming the section/bar and writes
  nothing. It is idempotent.

## Audit

```bash
python3 scripts/audit_score.py song/song.abc --max-seconds 299 \
  --maqam kurd --brief song/brief.json
```

`audit_score.py` prints one column per score so a new score can sit beside a
reference. Bands are in `assets/benchmark_profile.json` (override with
`--profile`). `--json` prints the measurements.

HARD rows describe the brief's core promises: duration under the limit with
the profile margin, vocal maqam fit (flat second present, natural second
absent for Kurd/Bayati), and ending on the tonic. FEEL rows describe what the
ear notices: chorus lift of at least 3 semitones, at least two interludes,
instrumental share 12-40%, average vocal note at most 0.8 beat, instrument
range at least 24 semitones, at least six scale tones, at least 40 notes in
interludes, and instrument under vocal at most 60%.

The audit is a report tool. `package_out.py` does not read it; delivery still
follows the mechanical gates in `references/gates.md`. Exit code 1 means any
input failed a HARD row. No similarity or taste row is added as a gate.
