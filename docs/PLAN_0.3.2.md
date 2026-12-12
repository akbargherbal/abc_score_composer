# Implementation Plan — 0.3.2: make `fill.json` writable

**Date:** 2026-12-11
**Status:** approved; implemented on `release/0.3.2`. The tag waits for the
owner’s real session.
**Base:** `release/0.3.1` at `0c9cec2`, plus this plan commit; `VERSION` 0.3.1
**Source:** `docs/archive/bug_report_v0.3.1.md` (the report as filed)
**One sentence:** the composer writes one line of music at a time; the tools cut
it into bars, count the syllables and check the sums, so the model stops doing
arithmetic by hand.

---

## 0. In plain words

The report is right about one thing: the composer burns tokens fitting note
lengths into bars. It is wrong to fix that by adding taste gates now. The report
read the evaluation document and became a music-criticism report. Taste checks
belong to a later stage.

This release fixes the fill path only:

- A form plan can no longer squeeze a line into too few bars without a warning.
- The skill names the three helpers it already ships: `author_fill.py`,
  `scaffold_fill.py` and `--check-fill`.
- The false “3, 4, or 2 syllables per bar” rule goes. The wrong decimal example
  goes.
- The scaffold writes a legal template, not a comment that fails the parser.

No schema change. No new musical gate. The model still chooses the notes; the
tools do the counting.

---

## 1. The report, claim by claim

This is the short version, and it is the one that counts. The report as filed
is archived beside this plan.

| Report claim | Verdict | What this plan does |
|---|---|---|
| Per-bar `fill.json` forces the model to do rational arithmetic | **True** | Make one degree string per lyric line the default; let `author_fill.py` cut it into bars. |
| The form plan packs 11–13 syllables into one bar | **True** | Add a density warning against the line’s existing `est_bars`. |
| The tools only reject; they do not assist | **Half true** | `author_fill.py`, `scaffold_fill.py` and `--check-fill` exist. They are missing from `SKILL.md`. Document them. |
| “Do NOT write scripts” | **Overbroad** | Ban hand-rolled generators, not the shipped helpers. |
| The skeleton needs “3, 4, or 2” syllables | **False** | Remove it. The count varies by line and plan; the scaffold prints it. |
| `1/11` was rejected because it is “finer than 1/32” | **False** | `1/11` is coarser. It fails because 11 does not fit the 1/16 or 1/32 grid. |
| `3 × .33 = 255/64 ≈ 3.98` | **False** | `.33` is rounded to `21/64`; `3 × .33 = 63/64`. |
| Add five musicality gates | **Out of scope** | Deferred to the later review stage. |
| Enforce the form-label contract | **Out of scope** | Deferred. It needs the same review stage. |
| Add `rhythm_skeleton.py` and a pitch-only fill | **Right long term** | Deferred to 0.4.0. This release first makes v1 honest. |
| 412 syllables, 46 bars, 123 in verse 1 | **Do not add up** | This plan uses no report totals. |

The report describes the pushed build `0c9cec2`. The warning it quotes is not in
the release commit `fe57281`; it was added by the fix. So the report is about the
current zip, not an older skill.

---

## 2. Decisions this plan makes

These are the decisions to approve. Everything else follows from them.

1. **`fill.json` v1 stays.** No new schema and no breaking change. The long-term
   pitch-only format waits for 0.4.0.
2. **The default authoring unit is one lyric line, not one bar.** The composer
   writes `{"verse_1.L1": "1:.5 b2:.5 1:1", ...}`. `author_fill.py` finds the
   line’s bars, cuts the string, and writes the rows. Per-bar rows remain for
   overrides and hand edits.
3. **The scaffold is a grid, not a composition.** `scaffold_fill.py` may only
   emit legal tokens. A bar it has not filled must fail with “needs a vocal
   line”, not “cannot parse duration”.
4. **Density is measured against the budget that already exists.** Intake
   already computes `est_bars` per line: 2 bars for 8 syllables or fewer, 4 for a
   normal line, 5 for a wide bayt. The plan’s allocation is compared to it.
   Default is a warning; `--strict-density` makes it exit 1; `--allow-dense
   "reason"` records an intentional exception.
5. **Musicality is not gated in 0.3.2.** No new test for phrasing, tessitura,
   return, counterpoint or peak. No form-label gate. The report’s five tests are
   read at the later review stage.
6. **No LLM end-to-end test in this plan.** Unit and fixture tests only. The
   owner runs one real session and reports what broke.

---

## 3. Base state

Measured on this VM on 2026-12-11:

- Code base `0c9cec2` on branch `release/0.3.1`; this plan is committed on top.
  `VERSION` 0.3.1.
