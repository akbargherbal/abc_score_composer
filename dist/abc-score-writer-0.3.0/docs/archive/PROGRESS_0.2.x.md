# abc-score-writer 0.3.0: progress

Branch: `main` (from `5572137`)
Plan: `docs/PLAN_0.3.0.md`
Last updated: 2026-12-11   Tests: 275 passed, 3 skipped (abc2midi present)
Next: 0.3.0 step 0 — branch `release/0.3.0`, push the tag `pre-0.3.0`; then step 1, clean out the 0.2.x pages. Not started: the owner asked for no implementation this session. Housekeeping: plan §6.

## 0.3.0 (planned) — the paradigm release

- [ ] 0 baseline: branch `release/0.3.0`, tag `pre-0.3.0` pushed
- [ ] 1 clean out: archive 0.2.x docs, new `PROGRESS.md`, in-progress README (C1)
- [ ] 2 `paper.py` + schemas (C2)
- [ ] 3 `check_lyrics.py` (C3)
- [ ] 4 intake re-cut: scan, mandatory form plan, no chords, reader split (C4)
- [ ] 5 inspector reader split (C5)
- [ ] 6 packaging `--song-dir` (C6)
- [ ] 7 SKILL, roles, template zip (C7)
- [ ] 8 tests, docs, README from scratch, dist, tag `v0.3.0` (C8)

Every item is one commit and a push. `PROGRESS.md` gets three lines in the same
commit. See `docs/PLAN_0.3.0.md` §6.

## 0.2.23 (released) — corpus reuse audit

The corpus is the owner's own 4–5/5-star Arabic pop selection, made for copying,
adapting, remixing and mixing. This release audits every agent-facing surface
for explicit, soft or implicit barriers to reuse and replaces them with
reuse-permissive instructions plus provenance.

- [x] audit `SKILL.md`, `references/`, script output, `.opencode/agents/composer.md`, the facilitator prompt and the debug template
- [x] remove or reframe "do not copy", "novelty", "too close", "original" language
- [x] make the corpus visible and easy to reuse (retrieval/import) and record what was used
- [x] acceptance tests: a score that reuses or copies corpus material passes; the composer sees no discouraging similarity line
- [x] write the audit plan from `docs/CORPUS_REUSE_NOTE.md` §5 → `docs/PLAN_0.2.23.md`

Plan: `docs/archive/PLAN_0.2.23.md`. Scope note: `docs/CORPUS_REUSE_NOTE.md`.

Suite: 275 passed, 3 skipped (abc2midi present). Dist and template extracted and
checked; the 0.2.23 package passes its own suite.

Archive: `docs/archive/PLAN_0.2.23.md`.

Decision log: `docs/DELIBERATION_paradigm_shift.md` §11.2 (2026-12-09).

## 0.2.22 (native ABC output + final stop bar)

- [x] compiler: paired native `V:` groups, one music line per voice, 1–4 bars
- [x] compiler: `M:` fields for meter changes (no inline `[M:...]`)
- [x] compiler: native duration set (no 7/14/15 units in `song.abc`)
- [x] compiler: default final full-bar rest; report `native.file_bars` /
      `native.file_seconds`
- [x] inspector: `native_format` gate for compiler output; stop-bar trim
- [x] tests: native format, note/rest ending, meter, durations, trim parity
- [x] example and main goldens refreshed; validation goldens unchanged
- [x] debug template 0.2.22 (`docs/templates/abc-debug-template-0.2.22.zip`)
- [x] release: `dist/abc-score-writer-0.2.22.zip` and `.skill`
- [x] template: `docs/templates/abc-debug-template-0.2.22.zip`

Suite: 259 passed, 3 skipped (abc2midi present). Dist and template extracted and
checked; the 0.2.22 package passes its own suite.

Archive: `docs/archive/PLAN_0.2.22.md`.

## 0.2.21 (the P0 contract + r2.4 debug-session fixes)

- [x] P0 charter pass: remove `SHARE_MAX`, tempo defaults/floors, default targets;
      demote the duration window; make `vocal_range` opt-in; rewrite `SKILL.md`
- [x] inspector: profile rows are `reference_deltas`; `target_deltas` is
      owner-only; profile is not loaded by default
