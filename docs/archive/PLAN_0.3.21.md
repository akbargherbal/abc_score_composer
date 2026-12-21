# Implementation Plan — 0.3.21: housekeeping, a smaller runtime pack, clean artifacts

**Date:** 2026-12-21
**Status:** implementing on `release/0.3.21` from `main` at `ad3e503`
(`W4: release 0.3.20 version, docs and artifacts`). Baseline tag `pre-0.3.21`.
**Source:** the owner's request to prepare 0.3.21 as a housekeeping release:
audit the roughly 60 files in the final skill pack, update `README.md` and the
key docs to the latest release, and keep in `dist/` only the last v0.2.x and
the last v0.3.x artifacts.
**One sentence:** keep only what the installed skill runs or teaches, archive
the rest, and make the docs and artifacts tell one current story.

---

## 0. In plain words

0.3.20 carried a 65-entry skill pack (61 skill files + 4 agent cards). Most of
those files are used by the tools or read by the composer. Some were not:

- `scripts/scaffold_fill.py` is the old 0.3.2 rest-grid helper from before
  `melody/2`; the default loop no longer calls it.
- `scripts/build_rhythm_vocab.py` is a source-checkout build tool that turns
  the phrase bank into `assets/rhythm_vocab.json`; the installed skill only
  reads the built file.
- Five assets are test/reference fixtures, not runtime inputs:
  `assets/example_prompt.txt`, `assets/example_intake.json`,
  `assets/example_blueprint_skeleton.json`, `assets/example_fill.json` and
  `assets/example_craft_intake.json`. They stay in the repository for tests
  and study, but the installed skill does not need them.
- Four example assets stay because `references/vocal_craft.md` names them as
  behavior examples: `example_blueprint.json`, `example_song.abc`,
  `example_craft_blueprint_skeleton.json` and `example_craft_fill.json`.

The rest of the release is cleanup around the skill:

- `dist/` keeps the last v0.2.x pair (`abc-score-writer-0.2.23.skill` and
  `.zip`) and the three 0.3.21 artifacts only. Old 0.3.13–0.3.20 files leave
  the tree; git history keeps them.
- `docs/templates/` keeps only the current `abc-song-template-0.3.21.zip`.
- Old plans, reviews, bug reports, evidence folders, the v0.2.23 docs archive
  and the old session evidence move under `docs/archive/`; live docs are
  rewritten as current-state pages instead of a stack of "what 0.3.x is".
- The ignored `.opencode/` developer skills are removed from the git index
  (they stay on disk, untracked).
- `README.md`, `docs/CONTEXT.md`, `docs/ROLES.md`, `docs/DECISIONS.md` and the
  package reference are updated; `CHANGELOG.md` gets the 0.3.21 entry with the
  release build.

No music behavior, gate, threshold, target, schema or package slot changes.

---

## 1. What the pack should contain

Final runtime skill files (54) + 4 agent cards (58 entries in the `.skill`):

| Group | Count | Rule |
|---|---:|---|
| `SKILL.md` | 1 | the model's working page |
| `references/*.md` | 12 | runtime references named by SKILL or each other |
| `assets/` | 14 | 10 runtime data files + 4 behavior examples named in `references/vocal_craft.md` |
| `scripts/` | 27 | every runtime tool, imported module or CLI named in SKILL/agents/references |
| agents | 4 | `song`, `interpreter`, `composer`, `judge` cards beside the skill |

Source-only, never in the installed skill: `tests/`, `docs/`, `sessions/`,
`dist/`, repo tools (`build_release.py`, `build_claude_skill.py`,
`build_rhythm_vocab.py`, `measure_footprint.py`, `measure_targets.py`,
`mine_corpus.py`), the five test fixture assets above and source provenance
files.

---

## 2. Decisions

**D1. The runtime allowlist carries runtime files only.** Installed tools must
not need test fixtures; test and smoke helpers read repo fixtures from the
source checkout. Removing fixtures changes no tool behavior.

