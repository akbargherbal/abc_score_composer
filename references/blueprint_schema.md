# Blueprint schema and error codes

The Blueprint is the only file the model composes. The compiler turns it into
SheetSage2-style ABC. Durations are in **quarter-note beats**, not ABC grid
units. Pitches are **scale degrees**, not note letters.

## Top level

```json
{
  "meta": {...},
  "motifs": {...},
  "sections": [...]
}
```

### `meta`

| Field | Required | Meaning |
|---|---|---|
| `key` | yes | Plain major/minor key: `Dm`, `Gm`, `F#`, `Bb`. The compiler emits `K:` and spells degrees against this signature. |
| `maqam` | no | Label for the report (`kurd`, `hijaz`, `nahawand`, ...). It does not change pitches; the degrees do. |
| `meter` | no | Default `4/4`. A section may override. |
| `tempo` | no | Quarter-note BPM, default 90. |
| `vocal_octave` | no | Integer octaves added to every vocal degree. |
| `instrument_octave` | no | Same for Ins. |
| `vocal_range` | no | `[low, high]` MIDI. Intake writes the target profile's widened range (`[60, 88]`); the observed target is `[62, 86]`. The compiler default for an external file is `[48, 84]`. |
| `instrument_range` | no | `[low, high]` MIDI, default `[36, 96]`. |
| `title` | no | Optional label for `notes.md`; the delivered ABC keeps `T:` empty like the corpus. |
| `targets` | no | Defaults come from the skeleton; table below. **Do not edit targets; if one cannot be met, report it.** An edited or added target prints `TARGET edited`. `craft: true` turns craft flags into a hard failure under `--strict`. |
| `flag_exceptions` | no | Optional list of accepted style flags: `[{"flag": "chorus_lift", "reason": "the lift is in the peak and density"}]`. The inspector prints `ACCEPTED`; `--strict` does not fail an accepted style flag. It never hides a hard error. |
| `allow_1_32` | no | Opt in to `L:1/32` for sub-1/16 values outside a melisma. Without it, the compiler warns (and `--strict` fails with `grid`). |

Targets (cap: stay at or under; goal: reach or exceed):

| Target | Kind | Default | Provenance |
|---|---|---|---|
| `vocal_span` | cap | 24 | target profile observed maximum |
| `max_phrase_seconds` | cap | 12 | heuristic |
| `chorus_lift` | goal | 0 | target section evidence (n=1): a flat median is valid when peak or density lifts |
| `call_response` | goal | 0.69 | target four-file minimum, lowered 10% |
| `ins_under_vocal` | cap | none | set by a vocal-forward brief; target band 0.23 |
| `maqam_fit` | goal | 0.8 | heuristic |
| `melisma` | goal | none | no corpus baseline (no lyrics); shown, never flagged unless set |
| `dominant_duration` | cap | none | heuristic; unset by default |

### A section

```json
{"id": "v1", "kind": "verse", "meter": "4/4", "bars": [...]}
```

- `id` — unique; used by `same_as`, `from`, and reports.
- `kind` — `intro`, `verse`, `chorus`, `interlude`, `bridge`, `pre-chorus`,
  `outro`, `silence`. The compiler writes `% <kind>`. `bad_verse_bars` applies
  only to `kind: verse`.
- `meter` — optional override; a standalone `M:` line is emitted for both
  voices at that section boundary.
- `bars` — list of bar objects.

### A bar

```json
{"ch": "Dm", "voc": "1:.5 b2:.5 1:2", "syl": "a b c", "ins": "rest"}
```

- `ch` — one chord symbol, optional. Only the vocal bar carries it. It may
  also be a list of `{beat, symbol}` dicts or `[beat, symbol]` pairs so two
  chords share a bar:

  ```json
  "ch": [{"beat": 0, "symbol": "Dm"}, {"beat": 1, "symbol": "Bb"}]
  ```

  Every symbol is validated; each chord is emitted before the event at its
  beat. A string keeps the old one-chord-per-bar output byte-identical.
