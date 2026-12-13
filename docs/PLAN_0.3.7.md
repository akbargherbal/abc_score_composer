# Implementation Plan — 0.3.7: the truth in the small print

**Date:** 2026-12-12
**Status:** ready to build once §3 is approved and the base is fixed (W0).
**Base:** `release/0.3.7`, branched from `release/0.3.6` at `0de0cac`
(`VERSION` 0.3.6). If `v0.3.6` is tagged first, branch from the tag instead.
**Source:** the 0.3.6 feedback report and the verification in
`docs/REVIEW_0.3.6_FEEDBACK.md`.
**One sentence:** make the small print match the tools — the 3+1 truth, both
intake commands, the working lyric, the hook rule, the room table for a
compressed song, and a read-back that counts the answer bar — without moving a
single gate.

---

## 0. In plain words

The 0.3.6 run passed every gate and still made the agent work around the
instructions. The gap is not in the music. It is in the words around it.

- The skill describes a 3+1 line as if intake builds it. It does not.
- One page says use `--strict-density`; the compressed path needs
  `--allow-dense`.
- The loop lists `lyrics_working.txt` but never says to create it.
- The hook rule is rhythm-only in code. Two pages say "tail or pitch".
- The budget card cannot answer "what if the song is 96 bars?".
- The read-back says no line ends with a rest while the phrasing gate sees the
  answer bar and passes.
- The plan check's `mean_pitch` weighting and the read-back's "returns" are
  not defined anywhere.
- `author_fill.py --merge` exists to avoid a second chain, but §5 never
  mentions it.
- The claude.ai environment says "the folder the environment provides" instead
  of naming it.

This release writes those things down, adds one budget option, fixes one
count, and leaves every gate and threshold exactly where it is.

There is one new finding from the baseline: on a host without `abc2midi`, the
suite fails 17 tests even though a missing `abc2midi` is supposed to be soft.
That is a test bug, not a skill bug. 0.3.7 makes the suite green on both hosts.

---

## 1. The run this has to serve

One conversation, a fixed lyric and a pile of style words. The song may be
compressed to fit the ceiling. `abc2midi` may be missing. The agent is the
interpreter, the composer and the packager.

Success is the report's own test, tightened where the review found a gap:

1. A compressed run can reach a score without hand-writing a required file,
   and the page says exactly which skeleton bars the agent must set.
2. The documented intake command works for both a natural and a compressed
   song, and the reason in `form_plan.keep_bars` matches `intake.json`.
3. `lyrics_working.txt` exists before the first check, so the check, the scan,
   the fill and the packager all see the same layout.
4. The hook-tail rule in the references is the rule the plan check measures.
5. The budget card answers the compressed case, including the room per
   syllable and a warning when it is very tight.
6. The read-back counts an answer bar as the line ending with a rest, without
   changing the phrasing gate.
7. The suite is green with and without `abc2midi`.

---

## 2. What changes

