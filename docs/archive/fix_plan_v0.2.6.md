# Fix plan: `abc-score-writer` 0.2.5-preview -> 0.2.6

**Status.** This plan **supersedes** `docs/fix_plan_v0.2.5.md`. That file stays
in the repository for provenance; this is the authoritative brief for the next
implementation session. The evidence check is in
`docs/fact_check_feedback_0.2.5.md`.

**One-line goal.** Make the skill's default feedback loop point at the LoRA
target, not at a mix of target pace and corpus/schema leftovers, and remove the
structural blocks that stop the model from writing the target's form, tessitura
and harmony — without taking musical choices away from the model.

**Version.** 0.2.6. The Blueprint schema stays backward-compatible (new fields
are optional); `target_profile.json` moves to `target_profile/2`. If an
implementation decision would remove or rename an existing Blueprint field, stop
and report; that would be 0.3.0, not 0.2.6.

## Progress check (2026-11-29)

| work | status | evidence |
|---|---|---|
| W1 target profile v2 + target card | **DONE** | `target_profile/2`, `--sectioned`, `target_compare`, default-card `TARGET` line, `seconds/line` gate |
| W2 form plan | **DONE** | `--form-plan`; 17/40/24/9/42 compiles with instrumental intro, 1/4 bridge and 42-bar final chorus |
| W3 range/span/tessitura | **DONE** | profile-derived `vocal_range`/span; reference has no register or chorus flag |
| W4 harmony | **DONE** | intra-bar `ch` lists; off-boundary chords rejected; progression default still uses the old loop |
| W5 Ins/melody gates | **DONE** | Ins/step/repeat/contour deltas on the default card; vocal-forward brief lowers the under-vocal target |
| W6 craft/release gates | **DONE** | meter-aware craft, target-relative register, peak/density chorus lift, `flag_exceptions`, hard/style split |
| W7 per-bar meter + grid | **DONE** | per-bar `meter`; `L:1/16` preferred; sub-1/16 warns and fails `--strict` unless opted in |
| W8 workflow/docs | **TODO** | `SKILL.md`, `blueprint_schema.md`, `vocal_craft.md`, `corpus.md`, README/CHANGELOG not yet updated |
| W9 incidental bug/tests/packaging | **PARTIAL** | intake `SCORE` fix, fixtures and 14 new tests done; version bump and `dist/` repackage pending |

Test status: 81 tests, 0 failures, 2 skipped; `abc2midi` available. The example
assets were regenerated for the new defaults and remain byte-identical on
recompile.

---

## 0. Ground rules

1. **Calibrate to the four LoRA transcriptions, not to the corpus.** The corpus
   (670 SheetSage2 files, all styles, no lyrics) remains the source for generic
   structural statistics only. The target profile is the source for range,
   tessitura, chord vocabulary, Ins density and melody ratios.
2. **Four files are thin evidence.** Every new band is provisional, wide, named
   in JSON with its source, and recomputable by `scripts/measure_targets.py`.
   Do not hard-code fixture-specific numbers in Python.
3. **Do not overfit to goldfish.** Goldfish is the worked example because it is
   the reference the owner rated 8/10. The other three files must be in every
   four-file band. Section-dependent metrics are one-file evidence until more
   labelled files exist; label them as such.
4. **Keep the model free.** The fix exposes the target and removes blocks. It
   does not forbid an ostinato, a scalar line, a low verse, or a literal repeat.
   It makes the target-matching choice the easy default and flags the mismatch.
5. **Keep the engineering contract.** Stdlib only; deterministic byte-identical
   recompiles; existing error codes; `abc2midi` guard; no `w:` lines in the
   delivered ABC; no schema break; no LLM judge; no claim that offline checks
   improve the owner's rating.
6. **Baseline before touching code.** With `abc2midi` installed, run
   `python3 -m unittest discover -s tests` and record the result. It should be
   the 0.2.5 suite (67 tests, 2 skipped). In an environment without `abc2midi`
   the suite reports 14 failures; that is the harness, not the skill.

---

## 1. What the fact check established

- The reference is the goldfish target by measurement: 132 bars, 2/4, 74 BPM,
  519 notes, 1.301 notes/syllable, 1.972 syllables/s, 11.96 s longest run,
  rhythm variety 0.454. The exact `hilarious-goldfish.abc` is absent, so this is
  an inference from exact metric agreement, not a file hash.
