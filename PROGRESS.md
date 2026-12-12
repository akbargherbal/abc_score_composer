# abc-score-writer 0.3.3: progress

Branch: `release/0.3.3`
Plan: `docs/archive/PLAN_0.3.3.md`
Last updated: 2026-12-12   Tests: 340 passed, 7 skipped, 39 failed
Next: the next session evaluates the 0.3.3 claude.ai run and, if it can be
exported, the chat log. The owner's first read is that the output was **not
impressive**, so this is a failure to investigate, not a success to protect.
Then decide what 0.3.4 needs. The `v0.3.3` tag is the owner's call.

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
- [x] `dist` keeps only 0.2.23 and 0.3.3; old archives removed
- [x] Merged into `main`

The two problems this release addresses:

1. **Length is arithmetic.** Time = bars × beats ÷ tempo. The 0.3.2 run made
   147 bars at 84 BPM = 7:00.
2. **Monotony is composition.** The 0.3.2 run sang for 231 s without a rest,
   used 7 bar rhythms in 138 bars, and held 42% of notes for a second or more.

The 0.3.2 page is archived at `docs/archive/PROGRESS_0.3.2.md`.

## Next session agenda (not this one)

1. Evaluate the artifacts from the claude.ai 0.3.3 run: the score, the pages,
   the package, and what the agent actually wrote. The first read is that the
   result was not impressive; find out why before changing anything.
2. Read the exported chat log, if one can be exported. Look at how the agent
   used the skill: where it read, where it skipped, where it stalled.
3. Decide the 0.3.4 scope from that evidence. Do not change the skill before
   the evidence is in.
