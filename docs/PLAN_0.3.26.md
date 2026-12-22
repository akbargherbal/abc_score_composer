# Implementation Plan — 0.3.26: quieter stages, one arrange route, one clock

**Date:** 2026-12-22
**Status:** planned on `release/0.3.26` from `main` at `96c5f7d`.
Baseline tag `pre-0.3.26`; release tag `v0.3.26`.
**Source:** `/content/v0325_feedback.zip` (executive summary, two agent reports,
questions) and the owner review of 2026-12-22.
**One sentence:** make the 0.3.25 runtime quieter and remove the small wording
and counting conflicts that made two agents waste tokens and rebuild.

---

## 0. In plain words

Two agents ran 0.3.25 on two different songs and models. They found the same
snags. The fixes are small and do not change how the song is composed.

This release:

- stops two tools from printing whole tables by default;
- stops the authoring step being run twice for the same report;
- gives one route for writing the arrangement file, with a valid example;
- makes arrangement and compile count the same last silent bar;
- puts the brief check into the main loop instead of hiding it at packaging;
- fixes the small wording gaps the two agents reported.

No music rule, gate, threshold, target, schema, bar box, second-voice rule or
package slot changes. The voice-range note, removing craft cards and adding a
draft-rhythm tool are not in this release.

---

## 1. Decisions

**D1. Tables go behind `--verbose`; summaries stay on screen.** `intake_lyrics.py
--scan` prints the scan summary and only the flagged lines by default; the full
per-line PROSODY table prints with `--verbose` and is always in
`lyrics_scan.json`. `song_budget.py` prints the summary, warnings, recommended
tempo and the TRADE card by default; the full room table prints with
`--verbose` and is always in `budget.json`. Both scripts use the shared
4,000-character cap (`bounded_cli`), which 0.3.25 missed. The phrase review and
mirror lines in `author_fill.py` stay on screen by default. The real write
already prints them; `--check` is a no-write preview for debugging, not a second
step before the real write.

**D2. One route writes `arrangement.json`.** `arrange.py sections --form FORM
--design DESIGN` is the route in `SKILL.md`, the arrange card and
`references/arrangement.md`. It writes a complete file, puts `trade` at the top
level and takes section ids from the scan (`chorus_2` for a second chorus). The
agent may edit tempo or a trade reason. The card shows a complete example with a
top-level `trade`. Hand-writing the file stays legal but is not taught.

**D3. The brief check is in the loop.** `paper.py check-brief <song-dir>
--require-parameters --require-duration --require-style` runs right after
`brief.json` is written, before `arrange.py options`. The brief card marks it
required. Packaging still reruns it as a backstop.

**D4. Arrange and compile share one clock.** A shared helper in
`lyric_duration.py` converts bars/beats and tempo to `musical_seconds`,
`stop_seconds` and `file_seconds`. Compile uses it with its real stop-bar rule
(a final silent bar gets no extra stop bar). Arrange has no notes yet, so it
uses the safe case of one extra stop bar: the fit table's `fits` and the
`apply` ceiling check use `file_seconds`, and both script prints show musical
and file seconds. `seconds` stays the musical length in existing JSON rows;
`file_seconds` is added. A 180-bar 4/4 plan at 144 BPM under a 300 s ceiling is
rejected at arrange time, not after a full rebuild at compile.

**D5. Clarify the small wording gaps.** Without changing a rule:
- "never reopen a step" applies to report-only rows after compile and
  validation pass; revising `melody.json` after the pre-compile phrase/mirror
  report is allowed.
- When the owner gives only a ceiling, the composer chooses meter, tempo and
  range and records each in `assumed`/`assumptions`.
- Pitches are quoted JSON strings; the pitch error says so and shows `"1"`.
- The owner's words are copied as a file verbatim, never retyped or
  reconstructed, including `input.txt`.
- Validate writes compact `report.json` beside compile's `song.report.json`;
  both stay.
- The package card reports `out.zip`; `song_state.py done` belongs to the
  `song` agent or to a run started with `song_state.py start`.

**D6. Release 0.3.26.** Version files, changelog, docs, four artifacts and the
template become 0.3.26. Remove the 0.3.25 artifacts and template. Archive
`docs/PLAN_0.3.25.md`. Full suite green twice without `abc2midi`. Merge to
`main` as a fast-forward and tag `v0.3.26`. The final release commit contains
the final `PROGRESS.md` and the source archive, so the baseline source-archive
drift is fixed and no post-tag progress-only commit is made.

---

## 2. Workstreams

### W0 — baseline and plan

**Files:** `docs/PLAN_0.3.26.md`, `PROGRESS.md`.

