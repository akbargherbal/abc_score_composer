# Implementation Plan — 0.3.25: lean unattended runtime

**Date:** 2026-12-22
**Status:** planned on `release/0.3.25` from `main` at `e234264`.
Baseline tag `pre-0.3.25`; release tag `v0.3.25`.
**Source:** the Ajam and Hijaz session post-mortems under
`local_workspace/post_mortem/`.
**One sentence:** cut wasted tokens and turns in the unattended run without
adding a human step, a new agent role, model-written summaries or a musical
gate.

---

## 0. In plain words

The two post-mortems found the same leaks in the song runs:

- big reference files and full command dumps stayed in the context for the
  whole run;
- the composer read script source to rediscover thresholds and schemas;
- one small lookup could burn minutes of hidden thinking;
- failed writes and validation loops repeated without a fixed stop.

The owner gives the lyrics and style once and walks away. The run must finish
or fail by itself with `status.json` and `RUN.md`; the owner never approves,
summarizes, chooses an agent or switches a session.

This release makes the running surface small and bounded. No new agent role is
added. No model-written summary is introduced. No music rule, gate, threshold,
target, melodic schema, bar-box rule, second-voice rule or package slot changes.

---

## 1. Decisions

**D1. Runtime contracts come from tiny step cards, not reference pages or
source code.** A new installed script `scripts/step_card.py` prints one short
card per stage (`brief`, `arrange`, `melody`, `second_voice`, `validate`,
`package`), at most 3,500 characters each. Each card names the exact JSON keys,
accepted values, one small example, common error codes and the next command.
Runtime agents read `SKILL.md`, the song folder and `step_card.py` only; they do
not read `references/` or `scripts/` for fields or thresholds. Reference pages
stay the maintainer source of truth. Cards are tested against the validators so
they cannot silently rot.

**D2. Tool output is bounded by default.** Model-facing stdout is capped at
4,000 characters per command. Full detail stays in the named report/file on
disk; a clipped print ends with `[truncated; full: <path>]`. Full JSON dumps
stay opt-in with `--verbose` or `--json`; the default loop never needs them.
One shared helper in `abc_common.py` applies the cap.

**D3. Errors name the edit; repair is limited.** Mechanical failures print one
compact block: file, JSON path or cell/line, expected, actual and the rerun
command. A failing validator writes no output file and reports at most five
errors. The composer fixes the data file named by the error, never a generated
script. The same error may be retried at most twice; then the composer returns
the failure to `song`, which retries the composer once and marks the run
`failed` with one line. No question is asked.

**D4. Hard pass means stop.** When compile, validation and `song_state.py
verify` pass, the composer packages and stops. Report-only rows never reopen a
step. `validate_and_inspect.py` prints one explicit next line: package, or the
named mechanical fix.

**D5. Agent steps are capped tighter.** `interpreter` stays at 20, `song` drops
from 200 to 60, `composer` drops from 300 to 120. The card also states the
repair cap from D3. No new role or orchestration step is added.

**D6. Live model acceptance uses the NVIDIA provider only.** The deterministic
suite cannot prove the model stops reading big files or spends fewer tokens.
Before the release tag, run the `song` agent end to end on the same two
lyric- and style-level inputs from the two post-mortem evidence files (Ajam and
Hijaz), with no human messages during the run. Every live call — both song runs
and any analysis or audit helper — uses the `nvidia` provider, never
`huggingface` and never the OpenCode free tier. Primary run model:
`nvidia/nvidia/nemotron-3-ultra-550b-a55b`; optional cheap audit/label model
from the same provider:
`nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b` or
`nvidia/nvidia/nemotron-3.5-lightning-30b-a3b`. Pass the model explicitly with
`opencode run --model <provider/model>`. Acceptance is automatic: both runs end
`state: done`, `song_state.py verify` passes, `out.zip` contains the expected
score, and the recorded session shows the targeted reductions from the
post-mortem baselines: no turn above 25% of reasoning or 200 s streaming, peak
prompt below 90,000 tokens, cache-read share below 85%, and at most 45
composer turns and 12 minutes wall time per run. The live run is a release
acceptance step, not part of the default offline suite. If a run misses, fix
the runtime and rerun before tagging; do not relax the numbers silently.

**D7. Release 0.3.25.** Version files, changelog, docs, four artifacts and
template become 0.3.25; full suite green twice without `abc2midi`; live
acceptance from D6 recorded; fast-forward merge to `main`; tag and push
`v0.3.25`.

---

## 2. Workstreams

### W0 — baseline and plan

**Files:** `docs/PLAN_0.3.25.md`, `PROGRESS.md`.