- `python3 -m pytest -q`: **315 passed, 7 skipped, 39 failed**. Every failure
  names `abc2midi: NOT FOUND`. The 0.3.0 plan’s step 0 was to install `abcmidi`;
  this VM does not have it. W0 below fixes that or records the red baseline.
- `dist/abc-score-writer-0.3.1.zip` matches the code base `0c9cec2` for the
  files this plan touches.
- The report’s quoted warning exists at `SKILL.md:110-115`.

The four defects, in one table:

| # | Defect | Where | Effect |
|---|---|---|---|
| 1 | A form plan may allocate fewer bars than the lyric budget | `scripts/intake_lyrics.py:756-768` (`build_plan_sections`) | 11–13 syllables land in one bar; `bar_sum` and `syl_mismatch` fail later. |
| 2 | `SKILL.md` says “3, 4, or 2” and forbids scripts | `SKILL.md:110-112` | The count is false; the ban hides the shipped helpers. |
| 3 | The decimal example is wrong | `SKILL.md:115`, `references/blueprint_schema.md:91` | `.33` is `21/64`; the bar totals `255/64`. The table’s `.25` row also blames decimals for a plain bar-sum error. |
| 4 | The scaffold emits an illegal `voc` placeholder | `scripts/scaffold_fill.py` | `/* N syllables */` causes `bad_duration` on every empty bar. It also emits `same_as` sections that must not be in a fill. |

What already works, and stays:

- `author_fill.py --derive-syl` cuts a line string into bars and rewrites `syl`.
- `compile_abc.py --check-fill` validates a fill without writing ABC.
- `intake_lyrics.py --scan` prints `est_bars` per line before the shape.
- `bar_syllable_ranges` spreads a line’s syllables over its bars.

---

## 4. Workstreams

### W0 — baseline and branch

**Files:** none (git only).

- Install `abcmidi` (`apt-get install abcmidi`) and rerun the suite. Record the
  green count. If the package cannot be installed, record the exact red set in
  `PROGRESS.md` and name `abc2midi` in every commit message.
- `git switch -c release/0.3.2`.
- Tag the base `pre-0.3.2` and push the branch and tag.
- Archive `PROGRESS.md` to `docs/archive/PROGRESS_0.3.1.md` and write a 0.3.2
  progress page with the workstreams below.

**Done when:** the new branch is pushed; `PROGRESS.md` names 0.3.2; the suite
result is written down, green or red with the cause named.

---

### W1 — density guard (P0)

**Files:** `scripts/intake_lyrics.py`, `tests/test_density.py` (new),
`tests/test_intake_kinds.py`.

**Change:**

- In `build_plan_sections`, after the per-line `allocations` are built, compare
  each `nbars` to `rec["est_bars"]`.
- Write to `out["density"]`:

  ```json
  {"warnings": [{"line": "verse_1.L1", "syllables": 12,
                 "bars": 1, "budget": 4}],
   "errors": [],
   "allowed": null}
  ```

- Print one line per row:

  ```text
  [density] verse_1.L1: 12 syllables in 1 bar; budget is 4 bars
  ```

- `--strict-density` copies `warnings` into `errors` and exits 1.
- `--allow-dense "reason"` clears `errors`, sets `allowed`, and prints one line
  naming the reason.
- W2 adds `--strict-density` to `SKILL.md`’s intake command. The tool is honest
  by default; the skill is strict.

**Tests:**

- 16 bars for 16 twelve-syllable lines gives 16 warnings and exits 1 under
  `--strict-density`.
- The same plan with 4 bars per line gives none.
- `--allow-dense "owner asked for a short verse"` exits 0 and records the reason.
- `--scan` still prints `est_bars`; the guard does not run in scan mode.

**Done when:** the report’s case fails loudly at intake, before a fill is
written; no compile loop is needed to discover it.

---

### W2 — `SKILL.md` truth pass (P0)

**Files:** `SKILL.md`, `agents/composer.md`, `tests/test_skill_md_contract.py`.

**Change:** replace `SKILL.md:110-115` with a short, true fill section:

```text
Each bar’s `syl` range gives its syllable count; it is not always 3, 4 or 2.
`scaffold_fill.py` prints the count per bar. Write one degree string per lyric
line in `lines.json`, then cut it into bars:

    python3 <skill>/scripts/author_fill.py --skeleton blueprint_skeleton.json \
      --lines lines.json --out fill.json --derive-syl --intake intake.json

For a blank per-bar grid:

    python3 <skill>/scripts/scaffold_fill.py blueprint_skeleton.json > fill.template.json

Check before a full compile:

    python3 <skill>/scripts/compile_abc.py --skeleton blueprint_skeleton.json \
      --fill fill.json --check-fill

Hand-write a bar only when it needs an override.

Durations are quarter-note beats. Use grid fractions (`1/8`, `1/4`, `1/2`,
`3/4`, `1`, `3/2`). A decimal is rounded to a 1/64 fraction, so `3 × .33` is
`63/64` and the bar is short. `1/3` and `1/11` are exact but off-grid; use a
tie or the nearest grid value.
```

