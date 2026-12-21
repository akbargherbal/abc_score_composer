# Implementation Plan — 0.3.12: the arrangement step

**Date:** 2026-12-17
**Status:** built; W0–W3 complete, release artifacts verified, tag `v0.3.12`.
**Base:** `release/0.3.12`, branched from `release/0.3.11` at `29f80c8`.
The baseline tag is `pre-0.3.12`.
**Source:** the v0.3.11 score/critique conversation in
`local_workspace/v0311/conversations-000.zip`, its output `claude_out.zip`,
the reference score `kurd_982e3dca.abc`, and the recovered prototype in the
conversation's last turn.
**One sentence:** recover the prototype arrangement/audit tools Claude started,
finish them inside `abc-score-writer`, and make the default loop plan a real
piece (verses, chorus lift, interludes, an instrument voice) before it writes
notes.

---

## 0. In plain words

v0.3.11 is accurate. It keeps the maqam, counts syllables and stays under the
time limit. The owner still preferred the reference score. The reference had
a real shape: intro, verses, a lifted chorus, a bridge, interludes, a second
voice that actually plays, and shorter vocal phrases with room to breathe.
Our default loop took its form from the lyric tags. The lyric had no chorus
tag, so there was no chorus; the instrument voice was silence by default, and
the style words "epic", "symphonic metal", "massive choir" and "electric oud"
only sat in a ledger.

Claude diagnosed the five gaps, then started a new set of tools in
`/tmp/abc-song-arranger`: `arrange.py` plans the form and tempo before the
skeleton; `sketch_melody.py` drafts a shaped melody; `write_ins.py` writes the
second voice into the fill; `audit_score.py` measures the result against the
reference feel. It stopped mid-run after the new score passed 8/8 feel rows,
before writing the skill sheet, references, benchmark profile, budget
integration, tests and release.

0.3.12 recovers those scripts, fixes the bugs found in their run, adds the
missing asset and documentation, folds the tools into the one
`abc-score-writer` skill, updates the default loop, and tests the deterministic
pipeline from a saved lyric to a packaged score without calling an LLM.

---

## 1. What the review found

Checked against the archived conversation, the archived outputs, the reference
score, and the v0.3.11 tree at `29f80c8`.

| Finding | Evidence |
|---|---|
| The default form follows lyric tags | `SKILL.md` step 3 runs `intake_lyrics.py --default-form`. A lyric tagged Intro/Verse/Verse/Verse/Outro has no chorus and no instrumental interlude. |
| Five gaps in the v0.3.11 skill | Claude's diagnosis in message 7: default form, style words allowed to disappear, duration tools push vocal fill, blank instrument voice, soft style reports. |
| Reference feel beats the old score | `audit_score.py` on `kurd_982e3dca.abc`: 29% instrumental bars, 3 interludes, 7/8 feel rows. Old `antara` score: 1% instrumental, no interludes, 2/8 feel rows. |
| The prototype works on the deterministic engine | Recovered scripts ran on the saved Antara lyric: 126 bars, 291 s at 104 BPM, 9 sections, 3 choruses, 2 interludes, 22% instrumental bars, 8/8 feel rows and 100% maqam fit. |
| What Claude had not finished | `SKILL.md` and references were never written; `assets/benchmark_profile.json` was named but missing; `budget.json` was not written by `arrange.py`, so `package_out.py` refused the package; the style ledger was edited by hand in the shell; no tests existed. |
| Bugs in the prototype | `audit_score.py` counted a `Z` bar twice before the mid-run fix; cadence order was patched; `hard_fail` checks only the first file; `arrange.py` `build_blocks` breaks on very short lyrics; `arrange.py` did not record its tempo assumption; `write_ins.py` only understands 4/4; the compiler adds a trailing rest bar when the outro ends on a note. |
| Existing real tests pass | Baseline suite: 624 passed, 7 skipped, 20 subtests passed (without `abc2midi`). |

---

