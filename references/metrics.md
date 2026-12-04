# Metrics: one definition, one number, one source

This page is the single source of truth for every number the inspector prints.
Other documents link here instead of repeating a band. If a number here and a
number in the JSON disagree, the JSON wins and `tests/test_metrics_doc.py`
fails; change both in the same commit.

Two files supply the numbers:

- `assets/target_profile.json` — the **target bands**, measured on the owner's
  four SheetSage2 LoRA transcriptions (`n = 4`, provisional).
- `assets/craft_thresholds.json` — the **structural thresholds** used by the
  craft checks (line/bayt shape, breath, cadence, long notes, variety).

`assets/corpus_profile.json` is context only: it is printed with `--verbose`
under `BAND (info)` and never appears among things to fix. Corpus values do not
describe the target singer.

The **Band** column below is machine-checked against the **Source** column.
Read `min`/`max` as the inclusive passing range; `value` as the exact threshold.
A compact flag names up to six responsible bars or lines; `--verbose` prints the
full lists under `LOCATIONS (full)` (also available as `flag_locations` in
`--json`).

## Duration window

From 0.2.15 a lyric with 400–800 Arabic letters is sized by the p95 fit, not
the old 0.371 s/letter ceiling. `cap` is `111.1 + 0.3126 × N` rounded to ten
seconds; `max` is five seconds under the cap; `min` is 85% of the cap rounded
down to ten seconds. N = 553 gives 283.97 → cap 280 s, max 275 s, min 230 s.
328–399 and 801–829 use the same window with a thin-data notice; outside
328–829 the legacy 0.371 s/letter cap and tempo 74 are kept.

The window is filled with 4-bar instrumental blocks (intro and outro first,
then interludes while the sung span stays near 8.4 s per lyric line), never by
lengthening a verse or chorus line. Non-vocal bars must stay at or below
`share_max`; the tempo starts at the meter default (66 at 2/4, 110 at 4/4) and
walks down one bpm at a time until a block fits. A tempo in the brief wins; if
it needs a larger share, the intake prints a warning instead of changing it.

| Metric | What it measures | Formula | Band | Source | When it flags, do this |
|---|---|---|---|---|---|
| `quantile` | Fit used for the window cap. | p95 of the letter/duration fit | value 0.95 | target_profile.duration_window.quantile | Definition only. |
| `cap_round_s` | Rounding step for the cap. | seconds | value 10 | target_profile.duration_window.cap_round_s | Definition only. |
| `max_margin_s` | Distance from cap to max. | seconds | value 5 | target_profile.duration_window.max_margin_s | Definition only. |
| `min_floor_frac` | Distance from cap to min. | fraction of cap | value 0.15 | target_profile.duration_window.min_floor_frac | Definition only. |
| `share_max` | Ceiling on bars without a vocal note. | non-vocal bars ÷ all bars | max 0.20 | target_profile.duration_window.share_max | Add fewer instrumental bars or raise the tempo inside the range. |
| `letters_min` | Lower edge of the full-confidence window. | Arabic `Lo` letters | value 400 | target_profile.duration_window.letters_min | Definition only. |
| `letters_max` | Upper edge of the full-confidence window. | Arabic `Lo` letters | value 800 | target_profile.duration_window.letters_max | Definition only. |
| `notice_letters_min` | Lower edge of the thin-data window. | Arabic `Lo` letters | value 328 | target_profile.duration_window.notice_letters_min | The window applies with a notice. |
| `notice_letters_max` | Upper edge of the thin-data window. | Arabic `Lo` letters | value 829 | target_profile.duration_window.notice_letters_max | The window applies with a notice. |

## Line plan (info only)

Intake prints a `LINE PLAN` card and writes `line_plan` into `intake.json`.
Its defaults are measured on the four favourites, not validated targets:
starts with a rest 18–23%, inner rest 21–40%, ends with a rest 11–20%; at line
level, ends in rest or hold 41%, repeat 0.38, leap 0.09. The rules live in
`assets/line_plan_profile.json`. They never enter `ok`, `--strict` or the
fix-me list; `validate_and_inspect.py` reports the five shape numbers as info.

## Target bands

