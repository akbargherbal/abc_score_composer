# Implementation Plan — 0.3.9: promises the score can keep

**Date:** 2026-12-13
**Status:** approved for implementation; the release tag is the owner's call.
**Base:** `release/0.3.9`, branched from `main` at `c47415a`, the 0.3.8 build.
The 0.3.8 release has no final `v0.3.8` tag yet; the baseline tag for this
release is `pre-0.3.9` on that commit.
**Source:** `abc-score-writer-0.3.9-maintainer-brief.md` (the maintainer brief
of 2026-12-13) and the code checks recorded in §1.
**One sentence:** stop the skill forcing an agent to write a number it cannot
reach, while keeping every measured promise visible and every broken promise a
gate.

---

## 0. In plain words

Three agents used the skill, wrote a real song, and then told us the same
thing: the rules pushed them to hit a number, not to write music.

Two examples:

- A style word had to name a numeric target. Many style words have no number
  that fits. So agents invented one, then decorated notes to reach it.
- The plan had to promise every section's average pitch. Nobody can predict
  that before writing the notes. So two agents wrote the plan after the song,
  which makes the promise worthless.

0.3.9 changes the promises, not the music gates:

- A declared target can be waived, with a reason. It is still measured and
  still printed. It stops blocking delivery.
- A style word can be `adapted` without a number, as long as the reason says
  what is delivered instead.
- A section's `mean_pitch` in the plan is optional. The peak, hook, cadences,
  form and order stay required.
- The optional helper tools read as optional, in one place.
- Two small fixes: `--check-fill` now counts rests, and the hard-gate page is
  linked before the writing step, not after it.

Nothing about notation, words, duration, paper structure or the five ear tests
gets looser. A waived target is written on the report card. An edited waiver is
still a hard failure.

---

## 1. What the code actually does

Checked on the baseline commit, not taken from the brief.

| Claim | Verdict | Evidence |
|---|---|---|
| A declared target cannot be waived | **True** | `scripts/paper.py` accepts only `kind: "test"`; `validate_and_inspect.py` makes every `*_ok: false` hard under `--strict` |
| `adapted` requires a target | **True** | `paper.py` raises `adapted needs a target`; `references/style_targets.md` lists two words with no target |
| A plan must state every section mean | **True** | `paper.py` `validate_plan` rejects a null mean when `vocal_bars > 0`; the inspector already skips a null mean |
| `--check-fill` ignores timed rests | **True** | `compile_abc.py` skips every token starting `r` when summing a bar; a bar `1:2 r:2` reports 2 beats, not 4 |
| Test waivers reach the real pipeline | **False** | `compile_abc.py` writes `targets` and `intake_targets` into `song.report.json` but **not** `waivers` or `intake_waivers`. `validate_and_inspect.py` reads those keys from the report, so in a real run it sees no waiver and compares nothing. The unit tests pass because they inject the keys by hand. This is a real defect and this release fixes it for both test and target waivers. |

That last row matters: a target waiver would be dead on arrival if we only
added it to `paper.py`. The fix is to carry the waiver lists through the
compile report, as the target lists already are.

---

## 2. What changes

| Piece | From (0.3.8) | To (0.3.9) |
|---|---|---|
| Brief waiver | only `kind: "test"` | `kind: "test"` or `kind: "target"` |
| Target failure under `--strict` | always hard | hard unless a valid target waiver names it |
| Target waiver output | none | `WAIVED <key>: <value> vs <target> — <reason>` on the card and in `craft.json` |
| Waiver tamper check | dormant in a real run | carried through `song.report.json`; an added, dropped or rewritten waiver fails `--strict` |
| Ledger `adapted` row | must name a target | target optional; a non-empty `why` always required |
| Ledger `kept` row | target and number required | unchanged |
| Plan `mean_pitch` | required for a section with sung bars | optional; null means "no promise", the ±2 check and ordering run only when a mean is stated |
| Plan scaffold message | "fill every mean_pitch…" | names the required fields; says the mean is optional |
| `--check-fill` bar sum | skips `r:<beats>` | counts rest duration; agrees with `--check` |
| `SKILL.md` folder list | includes optional `rhythm_menu.json` | separate required list and optional list, matching `package_out.py` |
| `SKILL.md` Step 5 | gates page first linked in Step 6 | short gate summary and link at the top of Step 5 |
| Version | 0.3.8 | 0.3.9 |

