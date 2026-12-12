# abc-score-writer 0.3.6: progress

Branch: `release/0.3.6`
Plan: `docs/PLAN_0.3.6.md`
Last updated: 2026-12-12   Tests: 466 passed, 4 skipped, 0 failed
Last: W3a `form-plan --keep-bars` writes a too-long shape with a reason.
Next: W3b the scan tells the truth; `--allow-dense` in the docs.

The 0.3.5 page is `docs/archive/PROGRESS_0.3.5.md`. The verification is
`docs/REVIEW_0.3.5_FIX_REPORT.md`.

## 0.3.6 — rules that agree, and an example that passes

- [x] plan written and checked against the code
- [x] the fix report verified: two claims corrected (3.3 partly wrong, 6.2
      is a doc gap, not a code gate); 6.3 is stronger than reported
- [x] W0 baseline: branch, `pre-0.3.6`, `abcmidi`, suite twice
- [x] W1a the plan line lookup
- [x] W1b one work prefix
- [x] W1c the read-back label
- [x] W2a `abc2midi` absence is soft
- [x] W2b one install rule
- [x] W3a `form-plan --keep-bars`
- [ ] W3b the scan tells the truth; `--allow-dense` in the docs
- [ ] W3c 3-plus-1 line; the false warnings
- [ ] W4a variation 0.28 and the return check
- [ ] W4b the docs match the gate
- [ ] W4c an example that passes 5/5
- [ ] W5 one authoring page; the fast path
- [ ] W6 the ledger groups and the record minimum
- [ ] W7 release build, E2E with and without `abc2midi`
- [ ] owner run on the long lyric
- [ ] tag `v0.3.6` (owner's call)

## Why this release exists

The 0.3.5 run passed notation and still cost a large number of tokens. The
agent had to hand-write a required file, and it wrote a rhythm generator to pass
a 0.75 variation gate that sits above every real song. The same gate punishes
the returning cell the skill asks for. The release lowers the floor to the
measured 0.28, adds a return check, and ships an example that passes both.

The four small lies are fixed first: a plan check that could not match a line, a
doubled folder name, an "optional" tool that failed the run, and a read-back
that called every answer an admission.
