# Implementation Plan — 0.3.13: return the creative choices

**Date:** 2026-12-17
**Status:** implemented (W0–W4); deterministic checks and build done; live
three-model acceptance run is pending before the final `v0.3.13` tag.
**Base:** `release/0.3.13`, branched from `main` at `633c3b9` (the SWOT and
evidence commit). The baseline tag is `pre-0.3.13`.
**Source:** `docs/BUG_REPORTS/SWOT_0.3.12_workflow.md` and the three v0.3.12
packages in `docs/BUG_REPORTS/evidence/v0312_three_models/`.
**One sentence:** keep the counting, checking and formatting tools, return the
small creative choices to the model instead of asking code for them, and prove
on the same poem and the same three models that the scores become different
while token use stays near v0.3.12.

---

## 0. In plain words

v0.3.12 makes a valid score cheaply. The scripts count syllables, fit the clock,
fill bars, format ABC, check gates and zip the package. That part works.

The problem is that the scripts also make the musical choices. They pick the
form and the tempo trade. They write fixed patterns for the second voice. They
pick note lengths from three rhythm labels and insert breaths. They write a
complete melody draft that every model then overwrites. As a result, three
different models produce almost the same song: the same first four instrument
bars, most instrument bars matching, the same couple of seconds of length.

0.3.13 moves the line between code and model:

- Code still counts, stores, expands and checks.
- The model writes a small object that carries the musical idea, not a long
  note list: a motif and a section map for the second voice, a chosen form and
  tempo from a fit table, named rhythm cells and a line map, and the pitches.
- A creative cell has no hidden default. If the model has not filled it, the
  tool says so and stops; it never quietly inserts a fixed pattern.
- No similarity number becomes a target or a gate. Difference between models is
  measured only to judge this release.

The first test frees one cell only: the second voice. If that makes three
models write clearly different scores without a token jump, the boundary is
right and the next cells follow. If the scores stay the same, or tokens jump,
stop and fix the first cell before touching more.

---

## 1. What the review found

Checked against `SKILL.md`, `docs/ai_tools_principles.md`, the three v0.3.12
packages, and the current tools.

| Finding | Evidence |
|---|---|
| Three models produce almost the same instrument part | First four instrumental bars are literal clones in all three (`D6E2D2C2D4|...|`); 80–91% of instrument bars match between pairs. |
| The clock trade lands on the same length | 292.5 / 295.4 / 292.8 s despite tempos of 96 / 104 / 109 BPM; `arrange.py` always picks the richest fitting plan at the slowest fitting tempo. |
| The second voice is code-composed | `write_ins.py` holds the taqsim, answer, gallop, run and cadence patterns; the model never touches `ins`. |
| Rhythm and note lengths are code-chosen | `melody.json` carries only `A`, `B` or `C`; `author_fill.py` turns that label into exact durations and also inserts planned breaths. |
| The melody draft did not save work | All three models overwrote every melody line; 0 of 24 lines matched a fresh `sketch_melody.py` run. The draft fixed the frame and was then discarded. |
| The model is squeezed into one cell | The only real model choice is the pitch list. A weak model and a strong model are hidden by the same surrounding code. |
| The tools still work well | Bar sums, syllable counts, maqam spelling, ABC formatting, validation, hard gates and packaging hold across all three packages. |
| Existing tests are a safety net | Baseline suite: 631 passed, 7 skipped, 20 subtests passed without `abc2midi`. |

---

## 2. What changes

