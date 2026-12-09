# Decision — 0.2.21 fix scope and merge path

**Date:** 2026-12-08  
**Status:** decided (version + merge path); fix scope under discussion

## Version

- Skill version stays **0.2.21**. No 0.2.22.
- Debug template package revision: **r2.4** (reports were produced on r2.3).
- 0.2.21 is an unreleased P0 checkpoint: no tag, no `dist/` packages, no
  `CHANGELOG.md` entry yet.

## Where the work happens

- Source: `/home/akbar/Jupyter_Notebooks/OpenCode/abc-score-writer-p0`
- Branch: `p0/charter-fix` at `2ab6a5e`
- No new branch, no new worktree.
- Do **not** edit 0.2.20 in `/home/akbar/Jupyter_Notebooks/OpenCode/abc_score_composer`.

## Merge

- `main` (`ec8de83`) is a direct ancestor of `p0/charter-fix`
  (`main..p0` = 4 commits, `p0..main` = 0).
- After fixes: `git checkout main && git merge --ff-only p0/charter-fix`.
- Fast-forward, no merge commit, no conflicts.
- `session/from-the-end` stays separate. Do not merge it; if its docs/template
  are needed in `main`, cherry-pick `docs/` only.

## Before merge

- Add the `CHANGELOG.md` 0.2.21 entry.
- Build `dist/abc-score-writer-0.2.21.zip` and `.skill`.
- Align `craft_thresholds.json` version if needed.
- Clean the uncommitted deletion on `session/from-the-end`
  (`sessions/from_the_end/bug_reports/session-e90aa765-...json`).

## Template

- Update `abc-debug-template-0.2.21.zip` in place.
- Set `PROVENANCE` inside it to **r2.4**.
- Update the `sha256` in `docs/`.
- Do not create a parallel zip; git history keeps r2.3.

## Fix scope for 0.2.21 (under discussion)

- **G1** Profile bands are references, not targets.
- **G2** `rest_ratio` definition + `rest_ratio_sung` info metric.
- **G3** Instrument texture example (additive; no refusal gate).
- **G4** `author_fill` bar delimiter and clean `[bad_fill]` errors.
- **G5** Intake cue-header merge (no empty section).
- **G6** Docs/accuracy: DURATION gate wording, `predicted_seconds`, missing
  `tests/` references.

Out of scope for 0.2.21:

- `place_ins.py` that refuses `ins` under the voice.
- `plan_rhythm.py` that generates the composer's rhythm.
- Lowering or retuning reference bands to make output pass.

## Test impact to plan for

- G1: `tests/test_separation.py`, `tests/test_target_compare.py`;
  `target_deltas` only for `meta.targets`, `reference_deltas` for profile.
- G2: add a `rest_ratio_sung` assertion.
- G4: add bar-delimiter and bar-boundary-error cases.
- G5: add a header-cue fixture (`[Verse 3]` + `[distorted guitar swell]`).
