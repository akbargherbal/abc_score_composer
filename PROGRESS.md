# abc-score-writer 0.3.12: progress

Branch: `release/0.3.12`
Plan: `docs/PLAN_0.3.12.md`
Last updated: 2026-12-17   Tests: 631 passed, 7 skipped, 20 subtests passed, run twice (without `abc2midi`)
Last: W3 0.3.12 version, changelog, decisions, deterministic evidence, release artifacts built; tag `v0.3.12`.
Next: none; release complete.

The 0.3.11 page is `docs/archive/PROGRESS_0.3.11.md`.

## 0.3.12 — the arrangement step

- [x] W0 baseline: branch, `pre-0.3.12`, plan/progress
- [x] W1 recover and finish the arrangement tools
- [x] W2 wire the default loop, docs and agents
- [x] W3 release 0.3.12: version, build, evidence, tag

## Why this release exists

v0.3.11 scores were technically correct but flat: no chorus, no interludes,
an instrument voice left as rests, and the style words did not shape the form.
Claude's v0.3.11 critique started a prototype (`arrange.py`,
`sketch_melody.py`, `write_ins.py`, `audit_score.py`) and stopped before
finishing the skill sheet, references, tests and package integration. This
release recovers and finishes that design inside `abc-score-writer`. See
`docs/PLAN_0.3.12.md`.