- The release gate is mixed. Target-calibrated: pace, long-note share, rhythm
  variety. Corpus/schema: range, span, chorus lift, form, harmony,
  instrumentation.
- Form, tessitura, harmony and Ins density are the largest measurable gaps.
  The candidate's own verbose `BAND (info)` line names the dimensions on which
  it is an outlier.
- The useful deltas are verbose-only; `seconds_per_lyric_line` is computed but
  not gated; craft checks flag the target's high, narrow-median verse and flat
  median chorus.
- The compiler can already represent most of the target form. The gaps are
  intake/form planning, craft lints, and the absence of a target comparison.
  Do not turn this into a schema break.

**Target values available from the shipped four files** (these go into the
profile, not into code):

| metric | range across four |
|---|---|
| vocal low / high | 62-69 / 81-86 MIDI |
| vocal span | 12-24 st |
| step / leap / repeat | 0.430-0.499 / 0.147-0.180 / 0.336-0.424 |
| rest ratio | 0.287-0.540 |
| onsets per beat | 1.28-1.97 |
| Ins active / under-vocal | 0.155-0.435 / 0.034-0.186 |
| call-response | 0.769-0.879 |
| chord distinct / changes per bar | 6-8 / 0.429-0.815 |

The sectioned reference adds: intro 17, verse 40, chorus 24, bridge 9, final
chorus 42; verse median 74, chorus median 74 with final-chorus peak 86;
contour overlap 0.33/0.32; chord distinct 8, changes 0.432. Mark the
section-derived values `n=1`.

---

## 2. Work items

### W1. [DONE] Target profile v2 and a target comparison on the default card

**Addresses:** P0-1, P1-6.

**Problem.** `assets/target_profile.json` records only pace, long-note share,
rhythm variety and a few descriptive counts. `validate_and_inspect.py` compares
range, tessitura, chords, Ins, step/repeat/rest and onsets only to the corpus,
and prints those comparisons under `--verbose` as `BAND (info)`.

**Change.**

1. Extend `scripts/measure_targets.py` to compute and write:
   - `vocal_low`, `vocal_high`, `vocal_span`
   - `verse_median`, `chorus_median`, `chorus_peak`, `chorus_lift`,
     `verse_density`, `chorus_density` (only when section labels exist)
   - `chord_symbols`, `chord_distinct`, `chord_changes_per_bar`
   - `ins_active_ratio`, `ins_under_vocal`, `call_response`
   - `step_ratio`, `leap_ratio`, `repeat_ratio`, `rest_ratio`,
     `onsets_per_beat`, `contour_overlap`
   - `section_lengths` (only when section labels exist)
2. Write `target_profile/2` with, for every metric, `min`, `max`, `median`,
   `values`, `n`, and a `why` string. Add bands only where a threshold is
   meaningful; write `null` plus `section_metrics_status: "unlabelled"` when the
   metric cannot be measured. Never silently substitute corpus numbers for
   target numbers.
3. Add a labelled fixture for section-dependent metrics. Preferred: restore
   the four LoRA originals' section labels. Fallback: commit the owner's
   `hilarious-goldfish.abc` (or a reconstruction with a clear provenance note)
   under `tests/fixtures/target/sectioned/` and mark every section-derived
   metric `n=1`. Do not claim a four-file section distribution.
4. Add `target_compare` to `validate_and_inspect.py`. For each metric emit
   `{metric, value, target, side, actionable, source}`. The default compact card
   prints one `TARGET` line: `TARGET matches profile` or the top three
   actionable deltas, e.g. `TARGET range 18 vs 24; ins_active 0.76 vs 0.24;
   repeat 0.03 vs 0.34`. `--verbose` prints the full comparison and keeps
   `BAND (info)` for corpus context.
5. Gate `seconds_per_lyric_line` when the line count is known from the compiler
   report or a `w:` line. For a bare-ABC estimate, print the line band as
   context, not a flag. This closes the hole where the candidate's 6.46 s/line
   sat just below the 6.52 minimum and was not reported.
6. Keep corpus-band notes verbose-only and explicitly labelled `corpus`, but
   stop using "corpus" as the reason a target delta is ignored.

