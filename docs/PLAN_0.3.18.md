# Implementation Plan — 0.3.18: audit truth and release hygiene

**Date:** 2026-12-20
**Status:** plan only; no code, skill, gate, test, version or release change has
been made from this plan yet.
**Base:** `origin/release/0.3.17` at `f1c17a9` (the 0.3.17 release build; if
tag `v0.3.17` is created first, use that same commit). Branch
`release/0.3.18` from that baseline; baseline tag `pre-0.3.18`.
**Release tag:** `v0.3.18`.
**One sentence:** make `audit_score.py` count what the compiler counts, fix
the broken CLI examples and stale policy data, make the OpenCode frontmatter
pass the skill validator, and close the small packaging leaks the 0.3.17
review found; no new musical gate, target or schema change.

The facts here come from the 0.3.17 critique and the verification run against
the v0.3.17 tree and all four release artifacts. The reviewed critique zip was
an installed-skill snapshot (60 allowlist files), not an official release
asset. Findings that came only from missing source files in that snapshot are
not defects of the release and are listed in §1.2 rather than turned into work.

---

## 0. In plain words

The 0.3.17 release works on its main path. The review found one real counting
bug, two broken documentation references, one stale policy file, one
frontmatter rule that the OpenCode bundle fails, and two small packaging
problems. It also found several things that were not bugs: the release already
has the right claude.ai upload, the source archive already has README,
CHANGELOG, tests and the dev scripts, and `benchmark_profile.json` is used by
the audit.

This release fixes the real items only:

- The audit counts chord symbols as sung notes and counts the final stop bar
  as a full-bar rest. On the bundled example it says 145 vocal notes instead of
  115, `in-str 0.0%` instead of a real instrumental share, and 1 full-bar rest
  instead of 6. Fix that first.
- Fix the `craft_cards.py init` command everywhere it appears without
  `--song-dir`, including the composer agent prompt.
- Remove stale policy text and old version strings from shipped data files,
  and mark the corpus regeneration tools as source-checkout-only.
- Move `version` under `metadata` in the OpenCode `SKILL.md` so the skill
  validator accepts the source skill and the OpenCode bundle too.
- Skip nested `.zip` files in `package_out.py` and remove the VM-specific
  `abc2midi` path.
- Rebuild and verify the four 0.3.18 artifacts from the final tree.

No taste gate, no numeric target, no new schema, no change to the reporting
policy and no change to the composer's musical freedom.

---

## 1. Facts and defect register

### 1.1 Confirmed defects in 0.3.17

| ID | Defect | Evidence | Fix in |
|---|---|---|---|
| F01 | `audit_score.py` parses chord symbols as vocal notes | `assets/example_song.abc`: compile 115 notes, audit 145 (30 phantom notes from 30 chord symbols); craft example 116 vs 148; `in-str 0.0%` on both | W1 |
| F02 | Audit and compact report disagree on rests and ratios | Bundled example report: 6 full-bar rests, all answered, ratio `1.0`; audit: 1 rest, 0 answered, ratio `0.0`. With chords stripped, audit still says 7 rests / `.857` because it feeds the final stop bar to `call_response` | W1 |
| F03 | Unknown `--maqam` silently uses the Kurd pitch set | `SETS.get(maqam, SETS["kurd"])` | W1 |
| F04 | `craft_cards.py init <song-dir>` fails with exit 2 | Appears in `SKILL.md:70`, `README.md:70`, `README.md:181`, `agents/composer.md:73`; required form is `--song-dir <dir>` | W2 |
| F05 | Stale policy and version text in shipped data/code | `assets/craft_thresholds.json` version `0.2.22`; glossary says tests are "hard by default" and waivable; `scripts/style_targets.py:6` says `0.3.16` | W3 |
| F06 | Runtime reference points at two files absent from the runtime bundle | `references/corpus.md:42,57` name `scripts/measure_targets.py` and `assets/corpus_profile.dedup.candidate.json`, both source-only | W3 |
| F07 | Repo and OpenCode frontmatter fail `quick_validate.py` | `version` is a top-level key; validator allows it only under `metadata`; official `-claude.skill` already passes | W4 |
| F08 | Unrelated `.zip` files in the song folder are swept into `out.zip` | Reproduced: `out2.zip` and `out_saved.zip` became `16_work/out2.zip` and `16_work/out_saved.zip` | W5 |
| F09 | Development VM path is hardcoded in `find_abc2midi` | `scripts/validate_and_inspect.py:63` lists `/tmp/opencode/abcmidi/root/usr/bin/abc2midi` | W5 |
| F10 | Bundled example triggers calibration warnings with no note | `song_budget.py` on `example_prompt.txt`: 125 letters outside 400–800, 46 s natural vs 120–145 s reference, 0.56 beats/syllable tight | W2 |
| F11 | The 0.3.17 source archive carries an older `PROGRESS.md` than the tree | Found during verification; rebuild order left the archive one edit behind | W6 |

