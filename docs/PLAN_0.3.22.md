# Implementation Plan — 0.3.22: lean default loop, frozen music quality

**Date:** 2026-12-21
**Status:** implemented on `release/0.3.22` from `main` at `1586c12`
(`docs: map installed skill files to workflow stages`). Baseline tag
`pre-0.3.22`. Release build and verification complete; merged to `main` and tagged `v0.3.22`.
**Source:** the owner froze musical quality at the current 0.3.21 plateau and
asked to remove every step that burns tokens or time without changing the bottom
line. The four-run feedback experiment and a three-part fact check (scripts,
delivered artifacts, quality impact) confirmed the cuts below.
**One sentence:** remove the post-score ceremony and duplicate passes, fold the
two useful audit checks into validation, and make the whole skill tell one
shorter, consistent story without changing a musical decision.

---

## 0. In plain words

0.3.21 produces the same kind of score it did before. This release does not try
to make the music better or worse. It removes work that happens around the
score.

The four runs showed:

- The Judge page, the required `revision.md`, the craft answer record and the
  standalone mirror pass are written after the music and never change it.
- `package_out.py` already runs the lyric check and brief check, so the extra
  manual runs are repeats.
- `write_ins.py --dry-run` previews placement but changes nothing; the real run
  already validates.
- `audit_score.py` mostly repeats checks in compile/validate. Two of its HARD
  rows are unique: maqam membership and ending on the tonic. Those move into
  validation before the standalone audit step is retired.
- `arrange.py options` writes a large advisory table; no script reads it after
  it is written.
- `arrange.py apply` reruns the budget and overwrites `budget.json`; the
  composer card also tells a composer to rerun scan and budget even when the
  interpreter already did.
- `sketch_melody.py` reprints cards that `craft_cards.py show` already prints.
- `out.zip` carries local history copies under `16_work/history/` even though
  they are not part of the score or delivery contract.
- The fixed per-line bar boxes are the one thing all four runs named as a
  quality limiter. That is music behavior. It stays frozen.

After 0.3.22 the default loop is shorter: save/scan/budget/brief, choose the
form, write and validate the melody and second voice, compile and inspect, then
package. Cards stay as short writing advice but need no answer record. One
authoring command validates and prints the phrase/mirror report. No Judge, no
revision file, no separate audit run, no dry-run ceremony.

No music choice, gate threshold, target, melodic schema, bar-box rule,
second-voice rule or required package slot changes.

---

## 1. What the pack contains after this release

Final runtime skill files: **52** plus **3** agent cards.

| Group | Before | After | Change |
|---|---:|---:|---|
| `SKILL.md` | 1 | 1 | rewritten loop |
| `assets/*` | 14 | 14 | same files; `benchmark_profile.json` is read by validation |
| `references/*` | 12 | 11 | delete `references/judge.md` |
| `scripts/*` | 27 | 26 | delete `scripts/audit_score.py` |
| Skill total | 54 | 52 | |
| Agents | 4 | 3 | delete `agents/judge.md`; keep `song`, `interpreter`, `composer` |
| `.skill` entries | 58 | 55 | |

`mirror.py` stays because `author_fill.py` imports it. `craft_cards.py` stays
because the cards remain writing advice; only `init` and the answer record go.
`arrange.py`, `song_budget.py`, `sketch_melody.py`, `write_ins.py` and the
other runtime tools stay.

---

## 2. Decisions

**D1. Freeze music behavior.** No change to `arrangement.json` rules, bar-box
floors, melody/2 or ins/2 shapes, compiler output, rhythm/pitch choices,
second-voice rules, craft thresholds, style targets or required package slots.
The fixed line boxes stay as they are. This release removes steps around the
music and moves one existing report into the existing validation pass.

**D2. Remove the Judge role completely.** Delete `agents/judge.md` and
`references/judge.md`. Remove the Judge step from `SKILL.md`, `agents/song.md`
and `song_state.py` (command, status fields, `RUN.md` lines). Remove Judge
mentions from live docs, tests and build/install allowlists. Keep the packager's
ignore for a stray legacy top-level `judge.md` only so an old song folder does
not get a review page packed into `out.zip`; no new run writes one.