No script is removed or renamed. No notation, words, duration, paper or ear-test
threshold changes.

---

## 3. Decisions

**D1. A target waiver is `{"kind": "target", "name": <TARGETS key>, "why":
"..."}`.** It sits in the same `waivers` list as the test waiver, so there is
one waiver mechanism, one tamper rule and one place to look. The brief's
suggested shape is used unchanged.

**D2. A target waiver must name a declared target.** `check-brief` rejects a
waiver for a key that is not in `targets`, because there is no number to waive.
It also rejects an empty reason. A duplicate waiver for the same `(kind, name)`
is rejected.

**D3. A target waiver and a `kept` row cannot name the same target.** `kept`
means "the score keeps this promise"; a waiver says "the score will not meet
it". Allowing both would put two contradictory statements in one brief. The
fix is the new `adapted` form from W2: change the row to `adapted` with a
reason that says what is delivered instead. A target declared in `targets`
with no ledger row may be waived freely.

**D4. A waived target is measured, printed, and kept out of `hard_fail`.**
`metrics.targets.<key>_ok` keeps its measured value, `craft.json` keeps the
row (status `waived` where the inspector has a row), and the card prints the
value, the target and the reason. Only the strict gate ignores it. This is the
"relaxation stays visible" rule.

**D5. Waivers are carried through the compile report.** `compile_abc.py` adds
`waivers` and `intake_waivers` to `report.meta`, exactly as it already carries
`targets` and `intake_targets`. This is required for target waivers and repairs
the dormant test-waiver check. The waiver map is keyed by `(kind, name)` so a
test and a target can never collide.

**D6. `adapted` may have no target; the reason carries the meaning.** The brief
offered an optional `delivered_as` field. We do not add it: `why` already says
what is delivered instead, and one field with one job is easier to check. The
docs say the reason must name the substitute, not just "fit".

**D7. `mean_pitch` is optional; the commitment moves to the peak, hook,
cadence, form and order.** Those are the things an agent can state before
writing. Making the mean optional weakens the plan as a commitment device; it
does not remove it. A timestamp or hash proving the plan came first is out of
scope and goes to the backlog.

**D8. The plan check uses the arithmetic mean; the lift check uses section
medians.** The plan check is `validate_and_inspect.py _mean_pitch`: sum of
vocal-note MIDI values ÷ number of vocal notes in the section. The tessitura /
chorus-lift check is `craft_checks.py _section_mean`: the median of each
section, then a median across sections. The docs stop saying "unweighted" and
say this in plain words.

**D9. No advisory-by-default target mode.** All targets report but do not
block would change the product's "a promise is a promise" rule and needs an
owner decision. It is a 0.4.0 candidate, not a patch-release change.

**D10. The optional helpers stay optional.** `rhythm_menu.py`,
`scaffold_fill.py`, `novelty_check.py` and `corpus_use.py` are not removed,
renamed or gated. The folder list is changed to match `package_out.py`, which
is the only authority on what a package needs.

**D11. A1 is in scope; A2 is in scope; A3 is deferred.** A1 is a verified bug
with a small fix and a regression test. A2 is docs-only and reduces the same
blind-work problem. A3 (collect every brief error in one pass) changes error
handling across the validator and is better done with the next brief-format
change; it waits.

**D12. This release may not make an old brief or plan fail.** Every 0.3.8
brief, plan and fill validates with the same meaning. The new waiver kind and
the optional mean are additions. The only intentional behaviour change is that
a waiver written in a brief now actually reaches the inspector.

---

## 4. Workstreams

### W0 — baseline

- Branch `release/0.3.9` from `main` at the 0.3.8 build; tag the base
  `pre-0.3.9`; push branch and tag.
- Run the suite twice: record the result with `abc2midi` present and absent.
- Archive the 0.3.8 `PROGRESS.md` page to `docs/archive/PROGRESS_0.3.8.md`
  and write the 0.3.9 page.
- The plan commit (`plan: 0.3.9`) holds this plan and the new `PROGRESS.md`.
- Any other tracked dirty file: stop and inspect. Do not fold it in and do not
  discard it.

**Done when:** branch and tag are pushed; the suite result is recorded both
ways; `PROGRESS.md` names the plan and the next item.