- `voc` — vocal line. Missing or `rest` means a whole-bar rest.
- `ins` — instrumental line. Missing or `rest` means a whole-bar rest.
- `syl` — one token per sung group, optional but required by `--strict` when
  the bar has vocal notes.
- `meter` — optional per-bar meter (for example `"1/4"` inside a 2/4 bridge).
  The compiler emits `[M:...]` at that bar and back to the section meter.
- `voc_shift` / `ins_shift` — semitone transposition, mainly for copies.
- `from` / `repeat` — copy one bar from another section; `take` selects the
  source bar index.

## Note grammar

```text
degree:beats
```

- Degree: `1`, `b2`, `2`, `b3`, `3`, `4`, `b5`, `5`, `b6`, `6`, `b7`, `7`.
  Accidental prefixes can repeat (`##`, `bb`). Examples: `#4`, `b2`.
- Octave: trailing `+`/`-` shift by one octave each. `1` is the tonic in
  octave 4; `1+` is one octave higher. Degree `7` is the leading tone **above**
  the tonic (`b7` is C5 in Dm); use `b7-` for the flat seventh below (C4).
  This is the most common octave slip when writing a descending phrase.
- Duration: quarter-note beats. Use `0.25`, `0.5`, `0.75`, `1`, `1.5`, `2`,
  `3`, `4`. Fractions (`3/2`) and decimals (`1.5`) are accepted.
- Tie: trailing `~` ties to the next note. `1:2~ 1:1` is a three-beat D.
- Rest: `r:<beats>` inside a line; `rest` alone fills the whole bar. A rest
  does not consume a syllable.

### Melisma

Parentheses group notes that are sung on **one** syllable:

```text
(b2:.25 1:.25 b2:.5)
```

This group is one syllable, three notes. The group must contain at least one
note. Groups cannot nest.

## Motifs

```json
"motifs": {
  "R1": {"ins": "1:.5 b2:.5 1:.5 b7-:.5 1:2"},
  "R2": {"ins": "R1 +oct"},
  "R3": {"ins": "R1 vary:end-b2"}
}
```

Transforms are separated by spaces after the motif name:

| Transform | Effect |
|---|---|
| `+oct` / `-oct` | transpose by ±12 semitones |
| `shift:<n>` | transpose by n semitones |
| `vary:end-<degree>` | replace the last note's degree |

A motif may contain `voc` and/or `ins`. A vocal field can only use a motif with
a `voc` line; an Ins field can only use one with `ins`.

## Reuse

### Whole section

```json
{"id": "c2", "kind": "chorus", "same_as": "c1",
 "take": [0, 1, 2, 3], "voc_shift": 0,
 "syl": ["@chorus_2.L1:1-4", "@chorus_2.L1:5-8",
         "@chorus_2.L2:1-4", "@chorus_2.L2:5-8"]}
```

- `same_as` copies all bars from the source.
- `take` selects source bar indexes (0-based).
- `voc_shift` / `ins_shift` transpose the copy by semitones. That changes the
  key, so do not use it as a chorus register lift; write higher degrees in the
  same key instead.
- `syl` is an optional per-bar override list. Use it when the repeated music
  carries different words.

### One bar

```json
{"from": "v1", "take": [0], "voc_shift": 0, "ch": "Dm"}
```

A bar-level copy must resolve to exactly one bar. Explicit `voc`, `ins`, `syl`,
and `ch` override the copied fields.

## Lyric references

`syl` accepts literal tokens or `@` references into `intake.json`:

| Form | Meaning |
|---|---|
| `@verse_1.L1` | all syllables of that line |
| `@verse_1.L1:1-4` | syllables 1 through 4 (1-based, inclusive) |
| `@verse_1.L1:5-8 @verse_1.L2:1-3` | concatenate ranges |

The compiler checks the resolved syllable count against the number of vocal
groups. A mismatch is a `syl_mismatch` error with the section, bar, and the
first syllables. It also reports unused and partially used lines, and builds
the report `line_map` from these references.