| Piece | From (0.3.12) | To (0.3.13) |
|---|---|---|
| Second voice | `write_ins.py` composes from built-in taqsim, answer, gallop, run and cadence patterns | The model writes `ins.json` (`schema: "ins/1"`): a short motif, an answer cell and an explicit choice for every section. `write_ins.py` expands the cells into the `ins` bars and checks maqam, bar sums and the final rest. No built-in pattern table and no default. |
| Form and tempo | `arrange.py suggest` chooses the richest fitting preset at the slowest fitting tempo and writes `arrangement.json` | `arrange.py options` computes and prints/writes the fit table and option list, but writes no arrangement choice. The model writes `arrangement.json` (form map, section bars, tempo, cues). `arrange.py apply` checks the choice against the scan floor, the owner's range and the ceiling, and records any shorter-line trade. |
| Rhythm, note lengths and breaths | Model writes `rhythm: "A"/"B"/"C"`; `author_fill.py` chooses durations from templates and inserts planned breaths | `melody.json` (`schema: "melody/2"`) has model-written named rhythm cells and a line map. Cells contain explicit note lengths and any rests/breaths. `author_fill.py` expands them, checks counts and bar sums, and inserts nothing of its own. |
| Melody draft | `sketch_melody.py` writes a complete `melody.json` draft; the model overwrites it | `sketch_melody.py` prints an options card (degrees, syllable and bar boxes, register and cadence choices, rhythm-cell format). It writes no `melody.json`. The model writes the pitches and rhythm cells. |
| Missing creative cell | Scripts quietly use a fixed default or auto-pick | Tool exits with one clear message naming the missing choice and the next command. The model fills it and reruns. It never asks the owner and never gets a silent pattern. |
| Package and return files | Fixed default slots; agent files under `16_work/`; `status.json`, `RUN.md` and `out.zip` | Same slots, same return contract and same unattended flow. `arrangement.json` and `ins.json` travel in `16_work/`; no new required delivery slot. |
| Audit and gates | Mechanical facts gate; craft and audit rows report | Unchanged. No similarity row, similarity threshold or taste gate is added to the composer, audit, inspector or packager. |
| Docs and agents | Default loop names `suggest`, sketch draft and `write_ins` patterns | Default loop says which file the model writes, which tool expands it and how a missing cell is fixed. `references/arrangement.md`, `references/vocal_craft.md`, `agents/composer.md` and `README.md` match the tools. |
| Version and evidence | 0.3.12 | 0.3.13; changelog, decision log, three-model acceptance evidence, rebuilt artifacts and template. |

---

## 3. Decisions

**D1. Free the second voice first, alone.** It is the clearest cloned cell: the
first four instrument bars are identical in all three packages and 80–91% of
the instrument bars match. `write_ins.py` stops containing a pattern library.
The model writes `ins.json` (`ins/1`) with the smallest identity-carrying
object: a one- or two-bar pitch-and-duration motif, a one-bar answer cell, and
one explicit entry per skeleton section saying how the cells are used (for
example statement, answer at line ends, interlude, or rest, with a stated
density). The script repeats and places those cells according to the map,
checks every note is in the maqam and every bar sums exactly, and requires the
final outro bar to be a rest. If a cell is missing, a section has no choice, a
cell does not sum to the bar, or a degree is outside the maqam, the tool exits
with the section/bar name and writes no change. There are no hidden patterns.

**D2. The form and tempo are the model's choice from the computed table.**
Counting what fits is arithmetic and stays in code. Choosing between a plain
arc, an epic arc, another section order, or another tempo is musical and moves
to the model. `arrange.py options` keeps the preset plans, line-bar floors and
cost arithmetic, and writes an `arrangement_options.json` fit table with
candidate tempos, bar counts, durations and priced shorter-line trades. It
does not write `arrangement.json` and does not pick a default. The model writes
`arrangement.json`, then `arrange.py apply` validates it: every lyric line used
once in order, tempo inside the owner's range, total under the ceiling, and any
line below the scan floor recorded as an explicit `shorter_line` trade. The
literal-tag fallback `--default-form` stays unchanged.

**D3. Rhythm, note lengths and breaths return to the model as named cells.**
The model already writes one pitch per syllable. Instead of adding one full
duration list per line (which would undo the token gain), the model writes a
few named rhythm cells in `melody.json` (`melody/2`) and maps lines to them.
Each cell states the note lengths and any rests/breaths explicitly, with bar
separators where needed. `author_fill.py` expands a named cell across its
line, checks that the number of duration units equals the number of sung pitch
groups (including melismas) and that every bar sums to its skeleton box; it
inserts no breath, no ending rest and no default note length. If a cell does
not fit a line, the error names the line, the bar and the required unit count,
and the model edits the cell or the line map. Old `melody/1` files that use
`A`/`B`/`C` labels are refused with a message naming the new schema; there is
no silent conversion.