### 1.2 What the verification confirmed is not a defect

Do not change these:

- `assets/benchmark_profile.json` is loaded by `scripts/audit_score.py:69-70`
  and used by tests. It is not dead weight.
- `build_rhythm_vocab.py` is named by `scripts/rhythm_menu.py:108` and covered
  by `tests/test_rhythm_vocab.py`; `scaffold_fill.py` is named in
  `references/blueprint_schema.md:125` and required by `tests/test_install.py`.
  Both stay.
- `abc_common.parse_abc` is the shared parser used by the validator; the
  audit's private regex parser is the defect, not a missing library.
- The official artifacts already do the right job:
  `dist/abc-score-writer-0.3.17-claude.skill` has root folder
  `abc-score-writer/`, moves `version` under `metadata`, and passes
  `quick_validate.py`; `dist/abc-score-writer-0.3.17.zip` has README,
  CHANGELOG, tests, `measure_targets.py` and the candidate profile. Runtime
  bundles intentionally omit tests/docs.
- `assets/craft_thresholds.json`'s stale glossary is not read by code; the
  `thresholds` block is the live part. The stale prose is still a maintenance
  and trust problem, so W3 cleans it without changing any threshold value.
- The 0.3.17 policy stands: reports are not gates, craft cards/style rows/
  behavior observations never block `--strict` or packaging.

### 1.3 Evidence limits

The review did not run a real `abc2midi` binary; it exercised the missing
binary path and the repo has a fake-binary test for the present-error path. It
did not run the full-review paper pipeline end to end; the suite has fixtures
for it. This release changes no musical behavior, so no new three-model run is
required. The suite is run twice without `abc2midi`, and the bundled examples
are recompiled and validated.

---

## 2. What changes at a glance

1. **One parser for audit and validator.** `audit_score.py` uses the same
   parsed note/rest events as the compiler/validator, so chord annotations
   never become vocal notes, and trims the final native stop bar before
   `call_response`. Unknown maqam names fail with one named error.
2. **Docs tell the truth about the CLI.** Every `craft_cards.py init` example
   uses `--song-dir`, including the composer prompt. A doc smoke test catches
   any future drift. A short note explains the bundled example's calibration
   warnings.
3. **Stale policy data is cleaned.** `craft_thresholds.json` drops the
   superseded glossary policy and carries the release version;
   `style_targets.py` loses the old release-specific wording.
4. **Runtime references stay inside the runtime bundle.** `corpus.md` labels
   the regeneration command and candidate profile as source-checkout-only,
   matching the install allowlist. `arrangement.md`/`metrics.md` point to
   `benchmark_profile.json` as the audit's hard-row profile.
5. **Frontmatter is validator-clean everywhere.** `SKILL.md` puts `version`
   under `metadata`; all version readers and tests read
   `metadata.version`; the description drops internal jargon and keeps the
   trigger boundary.
6. **Packaging is closed.** `package_out.py` skips nested `.zip` files;
   `find_abc2midi` has no VM-specific path; the release build is made from the
   final tree and its source archive is checked against the tree.
7. **Release tags and verification stay disciplined.** `0.3.18` artifacts
   built, suite green twice without `abc2midi`, examples recompiled and
   validated, no new gate or target.

---

## 3. Decisions

