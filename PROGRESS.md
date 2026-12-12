# abc-score-writer 0.3.5: progress

Branch: `release/0.3.5`
Plan: `docs/PLAN_0.3.5.md`
Last updated: 2026-12-12   Tests: 439 passed, 4 skipped, 0 failed
Last: W6 `plan.json` comes before the fill and the score is measured against
its section means, line ends, climax, hook and second voice.
Next: W7: the read-back is computed from the score, plus the contour and
matrix views.

Suite: source 383 passed, 4 skipped, 0 failed. `abcmidi` is installed
(`abc2midi 4.88`) and the 40 `abc2midi` failures are gone. W0 also raised the
mandatory-reading limit by 2,000 B: `SKILL.md` grew 1,564 B in 0.3.4 and the
limit was never raised, so a real failure was hidden behind the missing binary.
The 0.3.4 page is `docs/archive/PROGRESS_0.3.4.md`.

## 0.3.5 — the score must prove it kept the brief

- [x] plan written, checked against the report and the code
- [x] plan amended to the interpreter's negotiation method (v0.2.23 role)
- [x] W0 baseline: branch, `pre-0.3.5`, `abcmidi` if possible, suite
- [x] W1 one build, one truth (installer + claude artifact)
- [x] W2 spine, style ledger and targets in the brief
- [x] W3 craft report with the five ear tests; `NOTATION OK` headline
- [x] W4 room table: tempo chosen before the brief
- [x] W5 form-plan identity, ceiling refusal, `--apply`
- [x] W6 `plan.json` before the fill; plan-vs-score check
- [ ] W7 computed read-back; contour and repeat views
- [ ] W8 second-voice rule, helpers in numbered phases, revision loop
- [ ] W9 docs, fixture, release build
- [ ] owner run on the same lyric and style
- [ ] tag `v0.3.5` (owner's call)

## Why this release exists

The 0.3.4 run passed every notation check and the owner scored it 6/10. The
brief kept "melismatic"; the score is 1.08 notes per syllable. The verses have
no full-bar rest. The second voice answers in two-note pips. The tools measured
some of this and printed it as info, under an `OK` headline.

The plan turns the interpreter's style decision into a ledger with numbers, so a
term that cannot survive is recorded with its reason instead of vanishing. It
makes the five ear tests a report that can block delivery, and puts a short plan
before the first note. It also fixes the build that shipped a different
`paper.py`, the `form-plan` that merged two choruses, and the ceiling that the
density budget could silently break.