| Piece | From | To | Finding |
|---|---|---|---|
| `SKILL.md` §4, `inputs.md` §3 | 3+1 reads as intake output | says intake spreads by syllable share; shows the hand step; the option waits for 0.4.0 | F1 |
| `docs/archive/E2E_0.3.6.md` §3 | claims intake built the 3+1 line | a dated correction: the layout was set in the skeleton by hand | F1 |
| `SKILL.md` §5, `agents/composer.md` step 5 | `--strict-density` only | two labelled command pairs: natural and compressed | F2 |
| `SKILL.md` §1 and §4, `README.md`, `agents/composer.md` step 4 | `lyrics_working.txt` is listed, never created | copy `lyrics.txt` to it before the first check or scan | F3 |
| `check_lyrics.py` missing-file error | `missing .../lyrics_working.txt` | names the copy; no silent fallback | F3 |
| `inputs.md`, `paper.md`, `metrics.md` | the hook rule is implied by phrases used for the variation gate | the plan hook check is rhythm-only; the variation gate is the one that accepts tail or pitch; each page points at the other | F4 |
| `inputs.md` §1 | `mean_pitch` has no definition | unweighted note mean, tolerance ±2 semitones | F5 |
| `paper.py`, `craft_checks.py` | `N return(s)` | `N returning cell(s)`; the unit is a two-bar cell | F5 |
| `craft_checks.py`, `paper.py` | counterpoint prints two denominators under one phrase | card says eligible sections; read-back names all instrument sections | F5 |
| `song_budget.py` | table uses the scan bars only | `--bars N` for the planned count; names it on the card | F6 |
| `song_budget.py` | no room warning | warns below 1.0 beat per syllable; never a gate | F6 |
| `craft_checks.py` read-back | line rest counted only inside the last sung bar | also counts a full-bar vocal rest in the next bar | F7 |
| `SKILL.md` §5 | no `--merge` | two sentences: write `ins` once, re-cut `voc` with `--merge` | F10 |
| `packaging/claude/environment.md` | "the folder the environment provides" | names `/mnt/user-data/outputs`, `present_files` or `SendUserFile`, and `09_song.abc` inside the zip | F11 |
| `inputs.md` §6 | says ornamenting line ends can reach the target | says decoration raises the rate and is not the way to reach a target | F8 (partial) |
| `tests/test_must_pass_set.py`, `tests/test_integration.py` | fail when `abc2midi` is absent | accept the soft line; skip the fail-card word count with no binary | new, baseline |
| `VERSION`, `CHANGELOG.md`, `dist/`, `docs/templates/` | 0.3.6 | 0.3.7 | release |

No gate, craft test or score shape changes. The only new threshold is the
printed room warning, and it warns; it does not fail a score.

---

## 3. Decisions

**D1. 0.3.7 is a truth release, not a rules release.** Every change either
makes a page match code that already exists, or adds a report line. No craft
gate is loosened or tightened. The one number that moves is the
mandatory-reading budget in `measure_footprint.py` (14,000 → 15,300 B): it is
a cost ledger that every release extends, not a song gate, and the old budget
had 90 B of room because 0.3.6 spent it. No craft test, target range or score
shape is touched.

**D2. The 3+1 line is documented as a hand step in 0.3.7.** The intake option
is 0.4.0 work because it changes the skeleton. The page says: intake spreads
the section's vocal bars by syllable share; after intake, move the line's
syllables into the first three bars and set the last bar's `syl` to `""`; fill
that bar with `rest`. Do not invent a second command that does not exist.

**D3. `lyrics_working.txt` is created by copying, not by a fallback.**
`check_lyrics.py` keeps its hard requirement. Its missing-file error names the
copy. Reason: the file is a required package slot (`package_out.py` slot 01),
so a fallback would only move the failure from the words step to packaging.
The copy is one line in the fast path and in the composer's words step.

**D4. `song_budget.py --bars N` changes the room table only.** `bars_needed`
stays the scan's natural need; `bar_budget` stays the maximum bars at the
chosen tempo. The table uses `N`, always records `table_bars`, and records
`bars_source: "planned"` when `--bars` is given, otherwise `"scan"`. The card
says "planned N bars". This keeps the measured numbers and the question
separate.

**D5. The room warning is one beat per syllable.** Below `1.0`, print one
sentence: a melismatic style is very tight. It is a warning, never a gate. The
threshold is a judgement call and can be changed later without a schema break.

**D6. The read-back counts a full-bar vocal rest after a line.** A line ends
with a rest when its last sung bar has a trailing rest, or when the next bar
has no vocal notes. The instrument may play in that bar. The phrasing gate is
not touched.

**D7. The hook plan check stays rhythm-only.** The docs change; the code does
not. The variation gate keeps its own rule: a returning cell with a changed
tail or a different pitch sequence. These are two checks with two jobs, and the
pages now say so.

**D8. Counterpoint keeps its two views and names them.** The card reports the
eligible sections the gate measures. The read-back reports every section with
an instrument line. Both sentences name the denominator. No gate change.