## 2. What changes

| Piece | From (0.3.11) | To (0.3.12) |
|---|---|---|
| Form | `intake_lyrics.py --default-form` always mirrors the lyric tags | `arrange.py suggest` drafts `arrangement.json` from the style/brief and the time limit; `arrange.py apply` re-tags only `lyrics_working.txt` (words untouched), writes `form_plan.json`, `intake.json`, `blueprint_skeleton.json`, updates `brief.json` tempo and the recorded shorter-line trade, and ensures `budget.json` exists. `--default-form` stays as the literal-tag fallback. |
| Preset choice | none | `--preset auto` (default) picks `epic_arc` when the brief asks for a lift, call/response, choir or epic band; `plain` otherwise. `--preset epic_arc` and `--preset plain` can be forced; the draft `arrangement.json` can be edited before `apply`. |
| Length choice | budget card offers one trade | `arrange.py suggest` tries the richest plan first and the slowest tempo in range that fits inside the owner's limit. `apply` records the `shorter_line` trade with exact `line_bars` and beats-per-syllable cost, and records the chosen tempo in `assumptions`. |
| Melody | model writes `melody.json` from scratch | `sketch_melody.py` writes a complete `melody.json` draft: one pitch per syllable, maqam degrees, register arc, sadr/ajuz cadences, reciting repeats and two-note tarab turns. The model may overwrite any line; it never edits ABC. |
| Second voice | `author_fill.py` leaves every instrument bar `rest` | `write_ins.py` runs after `author_fill.py`: taqsim lead-in/tail, answers at line ends, gallop growing by section, full interlude patterns, and a final rest bar. It writes only the `ins` cells and stays inside the maqam. |
| Audit | soft craft rows in the inspector | `audit_score.py` compares one or more scores against `assets/benchmark_profile.json`: HARD (duration, maqam fit, tonic ending) and FEEL (chorus lift, interludes, instrumental share, vocal movement, instrument range and scale tones, instrument in interludes, instrument under vocal). It is a report tool; `package_out.py` still gates only mechanical errors. |
| Style ledger | `check-brief` validates rows; vague rows pass | The composer updates scheduled/adapted rows and targets to the arranged section ids after `apply`. `audit_score.py --brief` prints a `STYLE` warning for any dropped word or a row with no recorded delivery. |
| Skill boundary | one skill | The recovered tools live inside `abc-score-writer` under `scripts/`, with `references/arrangement.md` and the benchmark asset in the runtime allowlist. There is no second skill to trigger. |
| Docs and agents | default loop ends at `--default-form` + manual melody | `SKILL.md` stays under 12,000 chars and 9,000 UTF-8 bytes; `agents/composer.md`, `agents/interpreter.md`, `README.md`, `references/package.md` and `references/vocal_craft.md` describe arrange → sketch → fill → instrument → compile → audit → package. |
| Version and artifacts | 0.3.11 | 0.3.12; `VERSION`, frontmatter, changelog, decision log, dist `.skill`, `.zip`, `-claude.skill` and the template workspace are rebuilt. |

---

## 3. Decisions

**D1. Plan the form from the style and the brief before the skeleton.** The
default step is `arrange.py`, not `--default-form`. `--preset auto` reads the
brief's style ledger and targets: if it carries `chorus_lift`, `call_response`,
or words for choir, epic, symphonic, metal, electric oud, belting or backing
voices, the preset is `epic_arc` (intro, verses, three choruses, two interludes,
outro); otherwise `plain` (intro, verse, outro). `arrangement.json` is a draft
the composer may edit before `apply`. `--default-form` remains for a form that
must match the lyric tags exactly.