**Change:** branch `release/0.3.25` from `main` at `e234264`; tag and push
`pre-0.3.25`; write this plan and progress.

**Done when:** branch, plan and baseline tag are pushed. **Checkpoint:** C0
`pre-0.3.25`.

### W1 — step cards and runtime read boundary

**Files:** `scripts/step_card.py` (new), `SKILL.md`, `agents/composer.md`,
`agents/interpreter.md`, `install.sh` (allowlist), `docs/WORKFLOW.md`,
`tests/test_step_card.py`, `tests/test_install.py`, `tests/test_live_docs.py`,
`PROGRESS.md`.

**Change:** execute D1. Add the six cards from shared validator constants where
practical; add tests for card size, required keys, accepted values and one
example parse. Point `SKILL.md`, `agents/composer.md` and
`agents/interpreter.md` at the cards and remove instructions to read
`references/*.md` during a normal run. Keep references installed and valid for
maintainers and full review. Add the new script to the installer allowlist and
the installed file map; update the file count wherever it is stated.

**Tests:** targeted card, install and live-docs tests.

**Done when:** all six cards print within 3,500 chars and match the validators;
runtime cards name no reference read; targeted tests green. **Checkpoint:** C1
`v0.3.25-rc1`.

### W2 — bounded tool output

**Files:** `scripts/abc_common.py`, `scripts/arrange.py`,
`scripts/sketch_melody.py`, `scripts/author_fill.py`, `scripts/write_ins.py`,
`scripts/compile_abc.py`, `scripts/validate_and_inspect.py`,
`scripts/package_out.py`, `scripts/song_state.py`, `SKILL.md`,
`agents/composer.md`, `references/package.md`, `tests/test_output_budget.py`,
`tests/test_agents.py`, `PROGRESS.md`.

**Change:** execute D2. Add the shared cap helper and route model-facing stdout
through it. Keep full measurement output in `report.json`, `arrangement_options
.json`, history files or the named report path; clip only stdout. Keep `--json`
and `--verbose` full for explicit opt-in. Add fixture tests that every default
stage command stays inside 4,000 characters and names the full file when
clipped.

**Tests:** targeted output-budget and script tests; existing CLI tests updated
only where they asserted full stdout.

**Done when:** all default loop commands tested stay within the cap; targeted
tests green. **Checkpoint:** C2 `v0.3.25-rc2`.

### W3 — structured errors, bounded repair and hard stop

**Files:** `scripts/author_fill.py`, `scripts/write_ins.py`,
`scripts/compile_abc.py`, `scripts/validate_and_inspect.py`,
`scripts/package_out.py`, `scripts/song_state.py`, `SKILL.md`,
`agents/composer.md`, `agents/song.md`, `references/gates.md`,
`tests/test_error_payloads.py`, `tests/test_agents.py`,
`tests/test_unattended_contract.py`, `PROGRESS.md`.

**Change:** execute D3 and D4. Make the main mechanical failures print the named
edit block and emit no partial output. Cap one validation print at five errors.
Add the explicit next line (`next: package` or `next: fix <file> ...`). State
the two-repair stop rule in the composer card and the one composer retry in the
song card. Change agent `steps` to D5 values. Keep all existing gates and
report-only policy unchanged; no report row blocks delivery.

**Tests:** targeted error-payload, agent and unattended-contract tests; confirm
a failed validation leaves no new output file and a passing one says package.

**Done when:** error payloads, caps, stop line and steps match D3–D5;
targeted tests green. **Checkpoint:** C3 `v0.3.25-rc3`.

### W4 — live model acceptance

**Files:** `docs/archive/E2E_0.3.25.md` (new evidence record),
`tests/e2e_unattended.py` (only if a metric helper is needed),
`PROGRESS.md`.

**Change:** execute D6, using the `nvidia` provider for every live call. Build
the new artifact/template first in a scratch install, extract the Ajam and
Hijaz inputs from `local_workspace/post_mortem/*/evidence/*.json`, run the
`song` agent with `opencode run --agent song --auto --model
nvidia/nvidia/nemotron-3-ultra-550b-a55b` (or another named NVIDIA provider
model per D6) and no human message during the run, capture each session export
and audit it against the post-mortem baseline. Record the exact model ids and
numbers and any failure/fix loop in `docs/archive/E2E_0.3.25.md`.

**Tests:** both live runs use the `nvidia` provider only, end `done`, verify
clean, and meet every D6 bound; record model ids, session ids, turns, wall
time, peak prompt, cache-read share and top reasoning turn. No hand edits to
the score or package.