**D2. Delete the legacy scaffold helper.** `scripts/scaffold_fill.py` predates
`melody/2`; delete it and its test, remove the mention in
`references/blueprint_schema.md`, and remove the outdated runtime assertion in
the install/artifact tests.

**D3. Keep the rhythm vocabulary builder in the repo, not the pack.** Its
output `assets/rhythm_vocab.json` is shipped; `rhythm_menu.py` stops telling an
installed run to execute a script the skill does not carry.

**D4. Four behavior examples remain in the pack.** They are named by
`references/vocal_craft.md` and teach shape, not templates. The five
unreferenced example fixtures move to repo-only.

**D5. Keep only the last release of each line in `dist/`.** Keep
`abc-score-writer-0.2.23.{skill,zip}` and the 0.3.21 `.skill`, `.zip` and
`-claude.skill`; delete 0.3.13–0.3.20 from the working tree (git history
keeps them). Same cleanup for `docs/templates/`: only the current template.

**D6. History lives in `docs/archive/`.** Move old root plans, reviews, bug
reports/evidence, `sessions/from_the_end/` and `references/v0223_docs.zip`
under `docs/archive/`. Live docs are current: README, CONTEXT, ROLES,
DECISIONS, the current plan and references describe 0.3.21, not every past
release. No live page points at a missing file.

**D7. Untrack `.opencode/`.** It is in `.gitignore` as private work context;
remove it from the index, leave local files on disk. The source archive already
excludes it.

**D8. Release 0.3.21.** `VERSION`, `SKILL.md` metadata and
`assets/craft_thresholds.json` become `0.3.21`; the four artifacts and the
template are rebuilt from the final tree; full suite green twice without
`abc2midi`; merge to `main` fast-forward and tag `v0.3.21`.

---

## 3. Workstreams

Each workstream is one commit, pushed, with `PROGRESS.md` in the same commit.
Targeted tests run before each commit; the full suite runs at the final
checkpoint without `abc2midi` (twice as AGENTS.md requires).

### W0 — baseline and plan

**Files:** `docs/PLAN_0.3.21.md`, `PROGRESS.md`; tag `pre-0.3.21`.

**Change:** branch `release/0.3.21` from `main` at `ad3e503`; tag and push
baseline; write plan and progress naming W1.

**Tests:** baseline from 0.3.20 release; no code change.

**Done when:** branch, plan and baseline tag are pushed. **Checkpoint:** C0
`pre-0.3.21`.

### W1 — slim runtime pack and allowlist

**Files:** `install.sh`, `scripts/scaffold_fill.py` (delete),
`scripts/rhythm_menu.py`, `references/blueprint_schema.md`,
`assets/PROVENANCE.md`, `tests/smoke_deployed.py`,
`tests/test_install.py`, `tests/test_artifact_truth.py`,
`tests/test_scaffold_fill.py` (delete), `tests/test_rhythm_vocab.py` (only if
the message assertion needs it), `PROGRESS.md`.

**Change:** remove `scripts/scaffold_fill.py`,
`scripts/build_rhythm_vocab.py` and the five test fixtures from the install
allowlist; delete the legacy script and its test; update
`references/blueprint_schema.md`; reword `rhythm_menu.py` missing-meter text;
make `smoke_deployed.py` read the two example inputs from the repo assets;
update install/artifact tests to assert the legacy helper and fixtures are not
shipped; refresh `assets/PROVENANCE.md` stale "shipped" wording.

**Tests:** targeted `tests/test_install.py`,
`tests/test_artifact_truth.py`, `tests/test_rhythm_vocab.py`,
`tests/test_skill_links.py`, `tests/test_live_docs.py` (as touched).

**Done when:** installed skill has 54 files + 4 agents = 58 entries; no runtime
import missing; targeted tests green. **Checkpoint:** C1 `v0.3.21-rc1`.

### W2 — repository artifact and history cleanup