**Change:** branch `release/0.3.26` from `main` at `96c5f7d`; tag and push
`pre-0.3.26`; write this plan and progress. Record the baseline suite:
817 passed, 7 skipped, 1 failed (`test_dist_truth`: the 0.3.25 source archive
was built before the final progress-only commit). W4 repairs that drift.

**Done when:** branch, plan and baseline tag are pushed. **Checkpoint:** C0
`pre-0.3.26`.

### W1 — quiet default output

**Files:** `scripts/intake_lyrics.py`, `scripts/song_budget.py`,
`scripts/step_card.py`, `SKILL.md`, `agents/composer.md`,
`references/arrangement.md`, `references/inputs.md`, `tests/test_output_budget.py`,
`tests/test_song_budget.py`, `tests/test_trade_card.py`, `PROGRESS.md`.

**Change:** execute D1. Add `--verbose` to `intake_lyrics.py` and
`song_budget.py`; route both through `bounded_cli`. Default scan prints the
summary counts, the meter guess and one row for each flagged line, then names
`lyrics_scan.json` for full detail. Default budget prints today's summary,
warnings, recommended/TRADE lines and names `budget.json`; the room table prints
only with `--verbose`. Update SKILL, card and reference wording: the real
`author_fill.py` write prints the review; `--check` is only an optional no-write
preview. Keep `[phrase review]` and `[mirror]` on screen by default.

**Tests:** output-budget tests include `intake_lyrics.py --scan` and
`song_budget.py` and check `--verbose` restores the table; budget/trade tests
that asserted the full table default now pass `--verbose` or assert the summary.

**Done when:** both commands stay under 4,000 chars by default, show flagged
lines, and print full tables with `--verbose`; targeted tests green.
**Checkpoint:** C1 `v0.3.26-rc1`.

### W2 — one arrange route and the wording gaps

**Files:** `scripts/step_card.py`, `SKILL.md`, `agents/composer.md`,
`agents/interpreter.md`, `scripts/author_fill.py`,
`references/arrangement.md`, `references/inputs.md`,
`tests/test_step_card.py`, `tests/test_agents.py`, `tests/test_live_docs.py`,
`tests/test_author_fill.py`, `PROGRESS.md`.

**Change:** execute D2, D3 and D5. In the arrange card and SKILL step 3, run
`arrange.py options` then `arrange.py sections --form FORM --design DESIGN`;
show a complete example with a top-level `trade`; say section ids come from the
scan (`chorus_2`). Put `paper.py check-brief ...` in SKILL step 2 and the
composer loop; mark it required in the brief card. Reword the reopen scope,
owner-missing numbers rule, pitch string error/example, verbatim `input.txt`
copy, `report.json` vs `song.report.json`, and package-card next line. Keep
every card within 3,500 chars.

**Tests:** card size and required terms include `sections`, top-level `trade`
and required `check-brief`; live-doc tests match; a fresh pipeline runs
`check-brief` in sequence; pitch error names a quoted JSON string.

**Done when:** SKILL, card, composer and reference tell one arrange route and
one loop; wording gaps are closed; targeted tests green.
**Checkpoint:** C2 `v0.3.26-rc2`.

### W3 — one duration clock

**Files:** `scripts/lyric_duration.py`, `scripts/arrange.py`,
`scripts/compile_abc.py`, `scripts/step_card.py`, `SKILL.md`,
`references/arrangement.md`, `tests/test_lyric_duration.py`,
`tests/test_arrangement.py`, `tests/test_answer_bars.py`,
`tests/test_breath_option.py`, `tests/test_clock_consistency.py`,
`tests/test_e2e_acceptance.py`, `PROGRESS.md`.

**Change:** execute D4. Add one shared clock helper in `lyric_duration.py` used
by `compile_abc.py` and `arrange.py`. Compile keeps `predicted_seconds` as the
musical length and `file_seconds` with its real stop bar. Arrange adds
`file_seconds` to each tempo row, bases `fits`/`slowest_fit_bpm` on it, checks
`apply` against it, and prints both musical and file time. Update any fixture
expectation whose slowest fitting tempo moves by one BPM. Add a boundary test:
180 bars of 4/4 at 144 BPM under a 300 s ceiling does not fit (musical 300 s,
file 301.7 s), and the chosen boundary tempo compiles under the ceiling.

**Tests:** shared-helper unit test, boundary arrange/compile test, plus updated
arrangement, answer-bar, breath-option and acceptance tests.

**Done when:** arrange and compile report the same file duration for the same
bar count and meter; the 300/302 rebuild case is caught before authoring;
targeted tests green. **Checkpoint:** C3 `v0.3.26-rc3`.

