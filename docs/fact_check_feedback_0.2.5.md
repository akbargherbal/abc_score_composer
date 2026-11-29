# Fact check: `feedback.md` against `abc-score-writer` 0.2.5-preview

**Scope.** This checks the feedback's factual claims against the shipped
0.2.5-preview source and fixtures. It does not re-rate the music.

**Source used.** The contents of `dist/abc-score-writer-0.2.5-preview.zip`
match the repository tree at `VERSION` 0.2.5. The feedback's candidate artifacts
(`out/song.abc`, `out/song.report.json`, `hilarious-goldfish.abc`) are **not**
in the repository or the dist archive, so the candidate's exact numbers cannot
be re-run here. The LoRA target fixtures are present:
`tests/fixtures/target/lora/{goldfish,hog,shellfish,vulture}_*.abc` and
`tests/fixtures/target/agent/bear_agent_4-4_93bpm.abc`.

**Environment difference.** This container has no `abc2midi`. The inspector's
`--json` and `--verbose` output is usable, but the test suite reports 14
failures and 4 skips because `abc2midi not found` makes `ok` false. The
feedback's `abc2midi 4.88` environment is the right one for the full suite.

**Reconstruction used below.** To test section-dependent checks, the shipped
`goldfish_lora_2-4_74bpm.abc` was copied and `% intro` / `% verse` / `% chorus`
/ `% bridge` / `% chorus_2` markers were inserted at bars 1, 18, 58, 82 and 91
(the 17/40/24/9/42 shape stated in the feedback). This is a **reconstruction**,
not the owner's `hilarious-goldfish.abc`; it preserves the notes, chords and
meter, but not necessarily the original source-line grouping.

---

## 1. The reference is the goldfish target

The profile entry for `goldfish_lora_2-4_74bpm.abc` and the shipped fixture
agree on every field the profile measures:

| field | profile | inspector on fixture |
|---|---:|---:|
| bars | 132 | 132 |
| total minutes | 3.55 | 3.55 |
| notes | 519 | 519 |
| notes / syllable | 1.301 | 1.301 |
| syllables / second | 1.972 | 1.97 |
| longest run | 11.96 s | 11.96 s |
| rhythm variety | 0.454 | 0.454 |
| meter / tempo | 2/4 / 74 | 2/4 / 74 |

The profile is documented in `README.md` as measured on "the owner's four LoRA
transcriptions of the same 28-line poem". The feedback's identity claim is
therefore **verified by measurement**, though not by file hash: the actual
`hilarious-goldfish.abc` is absent, so the inference is that it is the same
music as the shipped goldfish fixture, perhaps with section labels and source
line breaks restored.

The reconstructed sectioned copy reproduces the feedback's inspector output
almost exactly:

```text
FORM 132 bars  2/4  Dm  74 BPM  | intro 17 verse 40 chorus 24 bridge 9 chorus_2 42
PACE 7.22 s/line  1.97 syl/s  3.55 min
VOCAL range D4-D6 (24 st)
REGISTER verse 74.0  chorus 74  lift +0 st
INS active 32/132 bars  under-vocal 0.18  call-response 0.77
PHRASE longest 11.96s  |  CHORDS 0.43/bar  m, maj, m7
CRAFT long-notes 0.03  register-range 4
CRAFT FLAGS register flat: verse line medians span 4 st; lift the ajuz 4-7 semitones
VARIETY rhythm verse 0.62 chorus 0.51  contour-overlap verse 0.33 chorus 0.32
  chords {'distinct': 8, 'changes_per_bar': 0.432}
DIAGS chorus is not above the verse; lift the chorus register
```

The exact `bayt ... spans 5 bars` bridge flags were not reproduced because the
shipped fixture has no section labels and no original source-line grouping;
the reconstruction puts each bar on its own line. The flag family is confirmed
by the source: `craft_checks.analyse_craft` pairs lyric-line entries and
requires every bayt to total 8 bars, with no meter awareness.

---

## 2. Claim-by-claim verdicts

Status key: **VERIFIED** = source/fixture proves the claim; **VERIFIED\*** =
mechanism and measured target values verified, but the exact candidate artifact
is absent; **PARTLY** = the core is real but a detail is wrong or overstated;
**UNVERIFIED** = cannot check from the available files.