- [x] `rest_ratio_sung` and the `rest_ratio` definition
- [x] `author_fill.py` `|` bar boundary and clean `[bad_fill]` errors
- [x] intake cue-header merge (no empty section)
- [x] `predicted_seconds` at the score tempo; intake estimate preserved
- [x] Instrument texture reference and the notation-demo label
- [x] duration/test-reference doc fixes
- [x] release: `dist/abc-score-writer-0.2.21.zip` and `.skill`

Archive: `docs/archive/PLAN_0.2.21.md`,
`docs/archive/DECISION_0.2.21.md`,
`docs/archive/SNAGS_R2.3_VERIFICATION.md`.

## 0.2.20 (the frame, not the tempo)

- [x] patch 1: syllable-driven line grid (4/5 bars per hemistich, bayt 8/10)
- [x] patch 2: smallest instrumental block, 4+4 furniture (`MIN_INTRO_BARS`, `MIN_OUTRO_BARS`)
- [x] patch 3: declamation text in `references/vocal_craft.md` section 4
- [x] thresholds, docs and tests updated (`line_bars_allowed`, `bayt_bars`, `est_bars_for`)
- [x] Release: VERSION 0.2.20, CHANGELOG, PROGRESS, dist pair

Suite: 238 passed, 2 skipped with abc2midi present. This sandbox reports 34
pre-existing failures and 4 errors, identical in 0.2.19, because abc2midi is
missing.
y lyrics intake: 120 sung + 8 furniture = 128 bars, 232.7 s, 6.2% non-vocal
(0.2.19: 96 + 24 = 120 bars, 218.2 s, 20%).

## 0.2.19 (softer messages, wider duration window)

- [x] patch A: soften breath message in `craft_checks.py` (optional; add r: only where phrase needs air)
- [x] patch B: make 12s vocal run message informational only in `validate_and_inspect.py`
- [x] patch D: raise `WINDOW_FLOOR_FRACTION` from 0.15 to 0.20 (min 80% of cap); update docs and tests
- [x] Update VERSION, SKILL.md frontmatter, assets/craft_thresholds.json, assets/target_profile.json, README.md
- [x] Release: VERSION 0.2.19, CHANGELOG, PROGRESS, dist pair

Last step: Release (VERSION 0.2.19, dist pair).
Next: none; 0.2.18 is packaged. The line-length range item stays out of scope.
Suite: 237 passed, 2 skipped, run twice; 24 subtests passed.
Notes: 177 liked scores measured independently: min low 53 (p10 57, median 60),
max high 89 (p10 82, median 84, p90 86); 71/177 rejected by the old [60, 88].
SKILL.md is 9,493 B (down from 10,528 B).

## 0.2.17 (install, stop rule, smaller reading)

- [x] I1 install.sh allowlist
- [x] I2 README install and quick-start paths
- [x] I3 deployed smoke helper + tests/test_install.py
- [x] S1 stop rule and absolute delivery path
- [x] S2 default output: no info card, no matches suffix
- [x] R1 one table of all lines
- [x] R2 accepted forms in bad_fill/bad_chord
- [x] R3 bracketed error tags
- [x] R4 remove target_profile pointer from SKILL
- [x] M1 measured Ajam progression + no-entry notice
- [x] D1 duration window floor 15% (behaviour change)
- [x] Release: VERSION 0.2.17, CHANGELOG, PROGRESS, dist, tag v0.2.17-rc1

Last step: Release (VERSION 0.2.17, dist pair, tag v0.2.17-rc1).
Next: none; 0.2.17 is packaged. Item 6 (line-length range) still awaits approval.
Suite: 233 passed, 2 skipped, run twice; install tests 6 passed.
Open: item 6 line-length range still awaits approval.

## 0.2.16 (line plan, workstream E)

- [x] E0 bare target deltas labelled TARGET (info)
- [x] E1 prosody_weight.py (syllable weights)
- [x] E2 line_plan in intake.json + line card
- [x] E3 author_fill --derive-syl, --breath no longer default
- [x] E4 compiler takes the line ending from the plan
- [x] E5 prose: line card, one new worked line
- [x] E6 line-plan default-on, --line-plan legacy; release
- [x] E7 one info card in the inspector

## 0.2.15 (duration window, workstream A)

- [x] A1 window() in lyric_duration.py
- [x] A2 N gate and window tempo in intake_lyrics.py
- [x] A3 window tempo and 4-bar block selector
- [x] A4 grow_sections_to_bars placement
- [x] A5 window path integrated (skeleton grows into the window)
- [x] A6 validator window
- [x] A7 docs/numbers, rewritten tests, measure_targets window block
- [x] A8 release: VERSION 0.2.15, CHANGELOG, byte-identical .zip/.skill; S3B stays 0.2.17