### W1 — a declared target can be waived (WI-1)

`scripts/paper.py`, `scripts/abc_common.py`, `scripts/compile_abc.py`,
`scripts/validate_and_inspect.py`, `tests/test_target_waivers.py` (new),
`tests/test_brief_targets.py`, `tests/test_craft_report.py`,
`tests/test_package_out.py`.

- `paper.py` waiver validation:
  - `kind` is `test` (default) or `target`;
  - `target` name is a `TARGETS` key and is declared in `targets`;
  - `why` is non-empty;
  - no duplicate `(kind, name)`;
  - reject a target waiver when a `kept` ledger row names the same target,
    with a message that points at `adapted`.
- `abc_common.py`: key the waiver map by `(kind, name)`; keep the old
  test-waiver meaning. `waivers_edited` reports `kind`, `name`, `default` and
  `value`.
- `compile_abc.py`: add `waivers` and `intake_waivers` to `report.meta`.
- `validate_and_inspect.py`:
  - build the target waiver map from rows with `kind: target`;
  - when a declared target fails and is waived, record
    `WAIVED <key>: <value> vs <target> — <reason>`, keep the measured
    `*_ok: false`, and do not count it as a delta or a strict failure;
  - keep an unwaived target failure exactly as today;
  - write `targets_waived` into `metrics` and `craft.json`;
  - print the waived lines on the default card and the verbose card.
- The existing `craft_checks.py` waiver lookup already turns a matching row
  into status `waived`; that is what keeps `package_out.py` from refusing.
- Tests:
  - a melisma-below-target fixture fails `--strict` without a waiver and
    passes with a valid target waiver; the card prints the value, target and
    reason;
  - a waiver without a reason fails `check-brief`;
  - a waiver for an undeclared target fails `check-brief`;
  - a `kept` row plus a waiver for its target fails `check-brief`;
  - adding, dropping or rewriting a target waiver after intake makes
    `--strict` fail with the edited flag;
  - the compiled report carries both waiver lists;
  - `package_out.craft_reason` refuses a `fail` row and accepts a `waived`
    row;
  - an old brief with a `kind: test` waiver still validates and still lifts
    its test.
- Docs in this item: `references/gates.md` (remove "not waivable", describe
  the target waiver), `references/paper.md` (waiver schema), `SKILL.md`
  (brief paragraph and Step 7), `references/inputs.md` §6, and
  `agents/interpreter.md` (waiver rules).

**Done when:** all acceptance criteria in brief §4 WI-1 hold, and a waived
target is visible on the card and in `craft.json`.

### W2 — `adapted` without a number (WI-2)

`scripts/paper.py`, `tests/test_brief_targets.py`,
`references/style_targets.md`, `references/paper.md`, `SKILL.md`,
`agents/interpreter.md`.

- Remove the `adapted needs a target` error. Keep the non-empty `why` error.
- If an `adapted` row does name a target, it must still be a real target key;
  nothing else about the row changes.
- `kept`, `scheduled` and `dropped` rules are untouched.
- Audit consumers: `paper.py` render already tests `if target`; the intake and
  inspector never read `style_terms`; `style_targets.py` only answers for a
  real key. Record this in `PROGRESS.md`.
- Tests:
  - `adapted` + null target + a reason passes `check-brief --require-style`;
  - `adapted` + null target + an empty reason fails and names the row;
  - `kept` + null target still fails;
  - a brief mixing target-bearing and target-free `adapted` rows validates and
    renders;
  - intake builds a skeleton from that brief without error.
- Docs: say plainly what each status means; say that "adapted to something the
  score cannot measure" is allowed and the reason must name what is delivered.
- No optional `delivered_as` field (D6).

**Done when:** a target-free `adapted` row is valid with a reason, and no
downstream step crashes or invents a target.

### W3 — the plan mean is optional (WI-3)

`scripts/paper.py`, `scripts/validate_and_inspect.py` (docstring only if
needed), `tests/test_plan.py`, `references/inputs.md`, `references/paper.md`,
`SKILL.md`.

- `validate_plan`: a null `mean_pitch` is valid for any section. A present
  value must still be an integer MIDI note 0–127.
- The plan scaffold message stops demanding every mean; it names texture,
  voices, second_voice, cadence, end_degree, hook and climax as the required
  commitments and calls the mean optional.
