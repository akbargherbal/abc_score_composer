# abc-score-writer 0.3.3: progress

Branch: `release/0.3.3`
Plan: `docs/archive/PLAN_0.3.3.md`
Last updated: 2026-12-12   Tests: 340 passed, 7 skipped, 39 failed
Next: the owner runs one real session from the extracted 0.3.3 skill. Tag
`v0.3.3` only after that run passes.

Suite: source 340 passed, 7 skipped, 39 failed; extracted `dist/` 332 passed,
11 skipped, 39 failed. Every failure names `abc2midi: NOT FOUND`. The VM has no
`abcmidi`. The deployed smoke test stops on the same missing binary. This is
recorded, not hidden.

## 0.3.3 — put the why where it acts

- [x] W0 baseline: branch `release/0.3.3`, tag `pre-0.3.3`, suite recorded
- [x] W1 subtract: composer card points at the loop; craft reference keeps the example
- [x] W2 the eight rules: five questions, two arithmetic rules, one owner rule
- [x] W2b the brief carries a validated `duration` range
- [x] W3 roles and memory: interpreter pace, ROLES, DECISIONS, CONTEXT
- [x] W4 release: `VERSION` 0.3.3, CHANGELOG, dist, extracted suite
- [x] Post-plan: claude.ai upload in `dist/abc-score-writer-0.3.3-claude.skill`; converter skill in `.opencode/`

The two problems this release addresses:

1. **Length is arithmetic.** Time = bars × beats ÷ tempo. The 0.3.2 run made
   147 bars at 84 BPM = 7:00.
2. **Monotony is composition.** The 0.3.2 run sang for 231 s without a rest,
   used 7 bar rhythms in 138 bars, and held 42% of notes for a second or more.

The 0.3.2 page is archived at `docs/archive/PROGRESS_0.3.2.md`.
