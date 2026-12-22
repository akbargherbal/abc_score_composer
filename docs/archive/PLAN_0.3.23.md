# Implementation Plan — 0.3.23: YuE2 native score standards alignment

**Date:** 2026-12-22
**Status:** implemented on `release/0.3.23` from `main` at `b2f25ff`
(`docs: record 0.3.22 release push`). Baseline tag `pre-0.3.23`. Release build
and verification complete; merged to `main` and tagged `v0.3.23`.
**Source:** `local_workspace/score_standards.md` (reviewed against YuE2's
vendored `plumbing/yue2_instrumental/abc_tools.py`, `generate.py`,
`plumbing/instrumentalize_scores.py` and this repository's compiler, parser,
validator, docs and tests).
**One sentence:** make `song.abc` match the strict YuE2 native dialect the
standards document describes, fix the errors in that document, and ship it as
an installed reference in 0.3.23 without changing any musical choice.

---

## 0. In plain words

The standards file is mostly right. The strict YuE2 checker accepts its
minimal score. But the file has a few wrong or confusing sentences, and our
score writer breaks some of its rules:

- Our score writes `% verse_1` in section comments. The strict YuE2 helper
  accepts that spelling but the instrumental converter rejects it
  (`Unknown section label: verse_1`). The standards say to use only `% verse`.
- Our chord list allows `9`, `m9`, `maj9` and `5`. The strict helper rejects
  all four. It accepts `m(maj7)` and our chord list rejects that one.
- Our note writer can write a bare note after another accidental on the same
  letter in the same bar. YuE2 reads accidentals by letter across all octaves.
  So a note can sound wrong even though our own parser says it is right.
- Our own native-format check is much weaker than the strict helper. It misses
  bad section labels, bad chords, fractions, tuplets, repeats, decorations and
  other rejected forms.
- The compiler accepts some meters and keys that the strict helper rejects.
- A final bar that has a chord plus a rest is treated as a clean stop bar, so
  the separate `Z|` stop bar is not added.
- The standards file tells the reader to run `plumbing/...` and `generate.py`
  as if they live in this repository. They live in the downstream YuE2 host
  project. This skill needs its own validation section.
- `references/blueprint_schema.md` already says section comments write
  `% <kind>`, but the compiler writes `% <id>`. One of them is wrong.

After 0.3.23 the compiler writes only the strict native form, the validator
checks the same closed rules, the corrected standards file ships inside the
skill as `references/score_standards.md`, and the docs tell one story.

No musical decision changes: no form rule, bar box, rhythm choice, pitch
choice, second-voice rule, threshold, target or package slot changes. This is
a format-correctness release.

---

## 1. Review findings

### 1.1 The standards document itself

Checked against `abc_tools.py`, `generate.py`, `instrumentalize_scores.py` and
`melody_score.py` in `arabmaqamrock`. The minimal score in §4 passes
`abc_tools.py inspect`; `assets/example_song.abc` passes `inspect` but fails
`instrumentalize_scores.py`.