- The inspector already skips a null mean; add a test that proves it.
- Docs:
  - `inputs.md` table: `mean_pitch` optional, "arithmetic mean of the vocal
    note MIDI values in the section; tolerance ±2 semitones";
  - `inputs.md` §8: the commitment is peak, hook, cadences, form and order;
    the mean is an optional extra;
  - `paper.md`: same definition, plus one sentence that the chorus-lift check
    uses section medians;
  - remove every "unweighted" claim.
- Tests:
  - a plan with null means on every section passes
    `paper.py check --require-plan`;
  - `validate_and_inspect.py --plan` on that plan reports no
    `mean_pitch:*` rows;
  - a stated mean still gets the ±2 check and the ordering check;
  - a plan missing texture, voices, second_voice, cadence, end_degree, hook or
    climax still fails.

**Done when:** all three acceptance criteria in brief §4 WI-3 hold and the two
statistics are named in the docs.

### W4 — optional means optional, and the gates page comes first (WI-4 + A2)

`SKILL.md`, `tests/test_optional_steps.py` (new).

- Add one short "required and optional" statement near the folder list:
  - required by `package_out.py`: `lyrics.txt`, `lyrics_working.txt`,
    `brief.json`, `brief.md`, `shape.json`, `shape.md`, `form_plan.json`,
    `lyrics_scan.json`, `intake.json`, `blueprint_skeleton.json`, `fill.json`,
    `song.abc`, `song.report.json`, `song.validation.abc`, `record.json`,
    `record.md`, `read_back.json`, `read_back.md`, `provenance.json`;
  - optional to the packager: `plan.json`, `craft.json`;
  - optional helpers: `rhythm_menu.json`, `scaffold_fill.py`,
    `novelty_check.py`, `corpus_use.py`; skipping needs no note.
- Match the folder list to `package_out.py` `SLOTS`. Do not guess.
- Keep `provenance.json` as a required slot whose value may be `[]`.
- Reword each optional helper in one sentence, in place:
  - `scaffold_fill.py` "Optional: writes a blank per-bar grid";
  - `rhythm_menu.py` "Optional: nothing in the loop requires the file";
  - `novelty_check.py` "optional source-match receipt, never a gate";
  - `corpus_use.py` "Optional when you reuse a phrase-bank shape".
- A2: at the start of Step 5, add a five-line gate summary and a link to
  `references/gates.md`:
  - phrasing: a full-bar vocal rest in every sung verse or chorus of 8+ bars;
  - tessitura: chorus +3 st, or the last section 2 st from the first;
  - variation: 0.28 distinct bar patterns, 3 cadence types, one returning
    cell;
  - counterpoint: a 3-pitch instrument phrase in every non-final sung section
    of 8+ bars;
  - climax: one peak 2 st above the next bar, or a prepared peak.
- Tests:
  - every required file in `package_out.SLOTS` appears in the SKILL required
    list;
  - `rhythm_menu.json` is not in the required list;
  - `references/gates.md` is linked inside Step 5;
  - the four helper names are present and the words "optional" and "never a
    gate" appear where expected.

**Done when:** a reader can tell, for each optional helper, that skipping it
costs nothing, and the hard-gate page is visible before the write step.

### W5 — `--check-fill` counts rests (A1)

`scripts/compile_abc.py`, `tests/test_check_fill_rests.py` (new).

- In `_validate_fill_against_skeleton`, a token starting `r:` adds its
  duration to the bar sum, just as the compiler does. `rest`, `|` and `/`
  comments stay skipped, because the compiler treats them as separators. A
  bare `r` is flagged `bad_duration`, because the compiler rejects it too: the
  dry run must not be quieter than the real one.
- Do not touch the syllable-group parser: it is a separate path and already
  correct.
- Tests:
  - bars ending `r:1`, `r:0.5`, and with a mid-bar rest sum correctly under
    `--check-fill`;
  - the same skeleton and fill report no `bar_sum` error under `--check`;
  - the shipped `assets/example_*` fill still passes `--check-fill` and
    `--check` with the same result as 0.3.8.

**Done when:** `--check-fill` and `--check` agree on a bar with a timed rest,
and the shipped example is unchanged.

### W6 — release