**D9. The decoration sentence goes; target adaptation waits.** 0.3.7 removes
the `inputs.md` sentence that invites ornamenting to a number. The guidance for
choosing a lower, honest target when the room is tight belongs with F9 and the
0.4.0 brief work.

**D10. The 0.3.6 E2E log is corrected, not rewritten.** Add a dated
"Correction (0.3.7)" note beside the false sentence. A log is a record; a
silent edit destroys the evidence that the page was wrong.

**D11. The suite must pass without `abc2midi`.** A missing binary is soft in
the skill, so the test suite must not make it hard. This is a test-only change:
allow the soft line in `test_must_pass_set`, and skip the fail-card word count
in `test_integration` when no binary is present.

**D12. The base is `v0.3.6` if it exists, otherwise `0de0cac`.** W0 does not
start until the owner either tags `v0.3.6` or confirms `0de0cac` as the base.
This is the only open decision.

---

## 4. Workstreams

### W0 — baseline

- Confirm the base (D12). Branch `release/0.3.7`; tag the base `pre-0.3.7`;
  push branch and tag.
- Install `abcmidi` if the VM allows it. Record the suite twice with it when
  it is present.
- Record the suite without it as well. On this VM: 484 passed, 17 failed,
  7 skipped. The failures are 16 in `test_must_pass_set` and one word count in
  `test_integration`; W2d fixes them.
- The plan commit (`plan: 0.3.7`) holds this plan, the verification note, the
  0.3.7 `PROGRESS.md` page and the archived 0.3.6 page.
- Any other tracked dirty file: stop and inspect. Do not fold it in and do not
  discard it.

**Done when:** branch and tag are pushed; the suite result is recorded both
ways; `PROGRESS.md` names the plan and the next item.

### W1a — the 3+1 truth (F1)

`SKILL.md` §4, `references/inputs.md` §3, `docs/archive/E2E_0.3.6.md` §3.

- After the "The 3-plus-1 line" heading, state: "Intake does not build this
  layout. It splits a section's vocal bars across its lines by syllable share."
- Show the hand step: after intake, move the line's syllables into the first
  three bars, set the last bar's `syl` to `""`, and fill that bar with `rest`.
- Say an intake option that reserves the answer bar is planned for 0.4.0. Do
  not write a flag that does not exist today.
- In the E2E log, add the dated correction beside "The skeleton is then laid
  out as 3 sung bars and 1 answer bar per line": the layout was set by hand in
  the skeleton, not produced by intake.
- `inputs.md` §3 gets one sentence with the same fact.

**Done when:** a reader cannot conclude that intake reserves an answer bar, and
the E2E no longer says it did.

### W1b — both intake commands (F2)

`SKILL.md` §5, `agents/composer.md` step 5, `README.md` build block.

- Show the natural pair:

  ```bash
  paper.py form-plan <song-dir> --apply
  intake_lyrics.py ... --strict-density
  ```

- Show the compressed pair:

  ```bash
  paper.py form-plan <song-dir> \
    --keep-bars "3 sung bars + 1 answer bar per line to fit the ceiling" --apply
  intake_lyrics.py ... \
    --allow-dense "3 sung bars + 1 answer bar per line to fit the ceiling"
  ```

- Label them "natural length" and "compressed". Say the reason must match
  `form_plan.keep_bars.reason`.
- In `composer.md` step 5, replace "Run intake with `--strict-density`" with
  both forms, one line each.
- In `README.md`, add a comment under the build command: "use `--allow-dense
  \"reason\"` when the form plan used `--keep-bars`".

**Done when:** every place that shows an intake command shows the compressed
form beside the natural one.

### W1c — the working lyric (F3)

`SKILL.md` §1 and §4, `README.md`, `agents/composer.md` step 4,
`scripts/check_lyrics.py`.

- Add the copy before the first scan:

  ```bash
  cp <song-dir>/lyrics.txt <song-dir>/lyrics_working.txt
  ```

- In §1, scan `lyrics_working.txt`, not `lyrics.txt`.
- In §4, say: `lyrics.txt` is the source; copy it once, then edit only the
  working file. Never edit the source.