**D3. Retire the standalone audit step; keep its unique checks.** Move the
maqam-membership and final-tonic HARD rows from `audit_score.py` into
`validate_and_inspect.py`, using the same thresholds from
`assets/benchmark_profile.json`. Print them in the validation card and compact
`report.json`. Move any remaining audit review questions not already present
into `report.json`'s `review_questions`. Keep them report-only, as audit was:
they do not change `ok`, `--strict` or packaging. Delete `audit_score.py` and
retarget its tests to `validate_and_inspect.py`, keeping the same measured
examples and counts.

**D4. Remove post-score and answer-record ceremony.**
- `author_fill.py --check` remains the place where the `[phrase review]` and
  `[mirror]` blocks come from. Remove the mandatory standalone `mirror.py` call
  from the default loop. Keep `mirror.py` as the shared module and optional CLI;
  its wording no longer asks for `revision.md`.
- Remove the required `16_work/revision.md` step. Do not create or require it.
- Keep the craft cards as short pre-writing advice. Remove `craft_cards.py
  init`, remove the mandatory `16_work/craft_decisions.json` record and its
  wording from `SKILL.md`, agents and references, and remove the package check
  for that file. `craft_cards.py` keeps only `list` and `show`.
- Stop `sketch_melody.py` from reprinting the same cards. `SKILL.md` calls
  `craft_cards.py show` once for the cards a stage needs; `sketch_melody.py`
  prints only melody data (degrees, boxes, weights, breaths, cell shape and
  return reminder).

**D5. One authoring pass, one budget path, fewer repeats.**
- `author_fill.py` with `--out` validates first, writes only on success and
  prints the same `[phrase review]` and `[mirror]` blocks as `--check`. The
  default loop runs it once; `--check` stays as an optional draft preview.
  Batch independent per-line count/cell/bar errors into one report so one retry
  can fix all named lines.