**D4. Remove the pre-filled melody draft.** `sketch_melody.py` becomes an
options card, not a composer. It prints the maqam degrees, each line's syllable
count and bar box, the rhythm-cell format, and cadence/register choices the
model may use or ignore. It does not write `melody.json` and does not seed a
contour. All three v0.3.12 models overwrote every line anyway, so this removes
a hidden default without losing work the model kept. The scan and prosody card
still report weights and foot cuts as advice; no scan result forces a breath or
a note length.

**D5. No hidden defaults in a creative cell, and no stall for the owner.**
Counting, layout and validation may be automatic. A creative cell must be
written by the model. When it is absent or malformed, the tool exits with a
named fix instead of inserting a pattern. The composer model reads that message,
fills its own file and reruns; it never asks the owner. The unattended return
contract (`status.json`, `RUN.md`, `out.zip`) is unchanged. A weak model may
produce a poor choice; that is visible, but it does not break the mechanical
gates or the run protocol.

**D6. Similarity is a diagnostic for this release, never a ruler.** The
acceptance check compares the three v0.3.13 packages. A comparison helper may
live with the evidence or tests, outside the installed skill's default path,
and is never called by the composer, `audit_score.py`, `paper.py`,
`package_out.py` or a gate. No similarity score, variation floor or taste
threshold is added. Existing `audit_score.py` HARD/FEEL rows stay a report; the
package gate remains mechanical.

**D7. Start with one cell, make a go/no-go decision before opening more.**
After W1, run the same poem on the same three models with only the second-voice
cell freed. All gates must pass. The compare is diagnostic: the second-voice
bars should stop being clones and the scores should clearly differ, and token
use should stay near the v0.3.12 runs. If the scores stay the same, stop and
find where the script still overrides the model. If token use jumps, the model
is being asked for too much: shrink the object (shorter motif or smaller map)
and rerun W1. Only a passing W1 proceeds to W2. A failed W1 is a conflict with
this plan; record it and stop rather than freeing more cells on a bad boundary.

**D8. Keep every working tool and test.** The scan, budget, room table,
prosody weights, footprint, bar fill, ABC compiler, validator, hard gates,
compact report, audit and packager stay. Deterministic tests still cover the
whole no-LLM pipeline; they now supply small model-choice fixtures
(`arrangement.json`, `melody/2` cells, `ins.json`) instead of relying on a
script default. The suite runs without `abc2midi`; live three-model runs are
release evidence, not part of the unit suite.

---

## 4. Workstreams

### W0 — baseline and plan

**Files:** `PROGRESS.md`, `docs/archive/PROGRESS_0.3.12.md` (archive the
current 0.3.12 page), `docs/PLAN_0.3.13.md`.

- Branch `release/0.3.13` from `main` at `633c3b9`; tag the base
  `pre-0.3.13` and push branch and tag.
- Run the suite at baseline (631 passed, 7 skipped, 20 subtests passed without
  `abc2midi`).
- Archive the 0.3.12 progress page and write the 0.3.13 progress page.
- Commit the plan and progress page after the baseline tag.

**Done when:** branch and `pre-0.3.13` are pushed; `PROGRESS.md` names 0.3.13
and the next item is W1.

### W1 — the second voice returns to the model

**Files:** `scripts/write_ins.py`, `tests/test_second_voice.py` (new),
`tests/test_arrangement.py`, `tests/test_default_mode.py` / other tests that
call `write_ins.py`, and a fixture `ins.json` for the full pipeline test.

**Change:**

- Define and document `ins.json` (`schema: "ins/1"`): motif cell, answer cell,
  and one explicit section map entry per skeleton section. Cells are short
  degree-and-beat strings; no full score is written by the model.