- In `README.md` §Words and the command block, add the copy before
  `check_lyrics.py`.
- In `composer.md` step 4, add the copy as the first act of the words step.
- In `check_lyrics.py`, when the working path is missing, print
  `[lyrics_error] missing {working_path}; copy lyrics.txt to lyrics_working.txt
  before the check`. Keep the source-missing message unchanged.
- Do not add the fallback. D3 explains why.

**Done when:** the documented loop creates the file, and the error tells the
agent what to do if it forgot.

### W1d — the hook rule and the plan measures (F4, F5 docs)

`references/inputs.md`, `references/paper.md`, `references/metrics.md`.

- `inputs.md`: add a short "The hook check" section. The plan check compares
  the last two vocal bars of each hook statement by rhythm only — note/rest
  types and durations. A pitch-only change does not pass.
- `paper.md` around the plan check: replace "statements with one changed tail"
  with "statements at distinct bars, with a changed rhythm in the last two
  vocal bars of at least one statement." Point to `inputs.md`.
- `metrics.md` under the variation row: one sentence that this gate accepts a
  changed tail or a different pitch sequence, while the plan hook check is
  rhythm-only. The two checks are not the same check.
- `inputs.md` plan enums: `mean_pitch` is the unweighted mean of the section's
  vocal note events; the check allows two semitones either way.
- `metrics.md` or `inputs.md`: a return is counted per cell, and a cell is two
  sung bars. The read-back reports cells.

**Done when:** the three pages say the same thing about the hook, and
`mean_pitch` has a definition an agent can apply.

### W1e — merge and decoration (F10, F8 partial)

`SKILL.md` §5, `references/inputs.md` §6.

- After the `author_fill.py` block, add: "Write `ins` once. If only the vocal
  changes, re-run with `--merge old_fill.json`; it keeps `ins`, `ch`, `syl` and
  meta and replaces only `voc`."
- `inputs.md` §6: replace "Ornamenting a few line ends can reach the target;
  you do not need a note on every syllable" with: "The rate counts every vocal
  note, so decoration raises it. Do not add decoration to reach a target the
  song does not support." Do not add target-adaptation guidance here; that is
  0.4.0.
- Keep `SKILL.md` §5's "subtract notes that only decorate". The two pages now
  agree.

**Done when:** the re-cut path is on the main page, and no page invites
decoration as a way to pass a target.

### W1f — the claude.ai environment (F11)

`packaging/claude/environment.md`.

- Name the folder: `/mnt/user-data/outputs/`.
- Say "`present_files`, or `SendUserFile` if that is the tool your session has".
- Say `out.zip` is the delivery and the score is inside it as `09_song.abc`.
  Do not deliver a loose `song.abc` unless the person asks.
- Keep "Files left in `$HOME` are invisible".

**Done when:** the page has no "the folder the environment provides", and it
answers where `song.abc` is.

### W2a — the compressed room table (F6)

`scripts/song_budget.py`, `tests/test_song_budget.py`.

- Add `--bars N` (integer, optional). Reject `N <= 0` with
  `[bad_bars] <N> is not a bar count`.
- `tempo_table(scan, ceiling, meter, ..., bars=None)` uses `bars` when given,
  otherwise `scan_bars(scan)`.
- `build()` takes `table_bars`; always set `table_bars`, and set
  `bars_source` to `"planned"` when `--bars` is given, otherwise `"scan"`.
  Leave `bars_needed` and `bar_budget` alone.
- After the table is built, compute the room from the table bars. If
  `beats_per_syllable < 1.0`, append to `warnings`:
  `"<per> beats per syllable at <bars> bars: a melismatic style is very
  tight"`.
- `print_card`: when the source is planned, print
  `[budget] room table for N planned bars (the scan asks M)` before the table.
- Tests:
  - `--bars 80` on `tests/fixtures/review_0_3_4`: table rows use 80,
    `bars_needed` is still 120, `table_bars` is 80, `bars_source` is `planned`,
    and the warning contains `0.94 beats per syllable`.
  - `--bars 0` exits 2 with `[bad_bars]`.
  - Without `--bars`, `table_bars` is 120, `bars_source` is `scan`, and no
    room warning appears.