`intake_lyrics.py` marks every line `sadr` or `ajuz` (trailing `...` or
alternation), numbers its bayt, and budgets four bars per hemistich by default.
A short line may take two bars and a form plan may set another budget; the craft
checks read the actual bar references.

## Skeleton

`intake_lyrics.py --skeleton blueprint_skeleton.json` writes the mechanical
part of a Blueprint: `meta`, sections, bars, `ch`, and one `syl` reference per
bar. The bars follow the shatr/bayt budget (4/8, or 2/4 for a line of eight
syllables or fewer). For a repeated section named exactly the same (`Chorus`,
`Chorus`), the later one uses `same_as` and a new `syl` list. Fill
`voc`/`ins`; `ch` and `syl` are defaults that the Fill may override. The
compiler adds a missing breath rest.

`meta.vocal_range` comes from the target profile's widened range (`[60, 88]`).
`meta.targets.vocal_span` is 24 and `call_response` is 0.69; a vocal-forward
brief also lowers `ins_under_vocal`.

### Form plan

`--form-plan plan.json` replaces the lyric-header form. Schema `form_plan/1`:

```json
{"schema": "form_plan/1",
 "sections": [
   {"id": "intro", "kind": "intro", "source": "intro", "bars": 17,
    "instrumental_before": 4, "pickup": 0, "vocal_bars": 8,
    "instrumental_after": 5},
   {"id": "verse_1", "kind": "verse", "source": "verse_1", "bars": 40},
   {"id": "chorus", "kind": "chorus", "source": "chorus", "bars": 24},
   {"id": "bridge", "kind": "bridge", "source": "verse_2", "bars": 9,
    "metric_break": {"bar": 5, "meter": "1/4"}},
   {"id": "chorus_2", "kind": "chorus", "source": "chorus", "bars": 42,
    "copy_from": "chorus", "tag_from_bar": 41}
 ]}
```

- `source` names a lyric section from the prompt; `kind` overrides its kind
  (for example `[Verse 2]` as a `bridge`).
- `instrumental_before`, `instrumental_after` and `pickup` bars carry no
  `syl` and no vocal notes. `pickup` is an extra leading instrumental bar.
- `vocal_bars` is used when `bars` is omitted; otherwise the vocal span is
  `bars - before - after`.
- Syllables are distributed over the vocal bars by syllable share, not four
  per line.
- `copy_from` copies bars from an earlier section with bar-level `from`/`take`.
  `tag_from_bar` is where the copied run gives way to tag bars that wrap the
  source and are rewritten explicitly. A longer final chorus therefore does not
  need `same_as`.
- `meter_changes` is a list of `{bar, meter}`; `metric_break` is the same for
  one declared break. Both set a per-bar `meter`.
- `cues` is copied into the section for the report.

The intake JSON stores the plan under `form_plan` and the source-line mapping
for the compiler report.

### Progression

`--progression "Dm C Bb Gm Am F A"` sets the starting chord order;
`--harmonic-rhythm 2` sets bars per chord. With neither flag, the skeleton uses
`target_profile.json`'s `defaults.progression` (first-appearance order in the
goldfish transcription) at `harmonic_rhythm_bars: 2`. If the target profile is
missing, the old four-chord loop is used and intake prints a `fallback loop`
line. An explicit progression is literal; the target progression is transposed
when the brief's key differs from the profile key.

### Fill

`compile_abc.py --skeleton sk.json --fill fill.json` takes `fill[section]` as
one `[voc, ins]` row per skeleton bar, in order. A row may instead be a dict
with `voc`, `ins`, `ch`, `syl` (or a `[voc, ins, ch, syl]` list): `ch`/`syl`
override the skeleton's defaults for that bar. `same_as` sections are copied
and must not appear. `meta`/`motifs` are optional.

## Report line map