Last step: E6 (release). Next: tag v0.2.16-rc1; 0.2.17 line-length range (S3B) awaits approval.
Suite: 209 passed, 2 skipped, run twice. Compact card 120/67 words. Legacy mode
matches v0.2.15 bytes. SKILL.md footprint 32,218 B (limit 32,605 B, 387 B
headroom).

## 0.2.14 (out.zip delivery)

- [x] S0 baseline recorded; reference artifact diff is the expected six files
- [x] S1 scripts/package_out.py + tests/test_package_out.py
- [x] S2 SKILL.md section 6, VERSION/frontmatter, CHANGELOG, footprint budget
- [x] S3 progress, version collision, verifier retirement
- [x] S4 suite, footprint, manual packaging checks
- [x] S5 package 0.2.14 (.zip and .skill, byte-identical); retire interim artifact
- [ ] S3B line-length range implementation (moved to 0.2.17); awaits approval

## 0.2.13 (false alarms and separation)

- [x] S0 fixtures: 16 good + 6 weak + FIXTURES.md, byte-identical
- [x] S1 remove false alarms on the good set (seconds, line/verse gating, advisory bands, SKILL wording)
- [x] S2 separate good from weak on step and repeat (`step_ratio_max` 0.69, `tests/test_separation.py`)
- [x] S5 VERSION 0.2.13, CHANGELOG, packages; footprint 31,003 B
- [x] S3A line-length range design document (`docs/design_line_length_range.md`)
- [ ] S3B implementation (0.2.17); awaits the second approval

## 0.2.12 (I1-I4)

- [x] I1/I2 line and section end-hold counts (info only)
- [x] I3 very-short-note count + threshold + metrics doc + flag locations
- [x] I4 step/repeat/variety demoted to info; patch-cap recommendation written
- [x] Hard gates, ABC, report JSON and exit codes unchanged
- [x] VERSION, CHANGELOG, packages; footprint 30,944 B; card 89/66 words

## 0.2.11 (P1-P4)

- [x] P1 meta.breath_beats, clamp + warning, report meta, both printers
- [x] P2 --cadence-reserve with reserve=0 property test
- [x] P3 meta.hold_band + melismatic ceiling + reworded flag + metrics row
- [x] P4 --ins-under-vocal writes targets and intake_targets
- [x] Prompt addendum docs/agent_prompt_0.2.11_addendum.md
- [x] VERSION, CHANGELOG, packages; footprint 30,843 B

## 0.2.10 (T1-T4)

- [x] T1 scripts/author_fill.py + tests/test_author_fill.py
- [x] T2 line-length outlier INFO and intake `outliers`
- [x] T3 REUSE HINT for exact repeated lines
- [x] T4 Kurd progression_by_maqam + --generic-progression
- [x] Goldens from the untouched 0.2.8 tree (tests/fixtures/golden_0_2_8)
- [x] VERSION, CHANGELOG, packages; footprint 30,888 B

## 0.2.9 (D1-D7)

- [x] D1 sanctioned overrides in SKILL.md; detail in vocal_craft.md
- [x] D2 interlude/bridge recipe in the error text, schema and vocal_craft.md
- [x] D3 two-round stop clarified
- [x] D4 pickup documented as instrumental only
- [x] D5 recompose notice reworded
- [x] D6 patch the form before the tempo
- [x] D7 prompt block in docs/agent_prompt_0.2.9.md
- [x] VERSION, CHANGELOG, packages; footprint 30,972 B

## Earlier: 0.2.8

Branch: fix/friction-0.2.8   Plan: docs/v0.2.8_abc-score-writer_fix_plan.md
Last commit: 0a65aba   Tests: 125 passing, 2 skipped

## Decisions (from plan section 3)

- [x] D1 PACE approach: **(b)** keep the band; intake forecasts PACE with the exact fix.
      (c) default-skeleton bars/line is deferred to 0.2.9.