| Metric | What it measures | Formula | Band | Source | When it flags, do this |
|---|---|---|---|---|---|
| `seconds_per_lyric_line` | Pace of the words: how long the singer takes per lyric line. | sung span seconds ÷ lyric lines | min 6.52 / max 8.57 | target_profile.bands.seconds_per_lyric_line | Below the minimum: add bars per line or lower the tempo (intake prints the exact fix). Above: trim the form. Patch the form, not the melody. |
| `syllables_per_second` | How fast syllables pass in the sung span. | syllables ÷ sung span seconds | min 1.51 / max 2.51 | target_profile.bands.syllables_per_second | Below: fewer notes per syllable or a longer sung span. Above: simpler rhythm, fewer melismas. |
| `vocal_span` | Distance between the lowest and highest sung pitch. | highest MIDI − lowest MIDI | max 24 | target_profile.bands.vocal_span_max | Bring the extreme note into the same singer's range; do not widen `meta.vocal_range`. |
| `ins_active` | Share of all bars where the instrument sounds. | bars with an Ins note ÷ all bars | max 0.50 | target_profile.bands.ins_active_max | Leave more instrumental bars empty, especially under the voice. |
| `ins_under_vocal` | Share of **sung** bars where the instrument also plays. | bars with both vocal and Ins ÷ bars with vocal | max 0.23 | target_profile.bands.ins_under_vocal_max | Drop the ostinato in some sung bars; answer the gaps instead. A vocal-forward brief sets the tighter default below. |
| `ins_under_vocal` (vocal-forward default) | The value intake writes when the brief asks for a vocal-forward mix. | reference-file median | value 0.167 | target_profile.metrics.ins_under_vocal.median | Same fix as above; the tighter number is the brief's choice, not a second band. |
| `call_response` | Share of vocal-silent bars where the instrument answers. | bars with Ins but no vocal ÷ vocal-silent bars | min 0.69 | target_profile.bands.call_response_min | Add gap riffs in the rests between lines. |
| `chord_distinct` | Size of the chord vocabulary. | distinct chord symbols | min 4.5 | target_profile.bands.chord_distinct_min | Choose 6–9 chords from the target vocabulary; avoid a four-chord loop. |
| `contour_overlap` | How alike two lines' melodic contours are. | mean Jaccard overlap of 3-note up/down/same grams | max 0.38 | target_profile.bands.contour_overlap_max | Change the opening interval or the cadence of one section's lines. |
| `leap_ratio` | Share of vocal moves larger than a whole step. | leaps ÷ vocal moves | max 0.21 | target_profile.bands.leap_ratio_max | Replace some leaps with steps; save the leap for a climax. |
| `step_ratio` | Share of vocal moves of a whole step or less. | steps ÷ vocal moves | max 0.69 | target_profile.bands.step_ratio_max | Add leaps or repeated notes; the line is walking a scale. |
| `repeat_ratio` | Share of vocal moves that repeat the pitch. | repeats ÷ vocal moves | min 0.25 | target_profile.bands.repeat_ratio_min | Bring the motif back with `vary:end-`, `+oct` or `shift:<n>`. |
| `rest_ratio` | Share of vocal beats that are rest. | vocal rest beats ÷ vocal beats | min 0.23 | target_profile.bands.rest_ratio_min | Leave the planned breaths; do not fill every beat. |
| `onsets_per_beat` | How busy the vocal line is. | vocal notes ÷ vocal beats | max 2.17 | target_profile.bands.onsets_per_beat_max | Use longer note values; fewer notes per syllable. |
| `long_note_share` | Share of vocal notes held for at least one second. | notes ≥ 1 s ÷ vocal notes | max 0.10 | target_profile.bands.long_note_share_max | Shorten `:1`/`:2` notes to `:.5`/`:.25`; keep one hold for a cadence. |
| `rhythm_variety` | How many different bar rhythms the song uses. | distinct `(type, duration)` bar patterns ÷ sung bars | min 0.28 | target_profile.bands.rhythm_variety_min | Split bars differently line by line; do not copy one template. Pitch is ignored. |

## Structural thresholds

