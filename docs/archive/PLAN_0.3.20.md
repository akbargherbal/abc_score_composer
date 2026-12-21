# Implementation Plan — 0.3.20: the word mirror before packaging

**Date:** 2026-12-20
**Status:** implementing on `release/0.3.20` from `main` at `de2c503`
(`docs/report_gap_evidence` committed). Baseline tag `pre-0.3.20`.
**Source:** the owner's earlier Claude conversation that fixed the skill from
`docs/report_gap_evidence/` (`conversations-000.zip`, conversation
"حل مشكلة /skill-creator"), and the report it answered. The conversation's
final packaged skill (`abc-score-writer.skill`) is the fix to merge; the
reference score and the report's example thresholds are not a ruler.
**One sentence:** show the composer, before packaging, what its own rhythm and
melody choices did to its own words, without adding a gate or a target number.

---

## 0. In plain words

The report showed that a score can pass every mechanical gate and still sound
dead: the same rhythm stamped across bars, rests inside words, heavy and light
syllables treated alike, and every section at the same height. Adding a new
gate would only give the composer a number to chase; the report proved an
algorithm can pass its checks.

This release adds a **mirror**, not a gate:

- `scripts/mirror.py` reads `fill.json` and `intake.json` and prints concrete
  observations with their place: section and bar, or line and syllable, and one
  question for each. It compares the fill only with its own words and with
  itself. It prints no total, no pass/fail score, no target, and always exits
  0. It never changes `ok`, `--strict` or packaging.
- `author_fill.py --check` prints the same `[mirror]` section before any fill is
  written, next to the existing `[phrase review]`.
- `sketch_melody.py` prints the syllables after which each word ends, so the
  composer can choose a held note or a rest at a word boundary.
- `SKILL.md` tells the composer that a box counts syllables and is not a
  rhythm; write each bar from its own words, a rest of 1–3 quarter beats may
  sit at any word end, and answer every mirror item in
  `16_work/revision.md` (change the music or give a musical reason; at most
  two rounds).
- `references/gates.md`, `references/judge.md`, `references/package.md`,
  `agents/composer.md`, and the `bar_rhythm` card carry the same truth.
- `VERSION`, `SKILL.md` metadata, `assets/craft_thresholds.json`, the
  `CHANGELOG.md` entry, docs and the four release artifacts become `0.3.20`.

No mechanical gate changes, no craft threshold changes, no new target, and no
schema change. The skill still cannot hear; the owner's ear has the last word.

---

## 1. What the conversation fixed (merge list)

| Item | Files | Behaviour |
|---|---|---|
| Report-only mirror | `scripts/mirror.py` (new) | Five observation groups: rhythm runs and common-rhythm share, heavy/light weights, word endings, rests inside words and long lines without breath, section register medians. Each item has `where`, `saw`, `ask`; no total; exit 0; tolerates broken pipe and bad input. |
| Mirror in the dry run | `scripts/author_fill.py` | `--check` builds an in-memory fill and prints `[mirror]` after `[phrase review]`; wrapped so a mirror failure never changes the exit code or writes a file. |
| Word ends in melody card | `scripts/sketch_melody.py` | For each line with a safe syllable/word map, prints `word ends after syllable: ...` as memory only, not a target. |
| Card wording | `assets/craft_cards.json` | `bar_rhythm` question asks what rhythm each bar makes from its own words, where a word end holds or breathes, and what changes in the returning bar. Eight cards, same ids. |
| Skill truth pass | `SKILL.md` | Version 0.3.20; roles say `mirror.py` shows what choices did to the words and has no target; step 2 requires a musical reason for `maqam`/`key`; step 4 says a box counts syllables, not rhythm, and allows rests at word ends; step 5 names `[mirror]`; step 6 runs `mirror.py` and answers in `16_work/revision.md` (two rounds, never add notes to silence an item, empty list is not proof); Gates says the mirror never blocks. |
| Docs | `references/gates.md`, `references/judge.md`, `references/package.md` | Mirror is listed under reports not gates; judge reads `revision.md`; package page has the 0.3.20 note. |
| Composer prompt | `agents/composer.md` | Mirrors the new step 4/5/6 guidance in the repo's agent card. |
| Synthetic tests | `tests/test_mirror.py` (new) | No reference song, no corpus. Check repeated-bar notice, varied bars not flagged, rest inside a word noticed, rest at word end allowed, no pass/fail total printed, bad input never raises. |
| Runtime allowlist | `install.sh` | Adds `scripts/mirror.py` because `author_fill.py` and `sketch_melody.py` import it; `build_claude_skill.py` follows the same allowlist. |
| Release | `VERSION`, `assets/craft_thresholds.json`, `CHANGELOG.md`, `README.md`, `docs/CONTEXT.md`, `docs/DECISIONS.md`, `dist/`, `docs/templates/` | Version 0.3.20 and artifacts rebuilt from the final tree. |