**D1. Audit reuses shared parsed events and stays report-only.** Remove the
private `NOTE`/`parse()` note scanner in `audit_score.py`; adapt
`abc_common.parse_abc` output (or the compiler's report/structured events) into
the audit stats. Chords belong to the harmony notation and never become vocal
notes. Trim the final native stop bar with the same rule the validator uses
before building `call_response` bars. Keep `call_response` from
`score_metrics`, and keep the audit report-only: `package_out.py` does not read
it and no HARD row changes its gate status. Unknown `--maqam` exits 2 with the
valid list; no silent fallback to `kurd`.

**D2. Command examples are checked by a test.** Fix `craft_cards.py init
--song-dir <song-dir>` in `SKILL.md`, `README.md` (both places) and
`agents/composer.md`. Add a smoke test that invokes each documented
`craft_cards.py init` form through argparse or checks its flags and that scans
live docs/agents for the positional form. The CLI keeps `show` positional for
card IDs; only `init` requires `--song-dir`.

**D3. Policy lives in the gate docs, not copied into data JSON.**
`assets/craft_thresholds.json` keeps its numeric `thresholds`; remove the
stale `glossary` block (its `status`/`why` contradicts `references/gates.md`),
bump its `version` to the package version, and make the version test check it.
`scripts/style_targets.py` removes the `0.3.16` sentence and points to the
policy in `references/gates.md`/`references/style_targets.md`. No threshold
value changes and no waiver behavior is introduced.

**D4. Runtime references name only runtime files.** Do not add
`measure_targets.py` or the dedup candidate to the runtime allowlist; they are
maintainer/source tools. Rewrite `references/corpus.md` to say the command and
candidate live in the source checkout/source archive only, not in the installed
skill. Extend `tests/test_skill_links.py` so every script named in
`SKILL.md`, `agents/*.md` and `references/*.md` resolves in the installed
runtime bundle, with an explicit source-checkout-only exception for
`measure_targets.py`.

**D5. Frontmatter is valid for the shared skill format.** In `SKILL.md`, write:

```yaml
metadata:
  version: "0.3.18"
```

and keep `name` and `description` at top level. Update every reader and test
that currently expects top-level `version`: `scripts/package_out.py`,
`scripts/validate_and_inspect.py`, `scripts/build_claude_skill.py`,
`tests/test_install.py`, `tests/test_release_versions.py`,
`tests/test_skill_md_contract.py` and `tests/test_claude_skill.py`.
`build_claude_skill.py` must preserve `metadata.version` in the upload and not
duplicate it. Rewrite the description to keep “two-voice Arabic song from
lyrics”, the `.abc`/score/package deliverable and the “Not for SheetSage2 or
audio” boundary; remove “full review adds paper” from the trigger sentence.
The claude upload still truncates to its first sentence at 200 characters or
fewer.

**D6. Package only the files the package owns.** `package_out.py` excludes
`*.zip` work files from `16_work` (any case), while still excluding its own
output path. Document the rule in `references/package.md` and test stale
archives in the song folder, output inside the folder, and output outside the
folder. Remove the `/tmp/opencode/abcmidi/...` candidate from
`find_abc2midi`; keep explicit `--abc2midi`, `ABC2MIDI`, `PATH`,
`~/.local/bin`, `/usr/bin` and `/usr/local/bin`. Keep deprecated
`--require-craft`/`--allow-craft` as no-ops in 0.3.x; their removal waits for
0.4.0.

**D7. Release builds are made from the final tree.** Bump `VERSION` and
metadata to `0.3.18`, update CHANGELOG/README/CONTEXT/DECISIONS and `PROGRESS.md`
first, then build all four artifacts. Add a check that the source archive's
tracked files match the tree (or at least `PROGRESS.md` and the files changed
in this release), so the 0.3.17 stale-`PROGRESS.md` drift cannot recur.

---

## 4. Workstreams

Each workstream is one commit (or a small sequence where named), pushed, with
`PROGRESS.md` in the same commit. Every last commit of a workstream has the
full suite green, run twice without `abc2midi`.

### W0 — baseline and plan

**Files:** `docs/PLAN_0.3.18.md` (this plan), `PROGRESS.md` on the release
branch, version-check note.

**Change:** branch `release/0.3.18` from `origin/release/0.3.17` at `f1c17a9`
(or the `v0.3.17` tag if present); tag `pre-0.3.18`; push branch and tag.
Write `PROGRESS.md` with branch, plan path, baseline, suite status and next
item W1. Do not implement code in this commit.

**Tests:** none for docs; confirm clean tree and push access.

**Done when:** branch and tag pushed; `PROGRESS.md` names W1 as next.
**Checkpoint:** C0 `pre-0.3.18`.

### W1 — audit truth (F01, F02, F03)

**Files:** `scripts/audit_score.py`, optionally `scripts/score_metrics.py`,
`SKILL.md` if wording changes; tests: new `tests/test_audit_truth.py`,
`tests/test_honest_metrics.py`, `tests/test_examples.py`,
`tests/test_example_craft.py`, `tests/test_bar_counts.py`,
`tests/test_clock_consistency.py`.

**Change:**

- Replace `audit_score.py`'s hand-rolled `NOTE`/`parse()` with the shared
  parsed event stream from `abc_common.parse_abc` (or an adapter over the same
  structured events the compiler/validator use). Count only actual note events
  as vocal/instrument notes; chord symbols contribute no notes and no beat
  duration to the vocal line.
- Build the musical bar list with the final native stop bar trimmed using the
  same rule as `validate_and_inspect.py`; factor the rule into a shared helper
  if that avoids a second copy. Feed that same bar list to
  `score_metrics.call_response` so `full_bar_rest_count`, answered counts and
  ratios match the compact report.
- Keep `bars` and `file_bars` behavior; keep HARD rows and the
  `OBSERVATIONS (not targets)` output and disclaimer unchanged in spirit.
- Reject unknown `--maqam` with exit 2 and one line naming the valid maqams
  (no silent Kurd fallback).
- Add a note in `references/arrangement.md` that `audit_score.py` loads
  `assets/benchmark_profile.json` for its hard-row defaults, so it is clear
  why the file ships.

**Tests:**

- `assets/example_song.abc`: audit reports 115 vocal notes (not 145), a
  non-zero instrumental share and 6 full-bar rests with ratio `1.0`; matches
  the compact `report.json` values.
- Craft example: audit reports 116 vocal notes (not 148); chord symbols on
  vocal-rest bars do not make those bars look sung.
- A synthetic score with D + E-flat baseline PASSes the HARD maqam row; adding
  chord `"E"` on vocal rest bars does not change vocal pitch counts or flip
  the row. A D-only line still fails the flat-2 requirement (not a
  regression).
- Audit and validator agree on `full_bar_rest_count`, `full_bar_rest_answered`,
  `full_bar_answer_ratio`, `in_bar_gap_*` for the bundled example and a
  stop-bar fixture (including one without chords).
- Unknown maqam exits 2 with a named error; all eight known maqams still run.
- No package gate reads the audit; existing no-gate tests stay green.

**Done when:** tests green twice; audit numbers match compile/validator for
chorded and un-chorded files; no new gate. **Checkpoint:** C1 `v0.3.18-rc1`.

### W2 — CLI docs, smoke tests and example note (F04, F10)

**Files:** `SKILL.md`, `README.md`, `agents/composer.md`,
`references/inputs.md` (only if wording needs alignment),
`tests/test_skill_md_contract.py`, `tests/test_live_docs.py`,
`tests/test_craft_cards.py`, `tests/test_agents.py` (if command checks live
there).

**Change:**

- Change every `craft_cards.py init` example to use `--song-dir` (for example
  `craft_cards.py init --song-dir <song-dir>`, or `craft_cards.py init
  --song-dir song` in the README command block) in `SKILL.md`, `README.md`
  and `agents/composer.md`; fix the wrapped `show` command in `SKILL.md` to
  stay on one code line where practical.
- Add a short README/example note: `assets/example_prompt.txt` is a short-form
  example below the 400–800-letter calibration window, so `song_budget.py`'s
  extrapolation and tight-syllable notes are expected. Do not change the
  example input or suppress the honest warnings.
- Add a smoke test that runs `craft_cards.py init` with the documented
  flags against a temp song folder, and a live-doc scan rejecting the
  positional `craft_cards.py init` form.

**Tests:** documented `init --song-dir` succeeds and writes the eight-card
record; positional form fails; all live docs/agents have no stale positional
form; README note mentions the calibration range.

**Done when:** tests green twice; no documented default-loop command fails
when copied verbatim. **Checkpoint:** C2 `v0.3.18-rc2`.

### W3 — stale policy data and source-only references (F05, F06)

**Files:** `assets/craft_thresholds.json`, `scripts/style_targets.py`
(docstring only), `references/corpus.md`, `references/arrangement.md`,
`references/metrics.md`, `tests/test_metrics_doc.py`,
`tests/test_live_docs.py`, `tests/test_skill_links.py`,
`tests/test_release_versions.py` (or new asset-version test).

**Change:**

- `assets/craft_thresholds.json`: bump `version` to the package release
  version and remove the stale `glossary` policy block, keeping a one-line
  pointer to `references/gates.md` if needed; never keep “hard by default”/
  “may waive”. No numeric threshold changes.
- `scripts/style_targets.py`: remove the “observation-only in 0.3.16” sentence
  and say the four behavior keys are observation-only with policy in
  `references/style_targets.md`/`gates.md`.
- `references/corpus.md`: rewrite lines 42–57 so `measure_targets.py` and
  `corpus_profile.dedup.candidate.json` are explicitly source-checkout/source
  archive maintenance files, not runtime files. Do not present a runnable
  runtime command for a missing script.
- `references/arrangement.md`/`metrics.md`: note `benchmark_profile.json` is
  the audit's hard-row profile (not a target list or gate).
- Add a runtime-link test for every `scripts/*.py` named in skill docs; allow
  `measure_targets.py` only in its explicit source-only paragraph.

**Tests:** no live asset/doc contains the old policy phrases or stale
release-version claim; `craft_thresholds` thresholds unchanged and loadable;
runtime link test passes against the installed allowlist; source-only
references are clearly marked.

**Done when:** tests green twice; no shipped runtime doc points at a missing
runtime file; no numeric behavior changes. **Checkpoint:**
C3 `v0.3.18-rc3`.

### W4 — frontmatter compliance and description (F07)

**Files:** `SKILL.md`, `scripts/build_claude_skill.py`,
`scripts/package_out.py`, `scripts/validate_and_inspect.py`,
`packaging/claude/README.md` (if wording), `tests/test_install.py`,
`tests/test_release_versions.py`, `tests/test_skill_md_contract.py`,
`tests/test_claude_skill.py`, `tests/test_artifact_truth.py`.

**Change:**

- Move `version` to `metadata.version` in repository `SKILL.md`; keep
  `name` and `description` top-level.
- Update shared frontmatter readers to read `metadata.version` explicitly
  (both `package_out.skill_version` and
  `validate_and_inspect._compact_skill_version`, plus `build_claude_skill`'s
  upload transform) so no reader breaks or captures a different line.
- Update tests to assert `metadata.version == VERSION` and that no top-level
  `version` key remains; add a frontmatter allowed-key test so the skill
  validator contract is checked in-repo.
- Rewrite the OpenCode description: what it does (two-voice Arabic song from
  lyrics in `.abc` plus validation/package), when to use it (lyric-driven song
  or `.abc` composition), boundary (not for SheetSage2 or audio). Drop “full
  review adds paper” from the trigger sentence; keep the claude upload's first
  sentence <=200 chars.
- Confirm `dist/*-claude.skill` still passes `quick_validate.py` and OpenCode
  `SKILL.md` now passes too.

**Tests:** frontmatter check; quick-validate-style allowed-key test; install
parity test; claude upload top folder/paths/description tests; version readers
return `0.3.18`.

**Done when:** tests green twice; source skill, OpenCode bundle and claude
upload all pass frontmatter validation. **Checkpoint:** C4 `v0.3.18-rc4`.

### W5 — packaging zip exclusion and abc2midi path (F08, F09)

**Files:** `scripts/package_out.py`, `scripts/validate_and_inspect.py`,
`references/package.md` (zip rule), `tests/test_package_out.py`,
`tests/test_abc2midi_absent.py`, `tests/test_artifact_truth.py` (if needed).

**Change:**

- In `package_out.work_files`, skip any `.zip` file under the song folder
  (case-insensitive) in addition to the exact output path and `.tmp`; keep
  fixed slots unchanged. Document in `references/package.md` that retry
  archives are not packaged.
- Remove `/tmp/opencode/abcmidi/root/usr/bin/abc2midi` from
  `validate_and_inspect.find_abc2midi`; keep explicit `--abc2midi`, env var,
  PATH, `~/.local/bin`, `/usr/bin`, `/usr/local/bin`.
- Do not remove the deprecated craft flags in this release; keep docs saying
  they are no-ops.

**Tests:** stale `out2.zip` / `out_saved.zip` in song folder do not enter
`out.zip`; output inside folder stays excluded; output outside folder works;
a valid song still packages all fixed slots. `find_abc2midi` has no
`/tmp/opencode` candidate and still finds a fake binary on PATH or explicit
argument; absent-binary behavior unchanged.

**Done when:** tests green twice; no nested zips and no VM path remain.
**Checkpoint:** C5 `v0.3.18-rc5`.

### W6 — release 0.3.18 (F11 and D7)

**Files:** `VERSION`, `SKILL.md` (metadata version), `CHANGELOG.md`,
`README.md`, `docs/CONTEXT.md`, `docs/DECISIONS.md` (new rows),
`PROGRESS.md`, `dist/*` (rebuilt by `scripts/build_release.py`), tests:
`tests/test_release_versions.py`, `tests/test_dist_truth.py`,
`tests/test_e2e_acceptance.py`, `tests/test_install.py`,
`tests/test_template_workspace.py`, `tests/test_package_v3.py`.

**Change:**

- Bump `VERSION` to `0.3.18` and `SKILL.md` `metadata.version` to `0.3.18`;
  add a concise CHANGELOG entry for the audit fix, CLI/doc corrections,
  stale-data cleanup, frontmatter compliance, zip exclusion and path cleanup.
- Update README/CONTEXT/DECISIONS (including decision rows from §9), then
  update `PROGRESS.md` with final suite status and release notes. Build all
  four artifacts after those edits: source `.zip`, OpenCode `.skill`,
  `-claude.skill`, template workspace. Run deterministic acceptance on the
  bundled example and verify install/claude parity.
- Add/verify the source-archive drift check so `dist/...zip` carries the
  committed tree (at minimum `PROGRESS.md`, `SKILL.md`, changed scripts and
  references), fixing the 0.3.17 stale `PROGRESS.md` mismatch.
- Run the full suite twice without `abc2midi`; tag `v0.3.18` and push when
  green. No three-model rerun is required for this non-musical release.

**Tests:** full suite green twice; release version tests; dist truth;
installer allowlist; template workspace; example recompile and strict
validate; no generated song folders or nested zips committed.

**Done when:** `v0.3.18` built, tested, pushed and tagged; `PROGRESS.md`
records the final state. **Checkpoint:** C6 `v0.3.18`.

---

## 5. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** Branch `release/0.3.18` from
`origin/release/0.3.17` at `f1c17a9` (or tag `v0.3.17` when it exists); tag
the base `pre-0.3.18`; push branch and tag. If the tree is dirty, commit it
first as `baseline: 0.3.17`.

**2. One commit per workstream item.** Message:
`W1: audit truth [suite: green]`. Split only when a change genuinely spans two
ideas. Never one big commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.18`. A step
that is not pushed is not done.

**4. Green at every checkpoint.** Intermediate commits may be red only when
the message names the expected failures and why. The last commit of each
workstream is green, run twice.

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
`git bundle create ../abc-score-writer-<item>.bundle --all` and save it in the
shared outputs folder.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `judge.md`, `__pycache__`, `local_workspace/`, audio. The binaries that
belong are `docs/templates/*.zip` and `dist/*.zip`.

**10. Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch + plan/progress | `pre-0.3.18` |
| C1 audit truth | W1 | `v0.3.18-rc1` |
| C2 CLI docs and example note | W2 | `v0.3.18-rc2` |
| C3 stale data and source-only refs | W3 | `v0.3.18-rc3` |
| C4 frontmatter and description | W4 | `v0.3.18-rc4` |
| C5 zip exclusion and abc2midi path | W5 | `v0.3.18-rc5` |
| C6 release | W6 | `v0.3.18` |

**11. No question between steps.** The plan is approved once this document is
approved. Run W0 to W6 without asking between workstreams or commits. Stop
only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §3;
3. a push you cannot fix;
4. the release tag.

A question answerable from this plan or the code is answered there, written
into `PROGRESS.md`, and the work continues.

**Stop rule for a session.** If context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

---

## 6. Execution order

W0 baseline → W1 audit truth → W2 CLI docs and example note → W3 stale data
and source-only refs → W4 frontmatter and description → W5 zip exclusion and
abc2midi path → W6 release build, verification and tag `v0.3.18`.

W1 depends on shared parser behavior only; W2/W3/W4/W5 are independent of W1
and each other in code, but each commit keeps the suite green. W6 needs all of
them.

---

## 7. Out of scope

- Adding a new musical gate, taste score, threshold, target band or waiver
  policy; changing any numeric threshold value.
- Removing `assets/benchmark_profile.json`, `build_rhythm_vocab.py` or
  `scaffold_fill.py`; they are used/tested/kept on purpose.
- Re-rooting or adding README/CHANGELOG/tests to runtime skill bundles; the
  source archive and claude upload already have their correct layouts.
- Adding a `LICENSE` without an owner decision.
- Removing deprecated `--require-craft` / `--allow-craft` flags; defer to
  0.4.0.
- Changing the composers' default loop, form choices, melody rules, craft
  cards, judge protocol, pronunciation/audio/MIDI rendering, or `abc2midi`
  optional policy.
- Passing any reference, corpus, dataset or benchmark number to the composer
  as a target or template.

---

## 8. Definition of done

- [ ] `audit_score.py` reports 115 vocal notes on `example_song.abc`, 116 on
      the craft example, no phantom chord notes, matching full-bar rest/answer
      ratios with the compact report, and rejects unknown maqam with a named
      error.
- [ ] Every `craft_cards.py init` example uses `--song-dir`; smoke/doc tests
      catch the positional form.
- [ ] `craft_thresholds.json` has no stale “hard by default”/waivable policy
      and its version is current; `style_targets.py` has no stale `0.3.16`
      claim.
- [ ] `corpus.md` marks `measure_targets.py` and the dedup candidate as
      source-checkout-only; a runtime link test passes.
- [ ] `SKILL.md` has `metadata.version`, no top-level `version`; source skill,
      OpenCode bundle and claude upload pass `quick_validate.py`; version
      readers and tests use metadata.
- [ ] Stale `.zip` files are not packaged; no `/tmp/opencode` abc2midi path
      remains.
- [ ] Docs changed this session pass the rot / contradiction / confusion read.
- [ ] Full suite green twice without `abc2midi`; release artifacts rebuilt
      from the final tree; source archive matches the tree; tag `v0.3.18`
      pushed; `PROGRESS.md` names the final state.

---

## 9. Decision rows to add at release

Add these to `docs/DECISIONS.md` at release; they record the settled choices
from the 0.3.17 verification.

| Date | Decision | Status |
|---|---|---|
| 2026-12-20 | **Audit counts only actual notes from shared parsed events; chord symbols never enter vocal pitch/beat stats; final stop bar is trimmed before call-response; unknown maqam is a named error** | accepted; report-only policy unchanged |
| 2026-12-20 | **Runtime docs name only runtime files; `measure_targets.py` and the dedup candidate are source-checkout-only** | accepted |
| 2026-12-20 | **`SKILL.md` version lives under `metadata.version`; all frontmatter readers and tests use it; description keeps the trigger boundary without internal jargon** | accepted |
| 2026-12-20 | **`package_out.py` skips nested `.zip` work files; the audit's `benchmark_profile.json` stays and is documented as the hard-row profile** | accepted |
| 2026-12-20 | **No new gate, target, schema or musical default in 0.3.18; deprecated craft flags remain no-ops until 0.4.0** | accepted |