**Acceptance.**

- `python3 scripts/measure_targets.py --abc-dir tests/fixtures/target/lora
  --lyrics tests/fixtures/target/lyrics_only.txt --json` reproduces the table
  in §1 within rounding; the shipped profile regenerates byte-identically.
- Inspector on the goldfish fixture prints `TARGET matches profile` or only
  expected one-file section deltas.
- Inspector on the candidate-like fixture prints `range`, `ins_active`, `repeat`
  and `chords` deltas **without** `--verbose`.
- Inspector on the candidate prints the `seconds/line` band failure.
- A metric with no target source is shown as `n/a`, never as a corpus number.

**Tests.** `tests/test_target_compare.py`, extend
`tests/test_target_fixtures.py`, update the profile-regeneration assertion.

---

### W2. [DONE] Form plan: let the target form reach the skeleton

**Addresses:** P0-2, P3-13.

**Problem.** `intake_lyrics.py` derives sections from the lyric file's headers,
uses a fixed 4-bar shatr budget, creates `same_as` for a repeated chorus, and
puts an intro line at bar 1. The model can edit the resulting JSON, but the
printed instructions say "fill only voc/ins", the fill schema forbids filling a
`same_as` section, and `SKILL.md` says corpus bands are "never a reason to add
or remove sections". The result is an 8-bar intro, no bridge, and a 24-bar
repeated chorus even when the target has 17/9/42.

**Change.**

1. Add `--form-plan PATH` to `intake_lyrics.py`. Suggested schema
   (`form_plan/1`; adjust names during implementation if needed, but support
   every field below):
   ```json
   {"schema": "form_plan/1",
    "sections": [
      {"id": "intro", "kind": "intro", "source": "intro", "bars": 17,
       "instrumental_before": 4, "vocal_bars": 8,
       "instrumental_after": 4, "pickup": 1},
      {"id": "verse_1", "kind": "verse", "source": "verse_1", "bars": 40},
      {"id": "chorus", "kind": "chorus", "source": "chorus", "bars": 24},
      {"id": "bridge", "kind": "bridge", "source": "verse_2", "bars": 9,
       "metric_break": {"bar": 5, "meter": "1/4"}},
      {"id": "chorus_2", "kind": "chorus", "source": "chorus", "bars": 42,
       "copy_from": "chorus", "tag_from_bar": 41}
    ]}
   ```
2. `build_skeleton` must:
   - emit instrumental bars as `{}` / `{"ch": ...}` with no `syl` and no
     vocal notes;
   - place the lyric lines after `instrumental_before`;
   - distribute a line's syllables over the form section's `vocal_bars` (not a
     hard-coded 4 per line), reusing `bar_syllable_ranges`;
   - allow a section `kind` override (e.g. `[Verse 2]` -> `bridge`);
   - emit a final chorus longer than its source as explicit bars using
     `from`/`take` for the copied bars plus explicit bars for the tag, instead
     of `same_as`; do not require `same_as` for a recomposed section;
   - set `meta.vocal_range` from the target profile defaults (W3);
   - write the form plan and the source-line mapping into the intake JSON so the
     compiler report can use it.
3. Remove "never add or remove sections" as an absolute. Replace it with:
   "Corpus section-count bands are information. The form plan and the lyric
   structure are actionable. A bridge or a longer intro is allowed when the
   target profile or the brief asks for it."
4. Do **not** add a compiler schema break. Use the existing `bridge` kind,
   arbitrary bar lists, `from`/`take`, and explicit bars. `bad_verse_bars` must
   keep applying only to `kind: verse`.
5. Keep the no-form-plan path working: default to lyric headers, but print the
   target's `reference_form` (one-file, clearly labelled) and the instruction
   to write a form plan when the brief calls for it.

**Acceptance.**

- A form plan with `intro 17, verse 40, chorus 24, bridge 9, chorus 42`
  compiles with `--strict` and no `bad_verse_bars`.