| id | claim | verdict | evidence |
|---|---|---|---|
| TL;DR-1 | The 8/10 reference is one of the skill's LoRA targets, and the inspector still flags it. | **VERIFIED\*** | All eight profile fields match the shipped goldfish fixture exactly. A sectioned reconstruction reproduces `register flat` and the `chorus is not above the verse` diagnostic. Exact bridge flags depend on the missing original file. |
| TL;DR-2 | The release gate is a mix of LoRA-calibrated pace/density and corpus/schema defaults for range, span, chorus lift, form, harmony, instrumentation. | **VERIFIED** | `target_profile.json` only writes bands for `syllables_per_second`, `seconds_per_lyric_line`, `long_note_share_max`, `rhythm_variety_min`. `DEFAULT_TARGETS` still has `vocal_span: 20` (corpus p90) and `chorus_lift: 3` (corpus p75). `vocal_range` defaults to `[48,84]`. Form comes from lyric headers. `chord_loop` is fixed. |
| TL;DR-3 | The skeleton decides intro length, Verse 2 vs bridge, repeated chorus, and the fixed `Dm-Gm-Bb-A` loop before the model writes a note. | **VERIFIED** | Running `intake_lyrics.py` on the clean part of `lyrics_only.txt` produces intro 8, verse 40, chorus 24, verse 2 8, `chorus_2 same_as chorus`, outro 8; every bar's `ch` comes from `chord_loop()`. No bridge is created unless the lyric header says so. |
| TL;DR-4 | The useful corpus-band diagnostics are verbose-only, labelled `(info)`, and `SKILL.md` says they are never a reason to add/remove sections. | **VERIFIED** | `validate_and_inspect.py` lines 511-547 build `band_flags`; `print_compact` ignores them; `print_verbose` prints `BAND (info)`. `SKILL.md` line 84 says exactly that. |
| TL;DR-5 | Part of the gap is model choice, not schema. | **PLAUSIBLE, NOT CODE-VERIFIABLE** | The choices named (ostinato, scalar lines, no `ch` override, conservative tessitura, arpeggio intro) are allowed by the schema. The feedback's own attribution is reasonable; there is no code fact to falsify. |
| P0-1 | `target_profile.json` omits range, tessitura, chord vocabulary/harmonic rhythm, Ins density, repeat/step/leap/rest, and section lengths. | **VERIFIED** | `measure_targets.py` writes only the eight metrics in section 1. `build_profile` writes bands only for pace, long-note share and rhythm variety. |
| P0-1 | Those omitted dimensions are measured only against corpus bands, as info. | **VERIFIED** | `validate_and_inspect.py` reads corpus percentiles for span, step, leap, repeat, onsets, rest, Ins, call-response, chorus lift and chord changes, and prints them as `BAND (info)` under `--verbose`. |
| P0-1 | The proposed profile extension is feasible as stated. | **PARTLY** | Range, chord, Ins and melody ratios are computable from the four shipped fixtures. `verse_median`, `chorus_median`, `chorus_peak`, `chorus_lift` and `section_lengths` are **not** computable from the shipped target files: they have no section labels (the pack calls them "cleaned"). These need the labelled reference or re-labelled LoRA files, and must be marked as one-file evidence. |
| P0-2 | Form is derived from lyric headers; the skeleton produced intro 8, verse 40, chorus 24, verse 2 8, chorus `same_as`, outro 8. | **VERIFIED** | Reproduced with `intake_lyrics.py` on the clean portion of the shipped lyrics fixture. The extra `[End]` block in the full run is a separate intake bug (see §4). |
| P0-2 | The intake banner shows the target's intro 17 and bridge 9, then the skeleton ignores them. | **PARTLY** | The numbers 17 and 9 are printed from the **corpus** profile (`reference.section_lengths_p50`), not from the LoRA target profile. The target profile has no section lengths. The reference happens to follow the corpus medians, but the feedback's attribution to "the target" is imprecise. |
| P0-2 | The model cannot turn Verse 2 into a bridge, add an instrumental intro, or recompose the final chorus. | **PARTLY** | The **skeleton** cannot; the **compiler** can. `resolve_sections` accepts `bridge`, arbitrary bar counts, `same_as` with `take`, and bar-level `from`/`take` with explicit `voc`/`ins`/`syl`/`ch`. `bad_verse_bars` applies only to sections whose `kind` is `verse`. The real gaps are intake/form planning and the craft lints, not representability. |
| P0-3 | Default range `[48,84]` and `targets.vocal_span` 20 exclude the reference's D4-D6 (24 st); D6 is a hard `range` error. | **VERIFIED** | `compile_abc.py` line 617 defaults `vocal_range` to `[48,84]`; D6 is MIDI 86, outside. `DEFAULT_TARGETS["vocal_span"]` is 20. The target profile does not set a range. |
| P0-3 | `vocal_craft.md` says "start the verse low" and "lift the ajuz 4-7 semitones"; the reference sits at a high median and belts D6. | **VERIFIED** | `references/vocal_craft.md` lines 79-83 say exactly that. The sectioned reconstruction gives verse median 74 (D5) and final-chorus peak 86 (D6). |
| P1-4 | The skeleton assigns a fixed `Dm-Gm-Bb-A` loop; one chord per bar; the reference has 8 distinct chords at 0.43 changes/bar with mid-bar changes. | **VERIFIED** | `intake_lyrics.py` `chord_loop()` and `build_skeleton()`; `blueprint_schema.md` defines `ch` as one symbol. The goldfish fixture inspector reports 8 distinct, 0.432/bar, and the ABC contains bars such as `"Gm"z3G"C"G2G2` and `"Bb"f2dd"Gm"ccB2`. |
| P1-5 | `register flat`, median-only chorus lift, and the 4-bar bayt assumption produce false flags on the reference. | **VERIFIED\*** | The sectioned reconstruction reproduces `register flat: ... span 4 st` (`verse_register_range_min` is 12) and `DIAGS chorus is not above the verse` (`lift <= 0`, median-only). The exact bridge 5-bar flag is not reproduced because the original line grouping is absent, but the bayt check is bar-count-only and meter-blind in source. |
| P1-6 | Useful diagnostics are verbose-only; `seconds_per_lyric_line` is computed but only `syllables_per_second` gates. | **VERIFIED** | `print_compact` only prints CRAFT/TARGET/VARIETY/PACE failures; `band_flags` only in `print_verbose`. Lines 426-428 say "seconds_per_line is printed for context but never flagged on its own ... Only syllables_per_second gates." |
| P1-7 | Ins density and under-vocal doubling are not gated. | **VERIFIED** | The only Ins target is `call_response` (default 0.6). `ins_active_ratio` and `ins_under_vocal` are metrics and corpus-band info only. Goldfish: 32/132 active (0.242), under-vocal 0.185, call-response 0.769. |
| P2-8 | Melody-quality metrics are measured but not gated; contour-overlap max 0.80 is loose. | **VERIFIED** | `analyse_variety` flags only rhythm variety and contour overlap. There is no repeat/step gate. `contour_overlap_max` is 0.80. The sectioned reconstruction gives contour 0.33/0.32, repeat 0.336, step 0.485. |
| P2-9 | Workflow wording discourages chord work. | **VERIFIED** | Intake prints `SKELETON ... (fill only voc/ins)`; `SKILL.md` says "fill `voc`/`ins`"; `blueprint_schema.md` says `ch` may be overridden. |
| P2-10 | CRAFT advisory and release checklist contradict; 2-round patch limit. | **VERIFIED** | `SKILL.md` line 105 says "CRAFT is advisory: mention any flag, do not chase it"; line 108 says release requires "the chorus is above the verse and the vocal span fits one singer". Lines 22-25 set the 2-round limit. |
| P3-11 | Meter is section-level only; the reference has a 1/4 bar inside a 2/4 bridge. | **VERIFIED** | Schema/compiler only support a section `meter`. The goldfish fixture has a 1/4 bar at bar 87 inside the reconstructed 2/4 bridge. |
| P3-12 | The candidate emits `L:1/32` because of 0.375- and 0.125-beat values; prefer 1/16. | **PARTLY** | The grid code chooses `L:1/32` when the smallest duration is below 1/4 beat (e.g. 0.125), not because of 0.375. A 0.375-beat value alone keeps `L:1/16`. The conclusion (candidate used sub-1/16 values) is plausible; the stated cause is imprecise. |
| P3-13 | Intro lyric lines are forced to bar 1; `--strict` requires `syl` on every vocal bar. | **PARTLY** | Intake does place the first line at bar 1. But `--strict` only requires `syl` when a bar has vocal groups (`compile_abc.py` lines 730-743); an instrumental bar with `voc: rest` and no `syl` is already legal. The real blocker is the skeleton, not the strict check. |