The compiler report carries a `line_map` list. It does not change the ABC and
does not add `w:` lines. Each entry records one lyric line occurrence:

```json
{
  "line": "verse_1.L1", "section": "v1", "kind": "verse",
  "role": "sadr", "bayt": 1, "start_bar": 5, "end_bar": 8, "bars": 4,
  "lyric_count": 16, "notes": 21, "melisma": 1.31, "median": 62,
  "cadence_pc": 3, "cadence_degree": "b3",
  "lead_rest": 0.0, "end_rest": 1.5
}
```

`cadence_pc` is the semitone distance of the last note above the tonic
(0 = degree 1, 7 = degree 5); `cadence_degree` is the same note spelled as a
Blueprint degree. The report's `auto_breath` lists bars where the compiler
shortened notes for the breath rest. The inspector uses it to check that a sadr does
not end on degree 1 and that an ajuz settles on 5 or 1. `end_rest` and
`lead_rest` are the rests at the line boundary; at least 0.5 beat is a breath.

## Error codes

| Code | Meaning | Fix |
|---|---|---|
| `bar_sum` | a voice does not fill the bar | add/remove a note or `r:<beats>` |
| `syl_mismatch` | syllable count ≠ vocal group count | split the `@` range or change the notes |
| `no_syl` | `--strict` and a vocal bar has no `syl` | add `syl` |
| `bad_chord` | chord outside the corpus grammar | use an accepted quality |
| `range` | a pitch is outside `vocal_range`/`instrument_range` | move octave or widen the range |
| `grid` | a duration is finer than 1/32 or does not fit the chosen grid | use 0.25-beat values, or set `meta.allow_1_32` for a deliberate 1/32 |
| `bad_motif` | unknown motif/transform, cycle, or wrong field | fix the motif reference |
| `bad_repeat` | `take` index outside the source, or a copy is not one bar | fix the indexes |
| `bad_group` | unclosed/empty/nested melisma group | fix the parentheses |
| `bad_tie` | a tie crosses a rest or a different pitch | use the same pitch, or remove the `~` |
| `bad_meter` | malformed meter | use `N/D` |
| `bad_section` | missing/duplicate/unknown id or a cycle | fix ids |
| `bad_verse_bars` | a `kind: verse` section with intake is not whole bayts | make it 8, 16, 24… bars, or use a `bridge`/form plan for a deliberate metric break |
| `breath_space` | no room for the automatic breath rest | shorten a note in that bar |

## Inspector report

The validator prints a compact card:

- `FORM` — total bars and contiguous section labels, including per-bar meter
  changes.
- `VOCAL` — range, target span band, onset density, rest ratio.
- `MOTION` — step/leap/repeat ratios, dominant duration share.
- `REGISTER` — verse and chorus medians, peak and density, lift in semitones.
- `INS` — active bars, Ins-under-vocal ratio, call-response ratio.
- `MELISMA` — notes per syllable, target verdict.
- `PHRASE` — longest vocal run in seconds.
- `CHORDS` — changes per bar and common qualities.
- `SECTIONS` — per-section bars, median, notes.
- `TARGET` — the top three actionable target-profile deltas, or
  `TARGET matches profile`. The full comparison is in `--verbose` and `--json`
  (`target_compare`, `target_deltas`).
- `TARGET FLAGS` — edited or added targets (`TARGET edited`).
- `ACCEPTED` — style flags declared in `meta.flag_exceptions`.
- `FLAGS` — target misses and accepted exceptions.
- `DIAGS` — concrete musical fixes.
- `CRAFT` — shatr/bayt length, breath, sadr/ajuz cadence, register, long-note
  share.
- `CRAFT FLAGS` — compressed bayts, no breath, a repeated/tonic sadr cadence,
  a target-relative flat verse.
- `--verbose` — full card with corpus bands and diagnostics. The default is
  one line on success, and only the failing flags on failure.
- `ERRORS` / `WARNINGS` — hard failures from bar sums, voice alignment,
  abc2midi, grid, and representability.
