# abc-score-writer 0.3.3: progress

Branch: `release/0.3.3`
Plan: `docs/PLAN_why_in_the_loop.md`
Last updated: 2026-12-12   Tests: 334 passed, 7 skipped, 39 failed
Next: W2 — the eight rules in `SKILL.md`, the interpreter's pace duty.

The 39 failures are the `abc2midi` baseline: every one names
`abc2midi: NOT FOUND`. The VM has no `abcmidi`. This is recorded, not hidden.

## 0.3.3 — put the why where it acts

- [x] W0 baseline: branch `release/0.3.3`, tag `pre-0.3.3`, suite recorded
- [x] W1 subtract: composer card points at the loop; craft reference keeps the example
- [ ] W2 the eight rules: five questions, two arithmetic rules, one owner rule
- [ ] W3 roles and memory: interpreter pace, ROLES, DECISIONS, CONTEXT
- [ ] W4 release: `VERSION` 0.3.3, CHANGELOG, dist, extracted suite

The two problems this release addresses:

1. **Length is arithmetic.** Time = bars × beats ÷ tempo. The 0.3.2 run made
   147 bars at 84 BPM = 7:00.
2. **Monotony is composition.** The 0.3.2 run sang for 231 s without a rest,
   used 7 bar rhythms in 138 bars, and held 42% of notes for a second or more.

The 0.3.2 page is archived at `docs/archive/PROGRESS_0.3.2.md`.
