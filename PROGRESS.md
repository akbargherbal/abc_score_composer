# abc-score-writer 0.3.7: progress

Branch: `release/0.3.7`
Plan: `docs/PLAN_0.3.7.md`
Last updated: 2026-12-12   Tests: 488 passed, 4 skipped, 0 failed
Last: W2d the suite without `abc2midi`: the soft card line is allowed, and the
fail-card word count has its own expected value on each host.
Next: W3, release build and the E2E log.

Expected red until W3: `tests/test_template_workspace.py` compares the agents
inside `docs/templates/abc-song-template-0.3.6.zip`. The zip is rebuilt under
the 0.3.7 name in W3; until then one test is red. Every other test is green.
Suite: with `abc2midi` 493 passed, 4 skipped; without it 490 passed, 7 skipped.

The 0.3.6 page is `docs/archive/PROGRESS_0.3.6.md`. The verification is
`docs/REVIEW_0.3.6_FEEDBACK.md`.

## 0.3.7 — the truth in the small print

- [x] plan written and checked against the code
- [x] the feedback report verified: 11 findings hold; F1 is worse, F3 needs a
      copy not a fallback, F5's counterpoint puzzle solved, F7 reproduced; new
      F12: the suite fails without `abc2midi`
- [x] W0 baseline: `v0.3.6`, branch, `pre-0.3.7`, suite both ways
- [x] W1a the 3+1 truth
- [x] W1b both intake commands
- [x] W1c the working lyric
- [x] W1d the hook rule and the plan measures
- [x] W1e merge and decoration
- [x] W1f the claude.ai environment
- [x] W2a the compressed room table
- [x] W2b the answer bar in the read-back
- [x] W2c cells and the counterpoint denominators
- [x] W2d the suite without `abc2midi`
- [ ] W3 release build, E2E, changelog, artifacts
- [ ] owner run
- [ ] tag `v0.3.7` (owner's call)

## Why this release exists

The 0.3.6 run passed every gate and still made the agent work around the
instructions. The 3+1 line reads as tool output but is a hand step. Two pages
give different intake commands. The loop lists a working lyric it never asks
for. The hook rule in code is rhythm-only while the pages say "tail or pitch".
The budget card cannot answer the compressed case. The read-back ignores the
answer bar that the phrasing gate counts.

0.3.7 makes the small print match the tools. It adds one budget option, fixes
one count, and moves no gate.