- Keep the “model composes; tools measure” sentence, but attach it to pitch, not
  arithmetic: the model writes degrees; the tools write bars.
- Add one line to §5: run `--scan` before the shape; the section’s `vocal_bars`
  must cover the sum of its lines’ `est_bars`.
- Add `--strict-density` to the intake command in §5.
- Add the three commands to `agents/composer.md` in the same order.
- Do not add a second copy of the fill grammar. It stays in
  `references/blueprint_schema.md`.

**Tests:**

- `test_skill_md_contract.py` asserts the names `author_fill.py`,
  `scaffold_fill.py` and `--check-fill` appear.
- It asserts the strings `3, 4, or 2` and `255/64` do not appear.
- The word cap stays.

**Done when:** a reader of `SKILL.md` alone can write a line, cut it into bars,
check it and compile, without being told to write a script or to guess a count.

---

### W3 — fraction table (P0)

**Files:** `references/blueprint_schema.md`, `tests/test_live_docs.py`.

**Change:** repair the “Exact fractions” table. It currently says two things
that are false:

| Row | Current text | Correct text |
|---|---|---|
| `.33` | `3 × .33 = 255/64 ≈ 3.98` | `.33` is rounded to `21/64`; `3 × .33 = 63/64`, so the bar is short by `1/64` |
| `.25` | `8 × 0.25 = 128/64 = 2 ≠ 4` | `0.25` is exactly `1/4`; eight of them make 2 beats, and a 4/4 bar needs 4. The decimal is not the fault. |

Add one row for the grid:

| `1:1/11 …` | ✗ `grid` | `1/11` is exact but 11 does not divide the 16 or 32 units in a beat |

**Tests:** `test_live_docs.py` scans `SKILL.md` and live `references/*.md` for
`255/64` and `128/64` and fails if either returns. `docs/` is exempt: a plan may
quote the old text to explain the fix.

**Done when:** the table explains the parser’s real behavior; no reader is told
that `1/11` is “too fine”.

---

### W4 — helper polish (P1)

**Files:** `scripts/scaffold_fill.py`, `scripts/compile_abc.py`,
`tests/test_scaffold_fill.py` (new), `tests/test_author_fill.py`.

**Change:**

- `scaffold_fill.py`:
  - skip sections with `same_as` (a fill must not contain them);
  - write `"voc": "rest"` and `"ins": "rest"` plus the `syl` range; the range
    carries the count, because the merger rejects unknown keys;
  - never put a comment in `voc`.
- `--check-fill`:
  - keep the per-error JSON;
  - add a `summary` field to the JSON and one line to stderr:
    `N bars still need a vocal line; first at verse_1 bar 1`;
  - do not change the exit code.
- `author_fill.py`: no behavior change. Add a test for a 12-syllable line over
  4 bars: the rows carry `3/3/3/3` and each bar sums to the meter.

**Done when:** a scaffold file is valid JSON, contains no `same_as` section,
compiles far enough to say “needs a vocal line”, and never says
“cannot parse duration”.

---

### W5 — tests

**Files:** the tests named above, plus `tests/test_intake_kinds.py` and
`tests/test_live_docs.py`.

No LLM calls. No `tests/e2e_unattended.py` change. The owner runs the real
session.

Run the suite twice: with and without `-p no:cacheprovider`. The final commit
of the release is green in both.

---

### W6 — release 0.3.2

**Files:** `VERSION`, `CHANGELOG.md`, `dist/`, `PROGRESS.md`.

- `VERSION` → 0.3.2; SKILL frontmatter follows (pinned by a test).
- CHANGELOG entry in the 0.3.0 voice: what changed for the composer, not a file
  list.
- Build `dist/abc-score-writer-0.3.2.zip` and `.skill`. Extract both and run the
  suite from the extracted tree.
- The owner runs one real session from the extracted skill. That run is the
  release test; it is not in this plan’s automated scope.
- Tag `v0.3.2` only after that run passes. Archive this plan to
  `docs/archive/PLAN_0.3.2.md` and leave the pointer in `PROGRESS.md`.

---

## 5. Housekeeping: checkpoints, pushes, resume

This release is small, but the VM can still drop. A step is done only when it
is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or a
remote URL.

**1. Branch and baseline first.** `git switch -c release/0.3.2`; tag the base
`pre-0.3.2`; push the branch and tag. If the tree is dirty, commit it first as
`baseline: 0.3.1`.