`VERSION`, `SKILL.md`, `CHANGELOG.md`, `docs/DECISIONS.md`,
`docs/archive/E2E_0.3.9.md`, `dist/`, `docs/templates/`, `PROGRESS.md`.

- `VERSION` and the `SKILL.md` frontmatter are already `0.3.9`: they moved at
  W1 so the shipped template and the live agents stay in step, and the
  template guard keeps running. W6 checks them, and builds the template again
  from the final docs.
- `CHANGELOG.md` entry in the 0.3.8 voice: why, what relaxed, what did not,
  the waiver fix, the migration note ("no action for existing briefs; new
  capabilities are optional").
- Add the decision rows from §9.
- Build all four artifacts with `scripts/build_release.py`; the `.skill` and
  claude bundles and the template workspace.
- Write `docs/archive/E2E_0.3.9.md`:
  - a brief with a target waiver, compiled, inspected and packaged;
  - the same score without the waiver, failing `--strict`;
  - a target-free `adapted` row through intake;
  - a plan with null means passing the paper and plan checks;
  - a `--check-fill` run with timed rests;
  - the artifact file lists and the version in `trace.jsonl`.
- Run the suite twice, both ways with `abc2midi`.
- Read every changed doc for rot, contradiction and confusion. Fix in the same
  commit.
- Update `PROGRESS.md`: last item, next item, suite result, the owner run.
- Do **not** create the final `v0.3.9` tag. AGENTS.md says the release tag is
  the owner's call; the plan names it and stops there.

**Done when:** artifacts build, the E2E log is true, the suite is green both
ways, and the only remaining step is the owner's live run and the tag.

---

## 5. Housekeeping: branch, checkpoints, pushes, resume

This release touches four scripts, tests and docs. The VM can drop. A step is
done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** `git switch -c release/0.3.9` from `main`
at `c47415a`; tag the base `pre-0.3.9`; push the branch and tag. The plan
commit (`plan: 0.3.9`) is the first commit and holds this plan, the new
`PROGRESS.md` page and the archived 0.3.8 page. If any other tracked file is
dirty, stop and inspect it. Do not fold it in and do not discard it.

**2. One commit per workstream item.** Message:
`W1: a declared target can be waived [suite: green]`. Never one big commit at
the end.

**3. Push after every commit.** `git push -u origin release/0.3.9`. A step that
is not pushed is not done.

**4. No new red at a checkpoint.** Intermediate commits may be red only when
the message names the expected failures and why. The last commit of each
workstream runs green, twice.

**5. `PROGRESS.md` in the same commit.** Three lines: last finished item, next
item, suite result and any open question. Keep `Branch`, `Plan`,
`Last updated`, `Tests` and `Next` accurate.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.
Do not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of the
shared branch. A wrong commit is fixed by a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after
every step run
`git bundle create /tmp/opencode/abc-score-writer-0.3.9-<item>.bundle --all`
and say where it is.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The exceptions that belong are
the release binaries in `dist/` and the templates in `docs/templates/`.

**Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0: branch, `pre-0.3.9`, suite both ways | `pre-0.3.9` |
| C1 target waiver | W1 | `v0.3.9-rc1` |
| C2 adapted without a target | W2 | `v0.3.9-rc2` |
| C3 optional plan mean | W3 | `v0.3.9-rc3` |
| C4 optional steps and gates link | W4 | `v0.3.9-rc4` |
| C5 check-fill rests | W5 | `v0.3.9-rc5` |
| C6 release | W6 build, E2E, artifacts | `v0.3.9` after the owner run |

**10. No signature between steps.** The plan is approved once §3 is approved.
Run W0 to W6 without asking between workstreams or commits. Stop only for:

1. a decision this plan leaves open that the code cannot settle;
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
| 0 | W0: base, branch, `pre-0.3.9`, suite both ways | W0 exit criteria |
| 1 | W1: target waiver and the report fix | waived target passes, unwaived fails |
| 2 | W2: `adapted` without a target | target-free row validates |
| 3 | W3: optional plan mean | null-mean plan passes both checks |
| 4 | W4: optional wording and the gates link | a reader knows what is optional |
| 5 | W5: `--check-fill` rests | the two checks agree |
| 6 | W6: release | artifacts, E2E, docs, version |

W1 and W2 both touch `paper.py`; run them in order. W3 is independent of W2
and can run after W1. W4 and W5 are independent of each other. W6 waits for
all of them.

---

## 7. Out of scope

- **An advisory-by-default target mode.** Changes the product rule; 0.4.0
  candidate (D9).
- **A `delivered_as` field.** `why` already names the substitute (D6).
- **A plan timestamp or hash proving order.** AC's suggestion; a separate
  design, 0.4.0 backlog.
- **Collecting every `check-brief` error in one pass (A3).** Changes error
  handling across the validator; defer to the next brief change.
- **New composition tools: a linter, a variation diagnostic, an Arabic
  corpus.** Backlog.
- **Any change to notation, words, duration, paper structure or the five ear
  tests.**
- **Removing or renaming a script.**
- **The final release tag.** The owner's call.

**Backlog to record in the report, not to do now:** duration arithmetic versus
the native stop bar; `song_budget.py` versus `form-plan` bar counts;
`measure-readback return`; `--require-plan` coupling to the read-back; the
answer-bar intake option; a variation diagnostic; plan-first enforcement;
`hook.bars` / `prepared_by` semantics; an Arabic worked example; the
single-report items listed in brief §6.

---

## 8. Definition of done

1. A brief can waive a declared target with a reason; `check-brief` validates
   it and rejects a missing reason, an undeclared key and a `kept` contradiction.
2. A waived target is measured, printed with its reason and value, and does not
   fail `--strict` or block `package_out.py`; an unwaived failure still does.
3. A waiver added, dropped or changed after intake fails `--strict` in a real
   compiled run, for both test and target waivers.
4. `adapted` without a target and with a reason is valid; without a reason it
   fails and names the row; `kept` still needs a number.
5. A plan with null `mean_pitch` on every section passes
   `paper.py check --require-plan`; a stated mean still gets the ±2 and order
   checks; every other required field still fails when missing.
6. The docs name the plan statistic (arithmetic mean) and the lift statistic
   (medians), and no page says "unweighted" or "adapted needs a target" or
   "not waivable".
7. `SKILL.md` separates required files from optional helpers and agrees with
   `package_out.py`; `references/gates.md` is linked at the start of Step 5.
8. `--check-fill` counts timed rests and agrees with `--check` on the shipped
   example.
9. Every 0.3.8 brief, plan and fill still validates with the same meaning.
10. `VERSION` and `SKILL.md` are 0.3.9; the changelog entry, decision rows,
    E2E log and all four artifacts exist; the suite is green twice, with and
    without `abc2midi`; the final tag waits for the owner.

---

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release. They land as `accepted` in the
release commit, because the code ships with them; the last row lands as
`deferred: 0.4.0 candidate`.

| Date | Decision | Why | Status |
|---|---|---|---|
| 2026-12-13 | **A declared target can be waived with `kind: "target"` and a reason**; it stays measured and printed | A number the music cannot reach pushes an agent to decorate; the promise must be able to fail honestly instead | proposed |
| 2026-12-13 | **A target waiver must name a declared target, and cannot coexist with a `kept` row for it** | A waiver for an undeclared number is fiction; `kept` plus waived is a contradiction | proposed |
| 2026-12-13 | **Waivers are carried in `song.report.json`** | The inspector already reads them there; the compiler was not writing them, so the tamper check was dormant | proposed |
| 2026-12-13 | **An `adapted` style term may have no numeric target**; the `why` names what is delivered | The style table already lists words with no measurable target; forcing a number invents one | proposed |
| 2026-12-13 | **`plan.json` `mean_pitch` is optional**; the peak, hook, cadence, form and order remain the commitment | An agent cannot predict a section mean before writing; a plan written after the fill is not a commitment | proposed |
| 2026-12-13 | **The plan check uses the arithmetic mean; the chorus-lift check uses section medians** | Two checks, two statistics; "unweighted" did not say which | proposed |
| 2026-12-13 | **Optional helpers stay optional and unremoved**; `SKILL.md` lists required files from `package_out.py` | All three reports skipped them with no harm; the folder list read like a requirement | proposed |
| 2026-12-13 | **`--check-fill` counts timed rests** | It skipped `r:<beats>` while `--check` counted them, so the two dry runs disagreed | proposed |
| 2026-12-13 | **No advisory-by-default target mode in 0.3.9** | It changes the "a promise is a promise" rule; needs an owner decision and a minor release | proposed |