**Done when:** both live runs meet D6 and the table is recorded. **Checkpoint:**
C4 `v0.3.25-live`.

### W5 — release 0.3.25

**Files:** `VERSION`, `SKILL.md` (version), `assets/craft_thresholds.json`,
`CHANGELOG.md`, `docs/PLAN_0.3.25.md`, `docs/PLAN_0.3.24.md` (move to
`docs/archive/`), `README.md`, `docs/CONTEXT.md`, `docs/DECISIONS.md`,
`docs/ROLES.md`, `docs/WORKFLOW.md`, `references/package.md`,
`tests/test_live_docs.py`, release artifacts and template, `PROGRESS.md`.

**Change:** execute D7. Bump versions, add changelog, add decision row, update
live docs and file counts, archive the 0.3.24 plan, rebuild the four artifacts
and template, run the full suite twice without `abc2midi`, merge `main`, tag
and push `v0.3.25`.

**Done when:** version, docs, artifacts and live evidence agree; full suite
recorded twice; merge and tag pushed. **Checkpoint:** C5 `v0.3.25`.

---

## 3. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token or write it into a file, commit message, `PROGRESS.md` or
remote URL.

**1. Branch and baseline first.** `git switch -c release/0.3.25` from `main` at
`e234264`; tag the base `pre-0.3.25`; push branch and tag.

**2. One commit per workstream item.** Message:
`W1: add step cards and restrict runtime reads [suite: targeted green]`.
Split only if a change genuinely spans two ideas.

**3. Push after every commit.** `git push -u origin release/0.3.25`. Wrap
network commands in a timeout shorter than the tool timeout.

**4. Green at every checkpoint.** Run targeted tests before each commit and the
full suite twice without `abc2midi` at the final checkpoint.

**5. `PROGRESS.md` in the same commit.** Keep `Branch`, `Plan`, `Base`,
`Last updated`, `Tests`, `Last` and `Next` accurate.

**6. Resume protocol.** New session: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase.

**8. If a push fails.** Say so at once, keep committing locally, and run
`git bundle create ../abc-score-writer-<item>.bundle --all` after each step. Do
not start a push or fetch in the background.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
files, `16_work/history`, `__pycache__`, `local_workspace/`, audio or
test-created `budget.json`/dist drift. Restore tracked binaries if a test
rewrites timestamps. Release binaries are the five files in `dist/` and one
template in `docs/templates/`.

**10. Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch + plan/progress | `pre-0.3.25` |
| C1 step cards | W1 | `v0.3.25-rc1` |
| C2 bounded output | W2 | `v0.3.25-rc2` |
| C3 errors and stop | W3 | `v0.3.25-rc3` |
| C4 live acceptance | W4 | `v0.3.25-live` |
| C5 release | W5 | `v0.3.25` |

**11. No question between steps.** Stop only for an open decision, a plan
conflict, a push you cannot fix, or the release tag.

**Stop rule for a session.** If context is nearly used, finish the commit, run
the suite, push, and write the next item into `PROGRESS.md`.

---

## 4. Out of scope

- Any music behavior, gate, threshold, target, schema or package-slot change.
- New agent roles, new handoffs, manual review pauses or model-written
  summaries.
- Splitting the composer into extra sessions or phases.
- Changing the host OpenCode server, cost model or compaction settings; live
  acceptance stays on the `nvidia` provider already configured by the owner.
- Any `huggingface` provider call or OpenCode free-tier fallback in a live
  test.
- Rebuilding corpus data, changing `abc2midi` or adding audio.
- Adding a live LLM test to the default offline suite (the two D6 runs are
  release acceptance only).
- Editing the analyzed session files or the post-mortem reports.

---

## 5. Definition of done

- [ ] `scripts/step_card.py` prints six cards, each at most 3,500 chars, and
      runtime instructions no longer require reading `references/` or script
      source.
- [ ] Default model-facing command output is capped at 4,000 chars with the
      full file named when clipped.
- [ ] Mechanical failures name file/path/expected/actual/next command; failed
      validators write no output file; validation prints at most five errors and
      an explicit next line.
- [ ] Composer repair cap, song retry and agent step caps are stated and
      tested; no report row blocks delivery.
- [ ] No new agent role, no manual step and no model-written summary is added.
- [ ] Both live Ajam and Hijaz runs end done with no human message, verify
      clean and meet all D6 bounds; the table is recorded.
- [ ] Version, docs, four artifacts and template are 0.3.25; old 0.3.24
      artifacts/template are gone; full suite green twice without `abc2midi`.
- [ ] Merge to `main` fast-forward; `v0.3.25` tag pushed; every commit pushed.