The conversation's thresholds (`RUN_BARS = 4`, `TEMPLATE_COUNT = 3`,
`TEMPLATE_SHARE = 0.7`, `LONG_LINE = 10`, `SECTION_SPAN = 1`) stay internal
noticing triggers named at the top of `mirror.py`; they decide only whether to
print a line. They are not copied from the report's example score and no
reference song is used as a test fixture or ruler.

---

## 2. Decisions

**D1. The mirror is a report, never a gate or a score.** It prints no total, no
`PASS`/`FAIL` and no target number, always exits 0 (including missing or bad
input and a broken pipe), and is never read by `package_out.py` or `ok`. This
follows the report's strongest evidence: an algorithm reached 10/10 and 4/4 by
following the checks, so a visible number becomes a target to game.

**D2. It compares the fill with its own words and itself only.** No reference
score, no corpus, no dataset threshold. The report's reference is an example of
the gap; the fix works on any poem and maqam.

**D3. `author_fill.py --check` is where the composer first sees it.** The fill
exists in memory there, before a file is written. The call is wrapped so a
mirror error prints `[mirror] skipped (...)` and leaves the check result and
exit code unchanged.

**D4. `revision.md` is the written answer, not a required gate.** The composer
answers every mirror item in `16_work/revision.md`: change the music (reopen
step 4 or 5, at most two rounds) or give a musical reason to keep it. Never add
notes or move a duration only to make an item disappear. The file is packed as
an ordinary `16_work/` file; packaging never reads its content.

**D5. Word ends are shown, not assigned.** `sketch_melody.py` prints the
syllable numbers after which a word ends; rests and held notes stay the
composer's explicit choice, per the existing rhythm policy.

**D6. Documentation is merged into the repo's form.** The packaged Claude
artifact has a claude.ai environment overlay; the repo keeps its own
`<!-- environment:start -->` block and `build_claude_skill.py` overlay. Only
the 0.3.20 content changes are merged into `SKILL.md` and the repo's agent
card. The reference score is not bundled into runtime assets or tests.

**D7. Release 0.3.20.** `VERSION`, `SKILL.md` metadata,
`assets/craft_thresholds.json` are `0.3.20`; CHANGELOG entry; four artifacts
(runtime `.skill`, claude.ai upload, source `.zip`, template workspace) built
from the final tree; merge to `main` fast-forward and tag `v0.3.20`.

---

## 3. Workstreams

Each workstream is one commit, pushed, with `PROGRESS.md` in the same commit.
Targeted tests run before each commit; the full suite runs at the final
checkpoint without `abc2midi` (twice when time allows, as AGENTS.md requires).

### W0 — baseline and plan

**Files:** `docs/PLAN_0.3.20.md`, `PROGRESS.md`,
`docs/archive/PROGRESS_0.3.19.md`.