**D2. Richest fitting plan, slowest fitting tempo, one explicit trade.**
`arrange.py suggest` searches the plan knobs from rich to lean and, inside the
first plan that fits the owner's limit with a 2% margin, chooses the slowest
tempo in the given range. `apply` records the chosen tempo in
`assumptions` when it changed the brief. Every line shorter than its scan floor
is written into `duration.trade` as a `shorter_line` with exact `line_bars`
and cost. When the owner gave a hard limit above the lyric-derived ceiling, the
arranged brief uses that limit as `ceiling_seconds` and records a
`shorter_line` trade whenever any line is shortened; `budget.json` keeps the
lyric-derived numbers and the reason explains the instrumental room. No line
is cut silently.

**D3. The deterministic sketch is a draft, not the composer.** `sketch_melody.py`
produces a valid `melody/1` file for every sung line: one pitch per scanned
syllable, degrees inside the maqam, a low intro/verse register, each chorus
higher than the last, a sadr ending open and an ajuz ending on the tonic, a
step limit with phrase-head leaps, and a share of two-note turns. The model may
overwrite any line in `melody.json`; it never hand-writes ABC. The draft makes
a weak model's first pass shaped like the reference; the model still owns the
phrase.

**D4. The second voice is a step, not an afterthought.** `write_ins.py` is part
of the default loop after `author_fill.py`. It gives instrumental sections a
full pattern (taqsim, gallop, 16th-note runs, sequence, cadence), gives the
last bar of each sung line an answer figure, thickens the gallop from verse 2
to the final chorus, and ends the outro with a full-bar rest so the compiler
does not append a surprise bar. The patterns are written for 4/4; another
meter exits with a clear message and the composer writes that voice by hand.
Every note is a maqam degree and every bar sums exactly.

**D5. The audit is a report with a fixed benchmark profile.** `assets/benchmark_profile.json`
holds the HARD/FEEL bands: duration margin, maqam fit, tonic ending, chorus
lift, interlude count, instrumental share, average vocal note, instrument range
and pitch classes, interlude notes and instrument-under-vocal share. The
reference score measures 7/8 FEEL rows and the old vocal-only default 2/8; the
new deterministic pipeline must reach 8/8 in the regression test. `audit_score.py`
prints one column per score and exits 1 if any file fails a HARD row; it is not
read by `package_out.py`, so delivery still follows the mechanical gate policy
in `references/gates.md`.

**D6. The style ledger names the arrangement sections.** After `apply`, the
composer updates `style_terms` rows that were vague ("the second voice carries
it") to `scheduled`/`adapted` rows naming the section and reason (for example
massive choir → `chorus_3`, symphonic metal/electric oud → `interlude_2`) and
sets the declared `targets` the new score can meet. `check-brief` remains the
validator; `audit_score.py --brief` prints a warning for any dropped word or
row with no recorded delivery. This is advice, never a gate.

**D7. One skill, not two.** The prototype folder `abc-song-arranger` is folded
into `abc-score-writer` as `scripts/arrange.py`, `scripts/sketch_melody.py`,
`scripts/write_ins.py`, `scripts/audit_score.py`, `assets/benchmark_profile.json`
and `references/arrangement.md`. The installer allowlist, the `.skill` bundle,
the claude.ai upload and the template all carry them from one source.

**D8. Finish with tests and a build, no LLM.** The release adds deterministic
unit and end-to-end tests: arrange suggest/apply, word fidelity after re-tag,
budget creation, sketch counts/maqam, instrument fill, compile, audit rows and
package zip. The suite runs twice without `abc2midi`; artifacts are rebuilt and
verified; the release tag is `v0.3.12`. No live LLM run is part of this release.

---

## 4. Workstreams

### W0 — baseline and plan

**Files:** `PROGRESS.md`, `docs/archive/PROGRESS_0.3.11.md`,
`docs/PLAN_0.3.12.md`.

- Branch `release/0.3.12` from `release/0.3.11` at `29f80c8`; tag the base
  `pre-0.3.12` and push branch and tag.
- Run the suite at baseline (624 passed, 7 skipped, 20 subtests passed without
  `abc2midi`).
- Archive the 0.3.11 progress page and write the 0.3.12 progress page.
- Commit the plan and progress page after the baseline tag.

