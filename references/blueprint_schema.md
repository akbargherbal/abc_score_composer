# Blueprint schema and error codes

The Blueprint is the only file the model composes. The compiler turns it into
SheetSage2-style ABC. Durations are **quarter-note beats**, pitches are
**scale degrees**. Only `meta.key` and `sections` are required. Intake builds
the skeleton from a mandatory form plan; the lyric headers never decide the
form. Chord symbols are optional and unused.

## Top level

```json
{"meta": {...}, "motifs": {...}, "sections": [...]}
```

### `meta`

| Field | Meaning |
|---|---|
| `key` | Plain major/minor key: `Dm`, `Gm`, `F#`, `Bb`; sets `K:` and degree spelling. |
| `maqam`, `meter`, `tempo` | Set by the brief. Intake uses the brief's values; when the brief has no tempo it writes a neutral placeholder and marks it. |
| `vocal_octave`, `instrument_octave` | Integer octave shifts. |
| `vocal_range` | `[low, high]` MIDI. Intake writes `[51, 91]`, the liked-reference range with a two-semitone margin; external default `[48, 84]`. |
| `instrument_range` | `[low, high]` MIDI, default `[36, 96]`. |
| `title` | Optional `notes.md` label; `T:` stays empty in the ABC. |
| `targets` | Owner-declared only. Intake writes none; an edited or added target prints `TARGET edited`. `craft: true` makes craft flags hard under `--strict`. |
| `flag_exceptions` | A declared trait the owner accepts: `[{"flag":"<verbose flag>","reason":"why"}]`. Prints `ACCEPTED` in the JSON/verbose card; never hides a hard error. |
| `allow_1_32` | Opt in to `L:1/32` for sub-1/16 values outside a melisma. |
| `breath_beats` | Explicit trailing breath, honoured as written. If the bar has no room, a non-blocking `breath_space` note is reported and notes are left unchanged. |
| `provenance` | Optional list of source-use receipts. The compiler copies it to the report; `package_out.py` reads the same list from `provenance.json` in slot 14. It never blocks a score. |

A provenance entry is a receipt, not a verdict:

```json
{"line":"verse_1.L1","kind":"phrase","phrase_id":"P001",
 "source_id":"suno-0031.abc","source_bars":[63,64],
 "adaptation":"kept rhythm; new ending"}
```

`kind` is `phrase`, `section` or `whole-song`. A whole-song copy uses
`"source_bars":"all"` or the bar range. Copying, adapting and remixing the
owner's corpus are allowed and encouraged. `corpus_use.py` writes this list.

Targets (cap = stay at or under; goal = reach or exceed). Bands: `references/metrics.md`.

| Target | Kind | Default | Source |
|---|---|---|---|
| `max_phrase_seconds` | cap | none | owner declared |
| other measurements | JSON/reviewer | not written by intake | not a target; see `references/metrics.md` |

### Section and bar

```json
{"id":"v1","kind":"verse","meter":"4/4","bars":[
  {"ch":"Dm","voc":"1:.5 b2:.5 1:2","syl":"a b c","ins":"rest"}]}
```

- Section `id` is unique; `kind` is `intro`, `verse`, `chorus`, `interlude`,
  `bridge`, `pre-chorus`, `outro`, `silence` (writes `% <kind>`). Section
  `meter` emits `M:` at the boundary.
- Bar `ch` is optional and unused by default. When written, it is a chord symbol
  **or a list** of `{"beat":0,"symbol":"Dm"}` / `[beat, symbol]` pairs for
  mid-bar changes. Every symbol is validated; each chord is emitted before the
  event at its beat. A string is byte-identical to the old one-chord-per-bar
  output. Intake writes no `ch`.
- `voc` / `ins`: note line or `rest` (whole-bar rest). `syl`: one token per sung
  group, required by `--strict` on vocal bars. `meter`: per-bar override, e.g.
  `"1/4"` in a 2/4 bridge; emits `[M:...]` there and back.
