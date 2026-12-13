# abc-score-writer 0.3.9: progress

Branch: `release/0.3.9`
Plan: `docs/PLAN_0.3.9.md`
Last updated: 2026-12-13   Tests: 551 passed, 4 skipped (with `abc2midi`);
548 passed, 7 skipped (without)
Last: W6 the 0.3.9 build, changelog, decision rows, E2E log and artifacts.
Next: the owner run, then the `v0.3.9` tag.

The 0.3.8 page is `docs/archive/PROGRESS_0.3.8.md`.

**Version early.** `VERSION` and the `SKILL.md` frontmatter moved to 0.3.9 at
W1, because the template guard compares the shipped template against the live
agents. The template is rebuilt at W6 with the final docs.

**Ready for the owner.** The branch is green both ways, the artifacts are in
`dist/`, and `docs/archive/E2E_0.3.9.md` records the runs. The final tag is the
owner's call.

## 0.3.9 — promises the score can keep

- [x] W0 baseline: `pre-0.3.9`, branch, suite both ways
- [x] W1 a declared target can be waived
- [x] W2 `adapted` without a number
- [x] W3 the plan mean is optional
- [x] W4 optional means optional, and the gates page comes first
- [x] W5 `--check-fill` counts rests
- [x] W6 release: version, changelog, artifacts, E2E
- [ ] owner run
- [ ] tag `v0.3.9`

## Why this release exists

Three agents used 0.3.8 to write a song and then said the same thing: the rules
pushed them to hit a number. A style word had to name a numeric target, so
agents invented targets and added decoration. The plan had to promise every
section's average pitch, so two agents wrote the plan after the music.

0.3.9 lets a declared target be waived with a reason, still measured and still
printed. It lets an `adapted` style word stand without a number when the reason
says what is delivered. It makes the plan's section mean optional and keeps the
peak, hook, cadence, form and order as the commitment. Notation, words,
duration, paper structure and the five ear tests do not move.

The plan also fixes a real defect found while checking the brief:
`song.report.json` did not carry `waivers` or `intake_waivers`, so the tamper
check for waivers never ran in a real pipeline. Both waiver lists are carried
in 0.3.9.