| Threshold | What it measures | Formula | Band | Source | When it flags, do this |
|---|---|---|---|---|---|
| `long_note_seconds` | Duration that counts as a long note. | seconds (`dur_beats × 60 / tempo`) | value 1.0 | craft_thresholds.thresholds.long_note_seconds | Definition only; the share above is the flag. |
| `long_note_share` | Same as the target row, used by the craft check. | long notes ÷ vocal notes | value 0.10 | craft_thresholds.thresholds.long_note_share_max | Shorten held notes; keep a hold at the cadence. |
| `long_note_share_max_melismatic` | Ceiling selected by `meta.hold_band: melismatic`; ships equal to the default. | notes ≥ 1 s share | value 0.10 | craft_thresholds.thresholds.long_note_share_max_melismatic | The flag names the active ceiling; a cadence hold is fine. |
| `verse_bars_mod` | Verse length must be whole bayts. | bars mod 4 | value 4 | craft_thresholds.thresholds.verse_bars_mod | Make the verse 8/16/24 bars, or use a bridge/form plan. |
| `line_bars_allowed` | Allowed bars per hemistich. | bars | values 2, 4 | craft_thresholds.thresholds.line_bars_allowed | Use the skeleton's `syl` ranges; a form plan may set another budget. |
| `bayt_bars` | Bars in one bayt (two hemistichs). | sadr bars + ajuz bars | value 8 | craft_thresholds.thresholds.bayt_bars | Keep the 4+4 default unless a form plan says otherwise. |
| `breath_rest_min` | Shortest rest that counts as a breath. | beats | value 0.5 | craft_thresholds.thresholds.breath_rest_min | A planned `rest:<b>` of at least this length counts as a breath. |
| `very_short_note_seconds` | Note length below which a note is counted (info only). | `dur_beats × 60 / tempo` | value 0.15 | craft_thresholds.thresholds.very_short_note_seconds | No flag and no gate; the count is printed only when nonzero. `allow_1_32` permits sub-1/16 values. |
| `phrase_break_beats` | Rest that separates two phrases. | beats | value 1.5 | craft_thresholds.thresholds.phrase_break_beats | Definition only; it scales with the bar in 2/4. |
| `min_phrase_notes` | Notes needed to call a phrase a phrase. | notes | value 2 | craft_thresholds.thresholds.min_phrase_notes | Definition only. |
| `verse_register_range_min` | Fallback range for a verse with no target profile. | semitones | value 12 | craft_thresholds.thresholds.verse_register_range_min | Widen the verse; the target's observed minimum is 12 st. |
| `rhythm_variety` | Same as the target row, used by the variety check. | distinct bar rhythms ÷ sung bars | value 0.28 | craft_thresholds.thresholds.rhythm_variety_min | Vary how each bar is split; do not copy templates. |
| `contour_overlap` | Looser per-kind threshold used by the variety flag. | mean Jaccard overlap | value 0.80 | craft_thresholds.thresholds.contour_overlap_max | The target comparison uses 0.38; treat that as the actionable band. |

## The two Ins density numbers

`ins_active` is about the whole song: in how many bars does the instrument
sound at all. `ins_under_vocal` is about the voice: in how many **sung** bars
does the instrument play at the same time. A score can pass one and fail the
other — a busy instrument that stops whenever the singer starts has high
`ins_active` and low `ins_under_vocal`.

The band maximum is 0.23. A brief that asks for a **vocal-forward** mix writes
`meta.targets.ins_under_vocal = 0.167`, the reference-file median, so the
instrument stays out of most sung bars. Both are data-backed; 0.167 is the
tighter, brief-specific default, not a replacement for the band.

## `rhythm_variety` is pitch-blind

The pattern is the sequence of event types and durations in a sung bar:
`(note, 0.5), (note, 0.5), (note, 1.0)`. Pitches are deliberately excluded.
The ratio is distinct patterns ÷ sung bars. A copied chorus counts once, so a
verbatim repeat neither raises nor lowers it. With fixed group counts the
ceiling is **not** about 0.2: varying how each bar is split raises the ratio,
and copying a few bar templates lowers it.

## Flag priority

When several flags fire, fix them in this order. The order is about what
unlocks the next decision, not about which number is worst.

1. **Hard gates** — `bar_sum`, `syl_mismatch`/`no_syl`, `range`, `grid`,
   `bad_*`, `breath_space`, abc2midi errors/warnings. Nothing else is stable
   until these are clean.
2. **Form-level flags** — `PACE` and lyric `DURATION`. Patch the form (bars,
   intro/outro, tempo), not the melody; a melody fix cannot change the pace.
   The 0.2.15 `DURATION` window flags both ends: adjust the instrumental
   blocks, or the tempo inside the range.
3. **`TARGET edited`** — restore the value intake wrote, or explain the edit
   to the owner. An edited target makes every later comparison suspect.
4. **`rhythm_variety`** — change how bars are split. This is a composition
   decision and is cheaper before the line is polished.
5. **Ins density vs rest ratio** — if `ins_active`/`ins_under_vocal` and
   `rest_ratio` disagree, the brief decides: a vocal-forward brief protects the
   voice and accepts more instrument in the gaps; a dense arrangement accepts
   more instrument under the voice. State which one wins.

Some flags are valid style traits. Declare one in `meta.flag_exceptions` with a
reason (`[{"flag":"chorus_lift","reason":"lift is in peak and density"}]`) and
the inspector prints `ACCEPTED` instead of asking again. This never hides a
hard error and never changes a measured number.