- `voc_shift` / `ins_shift`: semitone transposition. `from` / `take`: copy one
  bar (or a section's bars) from another id.

## Note grammar

`degree:beats`. Degrees `1,b2,2,b3,3,4,b5,5,b6,6,b7,7` (also `#4`, repeated
accidentals). Trailing `+`/`-` shift octaves. `1` is tonic in octave 4;
`b7` is the flat seventh **above** the tonic (C5 in Dm), `b7-` below. Durations
are beats (`0.25`, `0.5`, `1`, `1.5`, `2`, `3`, `4`; grid fractions also
accepted);
trailing `~` ties. `r:<beats>` is a timed rest; `rest` fills a bar and consumes
no syllable.

Parentheses group notes sung on one syllable: `(b2:.25 1:.25 b2:.5)` is one
syllable, three notes; groups cannot nest or be empty.

### Fractions, decimals and the grid

The compiler uses rational arithmetic. A decimal is rounded to a 1/64 fraction,
and the rounded value may still miss the bar:

| Pattern | Result | Why |
|---|---|---|
| `1:1 2:1 1:2` | ✓ 4 beats | integers |
| `1:1/4 2:1/4 3:1/4 4:1/4 5:1 6:1 7:1` | ✓ 4 beats | four 1/4-beat notes plus three beats |
| `1:.33 2:.33 3:.33 4:1 5:2` | ✗ bar_sum | each `.33` is `21/64`; the three make `63/64`, so the bar is short by `1/64` |
| `1:1/3 2:1/3 3:1/3 4:1 5:2` | ✗ grid | `1/3` is exact but not a multiple of a 1/8 beat |
| `1:1/11` × 11 plus 3 beats | ✗ grid | exact but off-grid; the smallest grid step is a 1/8 beat |

The grid is `L:1/16` or `L:1/32`; a duration is a multiple of `1/4` or `1/8`
beat. In practice use `1/8`, `1/4`, `3/8`, `1/2`, `3/4`, `1`, `3/2`. The
decimals `0.25`, `0.5` and `1.5` are exact and legal; `.33` is not. A value such
as `1/3`, `2/3` or `1/11` is exact and still off-grid; use a tie or the nearest
grid value.

### Authoring one line at a time

`author_fill.py` takes a map from intake line id to one `voc` string:

```json
{"verse_1.L1": "1:.5 b2:.5 1:1",
 "verse_1.L2": "b3:1 2:1"}
```

It finds the line’s bars through the skeleton’s `@line` `syl` references, cuts
the string at the bar lines, and writes one row per bar; a 5-bar line needs
five bar cells. `--derive-syl` rewrites each bar’s `syl` range from the groups
actually written. With `--intake intake.json` it consumes `line_plan`: an
inner breath becomes a rest at the planned syllable boundary (or keeps a
written rest there), a `rest:<b>` ending reserves at least `b` trailing rest
beats in the line’s last bar, and `hold`/`run` add no forced rest. A planned
rest with no room is an error naming the line and bar, never dropped. A note
that crosses a bar line is an error; use a tie.

`scaffold_fill.py` prints a legal per-bar template: each bar is `rest`, and its
`syl` range gives the syllable count. `same_as` sections are left out because
they are filled through their source. `compile_abc.py --check-fill` checks bar
sums and syllable counts without writing ABC, and sums up the bars that still
need a vocal line.

## Motifs and reuse

```json
"motifs": {"R1":{"ins":"1:.5 b2:.5 1:.5 b7-:.5 1:2"},
           "R2":{"ins":"R1 +oct"},
           "R3":{"ins":"R1 vary:end-b2"}}
```

Transforms after the name: `+oct`/`-oct` (±12 semitones), `shift:<n>`,
`vary:end-<degree>`. A `voc` field can only use a motif with a `voc` line, an
`ins` field one with `ins`.

```json
{"id":"c2","kind":"chorus","same_as":"c1","take":[0,1,2,3],
 "voc_shift":0,"syl":["@chorus_2.L1:1-4","@chorus_2.L1:5-8"]}
```

`same_as` copies a whole section; `take` selects source bar indexes. A bar-level
`{"from":"v1","take":[0]}` must resolve to one bar. Explicit fields override
copied ones. `voc_shift` changes the key — do not use it as a chorus lift.

**To vary a repeated chorus**, do not hand-edit the skeleton: pass
`--recompose chorus_2` to intake (or `"recompose": true` on that section of a
form plan). Intake then emits an ordinary section with `bars` + `syl`, and the
normal fill rows apply. A fill row for an untouched `same_as` section is an
error.

## Lyric references

`syl` accepts literal tokens or `@` references into `intake.json`:
`@verse_1.L1`, `@verse_1.L1:1-4`, `@verse_1.L1:1-4 @verse_1.L2:1-3`
(inclusive, 1-based). The compiler checks the resolved count against vocal
groups (`syl_mismatch`) and reports unused lines. A mismatch names the section,
bar and first syllables.

`intake_lyrics.py` marks each line `sadr`/`ajuz` (trailing `...` or
alternation), numbers its bayt and budgets four bars per hemistich, or five
when the bayt averages 13 syllables or more; short lines and form plans may
change that budget.

## Skeleton

`intake_lyrics.py --skeleton sk.json --form-plan plan.json --brief brief.json`
writes `meta`, sections, bars and one `syl` reference per bar. The form plan is
required; there is no header-only build. The skeleton carries no `ch` and no
targets. A repeated section named exactly the same gets `same_as` with a new
`syl` list. Fill `voc`/`ins`; `syl` is a default the fill may override.
`vocal_range` is `[51, 91]`. Every measurement stays in the report JSON.

### Form plan (`--form-plan plan.json`)

```json
{"schema":"form_plan/1","sections":[
 {"id":"intro","kind":"intro","source":"intro","bars":17,
  "instrumental_before":4,"pickup":0,"vocal_bars":8,"instrumental_after":5},
 {"id":"verse_1","kind":"verse","source":"verse_1","bars":40},
 {"id":"chorus","kind":"chorus","source":"chorus","bars":24},
 {"id":"bridge","kind":"bridge","source":"verse_2","bars":9,
  "metric_break":{"bar":5,"meter":"1/4"}},
 {"id":"chorus_2","kind":"chorus","source":"chorus_2","bars":42,
  "copy_from":"chorus","tag_from_bar":41}]}
```

- `source` names an intake lyric section; `kind` can override it (`[Verse 2]`
  as `bridge`). `id` becomes the Blueprint section id. `name` is optional and
  helps `paper.py form-plan` match a scan section when the id is creative.
- `paper.py form-plan` is a dry run by default: it prints the proposed growth
  and the total bars and seconds, and writes neither output file. `--apply`
  writes `line_bars` for every lyric line, grows a short section by the exact
  deficit, and mirrors the change into `shape.json`. A section with extra
  vocal bars records the explicit per-line split in `line_bars`.
- Matching starts from `source`, then `id`. A display name or `kind` must name
  exactly one scan section, so two choruses with the same name stay separate.
- If the growth would be over the brief's `ceiling_seconds`, neither output
  file is written, the command exits 2, and the message gives the bars, seconds,
  ceiling and the slowest fitting tempo or instruction to widen the range.
  A recorded `longer_ceiling` trade (or legacy `allow_long`) allows it; a
  matching `shorter_line` trade sets `line_bars` and bars.
- `instrumental_before`, `instrumental_after`, `pickup` carry no `syl`/vocal
  notes. `pickup` is a leading instrumental bar, not a vocal anacrusis.
  `vocal_bars` is used when `bars` is omitted; otherwise the vocal span is
  `bars - before - after`. Intake allocates each line by its `line_bars`
  budget, not by syllable share and not four per line.
- `copy_from` copies earlier bars with `from`/`take`; at `tag_from_bar` the
  copied bars wrap the source and are rewritten explicitly.
- `meter_changes` is a list of `{bar, meter}`; `metric_break` does the same for
  one bar. `cues` is copied into the section for the report.
- The plan and source-line mapping are stored in the intake JSON for the report.

### Fill

`compile_abc.py --skeleton sk.json --fill fill.json` reads `fill[section]` as
one `[voc, ins]` row per skeleton bar. A row may be a dict with `voc`, `ins`,
`ch`, `syl` (or `[voc, ins, ch, syl]`): `ch`/`syl` override skeleton defaults.
`same_as` sections must not appear. `meta`/`motifs` are optional. The full
envelope and the rest-bar forms are in `references/inputs.md`.
`compile_abc.py --check` needs no `-o`: it reports all bar errors and
craft/variety, writes nothing; `--check-fill` checks the fill alone.

## Report line map

`report.line_map` has one entry per lyric occurrence: `line`, `section`,
`kind`, `role`, `bayt`, `start_bar`, `end_bar`, `bars`, `lyric_count`, `notes`,
`melisma`, `median`, `lead_rest`, `end_rest`. It adds no `w:` lines.
`auto_breath` stays empty: the compiler never shortens a note for a breath.

## Error codes

| Code | Meaning | Fix |
|---|---|---|
| `bar_sum` | voice does not fill the bar | add/remove note or `r:<beats>` |
| `syl_mismatch` | syllable count ≠ sung groups | split `@` range or change notes |
| `no_syl` | `--strict` and a vocal bar lacks `syl` | add `syl` |
| `bad_chord` | chord outside the grammar | use an accepted quality |
| `range` | pitch outside vocal/instrument range | move octave or widen range |
| `grid` | duration finer than 1/32 or off-grid | use ≥0.25 beats or `allow_1_32` |
| `bad_motif` | unknown/cyclic motif or wrong field | fix the reference |
| `bad_repeat` | bad `take` index or non-single-bar copy | fix indexes |
| `bad_group`, `bad_tie` | malformed melisma / unresolved tie | fix parentheses / pitch |
| `bad_meter` | malformed meter | use `N/D` |
| `bad_section` | missing/duplicate/unknown id or cycle | fix ids |

A requested breath that does not fit is a non-blocking `breath_space` note, not
an error: the notes stay exactly as written.

## Inspector card

The default card prints the hard-gate result, the lyric `DURATION` result and
the measured `VOCAL range`; `TARGET edited` and a failing `DURATION` also print.
`--verbose` adds the technical section table and the shape evidence.
`--reviewer` adds corpus bands, p50s and the target comparison for the owner.
The source match appears only with `--sources`; it is a neutral receipt, not a
verdict. `--json` exposes every measurement, including `target_compare`,
`target_deltas` and (with `--sources`) `source_match`. On success the default
card is the `OK` line plus the range and duration lines.