**Change:** branch `release/0.3.20` from `main` at `de2c503`; tag `pre-0.3.20`;
push branch and tag. Write `PROGRESS.md` with branch, plan path, baseline,
suite status and next item W1. No code.

**Tests:** baseline recorded from the 0.3.19 release; no code change.

**Done when:** branch and baseline tag pushed; `PROGRESS.md` names W1.
**Checkpoint:** C0 `pre-0.3.20`.

### W1 — mirror script and runtime allowlist

**Files:** `scripts/mirror.py` (new), `tests/test_mirror.py` (new),
`install.sh`, `PROGRESS.md`.

**Change:** add the report-only mirror from the conversation: `observe`,
`word_final_flags`, `print_mirror`, CLI `--song-dir`/`--fill --intake`/`--json`;
broken pipe exit 0; bad/missing input exit 0; no total or target. Add the
synthetic tests (pytest-collectable) and strengthen CLI exit-0 checks. Add
`scripts/mirror.py` to `install.sh` allowlist so imports from runtime scripts
resolve in both bundles.

**Tests:** `tests/test_mirror.py`, `tests/test_install.py` import-closure and
allowlist tests, `tests/test_artifact_truth.py`.

**Done when:** mirror tests pass; allowlist includes mirror; no runtime import
is missing from the allowlist. **Checkpoint:** C1 `v0.3.20-rc1`.

### W2 — mirror in the authoring loop

**Files:** `scripts/author_fill.py`, `scripts/sketch_melody.py`,
`assets/craft_cards.json`, `PROGRESS.md`.

**Change:** `author_fill.py --check` prints `[mirror]` from the in-memory fill
after `[phrase review]`, wrapped so errors never change exit status or write a
file. `sketch_melody.py` prints word ends after syllables from the shared
`word_final_flags`. Update the `bar_rhythm` card question; keep eight cards and
all ids.

**Tests:** `tests/test_melody_check.py`, `tests/test_phrase_review.py`,
`tests/test_craft_cards.py`, `tests/test_melody_rhythm.py`,
`tests/test_install.py`.

**Done when:** `--check` shows the mirror section and still writes no fill;
the sketch shows word ends on a safe map and not on an unsafe one; the card
question matches; existing craft/melody tests pass.
**Checkpoint:** C2 `v0.3.20-rc2`.

### W3 — skill, docs and composer prompt

**Files:** `SKILL.md`, `references/gates.md`, `references/judge.md`,
`references/package.md`, `agents/composer.md`, `PROGRESS.md`.

**Change:** merge the conversation's SKILL truth pass into the repo's SKILL
(version 0.3.20 for now? keep VERSION bump in W4? — bump both only in W4; the
wording changes land here and version bump in W4, see note below), add the
mirror under Reports not gates, teach the judge to read `revision.md`, add the
0.3.20 note to the package page, and update the composer agent step 4/5/6 to
match. Keep `SKILL.md` under the 12,000-char contract and keep the
`references/gates.md` single pointer.

*Note:* `SKILL.md` metadata stays in step with `VERSION`; both move to `0.3.20`
in W4's release commit to avoid a red intermediate contract commit. The wording
edits are W3; the version value is W4.

**Tests:** `tests/test_skill_md_contract.py`, `tests/test_live_docs.py`,
`tests/test_roles_contract.py`, `tests/test_judge_contract.py`.

**Done when:** SKILL and agent/docs read clean (no rot, contradiction or
confusion), contract/cap tests pass, mirror is clearly report-only.
**Checkpoint:** C3 `v0.3.20-rc3`.

### W4 — release 0.3.20

**Files:** `VERSION`, `assets/craft_thresholds.json`, `SKILL.md` (version),
`CHANGELOG.md`, `README.md`, `docs/CONTEXT.md`, `docs/DECISIONS.md`,
`dist/abc-score-writer-0.3.20.{skill,zip}`,
`dist/abc-score-writer-0.3.20-claude.skill`,
`docs/templates/abc-song-template-0.3.20.zip`, `PROGRESS.md`.