**Files:** old `dist/*` (delete 0.3.13–0.3.20, keep 0.2.23),
`docs/templates/*.zip` (delete old), `docs/PLAN_0.3.*` moves,
`docs/REVIEW_*` / bug report / `docs/BUG_REPORTS` /
`docs/report_gap_evidence` moves, `sessions/from_the_end` move,
`references/v0223_docs.zip` move, `.opencode/` untrack,
`tests/e2e_unattended.py`, `tests/test_song_budget.py`, `PROGRESS.md`.

**Change:** move old docs/evidence under `docs/archive/` (git mv), move
`v0223_docs.zip` to `docs/archive/v0223_docs.zip`, move
`sessions/from_the_end/` to `docs/archive/from_the_end/`, update the two
tests that read moved inputs, untrack `.opencode/` with `git rm -r --cached`,
delete old dist and old templates (except keep the 0.2.23 dist pair).

**Tests:** targeted `tests/test_song_budget.py`,
`tests/test_dist_truth.py`, `tests/test_template_workspace.py` (0.3.20
template until W4), `tests/test_install.py`.

**Done when:** `dist/` has only the 0.2.23 pair; old templates/docs are under
`docs/archive/`; two test paths updated; targeted tests green.
**Checkpoint:** C2 `v0.3.21-rc2`.

### W3 — docs rewritten for the current release

**Files:** `README.md`, `docs/CONTEXT.md`, `docs/ROLES.md`,
`docs/DECISIONS.md`, `references/package.md`, `tests/test_live_docs.py`,
`PROGRESS.md`.

**Change:** rewrite README and CONTEXT as current-state pages for 0.3.21;
state the final runtime pack rules and the dist policy (last v0.2.x and last
v0.3.x only, five files); update ROLES only where stale; add 0.3.21 decision
rows; replace the old `## 0.3.20` note in `references/package.md` with the
0.3.21 note; update live-doc tests to assert the current doc truth (no stale
"What 0.3.18 is" or deleted paths).

**Tests:** `tests/test_live_docs.py`, `tests/test_skill_links.py`,
`tests/test_skill_md_contract.py`, `tests/test_roles_contract.py`,
`tests/test_reading_load.py`, `tests/test_examples.py`.

**Done when:** live docs read clean (no rot, contradiction or confusion), all
pointers resolve in the repo and installed pack, targeted tests green.
**Checkpoint:** C3 `v0.3.21-rc3`.

### W4 — release 0.3.21

**Files:** `VERSION`, `SKILL.md` (version), `assets/craft_thresholds.json`,
`CHANGELOG.md`, `dist/abc-score-writer-0.3.21.{skill,zip}`,
`dist/abc-score-writer-0.3.21-claude.skill`,
`docs/templates/abc-song-template-0.3.21.zip`, `PROGRESS.md`.

**Change:** bump version files; add CHANGELOG 0.3.21 entry; build all four
artifacts with `scripts/build_release.py` from the final tree; verify dist
holds five files; run the full suite twice without `abc2midi`; merge
`release/0.3.21` into `main` fast-forward and push; tag `v0.3.21` and push.

**Tests:** full suite green twice without `abc2midi`; artifact truth and
release targeted tests.

**Done when:** version/docs/artifacts agree, suite recorded, merge and tag
pushed. **Checkpoint:** C4 `v0.3.21`.

---

## 4. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `git ls-remote origin` (or `gh auth status`) must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** Branch `release/0.3.21` from `origin/main` at
`ad3e503`; tag the base `pre-0.3.21`; push branch and tag. If the tree is
dirty, commit or restore it first.

