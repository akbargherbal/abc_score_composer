# abc-score-writer 0.3.11: progress

Branch: `release/0.3.11`
Plan: `docs/PLAN_0.3.11.md`
Last updated: 2026-12-17   Tests: full suite green, 624 passed, 7 skipped, 20 subtests passed
Last: W8 0.3.11 artifacts built (VERSION 0.3.11, CHANGELOG, dist skill/zip/claude zip, template).
Next: owner runs one real session from dist/abc-score-writer-0.3.11.skill; record docs/archive/E2E_0.3.11.md, archive the plan and tag v0.3.11.

The 0.3.10 page is `docs/archive/PROGRESS_0.3.10.md`.

## 0.3.11 — the short path and the honest report

- [x] W0 baseline: branch, review evidence, `pre-0.3.11`, plan/progress
- [x] W1 gate policy: mechanical blocks, craft reports
- [x] W2 save source lyrics and check against them
- [x] W3 resolve length before writing; always write the room table
- [x] W4 composer writes pitches; tool owns bars and counting
- [x] W5 prosody, metre and rhythm settings feed the writer
- [ ] W6 short default path, compact report, opt-in full review
- [x] W7 regression pack and documentation truth read
- [ ] W8 release 0.3.11 (artifacts built; owner run and tag pending)

## Why this release exists

The v0.3.10 tools work. The wrapper around them costs too much. The model read
about 99,000 characters of rules before writing a note, shipped 26 files for a
small score, treated craft tests as hard gates, and retyped the owner's words.
This release keeps the mechanical tools and shrinks the default path. See
`docs/BUG_REPORTS/REVIEW_0.3.10_WORKFLOW.md` and `docs/PLAN_0.3.11.md`.
