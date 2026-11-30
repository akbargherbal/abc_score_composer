# abc-score-writer 0.2.8: progress

Branch: fix/friction-0.2.8   Plan: docs/v0.2.8_abc-score-writer_fix_plan.md
Last updated: 2026-11-30   Last commit: <pending>   Tests: 103 passing, 2 skipped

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
- [ ] Push verified (sandbox may have no credentials; local commits are the fallback)
- [x] PROGRESS.md committed
- [x] Baseline suite green (99 passing, 2 skipped) — requires `apt-get update` then `apt-get install abcmidi`

## Phase 1: release blockers

- [x] WP1 TARGET edited provenance
- [ ] WP2 PACE forecast (D1=b)
- [ ] WP3 Breath rule, split, error text
- [ ] WP4 Document rhythm_variety
- [ ] WP5 ins_under_vocal definition and number (D2=0.167)
- [ ] WP6 Final chorus path (D4=A)

## Phase 2: diagnostics and docs

- [ ] WP7 --check dry run (investigation first)
- [ ] WP8 Flag -> location
- [ ] WP9 rest 0.23 < 0.23 display fix
- [ ] WP10 Cadence wording
- [ ] WP11 Flag priority guidance (D5=proposed)
- [ ] WP12 Two-rounds wording
- [ ] WP13 Small docs batch
- [ ] WP14 references/metrics.md + drift test

## Release

- [ ] CHANGELOG, VERSION 0.2.8, package .skill
- [ ] Layer 3 before/after run on the real brief (owner)

## Next action

WP9: make the target-comparison display show three decimals when two-decimal
strings would read as `0.23 < 0.23`, without changing pass/fail.

## Notes / blockers

- 2026-11-30: Phase 0 complete. `abc2midi` installed (apt-get update first, as the report said).
- 2026-11-30: Decisions D1–D5 taken from the plan's recommendations; the owner can override.
- 2026-11-30: WP1 done. Intake records `meta.intake_targets`; compile copies it into
  the report; `targets_edited(targets, intake_targets)` uses it as the baseline and
  also flags a deleted intake value. Footprint guard raised 2500 -> 3200 B for 0.2.8.