**Done when:** branch and `pre-0.3.12` are pushed; `PROGRESS.md` names 0.3.12
and the next item.

### W1 — recover and finish the arrangement tools

**Files:** `scripts/arrange.py`, `scripts/sketch_melody.py`,
`scripts/write_ins.py`, `scripts/audit_score.py` (all new),
`assets/benchmark_profile.json` (new), `install.sh`,
`tests/test_arrangement.py` (new), `tests/test_install.py` if needed.

**Change:**

- Land the four recovered scripts with their mid-run fixes (bar count in
  `audit_score.py`, cadence after step limit, thin chorus gallop, style warning
  text). Recover them from the conversation's inline files; do not invent a
  second implementation.
- Fix `arrange.py`: default `--preset auto` from the brief; robust line
  distribution for short and odd-length lyrics; step default 1 BPM; record the
  tempo assumption; ensure `budget.json` exists by invoking `song_budget.py`
  when missing; keep re-tagging limited to `lyrics_working.txt` and check words
  with `check_lyrics.py`.
- Fix `write_ins.py`: leave the final outro bar as `rest`; clear error on
  non-4/4; keep idempotent.
- Finish `audit_score.py`: load bands from `assets/benchmark_profile.json`
  (with `--profile` override); check every input file for `hard_fail`, not only
  the first; keep `--json` and `--brief`; warn for dropped words and rows with
  no recorded delivery.
- Add `assets/benchmark_profile.json` with the bands measured in the recovered
  run.
- Add the new scripts and asset to the `install.sh` allowlist so the installed
  tree, `.skill`, claude upload and template all include them.

**Tests:**

- `arrange.py suggest` chooses `epic_arc` for an epic brief and `plain` for a
  plain brief; the rich plan for the 28-line fixture is 126 bars at 104 BPM;
  the arrangement fits the limit.
- `arrange.py apply` preserves the saved words byte-for-byte (tags/layout free,
  word sequence fixed), re-scans, writes form plan/intake/skeleton, records the
  `shorter_line` trade and tempo assumption, ensures `budget.json`, and
  `paper.py check-brief` passes.
- Short/odd lyric counts do not crash and still use every line once.
- `sketch_melody.py`: pitch count equals syllables for every line, degrees are
  in the maqam, choruses lift, ajuz lines end on the tonic, sadr lines open.
- `write_ins.py`: every selected bar sums to the bar length, instrument plays
  in the interludes and under vocal at the intended level, final outro bar is
  a rest.
- `audit_score.py`: reads the profile, returns all HARD/FEEL rows as expected
  for a reference-like fixture or synthetic score, checks all files for hard
  failure, and prints the style warning.

**Done when:** the new tools are installed by `install.sh`, all new tests pass,
and the suite is green.

### W2 — wire the default loop, docs and agents

**Files:** `SKILL.md`, `references/arrangement.md` (new),
`references/package.md`, `references/vocal_craft.md`, `agents/composer.md`,
`agents/interpreter.md`, `README.md`, `tests/test_skill_md_contract.py`,
`tests/test_reading_load.py`, `tests/test_live_docs.py`,
`tests/test_default_mode.py` / `tests/test_workflow_short.py` if their
sentences move, and `tests/test_arrangement.py` end-to-end case.

**Change:**

- `SKILL.md` default loop becomes: save words → scan/budget → arrange
  (`arrange.py suggest` + `apply`, with `--default-form` named as fallback) →
  sketch/edit `melody.json` → `author_fill.py` + `write_ins.py` → compile →
  validate + `audit_score.py` → package. Keep `SKILL.md` ≤ 12,000 chars and
  < 9,000 UTF-8 bytes; move detail to `references/arrangement.md`.
- Write `references/arrangement.md`: `arrangement.json` schema, preset auto
  rule, plan/tempo search, trade record, retag/cue rules, sketch and instrument
  contracts, audit profile and rows, limits (4/4 instrument patterns), and the
  command examples.