- The inspector's `FORM` line prints `intro 17 verse 40 chorus 24 bridge 9
  chorus_2 42` (or equivalent).
- The first four intro bars are instrumental (`voc` rest, no `syl`), and no
  lyric line is reported unused.
- The bridge's 1/4 bar does not produce a 5-bar bayt flag.
- Existing intake on `tests/sample_prompt.txt` and the three
  `tests/prompts/*` still works; the compiled output is unchanged when no form
  plan is supplied, except for W3's range/meta changes.

**Tests.** `tests/test_form_plan.py`, `tests/test_intake_kinds.py` updates.

---

### W3. [DONE] Range, span and tessitura from the target profile

**Addresses:** P0-3, P1-5.

**Problem.** `meta.vocal_range` defaults to `[48,84]`; `DEFAULT_TARGETS`
`vocal_span` is 20 (corpus p90); `vocal_craft.md` says "start the verse low"
and "lift the ajuz 4-7 semitones". The target is D4-D6 (24 st), with verse
medians around D5 and a final-chorus D6. D6 is a hard `range` error.

**Change.**

1. Add `defaults.vocal_range` to `target_profile/2`: `[min(vocal_low),
   max(vocal_high)]` = `[62, 86]` for the four files; add
   `defaults.vocal_span_max` = `max(vocal_span)` = 24. Mark both "observed
   maximum, not a requirement".
2. `intake_lyrics.build_skeleton` writes `meta.vocal_range` from the profile.
   The compiler already honours `meta.vocal_range`; no compiler default change
   is needed for external files. Update `DEFAULT_TARGETS["vocal_span"]` to 24
   (or make the inspector compare to the profile's `vocal_span_max` when
   present) so an intake skeleton is not reported as `TARGET edited`.
3. Reword `SKILL.md` and `references/vocal_craft.md`:
   - "deep" is timbre, not octave; a high-tessitura verse is valid for
     tarab/operatic styles;
   - "start the verse low" is a default for a low-target style, not a law;
   - a chorus can lift by peak, tessitura or density, not only median.
4. Make the craft register check target-relative:
   - compute the verse's actual low/high range and the phrase-median span;
   - flag only when both are narrow relative to the target (and the score is
     not a target-like high narrow-median verse);
   - add a `--strict`-visible `register flat` only when the actual range is
     below the target's minimum.
5. Make the chorus-lift check peak/density-aware:
   - flag only when the chorus median is not above the verse **and** the chorus
     peak/90th percentile is not above the verse **and** the chorus density is
     not higher;
   - a flat median with a D6 peak and a denser final chorus passes.

**Acceptance.**

- A 24-st score with D6 compiles when `meta.vocal_range` is the target range;
  the inspector reports it as within the target, not as a `range` error.
- The sectioned goldfish reference reports no `register flat` flag and no
  `chorus is not above the verse` diagnostic.
- The four LoRA fixtures still pass `CRAFT` (or only expected one-file flags).
- A genuinely narrow verse (actual range below the target minimum) still
  flags.

**Tests.** `tests/test_range_profile.py`, `tests/test_craft_target.py`.

---

### W4. [DONE-ish] Harmony: target vocabulary, harmonic rhythm, intra-bar chords

**Addresses:** P1-4, P2-9.

**Problem.** `intake_lyrics.chord_loop()` assigns `Dm-Gm-Bb-A` in every 4-bar
group; `blueprint_schema.md` defines `ch` as one symbol per bar; the reference
has 8 distinct chords at 0.43 changes/bar, with mid-bar changes.

**Change.**

1. Extend the Blueprint bar `ch` field to accept either:
   - a string (one chord for the bar), or
   - a list of `{beat, symbol}` (or an equivalent compact pair list) so two
     chords can share a bar.
   Validate every symbol with `validate_chord`; emit each chord before the
   event at its beat; keep one-chord-per-bar output byte-identical for existing
   inputs.
2. Replace the fixed default loop with a target-derived progression:
   - add `chord_symbols`, `chord_distinct`, `chord_changes_per_bar` to the
     profile (W1);
   - add optional `--progression "Dm C Bb Gm Am F A Gm7 Am7"` and
     `--harmonic-rhythm 2` to intake; the skeleton assigns the progression
     across bars, allowing two-bar chords;
   - when no progression is supplied, use the target profile's chord
     vocabulary and a 2-bar rhythm, not the old four-chord loop. If the profile
     is missing, keep the old loop as a clearly labelled fallback.
3. Add a **harmony plan** step to the workflow: before filling bars, choose
   6-9 chords from the target vocabulary and a harmonic rhythm; write them into
   the skeleton/fill. Update the intake banner and `SKILL.md` to say
   "fill `voc`/`ins`/`ch`/`syl`; `ch` is a default, not a fixed loop."
4. Update `references/blueprint_schema.md` with the new `ch` form and the
   progression option. No existing field changes meaning.

**Acceptance.**

- A bar with two chords compiles; the report and inspector see both; the
  chord-change count matches.
- The default skeleton for the owner's brief uses 6-9 distinct target chords
  over a 2-bar harmonic rhythm, not four chords every bar.
- The goldfish target inspector still reports 8 distinct and 0.432/bar.
- Recompiling an existing one-chord example is byte-identical.

**Tests.** `tests/test_intra_bar_chords.py`, `tests/test_chord_profile.py`.

---

### W5. [DONE] Actionable quality gates: Ins density, melody ratios, contour

**Addresses:** P1-6, P1-7, P2-8.

**Problem.** `ins_active` and `ins_under_vocal` are info only; `call_response`
is the only Ins target and it rewards notes in gaps without penalising doubling
under the vocal. `repeat_ratio` and `step_ratio` are measured but have no gate;
`contour_overlap_max` is 0.80, far above the target's ~0.32.

**Change.**

1. Add target bands:
   - `ins_active_max` (e.g. 1.15 x four-file max; the raw max is 0.435, so
     about 0.50), `ins_under_vocal_max` (about 0.25), `call_response_min`
     (about 0.69);
   - `repeat_ratio_min` (about 0.25), `step_ratio_max` (about 0.55),
     `leap_ratio_max` (about 0.20), `rest_ratio_min` (about 0.23),
     `onsets_per_beat_max` (about 2.17);
   - `contour_overlap_max` from the sectioned reference (about 0.40), marked
     one-file and provisional.
   All values live in `target_profile/2` with `why` strings; do not bury them
   in code.
2. Add `ins` flags: continuous under-vocal doubling, especially a chorus
   ostinato under every vocal bar; too many active Ins bars; too few
   call-response answers. Add `melody` flags for low repetition, high step
   ratio, high leap ratio, high rest, high onset density, high contour
   overlap.
3. Keep them advisory by default, but make them **actionable**: they appear on
   the default card via `TARGET`/`FLAGS`, not only under `--verbose`.
4. Map "vocal-forward mix" in the brief to a low under-vocal target in the
   style parser and in `SKILL.md`.
5. Do not gate a musical choice merely because the corpus dislikes it. A
   target-like sparse verse is valid; only target-relative outliers flag.

**Acceptance.**

- A score with an ostinato under every vocal bar is flagged; the goldfish
  reference passes (Ins active 0.242, under-vocal 0.185).
- A candidate-like score (repeat 0.03, step 0.71, Ins 0.76) gets the repeat,
  step, Ins and contour deltas on the default card.
- The goldfish reference gets no step/repeat/Ins/contour flag.
- A target-like sparse score passes.

**Tests.** `tests/test_ins_density.py`, `tests/test_melody_quality.py`.

---

### W6. [DONE] Target-relative craft checks and a release checklist that matches code

**Addresses:** P1-5, P2-10.

**Problem.** `craft_checks.py` uses `verse_register_range_min: 12` on phrase
medians, a median-only chorus lift, and a bar-count-only bayt check. A 1/4 bar
or an instrumental bar can create a false 5-bar bayt. `SKILL.md` says CRAFT is
advisory but the release checklist requires "the chorus is above the verse".

**Change.**

1. Replace the median-only register check with the target-relative check in W3.
2. Make the line map meter-aware:
   - store each bar's meter/beats in the report;
   - pair lyric lines by their referenced bars, not by section bar counts;
   - ignore instrumental bars (no `syl`) when summing a bayt;
   - compare bayt length in beats to the target's 16-beat (or meter-derived)
     budget, allowing a documented metric break;
   - skip the strict 8-bar bayt rule for a `bridge` whose form plan declares a
     metric break, or for a section whose meter changes mid-section.
3. Separate **hard gates** from **style checks**:
   - hard: bar sums, voice alignment, `range`, `syl_mismatch`/`no_syl`,
     `grid`, `bad_*`, `abc2midi`, unrepresentable durations;
   - style: CRAFT, target deltas, Ins/melody/contour, rhythm variety.
4. Update the release checklist to name exactly the hard gates, then say:
   "style flags are reported; fix them unless they are a declared target trait
   or an accepted exception."
5. Add an optional `meta.flag_exceptions` list:
   ```json
   "flag_exceptions": [{"flag": "chorus_lift",
                        "reason": "target median is flat; the lift is in the peak and density"}]
   ```
   The inspector prints `ACCEPTED` and `--strict` does not fail an accepted
   style flag. Do not use this to hide structural errors.
6. Remove the contradiction between "CRAFT is advisory" and the release
   checklist. One source of truth: the code's hard-fail list.

**Acceptance.**

- The four LoRA fixtures pass CRAFT (or only explicitly expected one-file
  flags), and the reference is not told to raise its chorus.
- A 1/4 bar inside a 2/4 bridge and an instrumental intro bar do not produce a
  5-bar bayt flag.
- `--strict` fails only on the hard list plus declared targets, not on an
  accepted style flag.
- The release checklist and the code's hard-fail list are the same list.

**Tests.** `tests/test_craft_target.py`, `tests/test_release_gates.py`.

---

### W7. [DONE] Meter per bar and a 1/16 grid preference

**Addresses:** P3-11, P3-12.

**Problem.** Meter is section-level only, so the reference's 1/4 bar inside a
2/4 bridge cannot be represented in the Blueprint. The compiler picks
`L:1/32` whenever the smallest duration is below 1/4 beat, which makes the ABC
harder to read and hides a rhythm-plan problem.

**Change.**

1. Allow an optional `meter` on a bar object. The compiler uses it for that
   bar's beat sum, emits an `M:` change at the bar (and back), and records it in
   the report/line map. Keep section-level meter as the default. This is an
   optional field, not a schema break.
2. Grid:
   - keep `L:1/16` as the preferred grid;
   - when a sub-0.25-beat value appears, print a `GRID` information line and
     use `L:1/32` only if it is inside a melisma group or
     `meta.allow_1_32` is true;
   - otherwise quantize the value to the nearest 0.25 beat, print a warning,
     and fail under `--strict` with `grid` unless the Blueprint opts in;
   - add a test that a score with only 1/16 values emits `L:1/16`.
3. Add a test that a 1/4 bar inside a 2/4 section compiles and the line map
   uses the bar's actual beats.

**Acceptance.**

- A 1/4 bar inside a 2/4 section compiles; the line map is correct; the
  inspector's `FORM`/sections show the meter change.
- A score with only 1/16 values emits `L:1/16`.
- A sub-1/16 value outside a melisma produces a warning and does not silently
  downgrade the whole file to `L:1/32`.

**Tests.** `tests/test_meter_per_bar.py`, `tests/test_grid.py` (or extend
`test_representable.py`).

---

### W8. [TODO] Workflow, docs and wording

**Addresses:** P2-9, P2-10, and the user-facing side of W2-W5.

**Change.**

1. `SKILL.md`:
   - intake: read the target `reference_form`; write a form plan when the brief
     or target calls for a bridge/longer intro/recomposed chorus;
   - fill: `voc`/`ins`/`ch`/`syl`; `ch` defaults are a starting progression,
     not a fixed loop;
   - add a harmony-plan step before filling bars;
   - rewrite rule 1 (4-bar shatr is a default, not a law) and rule 5 (deep is
     timbre; high tessitura is valid; chorus lift can be peak/density);
   - replace the absolute "never add/remove sections" with the target/form-plan
     rule;
   - make the release checklist match W6.
2. `references/blueprint_schema.md`: document `vocal_range` from the profile,
   `ch` lists, per-bar `meter`, `form_plan`, `progression`, `flag_exceptions`.
3. `references/vocal_craft.md`: update the register advice and the flag table;
   add the form/harmony plan; state that the target profile, not the corpus,
   sets tessitura/chord/Ins/melody bands.
4. `references/corpus.md`: add a short "target profile" section; explain that
   LoRA sets the target and the corpus is context.
5. `README.md`, `CHANGELOG.md`, `assets/PROVENANCE.md`: new profile fields,
   version, provenance, one-file section evidence, tests.
6. Keep `SKILL.md` short. Do not add mandatory reading.

**Acceptance.** Docs and intake output agree; no "fill only voc/ins"; a fill
with `ch` overrides is a documented normal path; the release checklist and the
code's hard failures are the same list.

---

### W9. [PARTIAL] Incidental bug, tests, packaging

**Addresses:** the fact-check's additional finding and the release.

1. **Intake STOP_RE.** `intake_lyrics.py` must stop at a trailing `SCORE` block
   or ABC header, exactly as `measure_targets.count_lyrics` does. Add a test
   using `tests/fixtures/target/lyrics_only.txt`; the intake must report the
   clean 28-line/399-syllable lyric, not 193 lines / 16.3 min.
2. **Fixtures.** Add:
   - `tests/fixtures/target/sectioned/` with the labelled reference (or
     re-labelled LoRA files) and a provenance note;
   - the owner's candidate (`out/song.abc`, `out/song.report.json`) if it can be
     supplied; otherwise a small synthetic `candidate_like.abc` with range 18,
     4 chords, Ins 0.76, repeat 0.03, step 0.71 for regression tests.
3. **Tests.** Add/update the tests named in each work item, plus:
   - `tests/test_target_profile.py`: new fields, n/why, unlabelled behavior;
   - `tests/test_target_compare.py`: default card top-3 deltas;
   - `tests/test_form_plan.py`;
   - `tests/test_intra_bar_chords.py`;
   - `tests/test_meter_per_bar.py`;
   - `tests/test_range_profile.py`;
   - `tests/test_ins_density.py`;
   - `tests/test_melody_quality.py`;
   - `tests/test_craft_target.py`;
   - `tests/test_grid.py`;
   - `tests/test_intake_stops_at_score.py`.
4. Update existing tests deliberately: `test_target_fixtures.py` (profile
   regeneration with new fields; compact card still clean),
   `test_roundtrip.py` (golden example/defaults), `test_intake_kinds.py`
   (form-plan/no-form-plan), `test_representable.py` (grid/L:1/32),
   `test_variety.py` (new target gates), `test_targets.py` (default span).
   Do not weaken a test just to pass; state each deliberate change.
5. Regenerate `assets/example_*` only if intake output changes. Keep
   recompiles byte-identical.
6. Bump `VERSION`, `SKILL.md` front matter, `CHANGELOG.md`, `README.md`;
   repackage `dist/abc-score-writer-0.2.6.{zip,skill}`; extract the zip and run
   the suite there too.

---

## 3. Acceptance matrix

| feedback item | work | acceptance |
|---|---|---|
| P0-1 target profile fields | W1 | profile v2 has range/tessitura/chords/Ins/melody/section metrics; inspector prints target deltas on the default card |
| P0-2 form plan | W2 | `intro 17, verse 40, chorus 24, bridge 9, chorus 42` compiles; intro has 4 instrumental bars; final chorus 42; no `bad_verse_bars` |
| P0-3 range/span | W3 | D4-D6/24 st compiles with target range; warning, not error; reference passes register/chorus checks |
| P1-4 harmony | W4 | two chords in one bar compiles; default skeleton uses 6-9 target chords at a 2-bar rhythm |
| P1-5 craft flags | W3/W6 | goldfish reference passes CRAFT; no false register/chorus/bridge flags |
| P1-6 hidden diagnostics | W1/W5 | default card prints top-3 target deltas; `seconds/line` gates; corpus bands stay verbose-only |
| P1-7 Ins density | W5 | ostinato-under-vocal flagged; goldfish passes |
| P2-8 melody gates | W5 | repeat/step/contour deltas actionable; candidate-like score flagged; goldfish passes |
| P2-9 wording | W8 | docs/intake say fill `voc/ins/ch/syl`; harmony plan documented |
| P2-10 release contradiction | W6 | hard gates == release checklist; accepted style flag possible |
| P3-11 meter per bar | W7 | 1/4 bar inside 2/4 compiles; line map correct |
| P3-12 L:1/32 | W7 | 1/16-only score emits L:1/16; sub-1/16 warns |
| P3-13 intro | W2 | 4 instrumental intro bars + 8 vocal bars; no unused line |
| additional intake SCORE bug | W9 | intake on `lyrics_only.txt` reports 28 lines, not 193 |

---

## 4. Compatibility and versioning

- **Blueprint:** new optional fields only (`ch` list, per-bar `meter`,
  `flag_exceptions`, maybe `form_plan` metadata). Existing Blueprints compile
  unchanged; one-chord output stays byte-identical.
- **Target profile:** schema `target_profile/2`; `measure_targets.py` writes it.
  The inspector accepts `target_profile/1` by treating missing metrics as
  `n/a` and falling back to the old pace/long-note/variety bands.
- **Tests/assets:** golden files regenerate only where intake output changes;
  state which in the report. Keep `corpus_profile.json` and the phrase bank
  untouched.
- **Version:** 0.2.6. If a required field is removed or renamed, stop and report;
  that is a breaking release, not this plan.

---

## 5. Non-goals

- Do not overfit the skill to one transcription. The section-dependent metrics
  are one-file until more labelled files exist.
- Do not require D6, a 17-bar intro, a bridge, or a 42-bar chorus. Expose them
  as target options and make them easy to choose.
- Do not forbid ostinatos, scalar lines, low verses, literal repeats, or
  model-chosen motifs. Flag target mismatches; do not remove choices.
- Do not touch `corpus_profile.json`, the phrase bank, drums, quarter tones,
  `max_phrase_seconds`, the 2-round patch limit, or the no-LLM-judge rule.
- Do not claim a rating improvement. Only a Suno render can test that.

---

## 6. Verification commands

Run with `abc2midi` installed.

```bash
# 1. Baseline and final
python3 -m unittest discover -s tests

# 2. Target profile regeneration
python3 scripts/measure_targets.py \
  --abc-dir tests/fixtures/target/lora \
  --lyrics tests/fixtures/target/lyrics_only.txt \
  --json > /tmp/profile.json
diff <(python3 -m json.tool assets/target_profile.json) \
     <(python3 -m json.tool /tmp/profile.json)

# 3. Reference fixture: no false target flags
python3 scripts/validate_and_inspect.py \
  tests/fixtures/target/sectioned/goldfish_sectioned.abc --verbose

# 4. Candidate-like fixture: default card shows deltas
python3 scripts/validate_and_inspect.py \
  tests/fixtures/target/agent/candidate_like.abc

# 5. Form plan end to end
python3 scripts/intake_lyrics.py --in prompt.txt \
  -o out/intake.json --skeleton out/skeleton.json \
  --form-plan tests/fixtures/form/goldfish_form.json
python3 scripts/compile_abc.py \
  --skeleton out/skeleton.json --fill out/fill.json \
  -o out/song.abc --intake out/intake.json \
  --report out/song.report.json --strict
python3 scripts/validate_and_inspect.py out/song.abc \
  --report out/song.report.json --verbose

# 6. Determinism
python3 scripts/compile_abc.py ... -o /tmp/a.abc
python3 scripts/compile_abc.py ... -o /tmp/b.abc
cmp /tmp/a.abc /tmp/b.abc
```

The form-plan fixture may need a small hand-written fill for the verification;
the test suite should carry the actual fixture.

---

## 7. Report back

Provide:

1. A before/after table for the owner's brief: tempo, meter, bars, sung seconds
   per line, total minutes, form, range, chords, Ins density, and flags.
2. Every new threshold with its source files and `status` (`provisional`,
   `n=1`, `unlabelled`), and the exact rule used to derive it.
3. The decisions made: form-plan schema, range/span defaults, chord-default
   change, contour threshold, grid policy, which old tests changed and why.
4. Anything still unverified: the candidate artifacts, the exact
   `hilarious-goldfish.abc`, the section labels for the four LoRA files.
5. Questions for the owner:
   - Can you supply `hilarious-goldfish.abc` and `out/song.abc` so the
     acceptance cases become real regression fixtures?
   - Do you approve changing the default chord loop to a target-derived
     progression?
   - Can you supply section labels or more LoRA transcriptions to widen the
     section/melody evidence beyond one file?
6. A statement that no rating improvement is claimed; the next test is one Suno
   render from a score made with the new defaults.