**2. One commit per workstream item.** Message:
`W1: density guard [suite: green]`. Split only if a change genuinely spans two
ideas. Never one big commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.2`. A step that
is not pushed is not done.

**4. Green at every checkpoint.** Intermediate commits may be red only when the
message names the expected failures and why. The last commit of each workstream
is green, run twice.

**5. `PROGRESS.md` in the same commit.** Three lines: last finished item, next
item, suite result and any open question. Keep `Branch`, `Plan`, `Last updated`,
`Tests` and `Next` accurate.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`. Do
not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of the
shared branch. A wrong commit is fixed by a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after every
step run
`git bundle create ../abc-score-writer-<item>.bundle --all` and save it in the
shared outputs folder.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The binaries that belong are
`docs/templates/*.zip` and `dist/*.zip`.

**Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch from the plan commit on `release/0.3.1`, install `abcmidi` | `pre-0.3.2` |
| C1 density | W1 | — |
| C2 docs | W2, W3 | `v0.3.2-rc1` |
| C3 helpers | W4, W5 | `v0.3.2-rc2` |
| C4 release | W6 build | `v0.3.2` after the owner’s run |

**10. No signature between steps.** The plan is approved once §2 is approved.
Run W0 to W6 without asking between workstreams or commits. Stop only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §2;
3. a push you cannot fix;
4. the release tag.

A question answerable from the plan or the code is answered there, written into
`PROGRESS.md`, and the work continues.

**Stop rule for a session.** If the context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

---

## 6. Execution order

| Step | Work | Done when |
|---|---|---|
| 0 | install `abcmidi`, branch, baseline suite | W0 exit criteria |
| 1 | density guard | W1 exit criteria |
| 2 | `SKILL.md` and `agents/composer.md` | W2 exit criteria |
| 3 | fraction table | W3 exit criteria |
| 4 | scaffold and `--check-fill` polish | W4 exit criteria |
| 5 | tests, suite twice | W5 exit criteria |
| 6 | build dist, owner’s real run, tag | W6 exit criteria |

Steps 2 and 3 are independent. Step 1 does not depend on either. Step 6 needs
all of them.

---

## 7. Out of scope

- **Musicality gates.** The five tests, the form-label contract, a critic role
  and any taste threshold wait for the later review stage. The report is hard on
  music because it read the evaluation document; that is not the fill problem.
- **`rhythm_skeleton.py` and a pitch-only fill.** The right long-term fix, and
  the report’s real request. It changes the schema, so it is 0.4.0. This release
  first makes v1 honest.
- **Re-tuning `est_bars`.** It is a default from the owner’s favourites, not a
  validated target. Change it only after real sessions show where it is wrong.
- **Any new hard gate on taste.** Research §2.8 and the 0.2.18 decision still
  hold: there is no reliable automatic beauty test.
- **An LLM end-to-end run in CI.** The owner runs it.

---

## 8. Definition of done

- [ ] A 16-bar plan for 16 twelve-syllable lines warns on every compressed
      line; `--strict-density` exits 1; `--allow-dense` records a reason.
- [ ] `SKILL.md` names `author_fill.py`, `scaffold_fill.py` and
      `--check-fill`; it no longer says “3, 4, or 2” or `255/64`.
- [ ] The fraction table matches the parser: `.33` is `21/64`, `1/11` is
      off-grid, and the `.25` row no longer blames decimals.
- [ ] A scaffold file is legal JSON, skips `same_as`, and fails with “needs a
      vocal line”, not `bad_duration`.
- [ ] A 12-syllable line over 4 bars produces four legal rows that sum to the
      meter.
- [ ] The suite is green with `abc2midi`, run twice; the extracted `.zip` tree
      is green.
- [ ] The changed docs pass the rot / contradiction / confusion read.
- [ ] `VERSION` 0.3.2, CHANGELOG entry, dist built, plan archived, tag
      `v0.3.2` after the owner’s real session.
- [ ] Every step pushed; `PROGRESS.md` names the last step and the next.

---

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release. `accepted` marks the scope the owner
stated; `proposed` marks a design choice this plan makes.

| Date | Decision | Status |
|---|---|---|
| 2026-12-11 | **`fill.json` v1 stays in 0.3.2**; a pitch-only format waits for 0.4.0 | accepted |
| 2026-12-11 | **One degree string per lyric line is the default**; `author_fill.py` cuts it into bars; per-bar rows are for overrides | proposed |
| 2026-12-11 | **The form plan may not silently go below a line’s `est_bars`**; intake warns, `--strict-density` fails, `--allow-dense` records an exception | proposed |
| 2026-12-11 | **The shipped helpers are part of the skill**; the ban is on hand-rolled generators, not on `author_fill.py`, `scaffold_fill.py` or `--check-fill` | accepted |
| 2026-12-11 | **Musicality is reviewed later, not gated in 0.3.2** | accepted |