- Keep the interpreter's `song_budget.py` run before the brief. `arrange.py
  apply` owns the final budget update for the arranged form: it reuses/recomputes
  the budget silently through shared code instead of printing a second room
  table. Remove the composer card's duplicate scan/budget step.
- `arrange.py apply` remains the only writer of form plan, intake and skeleton.
  `SKILL.md` and the composer card use the same tempo ownership: the interpreter
  sets the starting tempo from the budget; `apply` may adjust inside the owner's
  range and records the assumption.
- Remove required `write_ins.py --dry-run` from the default loop; keep the flag
  as an optional placement preview.
- Keep `check_lyrics.py` and `paper.py check-brief` as real gates. Packaging
  runs them; do not tell the composer to run them again just before packaging.
  The song agent still checks the brief after the interpreter.

**D6. Compact the advisory outputs.**
- `arrange.py options` keeps one fit table, not extra comparison runs. Default
  output and file become compact: shared sections/floors once, one row per
  option with bars, tempo fit, answers and trade prices. Keep the old complete
  dump behind `--full` for debugging. Document `--meter` so the table can run
  before a finished brief when needed. Nothing downstream reads the file.
- `SKILL.md` asks for the one air-policy/form the song needs, not all policies.

**D7. Keep the delivery archive clean.** `package_out.py` stops packing
`16_work/history/` into `out.zip` by default (local copies stay in the folder
for recovery). Add `--include-history` if a debug archive needs them. No
required slot changes; trace hashing continues to match the zip.

**D8. One current story across docs and pack.** Delete or rewrite every live
mention of the Judge, `references/judge.md`, `agents/judge.md`,
`craft_decisions.json`, `16_work/revision.md`, standalone audit, mandatory
`write_ins --dry-run`, duplicate `sketch_melody` cards, four agents and the
54-file pack. Update `docs/WORKFLOW.md` counts to 52 skill files + 3 agent
cards and its file map to match the pack. Move `docs/PLAN_0.3.21.md` to
`docs/archive/`; keep this plan as the live design record. Update decision-log
rows that are superseded; do not leave two contradictory policies.

**D9. Release 0.3.22.** `VERSION`, `SKILL.md` metadata and
`assets/craft_thresholds.json` become `0.3.22`. Rebuild the four release
artifacts and the template from the final tree. `dist/` keeps only the 0.2.23
pair and the three 0.3.22 artifacts; `docs/templates/` keeps only
`abc-song-template-0.3.22.zip`. Full suite green twice without `abc2midi`,
fast-forward merge to `main`, tag `v0.3.22`.

---

## 3. Workstreams

Each workstream is one commit, pushed, with `PROGRESS.md` in the same commit.
Code, its docs and its tests change together so each checkpoint is green.
The full suite runs at the final checkpoint without `abc2midi` (twice).

### W0 — baseline and plan

**Files:** `docs/PLAN_0.3.22.md`, `PROGRESS.md`.

**Change:** branch `release/0.3.22` from `main` at `1586c12`; tag and push
baseline `pre-0.3.22`; write this plan and progress.

**Tests:** inherited 0.3.21 baseline; no code change.

**Done when:** branch, plan and baseline tag are pushed. **Checkpoint:** C0
`pre-0.3.22`.

### W1 — remove Judge and post-score ceremony

**Files:** `SKILL.md`, `agents/song.md`, `agents/composer.md`,
`agents/judge.md` (delete), `references/judge.md` (delete),
`scripts/song_state.py`, `scripts/mirror.py`, `scripts/package_out.py`,
`references/package.md`, `references/gates.md`, `references/inputs.md`,
`references/vocal_craft.md`, `docs/ROLES.md`, `docs/CONTEXT.md`,
`docs/WORKFLOW.md`, `README.md`, `install.sh`, `tests/test_agents.py`,
`tests/test_install.py`, `tests/test_install_agents.py`,
`tests/test_judge_contract.py` (delete), `tests/test_judge_mode.py` (delete),
`tests/test_run_contract.py`, `tests/test_roles_contract.py`,
`tests/test_skill_md_contract.py`, `tests/test_package_out.py`,
`tests/test_mirror.py`, `tests/test_verify_integrity.py`, `tests/support/`,
`tests/check_agents.py`, `PROGRESS.md`.

**Change:** execute D2 and the Judge/mirror/revision parts of D4. Remove Judge
from state, packaging comments/allowlist, agents and tests. Remove the
mandatory standalone mirror and revision steps; keep the mirror warning inside
`author_fill.py --check` and update its text. Keep the legacy top-level
`judge.md` packaging ignore. Update docs sections touched now; W5 does the full
document sweep.

**Tests:** targeted agent, install, run-contract, package, mirror and skill
contract tests.

**Done when:** no Judge agent/reference/command/status field remains; no
revision file requirement; current tests green. **Checkpoint:** C1
`v0.3.22-rc1`.

### W2 — fold audit into validation and retire the audit tool

**Files:** `scripts/validate_and_inspect.py`, `scripts/audit_score.py`
(delete), `assets/benchmark_profile.json` (description only if needed),
`references/arrangement.md`, `references/metrics.md`, `references/gates.md`,
`references/package.md`, `docs/WORKFLOW.md`, `docs/CONTEXT.md`, `README.md`,
`install.sh`, `tests/test_audit_truth.py`, `tests/test_clock_consistency.py`,
`tests/test_arrangement.py`, `tests/test_examples.py`,
`tests/test_example_craft.py`, `tests/test_bar_counts.py`,
`tests/test_feel_review.py`, `tests/test_honest_metrics.py`,
`tests/test_e2e_acceptance.py`, `tests/test_skill_md_contract.py`,
`tests/test_reading_load.py`, `tests/test_live_docs.py`, `PROGRESS.md`.

**Change:** execute D3. `validate_and_inspect.py` loads the same hard
thresholds, adds maqam-membership and ending-on-tonic rows, keeps duration,
prints them in the default card and compact `report.json`, and carries any
remaining audit review questions. Delete `audit_score.py` from the repo and
installed pack. Update tests to call validation and assert the same values.
Update the file map and asset description.

**Tests:** targeted validation, clock, arrangement, examples, metrics and
acceptance tests; confirm no `audit_score.py` import or reference remains.

**Done when:** the two unique checks are visible in validation output/report;
`audit_score.py` is absent; tests green. **Checkpoint:** C2 `v0.3.22-rc2`.

### W3 — collapse duplicate gates, budget, options and cards

**Files:** `SKILL.md`, `agents/composer.md`, `agents/interpreter.md`,
`scripts/arrange.py`, `scripts/song_budget.py`, `scripts/sketch_melody.py`,
`scripts/craft_cards.py`, `scripts/author_fill.py`, `scripts/write_ins.py`,
`scripts/package_out.py`, `references/arrangement.md`, `references/inputs.md`,
`references/package.md`, `references/gates.md`, `docs/WORKFLOW.md`,
`docs/ROLES.md`, `docs/CONTEXT.md`, `README.md`, `install.sh`,
`tests/test_arrangement.py`, `tests/test_answer_bars.py`,
`tests/test_song_budget.py`, `tests/test_author_fill.py`,
`tests/test_melody_check.py`, `tests/test_melody_rhythm.py`,
`tests/test_rhythm_vocab.py`, `tests/test_craft_cards.py`,
`tests/test_craft_record.py` (retarget/delete record parts),
`tests/test_second_voice.py`, `tests/test_package_out.py`,
`tests/test_e2e_acceptance.py`, `tests/test_workflow_short.py`,
`tests/test_skill_md_contract.py`, `tests/test_reading_load.py`,
`PROGRESS.md`.

**Change:** execute D4, D5, D6 and D7.
- Remove `craft_cards.py init` and the `craft_decisions.json` requirement and
  package validation. Keep `show`/`list` and the cards.
- Remove card printing from `sketch_melody.py`; keep compact melody data.
- `author_fill.py` prints `[phrase review]` and `[mirror]` on the real write
  and batches independent line errors; `--check` remains optional.
- `write_ins.py --dry-run` becomes optional, not a default step.
- `arrange.py options` writes compact `arrangement_options.json` by default
  (new compact schema or same schema if all fields remain useful; tests name
  the chosen shape) and keeps the complete dump behind `--full`. Remove extra
  policy runs from `SKILL.md`.
- `arrange.py apply` shares budget code instead of printing a second table;
  remove composer's duplicate scan/budget step; document `--meter` and tempo
  ownership once.
- `package_out.py` excludes `16_work/history/` unless `--include-history`.
- Remove manual pre-package duplicate gates from SKILL/composer; keep the
  song-agent brief gate and package gates.

**Tests:** targeted arrangement, budget, author-fill, craft cards, second voice,
package, workflow and skill contract tests.

**Done when:** default commands are single-purpose; no required craft answer
record, dry-run or duplicate gate remains; options/sketch are compact; history
is out of the zip; tests green. **Checkpoint:** C3 `v0.3.22-rc3`.

### W4 — one unified story: docs, references and rot sweep

**Files:** `SKILL.md`, `agents/*.md`, `references/*.md`, `docs/WORKFLOW.md`,
`docs/CONTEXT.md`, `docs/ROLES.md`, `docs/DECISIONS.md`, `README.md`,
`docs/PLAN_0.3.21.md` (move to `docs/archive/PLAN_0.3.21.md`),
`tests/test_live_docs.py`, `tests/test_roles_contract.py`,
`tests/test_skill_md_contract.py`, `tests/test_reading_load.py`,
`tests/test_workflow_short.py`, `tests/test_inputs_page.py`,
`tests/test_style_truth.py`, `tests/test_metrics_doc.py`,
`tests/test_install.py`, `tests/test_dist_truth.py`, `PROGRESS.md`.

**Change:** execute D8. Rewrite the default loop and every live page to the
3-role, 6-stage flow: brief, arrange, melody, second voice/fill, compile and
validate, package. Remove every stale reference to Judge, audit_score,
revision, craft decisions, mandatory dry runs, duplicate mirrors, four agents
and 54 files. Update `docs/WORKFLOW.md` stage numbers, helper table and file
map for 52 skill files + 3 agents. Update the song folder lists (no Judge page;
history stays local; optional records no longer described). Update decision
rows: mark prior Judge/craft-record/revision/audit rows superseded and add the
0.3.22 decisions. Archive PLAN_0.3.21 and point live docs at PLAN_0.3.22.
Read every changed doc for rot, contradiction and confusion before commit.

**Tests:** all doc/pointer/contract/install/dist-truth tests; grep live pages
for removed names (`judge`, `audit_score`, `craft_decisions`, `revision.md`,
`write_ins.py --dry-run` as a required step, `four agents`, `54` where it
counts files).

**Done when:** live docs tell one current story; no dead pointer or retired
claim; pack/file map counts match the tree. **Checkpoint:** C4 `v0.3.22-rc4`.

### W5 — release 0.3.22

**Files:** `VERSION`, `SKILL.md` (version), `assets/craft_thresholds.json`,
`CHANGELOG.md`, `docs/PLAN_0.3.22.md` (status/checkpoints),
`dist/abc-score-writer-0.3.22.{skill,zip}`,
`dist/abc-score-writer-0.3.22-claude.skill`,
`docs/templates/abc-song-template-0.3.22.zip`, old 0.3.21 dist/template
files (delete), `PROGRESS.md`.

**Change:** execute D9. Bump version files; add the 0.3.22 changelog entry;
build all four artifacts and the template from the final tree; verify `dist/`
holds only the 0.2.23 pair and 0.3.22 three, and `docs/templates/` only the
0.3.22 template; run the full suite twice without `abc2midi`; merge
`release/0.3.22` fast-forward into `main` and push; tag and push `v0.3.22`.
Do not claim green twice unless it actually ran twice.

**Tests:** full suite twice without `abc2midi`; artifact truth, dist truth,
template workspace, release version tests.

**Done when:** version, docs and artifacts agree; full suite recorded; merge
and tag pushed. **Checkpoint:** C5 `v0.3.22`.

---

## 4. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `git ls-remote origin` (or `gh auth status`) must
pass. Never print the token, write it into a file, a commit message,
`PROGRESS.md` or a remote URL.

**1. Branch and baseline first.** Branch `release/0.3.22` from `main` at
`1586c12`; tag the base `pre-0.3.22`; push branch and tag.

**2. One commit per workstream item.** Message:
`W1: remove judge and post-score ceremony [suite: targeted green]`. Never one
big commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.22`. Wrap
network commands in a timeout shorter than the tool timeout, for example
`GIT_TERMINAL_PROMPT=0 timeout 90s git push origin release/0.3.22`. A step that
is not pushed is not done.

**4. Green at every checkpoint.** Run targeted tests for the workstream before
its commit. Run the full suite at the final checkpoint (twice when time allows)
and record the exact result. If an intermediate full-suite run is not possible,
say so in `PROGRESS.md`; do not claim it.

**5. `PROGRESS.md` in the same commit.** Keep `Branch`, `Plan`, `Base`,
`Last updated`, `Tests`, `Last` and `Next` accurate. Name the last item, next
item, suite result and any open question.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.
Do not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of the
shared branch. Fix a wrong commit with a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after
every step run
`git bundle create ../abc-score-writer-<item>.bundle --all`. Do not start a
push or fetch in the background.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `judge.md`, `16_work/history`, `__pycache__`, `local_workspace/`,
audio, or test-created `budget.json`/dist drift. Restore tracked binaries if a
test rewrites timestamps. The release binaries that belong are the five files
in `dist/` (0.2.23 pair + 0.3.22 three) and one template in
`docs/templates/`.

**10. Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch + plan/progress | `pre-0.3.22` |
| C1 judge/ceremony | W1 | `v0.3.22-rc1` |
| C2 validation | W2 | `v0.3.22-rc2` |
| C3 lean tools | W3 | `v0.3.22-rc3` |
| C4 docs | W4 | `v0.3.22-rc4` |
| C5 release | W5 | `v0.3.22` |

**11. No question between steps.** The plan is approved once this document is
approved. Run W0 to W5 without asking between workstreams or commits. Stop
only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §2;
3. a push you cannot fix;
4. the release tag.

A question answerable from the plan or the code is answered there, written into
`PROGRESS.md`, and the work continues.

**Stop rule for a session.** If context is nearly used, finish the current
commit, run the targeted/full suite, push, and write the next item into
`PROGRESS.md`. Never stop with a half-edited file and no commit.

---

## 5. Execution order

W0 baseline → W1 Judge and post-score ceremony → W2 audit folded into
validation → W3 duplicate/start-tool cleanup → W4 docs rewritten for one current
story → W5 release build, full suite twice, merge to `main`, tag `v0.3.22`.

W1 and W2 are independent except both touch docs and tests; W3 depends on W1/W2
decisions but can follow either order; W4 documents all of them; W5 builds and
releases.

---

## 6. Out of scope

- Any change to music behavior, form/bar boxes, pitch/rhythm rules, second-voice
  rules, craft thresholds, style targets, waivers or numeric verdicts.
- Adding a new hard gate, taste gate, score or target. The two folded audit rows
  stay report-only at the same thresholds.
- Changing melody/fill/ins/brief schemas or required package slots.
- Rebuilding corpus data, changing `abc2midi`, or adding audio.
- Full-review paper behavior beyond removing Judge/audit/craft-record wording
  that is no longer current.
- LLM end-to-end runs in CI; the owner runs sessions.

---

## 7. Definition of done

- [x] `agents/judge.md`, `references/judge.md` and `scripts/audit_score.py` are
      gone; no live doc, test, installer, build script or artifact names the
      Judge or standalone audit as a step.
- [x] `song_state.py` has no Judge command/status/RUN lines; `judge.md` is
      never inside a zip; an old top-level `judge.md` is still ignored safely.
- [x] `validate_and_inspect.py` reports the same maqam-membership and
      ending-on-tonic HARD values as old audit, plus duration; compact
      `report.json` carries them and any moved review questions; thresholds and
      report-only policy are unchanged.
- [x] Default loop has no required `mirror.py`, `revision.md`,
      `craft_decisions.json`, `craft_cards.py init`, `sketch_melody` cards,
      `write_ins.py --dry-run`, separate audit run, extra budget table or manual
      pre-package `check_lyrics`/`check-brief` repeat.
- [x] `craft_cards.py show` remains the single card printer;
      `sketch_melody.py` is compact melody data; cards remain advisory and no
      answer record is required or checked.
- [x] `author_fill.py` real write validates first, prints `[phrase review]` and
      `[mirror]`, and batches independent line errors; `--check` remains
      optional. `write_ins.py --dry-run` remains an optional preview.
- [x] `arrange.py options` is compact by default and keeps `--full` for the old
      dump; `SKILL.md` asks for one form/air policy; `arrange.py apply` updates
      budget without a second printed table and no composer card reruns
      scan/budget unnecessarily.
- [x] `package_out.py` omits `16_work/history/` by default and can include it
      with an explicit flag; required slots and trace/hash verification are
      unchanged.
- [x] Live docs are unified for 3 roles, 52 skill files and 3 agents; 0.3.21
      plan is archived; changed docs pass the rot / contradiction / confusion
      read and no dead pointer remains.
- [x] Music behavior tests/goldens are unchanged; no musical decision changed.
- [x] `VERSION`, `SKILL.md` metadata and `assets/craft_thresholds.json` are
      `0.3.22`; CHANGELOG has 0.3.22; `dist/` has only the 0.2.23 pair plus the
      three 0.3.22 artifacts; template is 0.3.22; artifact truth passes.
- [x] Full suite green twice without `abc2midi`; `PROGRESS.md` names the last
      item and next; every commit pushed; merge to `main` fast-forward and tag
      `v0.3.22` pushed.

---

## 8. Decision rows

Add these to `docs/DECISIONS.md` at release and mark superseded old rows.
`accepted` marks the owner's freeze; `proposed` marks a design choice this plan
makes.

| Date | Decision | Status |
|---|---|---|
| 2026-12-21 | **Freeze music quality at the 0.3.21 plateau; remove ceremony only**; no change to form/bar boxes, melody/ins rules, thresholds, targets or package slots | accepted |
| 2026-12-21 | **Remove the Judge role completely**; no Judge agent, reference, state command or page in the default run | accepted |
| 2026-12-21 | **Fold audit's unique HARD rows into validation/report** and retire `audit_score.py`; same thresholds, stay report-only | proposed |
| 2026-12-21 | **Remove post-score records:** standalone mirror, `revision.md`, craft answer record and `craft_cards.py init`; cards stay advisory via one `show` and `sketch_melody` stops reprinting them | accepted |
| 2026-12-21 | **One authoring pass:** `author_fill.py` real write validates, prints phrase/mirror review and batches line errors; `--check` and `write_ins --dry-run` are optional | proposed |
| 2026-12-21 | **One budget owner and compact advisory outputs:** interpreter initial budget, `arrange.py apply` updates it without a second table; options compact with `--full`; one form/air policy per song | proposed |
| 2026-12-21 | **Deliver clean packages:** stop packing `16_work/history/` by default; no new required slot; legacy top-level `judge.md` stays ignored | proposed |
| 2026-12-21 | **0.3.22 release:** version/files/artifacts updated; pack has 52 skill files + 3 agents; full suite green twice; merge `main`, tag `v0.3.22` | proposed |