| Where | Finding | Fix in this plan |
|---|---|---|
| Scope header and §6 | Says "in this repository" and gives `plumbing/yue2_instrumental/abc_tools.py`, `generate.py`, `plumbing/instrumentalize_scores.py`, `plumbing/melody_score.py`. None of those files exist in abc_score_composer; they are downstream host tools. | Split §6 into "In this skill" (our `validate_and_inspect.py` native check) and "Downstream host checks" (clearly marked as outside the pack). |
| §1 key list (line 39) | Calls `Cb`/`Abm` "double-accidental key spellings". They are seven-flat key names. The helper's allowed set is 15 major and 15 minor spellings (`Cb`..`C#`, `Abm`..`A#m`); `G#` major or `Fb` major are rejected. | Correct the wording and list the allowed range; say other tonic spellings are rejected. |
| §1 meter (line 33) | Says denominator is a positive power of two; the helper also caps it at 1024. | Add the 1024 cap. |
| §1 section labels (lines 59–61) | Correctly says `% verse_1` is rejected by the strict instrumental converter. It should also say `generate.py`'s `lyrics_from_score` strips trailing digits, so passing `generate.py` is not proof the section labels are legal. | Add that distinction; keep the exact seven-label vocabulary. Note `pre-chorus` is its own label (not folded into `chorus`). |
| §1 lines 68–75 | Inline `[K:...]` rules are correct. Clarify the converter accepts an inline key change at a bar start and rejects one inside a bar. | Tighten wording only. |
| §2 item 1 (final rest) | Says use `Z|` in the last bar of both voices, while §1 says a rest carrying a chord cannot be compressed into `Z`. The cases collide when the last musical bar is `"Dm"z32` in Vocal. | State the one rule: the score ends with a pure full-bar rest in both voices; if the last musical bar is a rest carrying a chord, append a separate `Z|` stop bar in both voices. |
| §2 item 8 heading | "Polyphony or voice overlap" sounds like cross-voice overlap is forbidden. Only overlap inside one voice is forbidden; Vocal/Ins overlap is allowed and resolved by the instrumental converter's documented priority. | Retitle "Polyphony or overlap inside one voice" and say cross-voice overlap is allowed. |
| §5 pickups row | Says "choose a short pickup measure". The helper rejects any bar whose duration is not the active meter. | Fix: pad the pickup bar with rests to the active meter, or give that group an explicit shorter `M:`; never leave a short or overfull bar. |
| §5 ending row | Needs the same stop-bar rule as §2 item 1. | Match §2 wording. |
| §6 second check (`generate.py --dry-run`) | Correct that `generate.py` is more lenient and can size standalone `[K:...]` lines or multiple music lines per voice. It does not validate full native syntax, tunefulness or all bad tokens. | State exactly what that dry run checks (tags, length/cap, final rest) and keep `abc_tools inspect` as the structural check. |
| §4 minimal score | Verified valid with `abc_tools.py inspect`; it has no blank lines, uses empty `T:`, and ends with `Z|`. | Keep as is; add the local validation command once §6 is split. |

### 1.2 This repository against the standards