**Done when:** the card answers the compressed case and no gate reads the new
fields.

### W2b — the answer bar in the read-back (F7)

`scripts/craft_checks.py` `read_back_metrics`, `tests/test_readback.py`.

- For each `line_map` row with an `end_rest`, count it as a line end when:
  - `end_rest >= breath_rest_min`, or
  - the bar at 0-based index `end_bar` exists and has no vocal notes.
- `end_bar` is 1-based; the next bar is `v_bars[end_bar]`. Guard the end of the
  list.
- Do not change the phrasing test, `first_full_rest`, or any gate.
- Test with `assets/example_craft_blueprint_skeleton.json` and
  `assets/example_craft_fill.json`: `line_ends_with_rest` becomes 6 of 6
  (it was 4 of 6), and the phrasing row still passes.
- Add one negative case: a line whose next bar is sung is not counted twice.

**Done when:** the owner sentence and the phrasing verdict agree, and only the
report number changed.

### W2c — cells and the counterpoint denominators (F5 code)

`scripts/paper.py` `_readback_text`, `scripts/craft_checks.py`,
`tests/test_readback.py`, `tests/test_craft_report.py`.

- Return answer: `f"{len(rows)} returning cell(s), {changed} with a changed
  tail: ..."`.
- Variation card detail: `f"{len(returns)} returning cell(s)"`, not
  `return(s)`.
- Counterpoint card detail:
  `f"{len(eligible_ins)} eligible section(s) checked; all carry a 3-pitch
  phrase"`.
- Read-back second line:
  `f"{len(contour)} of {len(with_ins)} section(s) with an instrument line
  answer with a three-pitch phrase"`.
- Tests assert both strings, and that the counts are unchanged from the
  current craft report.

**Done when:** a reader can tell which sections each number counts, and no
gate value moved.

### W2d — the suite without `abc2midi` (new)

`tests/test_must_pass_set.py`, `tests/test_integration.py`.

- In `test_must_pass_set`, allow the line
  `NOTATION not checked (abc2midi missing)` in the card-lines check when the
  binary is absent. Keep every other assertion.
- In `test_integration.test_card_words`, skip the fail-card word count when no
  binary is found; keep the ok-card count.
- No skill code changes. This protects D11: a missing binary is soft in the
  product, so it must be soft in the suite.

**Done when:** `python3 -m pytest -q` is green with `abc2midi` present and with
it absent.

### W3 — release

- `VERSION` to 0.3.7; `CHANGELOG.md` with a 0.3.7 section in the 0.3.6 style.
- Build all four artifacts with `scripts/build_release.py`.
- Write `docs/archive/E2E_0.3.7.md`: the review fixture, `--keep-bars`,
  intake with `--allow-dense`, the hand 3+1 skeleton, fill, inspect,
  read-back, package. Record the read-back rest count and the room table with
  `--bars`. Run it without `abc2midi`; run it again with the binary where it
  can be installed.
- Run the suite twice, both ways. Run the claude artifact tests.
- Read every doc changed in this release for rot, contradiction and confusion.
  Fix what you find in the same commit.
- Update `PROGRESS.md`: last item, next item, suite result, and the owner run.
- Tag `v0.3.7` only after the owner's live run.

**Done when:** artifacts build, the E2E log is true, the suite is green, and
the tag is the owner's call.

---

## 5. Housekeeping: branch, checkpoints, pushes, resume

This release touches docs, the report tools and tests. The VM can drop. A step
is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** Confirm D12. `git switch -c release/0.3.7`
from `v0.3.6` or `0de0cac`; tag the base `pre-0.3.7`; push the branch and tag.
The plan commit (`plan: 0.3.7`) is the first commit and holds this plan, the
verification note, the 0.3.7 `PROGRESS.md` page and the archived 0.3.6 page.
If any other tracked file is dirty, stop and inspect it. Do not fold it in and
do not discard it.

