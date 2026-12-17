# abc-score-writer 0.3.12: progress

Branch: `release/0.3.12`
Plan: `docs/PLAN_0.3.12.md`
Last updated: 2026-12-17   Tests: targeted docs/install/arrangement tests green; full suite has one expected `test_template_workspace` failure until the 0.3.12 template is built in W3 (630 passed, 1 failed, 7 skipped before the fix run)
Last: W2 wired the default loop, `references/arrangement.md`, agents, README and the no-LLM end-to-end test.
Next: W3 release 0.3.12: version, changelog, build artifacts, evidence, tag.

The 0.3.11 page is `docs/archive/PROGRESS_0.3.11.md`.

## 0.3.12 — the arrangement step

- [x] W0 baseline: branch, `pre-0.3.12`, plan/progress
- [x] W1 recover and finish the arrangement tools
- [x] W2 wire the default loop, docs and agents
- [ ] W3 release 0.3.12: version, build, evidence, tag

## Why this release exists

v0.3.11 scores were technically correct but flat: no chorus, no interludes,
an instrument voice left as rests, and the style words did not shape the form.
Claude's v0.3.11 critique started a prototype (`arrange.py`,
`sketch_melody.py`, `write_ins.py`, `audit_score.py`) and stopped before
finishing the skill sheet, references, tests and package integration. This
release recovers and finishes that design inside `abc-score-writer`. See
`docs/PLAN_0.3.12.md`.