---

## 3. Measured target values available from the shipped four files

These are the values a target profile v2 can compute **without** section labels.
They support the feedback's central claim that the candidate is outside the
target distribution on many dimensions.

| metric | goldfish | hog | shellfish | vulture |
|---|---:|---:|---:|---:|
| vocal low | 62 (D4) | 69 (A4) | 67 (G4) | 69 (A4) |
| vocal high | 86 (D6) | 82 (Bb5) | 84 (C6) | 81 (A5) |
| vocal span | 24 | 13 | 17 | 12 |
| step ratio | 0.485 | 0.430 | 0.499 | 0.437 |
| leap ratio | 0.180 | 0.147 | 0.148 | 0.175 |
| repeat ratio | 0.336 | 0.424 | 0.353 | 0.388 |
| rest ratio | 0.287 | 0.448 | 0.540 | 0.368 |
| onsets / beat | 1.97 | 1.50 | 1.28 | 1.75 |
| Ins active ratio | 0.242 | 0.319 | 0.435 | 0.155 |
| Ins under-vocal | 0.185 | 0.150 | 0.186 | 0.034 |
| call-response | 0.769 | 0.791 | 0.879 | 0.783 |
| chord distinct | 8 | 6 | 7 | 7 |
| chord changes / bar | 0.432 | 0.429 | 0.815 | 0.451 |

