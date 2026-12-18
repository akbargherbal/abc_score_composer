# abc-score-writer 0.3.13: progress

Branch: `release/0.3.13`
Plan: `docs/PLAN_0.3.13.md`
Last updated: 2026-12-17   Tests: 642 passed, 7 skipped, 33 subtests passed, run twice (without `abc2midi`)
Last: W4 docs, version 0.3.13, evidence, release artifacts built; deterministic suite green twice.
Next: owner runs the same poem on Claude / DeepSeek / Nvidia independently; then tag `v0.3.13`.

The 0.3.12 page is `docs/archive/PROGRESS_0.3.12.md`.

## 0.3.13 — return the creative choices

- [x] W0 baseline: branch, `pre-0.3.13`, plan/progress
- [x] W1 second voice: model writes `ins.json`, tool expands and checks
- [x] W2 form and tempo: options table, model writes arrangement, apply checks
- [x] W3 rhythm and melody: named cells, explicit breaths, options card
- [x] W4 docs, version 0.3.13, build, deterministic suite (live three-model acceptance owner-run; final tag pending)

## Why this release exists

v0.3.12 produces valid scores cheaply, but the scripts also make most musical
choices: fixed form and tempo trade, fixed second-voice patterns, rhythm
templates and a pre-filled melody draft. Three different models produced almost
the same song. This release keeps the counting and checking tools and returns
small creative choices to the model, with no hidden defaults and no similarity
gate. See `docs/BUG_REPORTS/SWOT_0.3.12_workflow.md` and
`docs/PLAN_0.3.13.md`.