- `agents/composer.md` default loop follows the new steps and names the style
  ledger update after arrange. `agents/interpreter.md` tells the interpreter
  to declare lift/choir/instrument words with targets or scheduled rows so
  `arrange.py auto` can see them. Update `README.md` quickstart, default loop,
  song folder, commands and template name.
- Update `references/package.md` and `references/vocal_craft.md` where they
  describe the old default path.
- Add an end-to-end deterministic test from a saved paste through arrange,
  sketch, fill, instrument, compile, validate, audit and package, asserting the
  reference-style feel profile (8/8 FEEL rows) and default zip slots.

**Done when:** docs name the new tools and no dead pointer or stale
`--default-form`-only claim remains; `SKILL.md` reading-load tests pass; the
end-to-end no-LLM pipeline packages.

### W3 — version, release build and tag

**Files:** `VERSION`, `SKILL.md` frontmatter, `CHANGELOG.md`,
`docs/DECISIONS.md`, `docs/CONTEXT.md`, `docs/PLAN_0.3.12.md`,
`PROGRESS.md`, `docs/archive/E2E_0.3.12.md` (new, deterministic evidence),
generated `dist/abc-score-writer-0.3.12*`,
`docs/templates/abc-song-template-0.3.12.zip`.

- Bump `VERSION` and `SKILL.md` frontmatter to `0.3.12`; write the changelog
  entry and the decision rows; update the context page and README template
  references.
- Run `python3 scripts/build_release.py` to build the four artifacts; run the
  dist/artifact/template tests; run the full suite twice without `abc2midi`
  and record the results.
- Do the documentation truth read on every doc changed in this session (rot,
  contradiction, confusion) before pushing.
- Record the deterministic release evidence in `docs/archive/E2E_0.3.12.md`,
  finish `PROGRESS.md`, push, and tag `v0.3.12`.

**Done when:** artifacts exist and match the source; full suite is green twice;
docs are read clean; `PROGRESS.md` says complete; tag `v0.3.12` is pushed.

---

## 5. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL. In this environment the HTTPS push uses the `gh auth
git-credential` helper when the VS Code askpass helper is unavailable.

**1. Branch and baseline first.** Branch `release/0.3.12` from
`release/0.3.11` at `29f80c8`; tag the base `pre-0.3.12`; push branch and tag.
If the tree is dirty, commit it first as `baseline: 0.3.11`.

**2. One commit per workstream item.** Message:
`W1: recover and finish the arrangement tools [suite: green]`. Split only if a
change genuinely spans two ideas. Never one big commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.12`. A step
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
| C0 baseline | branch from `release/0.3.11`, plan/progress | `pre-0.3.12` |
| C1 tools | W1 arrangement/audit scripts, asset, allowlist, tests | `v0.3.12-rc1` |
| C2 default loop and docs | W2 `SKILL.md`, references, agents, README, end-to-end test | `v0.3.12-rc2` |
| C3 release | W3 version, changelog, artifacts, evidence | `v0.3.12` |

**10. No question between steps.** Run W0 to W3 without asking between
workstreams or commits. Stop only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §2/§3;
3. a push you cannot fix;
4. the release tag.

A question answerable from the plan or the code is answered there, written into
`PROGRESS.md`, and the work continues.

**Stop rule for a session.** If the context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

---

## 6. Execution order

1. W0: baseline tag already created; commit plan + progress, push.
2. W1: add recovered scripts + asset + allowlist + tests; fix the prototype
   bugs; run targeted tests and full suite; push and tag `v0.3.12-rc1`.
3. W2: update `SKILL.md`, new reference, agents, README, end-to-end test; run
   docs tests and full suite; push and tag `v0.3.12-rc2`.
4. W3: bump version, changelog, decisions, context, build artifacts, run full
   suite twice, read changed docs, write release evidence and final progress;
   push and tag `v0.3.12`.