The candidate values in the feedback's table (range 18, Ins 0.76, chords 4,
repeat 0.03, step 0.71, etc.) are consistent with the skill's defaults and the
model choices described, but cannot be re-measured here without `out/song.abc`.

---

## 4. Corrections and additional findings

1. **"Intake shows the target's form" is wrong in attribution.** The 17/40/24/9
   section medians are corpus p50 values, printed from
   `assets/corpus_profile.json`. The target profile has no section lengths at
   all. The reference follows those corpus medians, but the skill did not show
   target form.
2. **Section metrics need labelled files.** The four LoRA fixtures are
   "cleaned" and have no `%` section labels. A profile v2 cannot compute
   `verse_median`, `chorus_median`, `chorus_peak`, `chorus_lift` or
   `section_lengths` from them. Add the labelled reference (or re-labelled LoRA
   originals) and mark those metrics as one-file evidence.
3. **"Cannot represent the target" is overstated.** The compiler already
   represents a 17-bar intro, a 9-bar bridge, a 42-bar final chorus, a 1/4 bar
   stream (via section meter) and bar-level copies. The missing piece is an
   intake/form plan and the lints that reject the result. Do not add a schema
   break for representability.
4. **P3-12's cause is narrower.** Only durations below 0.25 beat force
   `L:1/32`; 0.375 beat does not. The fix should target sub-1/16 values inside
   melismas, not 0.375-beat values.
5. **P3-13's strict claim is too broad.** `--strict` does not demand `syl` on a
   bar that has no vocal groups. An instrumental intro bar with `voc: rest` is
   already legal. The fix belongs in intake/form planning.
6. **The chorus-lift line is a `DIAGS`, not a `CRAFT FLAG`.** The feedback
   sometimes folds it into CRAFT. The effect is the same: the inspector tells
   the author to change a target trait.
7. **Additional intake bug (not in the feedback).** `intake_lyrics.py` does not
   stop at a trailing `SCORE` block. Running it on the shipped
   `tests/fixtures/target/lyrics_only.txt` ingests `SCORE 1:` and `SCORE 2:`
   as 165 extra lyric lines, producing `[End]` with 454 bars and a 16.3-minute
   intake estimate. `measure_targets.count_lyrics` already has a `STOP_RE` for
   this. The intake needs the same guard. This matters whenever the owner's
   brief includes a reference score after the words.
8. **Candidate artifacts absent.** The feedback's exact candidate numbers and
   the `CRAFT FLAGS` line for `hilarious-goldfish.abc` cannot be turned into
   regression tests until those files are added to the repository.

## 5. Bottom line

The feedback's diagnosis is substantially correct. The strongest claims —
the reference is the goldfish target; the release gate mixes LoRA-calibrated
and corpus/schema defaults; form, tessitura, harmony and Ins density are not
target-calibrated; the useful deltas are verbose-only; craft checks flag target
traits — are all supported by the 0.2.5 source and fixtures.

The corrections do not weaken the fix; they change its scope:

- add a **form plan**, not a schema break;
- add **target-profile fields** where they are measurable, and mark the
  section-dependent ones as one-file evidence until labelled files exist;
- make **range/span** target-derived, but treat D6 as the target maximum, not a
  requirement;
- make **craft and melody gates target-relative** and surface them on the
  default card;
- fix the **intake `SCORE` bug** while touching intake.

The implementation plan is in `docs/fix_plan_v0.2.6.md`.
