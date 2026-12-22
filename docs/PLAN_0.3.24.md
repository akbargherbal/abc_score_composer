# Implementation Plan — 0.3.24: honor mid-score key changes in the shared parser

**Date:** 2026-12-22
**Status:** proposed; branch `release/0.3.24` from `main` at `cb144d6`.
Baseline tag `pre-0.3.24`; release tag `v0.3.24`.
**Source:** the 0.3.23 sanity check on `datasets/177_abc_lyrics_dataset_enriched.pkl`.
**One sentence:** make `abc_common.parse_abc` apply group-boundary `K:` changes so
validation reads the same pitches as the strict YuE2 helper when a score changes
key mid-song.

---

## 0. In plain words

The 0.3.23 sanity check ran the native check and parser over all 177 dataset
scores. All 177 pass the strict native check and the strict helper. Comparing
exact note events found one score (`9ccadbaf-052b-4683-9bf3-0ca2da5c9ddd`) where
a group-boundary `K:Bbm` line was ignored by our own parser, so one G was read
natural instead of flat. That can affect validation numbers for any score with
a mid-song key change.

This patch makes the shared parser update its key signature on body `K:` lines.
No musical choice, gate, threshold, schema or package slot changes.

---

## 1. Decisions

**D1. Track body key changes in `parse_abc`.** A `K:<key>` line inside the
body updates the current key for subsequent bars, matching the YuE2 helper's
group-boundary key change. An invalid body key leaves the previous key for
parsing and is reported by the native-format check.

**D2. Release 0.3.24.** Version files, changelog, docs, four artifacts and
template become 0.3.24; full suite green twice without `abc2midi`; fast-forward
merge to `main`; tag and push `v0.3.24`.

---

## 2. Workstreams

### W0 — baseline and plan

**Files:** `docs/PLAN_0.3.24.md`, `PROGRESS.md`.

**Change:** branch `release/0.3.24` from `main` at `cb144d6`; tag and push
`pre-0.3.24`; write this plan and progress.

**Done when:** branch, plan and baseline tag are pushed. **Checkpoint:** C0
`pre-0.3.24`.

### W1 — parser key-change fix and regression test

**Files:** `scripts/abc_common.py`, `tests/test_native_format.py`,
`PROGRESS.md`.

**Change:** execute D1. Update `parse_abc` to keep `current_key` and pass its
signature to `_parse_bar` after a body `K:` line. Add a test with `K:Bbm` inside
a group that verifies a later G is read as Gb (78).

**Tests:** targeted native tests, plus the full 177-score comparison against
the sibling helper when available.

**Done when:** all 177 dataset scores match the helper's sounding note events;
targeted tests green. **Checkpoint:** C1 `v0.3.24-rc1`.

### W2 — release 0.3.24

**Files:** `VERSION`, `SKILL.md` (version), `assets/craft_thresholds.json`,
`CHANGELOG.md`, `docs/PLAN_0.3.24.md`, `README.md`, `docs/CONTEXT.md`,
`docs/PLAN_0.3.23.md` (move to `docs/archive/`), `docs/DECISIONS.md`,
`references/package.md`, `tests/test_live_docs.py`, release artifacts and
template, `PROGRESS.md`.

**Change:** execute D2. Bump versions, add changelog, update live docs and
archive the 0.3.23 plan, rebuild the four artifacts and template, run the full
suite twice without `abc2midi`, merge `main`, tag and push `v0.3.24`.

**Done when:** version, docs and artifacts agree; full suite recorded twice;
merge and tag pushed. **Checkpoint:** C2 `v0.3.24`.

---

## 3. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token or write it into a file, commit message, `PROGRESS.md`
or remote URL.

**1. Branch and baseline first.** `git switch -c release/0.3.24` from `main`
at `cb144d6`; tag the base `pre-0.3.24`; push branch and tag.

**2. One commit per workstream item.** Message:
`W1: honor mid-score key changes in parser [suite: targeted green]`.

**3. Push after every commit.** `git push -u origin release/0.3.24`. Wrap
network commands in a timeout shorter than the tool timeout.

**4. Green at every checkpoint.** Run targeted tests before each commit and
the full suite twice without `abc2midi` at the final checkpoint.

**5. `PROGRESS.md` in the same commit.** Keep `Branch`, `Plan`, `Base`,
`Last updated`, `Tests`, `Last` and `Next` accurate.

**6. Resume protocol.** New session: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase.

**8. If a push fails.** Say so at once, keep committing locally, and run
`git bundle create ../abc-score-writer-<item>.bundle --all` after each step.
Do not start a push or fetch in the background.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
files, `16_work/history`, `__pycache__`, `local_workspace/`, audio or
test-created `budget.json`/dist drift. Restore tracked binaries if a test
rewrites timestamps. Release binaries are the five files in `dist/` and one
template in `docs/templates/`.

**10. Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch + plan/progress | `pre-0.3.24` |
| C1 parser fix | W1 | `v0.3.24-rc1` |
| C2 release | W2 | `v0.3.24` |

**11. No question between steps.** Stop only for an open decision, a plan
conflict, a push you cannot fix, or the release tag.

**Stop rule for a session.** If context is nearly used, finish the commit, run
the suite, push, and write the next item into `PROGRESS.md`.

---

## 4. Out of scope

- Any music behavior, gate, threshold, target, schema or package-slot change.
- Changing the downstream host project or vendoring its helper.
- Rebuilding corpus data, changing `abc2midi` or adding audio.
- Full 0.3.23 work; this is one parser regression fix.

---

## 5. Definition of done

- [ ] `parse_abc` applies body `K:` changes to subsequent bars.
- [ ] Regression test reads Gb in Bbm after a body `K:Bbm`.
- [ ] All 177 dataset scores match the strict helper's sounding note events.
- [ ] Version, docs, four artifacts and template are 0.3.24; old 0.3.23
      artifacts/template are gone; full suite green twice without `abc2midi`.
- [ ] Merge to `main` fast-forward; `v0.3.24` tag pushed; every commit pushed.