### W4 — release 0.3.26

**Files:** `VERSION`, `SKILL.md`, `assets/craft_thresholds.json`,
`CHANGELOG.md`, `README.md`, `docs/CONTEXT.md`, `docs/DECISIONS.md`,
`docs/WORKFLOW.md`, `docs/PLAN_0.3.25.md` (move to `docs/archive/`),
`references/package.md`, `tests/test_live_docs.py`, release artifacts and
template, `PROGRESS.md`.

**Change:** execute D6. Bump version and docs, add changelog and decision row,
update live file counts only if changed (none expected: 54 skill files plus
three agent cards, 14 assets, 12 references, 27 scripts), archive the 0.3.25
plan, remove the 0.3.25 `dist/` artifacts and template, rebuild the four
artifacts and template, run the full suite twice without `abc2midi`, commit the
final `PROGRESS.md` together with the artifacts, fast-forward merge `main`, tag
and push `v0.3.26`.

**Done when:** version, docs, artifacts and template agree; full suite green
twice with no dist drift; every commit pushed; `main` and tag pushed.
**Checkpoint:** C4 `v0.3.26`.

---

## 3. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token or write it into a file, commit message, `PROGRESS.md` or
remote URL.

**1. Branch and baseline first.** `git switch -c release/0.3.26` from `main` at
`96c5f7d`; tag the base `pre-0.3.26`; push branch and tag.

**2. One commit per workstream item.** Message:
`W1: quiet stage output [suite: targeted green]`.
Split only if a change genuinely spans two ideas.

**3. Push after every commit.** `GIT_TERMINAL_PROMPT=0 timeout 90s git push -u
origin release/0.3.26`. A step that is not pushed is not done. Never start a
push or fetch in the background.

**4. Green at every checkpoint.** Run targeted tests before each commit and the
full suite twice without `abc2midi` at the final checkpoint.

**5. `PROGRESS.md` in the same commit.** Keep `Branch`, `Plan`, `Base`,
`Last updated`, `Tests`, `Last` and `Next` accurate. For the release commit,
record the suite result in `PROGRESS.md` before building the source archive and
commit both together; do not create a post-build progress-only commit.

**6. Resume protocol.** New session: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase.

**8. If a push fails.** Say so at once, keep committing locally, and run
`git bundle create ../abc-score-writer-<item>.bundle --all` after each step. Do
not start a push in the background.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
files, `16_work/history`, `__pycache__`, `local_workspace/`, audio or
test-created `budget.json`/dist drift. Release binaries are the five files in
`dist/` and one template in `docs/templates/`.

**Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch + plan/progress | `pre-0.3.26` |
| C1 quiet output | W1 | `v0.3.26-rc1` |
| C2 arrange route and wording | W2 | `v0.3.26-rc2` |
| C3 one clock | W3 | `v0.3.26-rc3` |
| C4 release | W4 | `v0.3.26` |

**10. No question between steps.** Stop only for an open decision, a conflict
with the plan, a push you cannot fix, or the release tag.

**Stop rule for a session.** If context is nearly used, finish the commit, run
the suite, push, and write the next item into `PROGRESS.md`.

---

## 4. Out of scope

- Any music behavior, gate, threshold, target, schema, bar-box, second-voice or
  package-slot change.
- The voice-type pitch range note (wait for a report-only design and listening
  test).
- Removing craft cards or adding a draft-rhythm tool (experiments only).
- Re-retiring references or changing the agent step caps.
- Live LLM acceptance runs; the two feedback reports were self-reports and the
  next test is a fresh old-versus-new comparison after release.

---

## 5. Definition of done

- [ ] `intake_lyrics.py --scan` and `song_budget.py` print summaries and
      flagged lines by default, full tables only with `--verbose`, and stay
      under 4,000 chars.
- [ ] `author_fill.py` keeps phrase/mirror lines on the real write; docs say
      `--check` is only a no-write preview.
- [ ] One arrange route (`arrange.py sections`) is stated in SKILL, card and
      reference; the card shows a top-level `trade`; section ids come from the
      scan.
- [ ] `check-brief` is in the default loop and marked required.
- [ ] Arrange and compile use one shared clock including the stop bar; the
      180-bar 144 BPM 300 s case is caught at arrange.
- [ ] Small wording gaps (reopen scope, missing owner numbers, quoted pitch
      strings, verbatim copy, report names, package next line) are closed.
- [ ] Version, docs, four artifacts and template are 0.3.26; old 0.3.25
      artifacts/template are gone; full suite green twice without `abc2midi`.
- [ ] Merge to `main` fast-forward; `v0.3.26` tag pushed; every commit pushed.