- Rewrite `write_ins.py` as an expander and checker. It reads the model's
  `ins.json`, places the motif/answer cells where the section map says, fills
  only the `ins` cells, and checks maqam degrees, exact bar sums, all sections
  covered, no unknown section id, and the final outro rest bar. It contains no
  taqsim/answer/gallop/run/cadence default library.
- On missing file, missing section choice, bad degree, bad cell sum or missing
  final rest, exit non-zero with the section/bar and the file to edit; leave
  `fill.json` untouched. Stay idempotent for a valid run.
- Keep the output as `fill.json`; `ins.json` is an agent-written file that
  packages under `16_work/ins.json`.
- Run the W1 three-model experiment on the same Arabic poem and style as
  v0.3.12. Record it in `docs/archive/EXPERIMENT_0.3.13_W1.md`:
  gate results, output length/form, second-voice bar comparison, and token
  use beside the v0.3.12 runs. Apply the D7 go/no-go rule. The comparison is
  diagnostic only.

**Tests:**

- Missing `ins.json` exits non-zero, names the file, and leaves `fill.json`
  unchanged.
- Missing section, unknown section, unknown mode, out-of-maqam degree, a cell
  that does not sum to the bar, and a non-rest final outro bar each fail with
  the section/bar named and no partial write.
- Two different motifs/answers produce different second-voice bars in the same
  skeleton; both produce a valid fill, compile, validate and package.
- Idempotence: running `write_ins.py` twice gives the same `fill.json`.
- The deterministic pipeline packages with `16_work/ins.json` and no new
  required slot.

**Done when:** tests are green, the W1 three-model experiment passes D7, and
`v0.3.13-rc1` is tagged and pushed. If the experiment fails D7, stop with the
evidence and do not start W2.

### W2 — form and tempo are chosen from the fit table

**Files:** `scripts/arrange.py`, `tests/test_arrangement.py`,
`tests/test_default_mode.py` / `tests/test_workflow_short.py` if their command
examples move, and the pipeline fixture `arrangement.json`.

**Change:**

- Replace the default-picking `suggest` path with `arrange.py options`. It
  computes and writes `arrangement_options.json` (and prints a compact table):
  candidate presets/forms, section line maps, feasible tempos, bar counts,
  duration, line-bar floors and priced shorter-line trades. It writes no
  `arrangement.json` and selects no default. Keep `--default-form` as the
  literal-tag fallback.
- Make `arrangement.json` model-written. The model may pick a preset or write
  a different valid section order/map, edit bars and cues, and choose a tempo
  from the option list. `arrange.py apply` validates that choice: all lines
  used once in order, tempo inside the owner's range, bars inside the ceiling,
  line bars at/above the scan floor unless recorded as a `shorter_line` trade
  with exact bars and cost, and style/ledger fields stay honest. Missing or
  invalid choice exits with the field/section named.
- Keep the existing apply outputs: re-tagged `lyrics_working.txt`, scan,
  budget, form plan, intake and skeleton, with the words checked.
- Remove the `--preset auto` default choice from the default loop (the model
  chooses the form); keep explicit preset values only as names for an option,
  not as an automatic pick.

**Tests:**

- `arrange.py options` writes the fit table/options and writes no
  `arrangement.json`; the table includes multiple feasible choices and prices
  shorter lines explicitly.
- `apply` refuses a missing arrangement, a tempo outside range, a gap/reorder
  of lyric lines, and a below-floor line with no recorded trade.
- A model-chosen non-default arrangement (different tempo, section order,
  interlude count or line bars inside the fit table) applies, keeps words
  byte-identical, passes `paper.py check-brief`, and builds a valid skeleton.
- Existing deterministic pipeline fixtures now write their own
  `arrangement.json` and still pass all gates.

**Done when:** tests are green, default loop docs still match commands, and
`v0.3.13-rc2` is tagged and pushed.

### W3 — rhythm, note lengths, breaths and the melody options card