**2. One commit per workstream item.** Message:
`W1: runtime pack audit and allowlist [suite: targeted green]`. Never one big
commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.21`. A step that
is not pushed is not done.

**4. Green at every checkpoint.** Run targeted tests for the workstream before
its commit. Run the full suite at the final checkpoint (twice when time allows)
and record the exact result. If an intermediate full-suite run is not possible,
say so in `PROGRESS.md`; do not claim it.

**5. `PROGRESS.md` in the same commit.** Keep `Branch`, `Plan`, `Last
updated`, `Tests`, `Last` and `Next` accurate.

**6. Resume protocol.** `git fetch`; read `git log --oneline -20` and
`PROGRESS.md`; run the suite; continue at `Next`. Do not redo finished items.

**7. Never rewrite pushed history.** No force-push, squash or rebase of the
shared branch. Fix a wrong commit with a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after
every step run
`git bundle create ../abc-score-writer-<item>.bundle --all`.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `judge.md`, `__pycache__`, `local_workspace/`, audio, or test-created
`budget.json`/`dist` drift. Restore tracked binaries if a test rewrites
timestamps. The release binaries that belong are the five files in `dist/`
(0.2.23 pair + 0.3.21 three) and one template.

**10. Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch + plan/progress | `pre-0.3.21` |
| C1 pack | W1 | `v0.3.21-rc1` |
| C2 cleanup | W2 | `v0.3.21-rc2` |
| C3 docs | W3 | `v0.3.21-rc3` |
| C4 release | W4 | `v0.3.21` |

**11. No question between steps.** The plan is approved once this document is
approved. Run W0 to W4 without asking between workstreams or commits. Stop
only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §2;
3. a push you cannot fix;
4. the release tag (included as the last step of this requested release).

A question answerable from the plan or the code is answered there, written into
`PROGRESS.md`, and the work continues.

**Stop rule for a session.** If context is nearly used, finish the current
commit, run the targeted/full suite, push, and write the next item into
`PROGRESS.md`. Never stop with a half-edited file and no commit.

---

## 5. Execution order

W0 baseline → W1 runtime pack slim → W2 repo artifact/history cleanup → W3
docs rewrite → W4 release build, verification, merge to `main`, tag `v0.3.21`.

W1 and W2 are independent except both touch tests; W3 documents them; W4
builds and releases all of them.

---

## 6. Out of scope

- Any new HARD gate, craft gate, waiver rule, numeric target or total score.
- Any change to music behavior, schemas, package slots or tool output.
- Rebuilding the corpus profile/vocabulary data.
- Deleting git history; old artifacts and docs stay recoverable in history.
- End-to-end LLM runs in CI; the owner runs sessions.
- Fixing `abc2midi` availability or adding audio.

---

## 7. Definition of done

- [ ] Runtime allowlist has 54 skill files + 4 agents; legacy
      `scaffold_fill.py`, `build_rhythm_vocab.py`, five test fixtures and
      provenance files are not installed; no runtime import is missing.
- [ ] `references/blueprint_schema.md` and `rhythm_menu.py` no longer point an
      installed run at removed scripts.
- [ ] `smoke_deployed.py` still passes against the installed skill using repo
      fixtures.
- [ ] `dist/` contains only `abc-score-writer-0.2.23.skill`,
      `abc-score-writer-0.2.23.zip`, `abc-score-writer-0.3.21.skill`,
      `abc-score-writer-0.3.21.zip`, `abc-score-writer-0.3.21-claude.skill`.
- [ ] `docs/templates/` contains only `abc-song-template-0.3.21.zip`.
- [ ] Old plans/docs/evidence/session and `v0223_docs.zip` live under
      `docs/archive/`; `.opencode/` is untracked; live docs have no dead
      pointers.
- [ ] README, CONTEXT, ROLES, DECISIONS and package reference describe 0.3.21
      and the final pack/dist policy; changed docs pass the rot /
      contradiction / confusion read.
- [ ] `VERSION`, `SKILL.md` metadata and `assets/craft_thresholds.json` are
      `0.3.21`; CHANGELOG has 0.3.21; four artifacts match the tree.
- [ ] Full suite green twice without `abc2midi`; `PROGRESS.md` names the last
      item and next; every commit pushed; merge to `main` and tag `v0.3.21`.