- [x] D2 ins_under_vocal target: **0.167** (reference-file median). Band max 0.23 noted as the loose end.
- [x] D3 rhythm_variety: **keep pitch-blind**, document it and add locations.
- [x] D4 final chorus path: **(A)** `--recompose <section_id>` / form-plan `recompose`; option B deferred.
- [x] D5 flag priority order: **accept proposed order** — hard gates, form flags, TARGET edited,
      rhythm_variety, Ins density vs rest ratio (brief decides conflicts).

## Phase 0: setup

- [x] Snapshot of 0.2.7 committed and tagged v0.2.7-baseline
- [x] Branch created (`fix/friction-0.2.8`)
- [x] Push verified (`git push -u origin fix/friction-0.2.8` succeeded)
- [x] PROGRESS.md committed
- [x] Baseline suite green (99 passing, 2 skipped) — requires `apt-get update` then `apt-get install abcmidi`

## Phase 1: release blockers

- [x] WP1 TARGET edited provenance
- [x] WP2 PACE forecast (D1=b)
- [x] WP3 Breath rule, split, error text
- [x] WP4 Document rhythm_variety
- [x] WP5 ins_under_vocal definition and number (D2=0.167)
- [x] WP6 Final chorus path (D4=A)

## Phase 2: diagnostics and docs

- [x] WP7 --check dry run (investigation first; thin version shipped)
- [x] WP8 Flag -> location
- [x] WP9 rest 0.23 < 0.23 display fix
- [x] WP10 Cadence wording
- [x] WP11 Flag priority guidance (D5=proposed)
- [x] WP12 Two-rounds wording
- [x] WP13 Small docs batch
- [x] WP14 references/metrics.md + drift test

## Release

- [x] CHANGELOG, VERSION 0.2.8, package .skill
- [ ] Layer 3 before/after run on the real brief (owner)

## Next action

Release is packaged and locally verified. The only open item is Layer 3: run
the original brief in fresh 0.2.8 sessions and fill in the before/after table.

## Notes / blockers

- 2026-11-30: Phase 0 complete. `abc2midi` installed (apt-get update first, as the report said).
- 2026-11-30: Decisions D1–D5 taken from the plan's recommendations; the owner can override.
- 2026-11-30: WP1 done. Intake records `meta.intake_targets`; compile copies it into
  the report; `targets_edited(targets, intake_targets)` uses it as the baseline and
  also flags a deleted intake value. Footprint guard raised 2500 -> 3200 B for 0.2.8.
- 2026-11-30: WP3 done. New `tests/test_breath.py`; footprint guard -> 3500 B.
  `test_skeleton_completes_to_same_abc` now copies `syl` with the music, because
  the generated skeleton intentionally uses a different split than the shipped example.
- 2026-11-30: WP2/4/5/6 done and committed together (shared files made clean per-WP
  staging impractical). PACE forecast names the bar/tempo fix; rhythm-variety flag
  states its pitch-blind formula; vocal-forward Ins cap is 0.167; `--recompose` and
  form-plan `recompose` emit ordinary sections and the repeat INFO uses section ids
  from the compile report. Footprint guard -> 4300 B.
- 2026-11-30: WP11/WP14 done. New `references/metrics.md` is the single source for
  definitions, formulas, bands and flag priority; `tests/test_metrics_doc.py` parses
  its tables and fails if a band drifts from `target_profile.json` or
  `craft_thresholds.json`. `blueprint_schema.md` and `vocal_craft.md` now point to it
  instead of repeating numbers. Suite: 119 passing, 2 skipped (abc2midi present).
- 2026-11-30: `git push` from this sandbox needed the provided `GH_TOKEN` via
  `git -c http.extraHeader="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)" push`.
  After that, `fix/friction-0.2.8` was pushed successfully.
- 2026-11-30: WP7/WP8 done. `compile_abc.py --check` collects every per-bar
  error and prints the craft/variety card without writing ABC or running
  abc2midi (`tests/test_check.py`). Flags now carry compact `bars=...`
  locations; `--verbose`/`--json` carry full lists (`tests/test_flag_locations.py`).
  Card word counts moved 68/45 -> 70/47 and the footprint guard to 4400 B.
  Suite: 125 passing, 2 skipped.
- 2026-11-30: Release done. `VERSION` and `SKILL.md` frontmatter are 0.2.8,
  `CHANGELOG.md` has a per-WP 0.2.8 entry, and both dist archives were built.
  The extracted `dist/abc-score-writer-0.2.8.zip` passes 125 tests, 2 skipped.
  Tagged `phase-2-done` and `v0.2.8`.