**Files:** `scripts/author_fill.py`, `scripts/sketch_melody.py`,
`scripts/intake_lyrics.py` or `scripts/line_plan.py` only where the old
automatic breath consumption lives, `tests/test_author_fill.py`,
`tests/test_breath.py`, `tests/test_prosody.py`,
`tests/test_arrangement.py`, and any fixture using `melody/1`.

**Change:**

- Extend `melody.json` to `melody/2`: model-written `rhythm_cells` (named
  compact duration strings with explicit `r:`/`rest` units and `|` bar
  separators where needed) and a per-line entry with `pitches` and a rhythm
  cell reference (or inline cell). The model writes a few reusable cells, not
  a full bar-by-bar fill.
- Make `author_fill.py` expand only what the model wrote: validate the unit
  count against sung pitch groups (including melismas), bar sums against the
  skeleton boxes, explicit rests/breaths fit their bar, and no note crosses a
  bar line. Name the line/bar and required unit count on failure; leave old
  output untouched. Remove automatic breath/ending insertion from the default
  path and reject old `A`/`B`/`C` rhythm labels with a clear migration error.
  Keep `line_plan`/prosody computations as reports and optional full-review
  material, not hidden defaults.
- Turn `sketch_melody.py` into an options card: print maqam degrees, each
  line's syllable count/bar boxes, rhythm-cell format, and register/cadence
  choices; write no `melody.json`. Keep the file name and script location so
  existing references remain valid, but remove seeded contour/draft output.
- Keep `compile_abc.py`, validation, hard gates and package slots unchanged.

**Tests:**

- Missing or old-schema `melody.json` is refused; no silent conversion or
  fallback.
- A rhythm cell with the wrong unit count, a bar sum mismatch, a note crossing
  a bar line, or an explicit rest with no room fails naming line/bar and
  leaves `fill.json` untouched.
- Explicit breaths and ending rests in a cell are honored exactly; no rest is
  inserted where the model wrote none.
- Two different rhythm cells for the same pitches produce different note
  lengths/fills; both compile and pass gates.
- `sketch_melody.py` writes no `melody.json` and prints the option card;
  the full deterministic pipeline with fixture `melody/2` compiles,
  validates, audits and packages.

**Done when:** tests are green, `SKILL.md` command examples will work with W4
docs, and `v0.3.13-rc3` is tagged and pushed.

### W4 — docs, three-model acceptance, version and release

**Files:** `SKILL.md`, `references/arrangement.md`, `references/vocal_craft.md`,
`references/package.md`, `agents/composer.md`, `agents/interpreter.md` only if
a role sentence changes, `README.md`, `docs/CONTEXT.md`, `docs/DECISIONS.md`,
`CHANGELOG.md`, `VERSION`, `tests/test_skill_md_contract.py`,
`tests/test_live_docs.py`, `tests/test_default_mode.py`,
`tests/test_workflow_short.py`, `docs/archive/E2E_0.3.13.md` (new), generated
`dist/abc-score-writer-0.3.13*`, `docs/templates/abc-song-template-0.3.13.zip`.

**Change:**

- Update the default loop to the new boundary: `arrange.py options` → model
  writes `arrangement.json` → `arrange.py apply` → model writes `melody.json`
  (`melody/2`: pitches, named rhythm cells, line map, explicit breaths) →
  `author_fill.py` → model writes `ins.json` → `write_ins.py` → compile,
  validate, audit, package. Explain in one short paragraph per tool that the
  tool expands/checks, does not compose, and exits with a named fix when a
  creative cell is missing.
- Update `references/arrangement.md` with the `ins/1` and `melody/2` shapes,
  `arrangement_options.json`, the fit table/trade validation, and the
  no-hidden-default rule. Update `references/vocal_craft.md` for named rhythm
  cells and explicit breaths. Update `references/package.md` for
  `16_work/ins.json` and unchanged slots. Update `agents/composer.md` and
  `README.md` quickstart/default loop/song folder.
