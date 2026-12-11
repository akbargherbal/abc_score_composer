# abc-score-writer 0.3.2: progress

Branch: `release/0.3.2`
Plan: `docs/PLAN_0.3.2.md`
Last updated: 2026-12-11   Tests: 348 passed, 4 skipped
Next: the owner runs one real session from `dist/abc-score-writer-0.3.2.skill`.
Tag `v0.3.2` only after that run passes.

## 0.3.2 — make `fill.json` writable

- [x] W0 baseline: `abc2midi`, branch, tag `pre-0.3.2`, suite green
- [x] W1 density guard: compare each line’s bars to `est_bars`
- [x] W2 `SKILL.md` truth pass: name the three helpers, remove false rules
- [x] W3 fraction table: `.33` is `21/64`; `1/11` is off-grid
- [x] W4 helper polish: legal scaffold, `same_as` skip, check summary
- [x] W5 tests, suite twice: green with and without the pytest cache
- [x] W6 build: `VERSION` 0.3.2, CHANGELOG, dist; extracted suite green
- [ ] Owner run: one real session from the extracted skill
- [ ] Tag `v0.3.2` and archive this plan after that run passes

The built artifacts:

```text
docs/templates/abc-song-template-0.3.2.zip   41 files
dist/abc-score-writer-0.3.2.skill            38 files
dist/abc-score-writer-0.3.2.zip             287 files
```

In the extracted source archive the suite is `344 passed, 8 skipped`; the four
extra skips are the dist tests, because `dist/` is not inside the source zip.

The 0.3.1 log is archived at `docs/archive/PROGRESS_0.3.1.md`; its real Antara
run is still the owner’s test. The 0.3.0 plan is at
`docs/archive/PLAN_0.3.0.md`.
