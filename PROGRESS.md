# abc-score-writer 0.3.2: progress

Branch: `release/0.3.2`
Plan: `docs/PLAN_0.3.2.md`
Last updated: 2026-12-11   Tests: 357 passed, 4 skipped
Next: the owner re-runs one real session from the rebuilt
`dist/abc-score-writer-0.3.2.skill`. Tag `v0.3.2` only after that run passes.

## 0.3.2 — make `fill.json` writable

- [x] W0 baseline: `abc2midi`, branch, tag `pre-0.3.2`, suite green
- [x] W1 density guard: compare each line’s bars to `est_bars`
- [x] W2 `SKILL.md` truth pass: name the three helpers, remove false rules
- [x] W3 fraction table: `.33` is `21/64`; `1/11` is off-grid
- [x] W4 helper polish: legal scaffold, `same_as` skip, check summary
- [x] W5 tests, suite twice: green with and without the pytest cache
- [x] W6 build: `VERSION` 0.3.2, CHANGELOG, dist; extracted suite green
- [x] Hotfix: lyric bar-budget spiral; scan-first, `form-plan` auto-fit and
      sync-back, nine regression tests
- [x] Owner run found the spiral; the hand-patched Antara session reached `done`
- [ ] Owner re-run from the rebuilt artifact
- [ ] Tag `v0.3.2` and archive this plan after that run passes

The lyric bar-budget bug and its fix are recorded in
`docs/bug_report_0.3.2_lyric_budget.md`.

The built artifacts:

```text
docs/templates/abc-song-template-0.3.2.zip   41 files
dist/abc-score-writer-0.3.2.skill            38 files
dist/abc-score-writer-0.3.2.zip             289 files
```

In the extracted source archive the suite is `353 passed, 8 skipped`; the four
extra skips are the dist tests, because `dist/` is not inside the source zip.

The 0.3.1 log is archived at `docs/archive/PROGRESS_0.3.1.md`; its real Antara
run is still the owner’s test. The 0.3.0 plan is at
`docs/archive/PLAN_0.3.0.md`.