- Add decision log rows that supersede the v0.3.12 rows for automatic arrange
  choice, the sketch draft, built-in `write_ins.py` patterns, `A`/`B`/`C`
  rhythm labels and code-inserted breaths. Add one row that similarity is a
  release diagnostic only and never a composer target or gate.
- Run the acceptance check: same poem, same style, same three models, same
  harness as the v0.3.12 evidence. Record in `docs/archive/E2E_0.3.13.md`:
  all gates pass; file duration, form/tempo, instrument/voice differences
  (diagnostic comparison); token use beside v0.3.12. If final acceptance fails,
  do not tag: record the gap and stop. No comparison threshold goes into the
  skill, audit or gates.
- Bump `VERSION` and `SKILL.md` frontmatter to `0.3.13`; write the changelog
  entry; update `docs/CONTEXT.md`; run `python3 scripts/build_release.py`;
  verify the four artifacts and template; run the full suite twice without
  `abc2midi`; read every doc changed in this session top to bottom for rot,
  contradiction and confusion; finish `PROGRESS.md`; push and tag `v0.3.13`.

**Done when:** artifacts match the source; full suite is green twice; docs are
read clean; three-model acceptance evidence is recorded and passes; `PROGRESS.md`
says complete; `v0.3.13` is pushed.

---

## 5. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL. In this environment the HTTPS push uses the `gh auth
git-credential` helper when the VS Code askpass helper is unavailable.

**1. Branch and baseline first.** Branch `release/0.3.13` from `main` at
`633c3b9`; tag the base `pre-0.3.13`; push branch and tag. If the tree is dirty,
commit it first as `baseline: 0.3.12`.

**2. One commit per workstream item.** Message:
`W1: model writes the second voice [suite: green]`. Split only if a change
genuinely spans two ideas. Never one big commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.13`. A step
that is not pushed is not done.

**4. Green at every checkpoint.** Intermediate commits may be red only when the
message names the expected failures and why. The last commit of each workstream
is green, run twice.

**5. `PROGRESS.md` in the same commit.** Three lines: last finished item, next
item, suite result and any open question. Keep `Branch`, `Plan`,
`Last updated`, `Tests` and `Next` accurate.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.
Do not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of the
shared branch. A wrong commit is fixed by a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after every
step run
`git bundle create ../abc-score-writer-<item>.bundle --all` and save it in the
shared outputs folder.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The binaries that belong are
`docs/templates/*.zip` and `dist/*.zip`/`.skill`.

**Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch from `main` at `633c3b9`, plan/progress | `pre-0.3.13` |
| C1 second voice | W1 `ins/1`, expander/checker tests, W1 three-model experiment | `v0.3.13-rc1` |
| C2 form and tempo | W2 fit table/options, model arrangement, apply validation, tests | `v0.3.13-rc2` |
| C3 rhythm and melody | W3 `melody/2` cells, explicit breaths, options card, tests | `v0.3.13-rc3` |
| C4 release | W4 docs, acceptance evidence, version, artifacts | `v0.3.13` |

**10. No question between steps.** Run W0 to W4 without asking between
workstreams or commits. Stop only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §2/§3, including a failed W1 or W4 acceptance
   check;
3. a push you cannot fix;
4. the release tag.

A question answerable from the plan or the code is answered there, written into
`PROGRESS.md`, and the work continues.

**Stop rule for a session.** If the context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

---

## 6. Execution order

1. W0: branch, baseline tag, archive progress, commit plan + progress, push.
2. W1: `ins/1` second-voice object, expander/checker and tests; run the
   one-cell three-model experiment; if D7 passes, push and tag `v0.3.13-rc1`;
   if not, stop with evidence.
3. W2: options fit table, model-written arrangement and apply validation;
   tests; push and tag `v0.3.13-rc2`.
4. W3: `melody/2` rhythm cells, explicit breaths, options card and tests;
   push and tag `v0.3.13-rc3`.
5. W4: docs, three-model acceptance evidence, version, changelog, decisions,
   context, build artifacts, run suite twice, read changed docs, push and tag
   `v0.3.13`.