**2. One commit per workstream item.** Message:
`W1a: the 3+1 truth [suite: green]`. W1 and W2 split into the lettered items
above because each spans more than one idea. Never one big commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.7`. A step that
is not pushed is not done.

**4. No new red at a checkpoint.** Intermediate commits may be red only when
the message names the expected failures and why. The last commit of each
workstream runs green, twice.

**5. `PROGRESS.md` in the same commit.** Three lines: last finished item, next
item, suite result and any open question. Keep `Branch`, `Plan`, `Last
updated`, `Tests` and `Next` accurate.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.
Do not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of the
shared branch. A wrong commit is fixed by a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after
every step run
`git bundle create /tmp/opencode/abc-score-writer-<item>.bundle --all` and say
where it is.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The exceptions that belong are
the release binaries in `dist/` and the templates in `docs/templates/`.

**Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0: branch, `pre-0.3.7`, suite both ways, `abcmidi` | `pre-0.3.7` |
| C1 docs | W1a, W1b, W1c, W1d, W1e, W1f | `v0.3.7-rc1` |
| C2 tools | W2a, W2b, W2c, W2d | `v0.3.7-rc2` |
| C3 release | W3 build, E2E, artifacts | `v0.3.7` after the owner run |

**10. No signature between steps.** The plan is approved once §3 is approved.
Run W0 to W3 without asking between workstreams or commits. Stop only for:

1. the base decision in D12;
2. a conflict with a decision in §3;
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
| 0 | base, branch, `pre-0.3.7`, suite both ways | W0 exit criteria |
| 1 | W1a, W1b, W1c | the 3+1 page, both commands and the working lyric agree with the tools |
| 2 | W1d, W1e, W1f | the hook, the measures, `--merge` and the environment are on the page |
| 3 | W2a | the room table answers a planned bar count |
| 4 | W2b, W2c | the read-back counts the answer bar and names cells |
| 5 | W2d | the suite is green without `abc2midi` |
| 6 | W3 | artifacts, E2E, changelog, owner run, tag |

Steps 1 and 2 are independent. Steps 3, 4 and 5 are independent of each other
and of the docs. Step 6 needs all of them.

---

## 7. Out of scope

- **The 3+1 intake option.** It changes skeleton output; 0.4.0.
- **`carried_by` on the style ledger.** It changes the brief schema; 0.4.0.
- **Target adaptation guidance for a tight budget.** It belongs with F9 and
  the 0.4.0 brief work.
- **A second melismatic craft example.** 0.4.0, beside the adapted-target
  guidance.
- **Report-only multi-note and heavy-syllable lines.** Later, after design.
- **Any change to the melisma metric or the five craft gates.**
- **A stdlib MIDI renderer or audio audition.** Still out.
- **Nahawand colour.** `references/maqam.md` already documents it as natural
  minor. No change.

---

## 8. Definition of done

1. One commit per item; each pushed; `PROGRESS.md` updated in the same commit.
2. The suite is green twice on every host used: with `abc2midi` where it can be
   installed, and without it. If it cannot be installed, record that and run
   twice without it.
3. `SKILL.md` §4 and `inputs.md` §3 say intake spreads bars by syllable share,
   and show the hand 3+1 step. The 0.3.6 E2E carries the dated correction.
4. §5 and the composer show both intake command pairs, labelled, with matching
   form-plan commands.
5. The documented loop creates `lyrics_working.txt`; the missing-file error
   names the copy; the packager still finds slot 01.
6. The hook, `mean_pitch`, return cell and counterpoint pages match the code.
7. `song_budget.py --bars N` prints the planned room and warns below one beat
   per syllable; no gate reads the new fields.
8. The read-back counts an answer bar as a line ending with a rest; the
   phrasing gate is unchanged.
9. `packaging/claude/environment.md` names the output folder, both presenting
   tools and where the score is.
10. All four artifacts build; the changelog is written; the owner's run is the
    only step before `v0.3.7`.