**Change:** bump version metadata; add CHANGELOG entry in the 0.3.x voice;
update README/context/decisions; build all four artifacts with
`scripts/build_release.py`; run full suite without `abc2midi` twice; merge
`release/0.3.20` into `main` fast-forward and push; tag `v0.3.20` and push.

**Tests:** full suite green twice without abc2midi; extracted source suite or
artifact truth; release targeted tests.

**Done when:** version/docs/artifacts agree, suite recorded, merge and tag
pushed. **Checkpoint:** C4 `v0.3.20`.

---

## 4. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `git ls-remote origin` (or `gh auth status`) must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** Branch `release/0.3.20` from `origin/main` at
`de2c503`; tag the base `pre-0.3.20`; push branch and tag. If the tree is
dirty, commit or restore it first.

**2. One commit per workstream item.** Message:
`W1: report-only word mirror [suite: targeted green]`. Never one big commit at
the end.

**3. Push after every commit.** `git push -u origin release/0.3.20`. A step that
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
timestamps. The release binaries that belong are the four `0.3.20` artifacts.

**10. Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch + plan/progress | `pre-0.3.20` |
| C1 mirror | W1 | `v0.3.20-rc1` |
| C2 loop | W2 | `v0.3.20-rc2` |
| C3 docs | W3 | `v0.3.20-rc3` |
| C4 release | W4 | `v0.3.20` |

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

W0 baseline → W1 mirror + allowlist → W2 authoring loop → W3 skill/docs/agent
→ W4 release build, verification, merge to `main`, tag `v0.3.20`.

W1 is independent of W2. W2 uses W1's `word_final_flags` and `print_mirror`.
W3 documents W1/W2. W4 builds and releases all of them.

---

## 6. Out of scope

- Any new HARD gate, craft gate, waiver rule, numeric target or total score.
- Copying the reference score, dataset numbers or report thresholds into the
  skill or tests as a ruler.
- Changing how `blueprint_skeleton.json` distributes syllables across bars
  (still counted before composition); the mirror shows the composer the result
  and the skill says a box is not a rhythm.
- Adding a new craft card id for maqam choice; the existing requirement is a
  written reason in `assumptions`.
- End-to-end LLM runs in CI; the owner runs sessions.
- Fixing `abc2midi` availability or adding audio.

---

## 7. Definition of done

- [ ] `scripts/mirror.py` exists, is report-only, prints placed observations
      with `saw` and `ask`, prints no total/pass/fail/target, always exits 0
      on missing/bad input and broken pipe.
- [ ] `mirror.py` is in the runtime allowlist and both bundles; no runtime
      local import is missing.
- [ ] `author_fill.py --check` prints `[mirror]` from the in-memory fill and
      still writes no file; errors in the mirror do not change the result.
- [ ] `sketch_melody.py` prints word ends after syllable as memory only.
- [ ] `bar_rhythm` card question matches the fix; eight card ids unchanged.
- [ ] `SKILL.md`, `references/gates.md`, `references/judge.md`,
      `references/package.md` and `agents/composer.md` say what the mirror is,
      where it runs, how answers are recorded, and that it never blocks.
      `SKILL.md` stays under 12,000 chars with one `references/gates.md`
      pointer.
- [ ] `tests/test_mirror.py` is synthetic, reference-free and green.
- [ ] Changed docs pass the rot / contradiction / confusion read.
- [ ] `VERSION`, `SKILL.md` metadata and `assets/craft_thresholds.json` are
      `0.3.20`; CHANGELOG has 0.3.20; four `0.3.20` artifacts match the tree.
- [ ] Full suite green twice without `abc2midi`; `PROGRESS.md` names the last
      item and next; every commit pushed; merge to `main` and tag `v0.3.20`.