| # | Finding | Evidence | Fix |
|---|---|---|---|
| 1 | **Section comments break the strict instrumental converter.** Compiler writes `% <section id>` (`% verse_1`, `% chorus_2`, `% interlude_1`). The converter accepts only `intro`, `verse`, `pre-chorus`, `chorus`, `bridge`, `interlude`, `outro`, `instrumental`. | `scripts/compile_abc.py:1201`; `assets/example_song.abc` fails `instrumentalize_scores.py` with `ValueError: Unknown section label: verse_1`. `references/blueprint_schema.md:59` already says `% <kind>`, contradicting the code. | Emit the canonical kind label in `song.abc`. Keep exact ids in `song.report.json` and the validation copy. Map aliases (`prechorus` -> `pre-chorus`, `instrumental` -> `interlude`, `silence` -> `outro`) and reject unknown kinds. Fix `arrange.py`'s `_section_kind`, which currently classifies `pre-chorus` as `chorus` because "chorus" is a substring. |
| 2 | **Chord vocabulary differs from YuE2.** Compiler accepts `9`, `m9`, `maj9`, `5` (all rejected by `abc_tools.py`'s chord regex) and rejects `m(maj7)` (accepted by the helper). Root regex allows only one `#`/`b`, not `bb`/`##`. | `scripts/compile_abc.py:38-43` vs `abc_tools.py:QUALITIES` and `PITCH_NAME`. | Use the exact 15 native qualities: `""`, `m`, `dim`, `aug`, `7`, `maj7`, `m7`, `dim7`, `m7b5`, `sus4`, `sus2`, `6`, `m6`, `7sus4`, `m(maj7)`; allow `bb`/`##` in root and slash bass; update the `bad_chord` message and docs; add acceptance/rejection tests. |
| 3 | **Accidentals can sound wrong under the native convention.** `spell_midi` emits a bare letter when the pitch equals the key-signature default, even if an earlier note in the same bar altered that letter (possibly in another octave). YuE2 propagates accidentals by letter across octaves. Our `_parse_bar` tracks `(letter, octave)`, so it cannot see the mismatch. | `scripts/abc_common.py:130-180` (`spell_midi`), `scripts/abc_common.py:521-608` (`bar_acc[(letter, octave)]`), standards §1 line 98. | Track native per-bar accidental state by letter in the renderer and write an explicit accidental whenever a bare letter would be read differently (including restoring the key-signature default after an accidental). Align `_parse_bar` to the native letter-wide state. Tests for sharp and flat keys, octave crossings and cross-bar ties. |
| 4 | **Header and meter guards are looser than the helper.** `parse_meter` accepts any positive denominator (e.g. `4/3`) and no 1024 cap. `parse_key` normalizes unknown tonics (e.g. `G#` major) to an empty signature instead of rejecting them. `tempo = int(...)` accepts `0` or negative. | `scripts/compile_abc.py:107-119, 712-715`; helper `meter_value` and `KEYS`; standards §1 lines 33, 35, 39. | Validate meter (positive numerator, power-of-two denominator <= 1024), key (allowed 15 major/15 minor spellings after normalization), and positive integer tempo at compile time; use one shared meter check in `paper.py`, `song_budget.py`, `arrange.py`, `lyric_duration.py` and `write_ins.py` so a bad value fails early with `[bad_meter]`/`[bad_meta]`. |
| 5 | **`native_format_errors` misses most strict-helper rejections.** It skips blank lines instead of rejecting them, does not check section labels, chord vocabulary, chords in `Ins`, fractions, tuplets, slurs, grace notes, decorations, note stacks, broken rhythm, repeats, `w:`/`W:`, `%%`, `P:`/`R:`, standalone `[K:]` lines, tie resolution, rest ties, key/meter validity or MIDI range. | `scripts/abc_common.py:773-862` vs `abc_tools.py:parse` and standards §1–§2. | Port the closed rules into `native_format_errors` (stdlib only; no dependency on the sibling repo). Keep external bare ABC failures as informational notes and compiled-track failures as errors, as today. Add one negative test per rejected feature plus positive fixtures. |
| 6 | **A final chord+rest bar suppresses the stop bar.** `full_bar_rest` strips quoted chords, so `"Dm"z32` in Vocal and `Z` in Ins counts as a clean ending and no extra `Z|` bar is appended. | `scripts/compile_abc.py:1195-1200, 1292-1305`. | Treat only a pure full-bar rest (`Z`/`z` with no chord) as the stop bar in both voices; if the last musical bar carries a chord, append the separate `Z|` stop group. Update `file_bars`/`file_seconds` and add a test. |
| 7 | **The standards file is not in the skill pack.** Composer and validator have no local reference; `references/blueprint_schema.md` is the only native mention and one sentence is already stale. | `install.sh` allowlist; `docs/WORKFLOW.md` file map; tests assert 52 skill files. | Add `references/score_standards.md` (corrected copy), update the allowlist, docs, file-map counts and artifact tests. Pack becomes 53 skill files + 3 agent cards (14 assets, 12 references, 26 scripts). |
| 8 | **Live docs still tell the 0.3.22 story and some native prose is stale.** | `README.md`, `docs/CONTEXT.md`, `docs/WORKFLOW.md`, `docs/DECISIONS.md`, `references/metrics.md`, `references/gates.md`, `references/package.md`. | W4 rewrite; archive `docs/PLAN_0.3.22.md`; point live docs at `docs/PLAN_0.3.23.md` and the new reference. |

---

## 2. Decisions

**D1. Adopt the corrected standards as an installed reference.** Copy
`local_workspace/score_standards.md` to `references/score_standards.md` with
the §1.1 corrections. It is the single description of the YuE2 native dialect
in this skill. The installed pack becomes 53 skill files (14 assets, 12
references, 26 scripts) plus 3 agent cards.

**D2. Native section comments use only the canonical label vocabulary.**
`compile_abc.py` writes `% intro`, `% verse`, `% pre-chorus`, `% chorus`,
`% bridge`, `% interlude` or `% outro` in `song.abc`. Exact ids (`verse_1`,
`chorus_2`) stay in `song.report.json` and the validation copy (the validation
copy is a work file, not a YuE2 score). Normalize from section kind with:
`prechorus`/`pre chorus` -> `pre-chorus`, `instrumental` -> `interlude`,
`silence` -> `outro`; unknown kinds fail `bad_section`. Fix
`arrange._section_kind` so `pre-chorus` is not caught by the `chorus` substring
check. This supersedes the 2026-12-19 decision that the runtime ABC writes
exact section ids.

**D3. Align the chord grammar with YuE2 exactly.** Use the 15 native qualities
listed in §1.2 #2, double-accidental roots and slash basses, and reject
everything else with `[bad_chord]` naming the exact accepted list. Do not
normalize or simplify an unsupported chord silently. `mine_corpus.py` keeps
its source-analysis grammar because it reads the corpus, not emitted scores.

**D4. Make accidentals explicit and match native parsing.** The renderer
tracks per-bar accidental state by letter (all octaves) and emits `^`, `_`,
`=`, `^^` or `__` whenever the target pitch differs from what a bare letter
would sound under the native convention. The shared parser uses the same
letter-wide state. The sounding pitches do not change; only ambiguous spellings
gain explicit signs. Cross-bar ties keep the held pitch.

**D5. Fail early on non-native header values.** `parse_meter` accepts only a
positive numerator and a power-of-two denominator up to 1024. Output keys must
be one of the 15 standard major or 15 standard minor spellings; modal input
may still be normalized to its plain key before the check. Tempo is a positive
integer. The same meter check is used by the brief/arrangement/budget/write_ins
entry points so a bad meter cannot reach the compiler.

**D6. The native-format check is closed and matches the helper.** Extend
`abc_common.native_format_errors` to reject every form listed in standards §1
and §2, including bad section labels and chords, chord symbols in `Ins`,
blank lines, trailing text, fractions, tuplets, grace notes, slurs, decorations,
stacks, repeats/endings, `w:`/`W:`, `%%`/directives, `P:`/`R:`, duplicate
fields, standalone `[K:]` lines, invalid meters/keys/tempos, ties into rests,
unresolved ties and out-of-range MIDI. No sibling-repo import. It stays
stdlib-only. Compiled scores treat any error as a `native_format` failure;
external bare ABC notes stay informational.

**D7. Final stop bar is a pure rest in both voices.** A last musical bar that
is a chord plus a rest still gets a separate `Z|` stop group in both voices.
`full_bar_rest` used for the stop-bar decision must not strip chords.

**D8. Update the whole current story in one pass.** Rewrite the live docs for
0.3.23, document the new reference and counts, update the stale
`blueprint_schema.md` sentence, move `docs/PLAN_0.3.22.md` to
`docs/archive/PLAN_0.3.22.md`, and add/refresh `docs/DECISIONS.md` rows,
marking the 2026-12-19 exact-section-id row superseded.

**D9. Release 0.3.23.** Bump `VERSION`, `SKILL.md` metadata and
`assets/craft_thresholds.json` to `0.3.23`. Add the changelog entry. Rebuild
the four artifacts and the template from the final tree. `dist/` keeps only
the 0.2.23 pair and the three 0.3.23 artifacts; `docs/templates/` keeps only
`abc-song-template-0.3.23.zip`. Full suite green twice without `abc2midi`,
fast-forward merge to `main`, tag and push `v0.3.23`.

---

## 3. Workstreams

Each workstream is one commit, pushed, with `PROGRESS.md` in the same commit.
Targeted tests run before each commit; the full suite runs twice at W5.
Doc/code changes that alter compiler output update their fixtures in the same
commit.

### W0 — baseline and plan

**Files:** `docs/PLAN_0.3.23.md`, `PROGRESS.md`.

**Change:** create `release/0.3.23` from `main` at `b2f25ff`; tag and push
`pre-0.3.23`; write this plan and the new progress page.

**Tests:** inherited 0.3.22 baseline; no code change.

**Done when:** branch, plan and baseline tag are pushed. **Checkpoint:** C0
`pre-0.3.23`.

### W1 — corrected standards reference and pack metadata

**Files:** `references/score_standards.md` (new), `install.sh`,
`docs/WORKFLOW.md`, `README.md`, `docs/CONTEXT.md`, `tests/test_install.py`,
`tests/test_live_docs.py`, `PROGRESS.md`.

**Change:** execute D1. Add the reviewed standards file with the §1.1 fixes
(scope, key list, meter cap, section-label nuance, final-rest rule, pickup
wording, overlap heading, split §6). Add its allowlist entry and file-map row;
update counts to 53 skill files + 3 agents (14 assets, 12 references, 26
scripts).

**Tests:** install allowlist/list count, artifact truth (bundle contains the
new reference and matches repo bytes), workflow-map count test.

**Done when:** the new reference is installed and counted everywhere; targeted
tests green. **Checkpoint:** C1 `v0.3.23-rc1`.

### W2 — compiler output conformance

**Files:** `scripts/abc_common.py`, `scripts/compile_abc.py`,
`scripts/arrange.py`, `scripts/write_ins.py`, `scripts/paper.py`,
`scripts/song_budget.py`, `scripts/lyric_duration.py`,
`assets/example_song.abc`,
`tests/fixtures/golden_0_2_8/example/song.abc`,
`tests/fixtures/golden_0_2_8/form/song.abc`, `tests/test_native_format.py`,
`tests/test_roundtrip.py`, `tests/test_errors.py`,
`tests/test_intra_bar_chords.py`, `tests/test_meter_per_bar.py`,
`tests/test_arrangement.py`, `tests/test_intake_kinds.py`,
`tests/test_e2e_acceptance.py`, `tests/test_defaults_golden.py` (only if
fixtures move), plus any new tests for the changed compiler rules, `PROGRESS.md`.

**Change:** execute D2, D3, D4, D5 and D7.
- Canonical section comments in `song.abc`; exact ids in report/validation;
  fix `pre-chorus` classification and alias mapping in `arrange.py`; reject
  unknown kinds.
- Native chord list, double-accidental roots/basses, exact `bad_chord` text.
- Explicit accidentals under native letter-wide state in renderer and parser.
- Strict meter/key/tempo guards shared across entry points.
- Pure-rest stop-bar rule.
- Update `assets/example_song.abc` comments to canonical labels; update the
  frozen golden `song.abc` files for the intentional comment change. No sounding
  note, bar count or tempo changes in the examples.

**Tests:** targeted compiler, native-format, roundtrip, chord, meter, golden,
arrangement and acceptance tests. Add cases that a naive per-octave accidental
case now renders explicitly and sounds the same under the helper's rules.
Also run `abc_tools.py inspect` manually on the regenerated example when the
sibling helper is available (not a test dependency).

**Done when:** generated `song.abc` uses canonical labels, native chords and
unambiguous accidentals; `assets/example_song.abc` passes both
`abc_tools.py inspect` and `instrumentalize_scores.py`; targeted tests green.
**Checkpoint:** C2 `v0.3.23-rc2`.

### W3 — strict native validation

**Files:** `scripts/abc_common.py`, `scripts/validate_and_inspect.py`,
`tests/test_native_format.py`, `tests/test_score_standards.py` (new),
`tests/test_integration.py`, `tests/test_honest_metrics.py` (native notes if
affected), `PROGRESS.md`.

**Change:** execute D6. Implement the closed native-format checks in
`abc_common.native_format_errors`; keep the existing compiled-score gate and
external-file informational behavior. Update the validation card/JSON wording
if needed; no new threshold, target or gate type (`native_format` already
exists). Add negative/positive fixtures covering every rejected feature in the
standards and a test that `assets/example_song.abc` and a freshly compiled
song have no native errors.

**Tests:** targeted validator/native tests; confirm the validator fails a
compiled score with an injected bad label/chord/fraction while an external ABC
still reports informational notes.

**Done when:** the repo check matches the strict helper's closed rules;
targeted tests green. **Checkpoint:** C3 `v0.3.23-rc3`.

### W4 — one current story: docs, references and rot sweep

**Files:** `SKILL.md`, `agents/*.md`, `references/*.md` (including
`blueprint_schema.md`, `gates.md`, `metrics.md`, `arrangement.md`, `package.md`,
`score_standards.md`), `docs/WORKFLOW.md`, `docs/CONTEXT.md`,
`docs/DECISIONS.md`, `docs/ROLES.md`, `README.md`,
`docs/PLAN_0.3.22.md` (move to `docs/archive/PLAN_0.3.22.md`),
`tests/test_live_docs.py`, `tests/test_skill_md_contract.py`,
`tests/test_reading_load.py`, `tests/test_roles_contract.py`,
`tests/test_workflow_short.py`, `tests/test_metrics_doc.py`,
`tests/test_style_truth.py`, `tests/test_inputs_page.py`,
`PROGRESS.md`.

**Change:** execute D8. Rewrite the native score descriptions: canonical
section labels, exact chord vocabulary, accidental rule, stop bar, native
validation, reference pointer and pack counts. Update `blueprint_schema.md`
section-kind text and `bad_chord` help. Mark the 0.3.19/0.3.22 statements that
are superseded (exact section ids; pack size; plan pointer) and add the 0.3.23
decision rows. Move the 0.3.22 plan to the archive. Read every changed doc top
to bottom for rot, contradiction and confusion before commit.

**Tests:** doc/pointer/contract/install/workflow tests. Grep live pages for
`% verse_1` as the emitted form, old 52-file counts, old chord qualities
(`maj9`, `m9`, `5` as accepted), and `plumbing/`/`generate.py` paths presented
as files in this repo.

**Done when:** live docs describe 0.3.23 and the native dialect without
contradiction; no dead pointer; targeted tests green. **Checkpoint:** C4
`v0.3.23-rc4`.

### W5 — release 0.3.23

**Files:** `VERSION`, `SKILL.md` (version), `assets/craft_thresholds.json`,
`CHANGELOG.md`, `docs/PLAN_0.3.23.md` (status/checkpoints), `README.md` (dist
section if not already final), `dist/abc-score-writer-0.3.23.skill`,
`dist/abc-score-writer-0.3.23.zip`,
`dist/abc-score-writer-0.3.23-claude.skill`, old 0.3.22 dist/template files
(delete), `docs/templates/abc-song-template-0.3.23.zip`, `PROGRESS.md`,
`assets/PROVENANCE.md` only if current hashes require it.

**Change:** execute D9. Bump versions; add the 0.3.23 changelog entry; build
all four artifacts and the template from the final tree; verify `dist/` holds
only the 0.2.23 pair and the three 0.3.23 artifacts and `docs/templates/` only
the 0.3.23 template; run the full suite twice without `abc2midi`; merge
`release/0.3.23` fast-forward into `main`, push, tag and push `v0.3.23`. Do
not claim green twice unless it actually ran twice.

**Tests:** full suite twice without `abc2midi`; artifact truth, dist truth,
template workspace, release version and source-archive tests.

**Done when:** versions, docs and artifacts agree; full suite recorded; merge
and tag pushed. **Checkpoint:** C5 `v0.3.23`.

---

## 4. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** `git switch -c release/0.3.23` from `main`
at `b2f25ff`; tag the base `pre-0.3.23`; push branch and tag.

**2. One commit per workstream item.** Message:
`W1: native standards reference and pack counts [suite: targeted green]`.
Split only if a change genuinely spans two ideas. Never one big commit at the
end.

**3. Push after every commit.** `git push -u origin release/0.3.23`. Wrap
network commands in a timeout shorter than the tool timeout, for example
`GIT_TERMINAL_PROMPT=0 timeout 90s git push origin release/0.3.23`. A step that
is not pushed is not done.

**4. Green at every checkpoint.** Run targeted tests for the workstream before
its commit. Run the full suite twice at the final checkpoint without `abc2midi`
and record the exact result. Intermediate commits may be red only for the not
yet rebuilt release artifacts, and the message names that expected failure; do
not claim a full-suite pass that did not happen.

**5. `PROGRESS.md` in the same commit.** Keep `Branch`, `Plan`, `Base`,
`Last updated`, `Tests`, `Last` and `Next` accurate. Name the last item, next
item, suite result and any open question.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.
Do not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of the
shared branch. A wrong commit is fixed by a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after
every step run
`git bundle create ../abc-score-writer-<item>.bundle --all`. Do not start a
push or fetch in the background.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `16_work/history`, `__pycache__`, `local_workspace/`, audio, or
test-created `budget.json`/dist drift. The release binaries that belong are the
five files in `dist/` (0.2.23 pair + 0.3.23 three) and one template in
`docs/templates/`.

**10. Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch + plan/progress | `pre-0.3.23` |
| C1 standards reference | W1 | `v0.3.23-rc1` |
| C2 compiler output | W2 | `v0.3.23-rc2` |
| C3 strict validation | W3 | `v0.3.23-rc3` |
| C4 docs | W4 | `v0.3.23-rc4` |
| C5 release | W5 | `v0.3.23` |

**11. No signature between steps.** The plan is approved once §2 is approved.
Run W0 to W5 without asking between workstreams or commits. Stop only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §2;
3. a push you cannot fix;
4. the release tag.

A question answerable from the plan or the code is answered there, written
into `PROGRESS.md`, and the work continues.

**Stop rule for a session.** If context is nearly used, finish the current
commit, run the targeted/full suite, push, and write the next item into
`PROGRESS.md`. Never stop with a half-edited file and no commit.

---

## 5. Execution order

W0 baseline → W1 corrected standards reference → W2 compiler output
conformance → W3 strict validation → W4 docs rewritten for one current story
→ W5 release build, full suite twice, merge to `main`, tag and push `v0.3.23`.

W1 is independent of the code changes. W2 and W3 both touch `abc_common.py`;
W2 first changes output and parser state, then W3 closes the validator. W4
documents both. W5 builds and releases.

---

## 6. Out of scope

- Any change to music behavior: form/bar boxes, pitches, rhythms, second-voice
  rules, craft thresholds, style targets, waivers or numeric verdicts.
- Adding a new gate type, taste gate, score or target. The existing
  `native_format` gate only becomes honest; `bad_chord`/`bad_meter` remain
  schema gates.
- Changing melody/fill/ins/brief/arrangement schemas or required package slots.
- Vendoring `abc_tools.py`, `generate.py`, `instrumentalize_scores.py` or
  `melody_score.py`; implementing their closed rules in this repo's own check.
- Changing the downstream `arabmaqamrock` repository or its converter.
- Rebuilding corpus data, changing `abc2midi` behavior, or adding audio.
- LLM end-to-end runs in CI; the owner runs sessions.

---

## 7. Definition of done

- [x] `references/score_standards.md` is in the skill pack, installed, counted
      (53 skill files + 3 agent cards), and its §1.1 errors are corrected.
- [x] `song.abc` section comments use only the seven-label vocabulary;
      `pre-chorus` is its own label; exact section ids remain in
      `song.report.json` and the validation copy; unknown kinds fail.
- [x] The compiler accepts exactly the YuE2 chord vocabulary (including
      `m(maj7)` and double-accidental roots/basses) and rejects the rest with
      the exact accepted list.
- [x] Compiler output is unambiguous under letter-wide accidental propagation
      in both directions and across octaves; `_parse_bar` matches; tests cover
      sharp and flat keys and cross-bar ties.
- [x] Non-native meters (non-power-of-two or >1024), non-standard output keys
      and non-positive/non-integer tempos fail early with named errors.
- [x] `native_format_errors` rejects every unsupported construct in the
      standards; compiled output with any such error fails validation; external
      bare ABC notes stay informational.
- [x] A final chord+rest bar gets a separate `Z|` stop group in both voices;
      pure-rest endings do not; `file_bars`/`file_seconds` tests cover both.
- [x] `assets/example_song.abc` passes `abc_tools.py inspect` and, when the
      sibling converter is available, `instrumentalize_scores.py`; golden
      fixtures and example assets match the new canonical comments.
- [x] Music behavior tests and goldens differ only in those intentional
      technical edits; no threshold, target, schema or package slot changed.
- [x] Live docs rewritten for 0.3.23; `docs/PLAN_0.3.22.md` archived;
      decision rows added and superseded rows marked; changed docs pass the
      rot/contradiction/confusion read.
- [x] `VERSION`, `SKILL.md` metadata and `assets/craft_thresholds.json` are
      `0.3.23`; CHANGELOG has 0.3.23; `dist/` holds only the 0.2.23 pair plus
      the three 0.3.23 artifacts; template is 0.3.23; artifact/dist truth passes.
- [x] Full suite green twice without `abc2midi`; `PROGRESS.md` names last and
      next; every commit pushed; merge to `main` fast-forward and tag `v0.3.23`
      pushed.

---

## 8. Decision rows

Add these to `docs/DECISIONS.md` at release and mark old rows superseded.

| Date | Decision | Status |
|---|---|---|
| 2026-12-22 | **Adopt `references/score_standards.md` as the installed source of truth for the YuE2 native dialect**; correct its wording and split local vs downstream validation | proposed |
| 2026-12-22 | **`song.abc` uses canonical section labels only** (`intro`, `verse`, `pre-chorus`, `chorus`, `bridge`, `interlude`, `outro`); exact ids stay in report and validation copy; supersedes the 2026-12-19 exact-section-id-in-runtime-ABC row | proposed |
| 2026-12-22 | **Chord grammar equals YuE2's native list** (drop `9`/`m9`/`maj9`/`5`; add `m(maj7)`; allow `bb`/`##` roots and basses); unsupported chords fail, never normalized | proposed |
| 2026-12-22 | **Explicit accidentals and letter-wide per-bar state** in compiler output and parser; no sounding pitch changes, only unambiguous spelling | proposed |
| 2026-12-22 | **Strict header and native-format validation** mirrors the strict helper's closed rules in `abc_common`; external ABC notes stay informational; existing `native_format` gate only | proposed |
| 2026-12-22 | **Final bar is a pure rest in both voices**; a final chord+rest bar gets a separate `Z|` stop group | proposed |
| 2026-12-22 | **0.3.23 release:** pack has 53 skill files + 3 agents; version/docs/four artifacts/template updated; full suite green twice without `abc2midi`; merge `main`, tag `v0.3.23` | proposed |
