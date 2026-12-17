# abc-score-writer 0.3.8: progress

Branch: `release/0.3.8`
Plan: `docs/PLAN_0.3.8.md`
Last updated: 2026-12-13   Tests: 521 passed, 4 skipped (with `abc2midi`);
518 passed, 7 skipped (without)
Last: W4 the 0.3.8 version, the changelog, the four artifacts and the
automated E2E log.
Next: the owner's live run with a mid-to-low-end model; then tag `v0.3.8`.

The 0.3.7 page is `docs/archive/PROGRESS_0.3.7.md`. Its end-to-end log is
`docs/archive/E2E_0.3.7.md`. The 0.3.8 automated log is
`docs/archive/E2E_0.3.8.md`; its owner-run section is pending.

## 0.3.8 — install scaffolds the project

- [x] plan written and checked against the install and build code
- [x] W0a the README Dist names use `<version>`
- [x] W0b the 0.3.7 E2E log is on the branch; the suite is green
- [x] W0 baseline: `v0.3.7`, branch, `pre-0.3.8`, suite both ways
- [x] W1a create the project
- [x] W1b the managed `AGENTS.md` block
- [x] W1c the optional `/song` command
- [x] W1d the scope guards
- [x] W2a the scaffold matrix
- [x] W2b the bundles carry no scaffold
- [x] W3 docs
- [x] W4 release build, changelog, artifacts
- [ ] owner run
- [ ] tag `v0.3.8`
- [ ] the E2E log from the owner's run

## Why this release exists

The installer assumed the project folder already existed and assumed someone
had written `AGENTS.md` for it. On a fresh VM neither is true. A mid-to-low-end
model also needs to be told, in the project's own words, that this folder is a
song workspace and the score comes from the skill, not from hand-written ABC.

0.3.8 creates the folder, writes a short managed `AGENTS.md`, and offers a
`dev` version for a skill-debug workspace. The `.skill` and claude.ai uploads
carry no scaffold. The claude.ai website has no project root and does not read
`AGENTS.md`; its trigger stays the `SKILL.md` description and the `/` menu.
