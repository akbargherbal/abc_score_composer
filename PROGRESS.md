# abc-score-writer 0.3.13: progress

Branch: `release/0.3.13`
Plan: `docs/PLAN_0.3.13.md`
Last updated: 2026-12-17   Tests: targeted W1 green; full suite pending
Last: W1 model-written `ins/1` second voice, expander/checker, tests.
Next: W2 form/tempo options table and model-written arrangement. Open: three-model W1/W4 runs have no local model harness here.

The 0.3.12 page is `docs/archive/PROGRESS_0.3.12.md`.

## 0.3.13 — return the creative choices

- [x] W0 baseline: branch, `pre-0.3.13`, plan/progress
- [x] W1 second voice: model writes `ins.json`, tool expands and checks
- [ ] W2 form and tempo: options table, model writes arrangement, apply checks
- [ ] W3 rhythm and melody: named cells, explicit breaths, options card
- [ ] W4 docs, three-model acceptance, version 0.3.13, build, tag

## Why this release exists

v0.3.12 produces valid scores cheaply, but the scripts also make most musical
choices: fixed form and tempo trade, fixed second-voice patterns, rhythm
templates and a pre-filled melody draft. Three different models produced almost
the same song. This release keeps the counting and checking tools and returns
small creative choices to the model, with no hidden defaults and no similarity
gate. See `docs/BUG_REPORTS/SWOT_0.3.12_workflow.md` and
`docs/PLAN_0.3.13.md`.
