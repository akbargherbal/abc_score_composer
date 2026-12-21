# Implementation Plan — 0.3.19: felt time, phrase review and second-voice character

**Date:** 2026-12-20
**Status:** executed and released. **Owner release decision (post-review):**
merge on release `0.3.19`; `VERSION`, `SKILL.md` metadata and
`assets/craft_thresholds.json` are `0.3.19`; the four `0.3.19` artifacts are
built from the final tree and tag `v0.3.19` is created after the PR merge.
This final decision supersedes the earlier D7 wording about staying on
`0.3.18`.
**Base:** `origin/release/0.3.18` at `ef18b8a` (`v0.3.18`). Branch
`feature/0.3.19-feel` from that baseline; baseline tag
`pre-0.3.19-feel`.
**Release tag:** `v0.3.19` planned after owner review and merge; this PR does
not create the release tag. The existing `0.3.18` artifacts are rebuilt from
the final feature tree because the suite's source-archive truth test compares
them with the tree (`VERSION` itself stays `0.3.18`).
**One sentence:** make room for air before the melody is written, show melodic
and instrument repetition while the composer can still change it, and turn the
existing post-score observations into review questions without adding a new
musical gate.

The findings behind this plan come from one complete run on track
`f9cb7bf5-2b9e-4f2f-a9ed-11f6932851e9` (the owner rated the result 6.5/10)
compared with the extracted reference row. The score passed every mechanical
gate and 4 of 5 craft rows yet sounded like metered recitation: 190 bars at
96 BPM, 236–238 s of a 300 s ceiling, 0.625 s line-end rests, one-bar section
tails, a mostly stepwise melody (89.9% steps, 4.8% repeated notes inside
lines), a second chorus that lost its hook (line similarities 0.50, 0.00,
0.17, 0.93), and six instrument bar strings with one two-note `turn` in 27
bars. The reference used its full 290 s, left a median 2.14 s between sung
lines (40 of 43 gaps at least 1.5 s), returned a recognisable chorus head and
changed its final line, and gave the instrument its own phrases.

---

## 0. In plain words

The skill is good at stopping broken scores. It is weak at helping a composer
notice that a legal score has no air, no hook to remember, and an instrument
that repeats one answer everywhere.

This plan adds four things before the package is sealed:

1. **Air can be planned.** Arrangement sections can book `answer_bars` after
   chosen lyric lines. `arrange options --air-policy couplet|line` shows those
   choices with bars, seconds and ceiling use.
2. **The melody gets a mirror before fill.** `author_fill.py --check` prints a
   phrase review: repeated notes, steps, leaps, step-walk lines and similarity
   of returning lyric lines.
3. **The instrument can have a longer idea.** `ins/2` cells may be up to 8
   bars, `vocal_gaps` rules can choose gaps by length, and `write_ins --dry-run`
   shows how often one bar repeats.
4. **The report asks questions before packaging.** The validator adds a
   `review` block and `review_questions`; `audit_score.py` prints a short
   review list. Nothing blocks packaging: these are questions for the composer,
   not new gates or numeric targets.

The cards and docs that caused the wrong reflex are corrected: line-level
breathing, slower tempo first, keeping the hook and changing its tail, and
giving the instrument a motif that develops.

---

## 1. Facts and defect register

| ID | Finding from the run | Evidence | Fix in |
|---|---|---|---|
| F01 | Arrangement had no way to book a full-bar answer inside a section | 44 lines each filled 4 vocal bars; only one tail bar after each long section; reference gap median 2.14 s vs our 0.625 s | W1 |
| F02 | `arrange options` could not propose air or show ceiling use | options were `poem`, `poem_interludes` (fixed 4-bar), `poem_breath` (one tail bar); our 190 bars used 79% of 300 s | W1 |
| F03 | Returned line similarity appeared only after compile and was ignored | chorus 2 similarities 0.50 / 0.00 / 0.17 / 0.93 while reference repeats the chorus head and changes the final line | W2, W4 |
| F04 | Melodic behaviour was too stepwise inside lines, hidden by whole-song ratios | 89.9% steps, 4.8% repeated notes inside lines vs 54.8% steps, 33.2% repeats in reference phrases; `report.json` only showed whole-song 0.83 step / 0.07 repeat | W2, W4 |
| F05 | `ins/2` cells were capped at two bars and gap rules picked the first gaps | one `turn` of two notes appeared in 27 bars; 6 distinct bar strings across 58 active bars; no composed 8-bar interlude | W3 |
| F06 | Measurements passed the shape but not the feel | `tessitura` passed +15 st (card says small lift ~2 st); `climax` passed a local peak before an instrumental outro; `phrasing` passed 6 section rests; `audit` printed observations with no questions | W4 |
| F07 | Cards sent the wrong reflex | `breath_and_answer` is singular; `changed_return` does not say keep the head; `meter_tempo_choice` does not ask to try the slowest tempo | W2, W4 |
| F08 | Returned option was applied to the wrong half of the chorus | we changed lines 1–3 and kept line 4; reference keeps the head and changes the tail/climax | W2 |

### 1.1 What this plan does not change

- No new HARD gate, no new numeric craft target, no waiver policy change.
- `package_out.py` still does not read `audit_score.py`; packaging stays
  mechanical.
- `poem_breath` keeps working as before; it is not removed.
- No reference, corpus or dataset number is passed to the composer as a target
  or template. The run numbers are evidence for maintainers, not instructions
  to chase a score.
- Cross-bar ties and unequal melisma subdivision in `melody/2` need a larger
  `melody/3` change; they are out of scope here and listed in §7.

---

## 2. What changes at a glance

1. **`answer_bars` end to end.** `arrangement.json` sung sections may carry
   `"answer_bars": {"line_id": 1, ...}`. `arrange apply` validates and counts
   them separately from `line_bars`, writes them into `form_plan.json`, and
   `intake` inserts empty bars after those lines. `write_ins` already treats
   bars without `@line` references as instrumental, so answer bars are filled
   by `on: "instrumental"` rules.
2. **Air options.** `arrange options --air-policy none|couplet|line` generates
   answer bars after every second or every line, prices them in bars and
   seconds, and reports `ceiling_use_pct` on every tempo row.
3. **Phrase review in `author_fill --check`.** Prints within-line repeat / step
   / leap statistics, step-walk lines, and pitch similarity for lines whose
   lyric text repeats. Report only; no exit change.
4. **Second voice elbow room.** `ins/2` cells may have 1–8 bars;
   `on: "vocal_gaps"` rules accept optional `gap_min` and `gap_max` beats;
   `write_ins --dry-run` prints an instrument repetition summary.
5. **Review block before packaging.** `validate_and_inspect.py` adds a
   `review` block and `review_questions` to the compact report and default
   card; `audit_score.py` prints a short `REVIEW (questions, not gates)` block.
   `package_out.py` ignores them.
6. **Cards and docs tell the truth.** Cards say line-level breathing, slowest
   tempo test, keep the hook and vary the tail, instrument character; docs and
   SKILL loop mention the new fields and the review step. No new craft card is
   added, so `craft_cards.py init` still writes eight slots.
7. **Release version stays 0.3.18; artifacts are refreshed.** No VERSION bump
   and no release tag in this PR; CHANGELOG gets an `Unreleased` section. The
   four `dist/`/template artifacts are rebuilt from the final tree so
   `test_dist_truth.py` and `test_template_workspace.py` stay green.

---

## 3. Decisions

**D1. `line_bars` means sung bars; `answer_bars` is a separate map.**
`answer_bars` is optional per sung section, keyed by a line id in that
section, with a positive integer value. Unknown keys, non-integer or
non-positive values fail naming the section and line. Section `bars` is
`vocal_bars + answer_bars_total + lead_bars + tail_bars`; `vocal_bars` stays
the sum of `line_bars`. The top-level form plan, scan, budget and skeleton
copy both maps for inspection; `budget.json` keeps `bar_budget` equal to the
total arranged bars. `arrange.py apply` and `intake.build_plan_sections`
share this arithmetic. Empty bars are inserted after each line's bars, before
the next line, so `author_fill` already writes them as `rest` and `write_ins`
already sees them as instrumental.

**D2. Air is an option, not a default.** `arrange options --air-policy`
defaults to `none`, keeping existing option tables byte-compatible in shape.
With `couplet`, add one answer bar after every second line in a section and
after the last line when the count is odd; with `line`, add one after every
line. The option row carries `form` = `<base>_air_<policy>`, `air_policy`,
`answer_bars` (total), and each tempo row gets `ceiling_use_pct`. Existing
`form`, `sung_bars`, `instrumental_bars` keep their meaning; answer bars count
as instrumental in `instrumental_bars`. No option is selected automatically.

**D3. Phrase review is arithmetic and report-only.** In
`author_fill.py --check`, expand each line's pitch list (nested groups
included), convert degrees with the skeleton key, and count intervals inside
the line: repeat `0 st`, step `1–2 st`, leap `> 2 st`, big leap `>= 5 st`.
Print a summary and flag lines with at least five notes, no repeated note and
no leap of at least 5 st as "no repeated note or leap (step-walk)". Compare
lines with identical normalised lyric text by position-matched pitch
similarity; print each pair and flag pairs below 0.35 as "return changed too
far — keep the hook, vary the tail". Flag text is a question, not a failure.
The `--check` exit code stays 0 when the melody is mechanically valid.

**D4. `ins/2` grows to 8-bar cells and length-aware gaps.** `parse_cell`
accepts 1–8 bars (more than 8 is one named error). Full-bar placement keeps
the existing cycle; a single 8-bar cell on `all` with density 4 fills an
8-bar block as a through-composed phrase. `vocal_gaps` rules may add
`gap_min` and/or `gap_max` (positive beats). Eligible spans are filtered
before selecting up to `density` spans per four-bar block; if none match, the
error names the section and the bounds. `write_ins` prints an instrument
summary (active bars, distinct bar strings, most repeated share, longest
active run) at the end of a real run and at the end of `--dry-run`. No new
section mode is added; the overwrite trick still works for 4-bar phrases.

**D5. Review block in the validator and audit, never a gate.**
`build_report` adds `melodic_review` (within-line totals and per-line rows),
`instrument_review` (active bars, distinct active bar strings, most repeated
share, longest active run), `air_review` (median and maximum full-bar gap
between consecutive lines, using `line_map`), `final_line_review` (last line
id, bars, estimated seconds, global vocal peak bar and whether it sits in the
last line, trailing bars after the last sung line) and `review_questions`.
`build_compact_report` copies `review` and `review_questions`, adds a style
question when any style row is `dropped`, and `print_compact` prints
`REVIEW (questions, not gates)` lines. `audit_score.py` computes simple
review questions from its own stats (ceiling use, chorus lift band, in-str
share, answer ratios) and prints them under the observations. Exit codes and
`ok` do not change. `package_out.py` does not import or read any of it.

**D6. Cards and docs are corrected, not expanded into new gates.**
Update existing card text only (same eight ids): `breath_and_answer` asks
about line-level and section-level breaths and the answering phrase;
`changed_return` says keep the head/hook and vary the tail/ornament/cadence;
`small_chorus_lift` repeats the small-lift note without a hard number;
`meter_tempo_choice` asks to try the slowest fitting tempo first;
`second_voice_character` asks for a motif that develops, varied answers, a
composed feature and deliberate silence. Docs and SKILL describe
`answer_bars`, `air-policy`, phrase review, 8-bar cells, gap bounds, and the
review step as report-only. No new card id, no threshold value changes, no
card count change.

**D7. No version bump or release tag; rebuild the existing artifacts.**
`VERSION` and `SKILL.md` stay `0.3.18`. `CHANGELOG.md` gets a short
`Unreleased` entry. `v0.3.19` is not tagged; the owner can cut the release
after review. Because `test_dist_truth.py` checks that the `0.3.18` source
archive equals the tree and `test_template_workspace.py` checks its four
agents, the four artifacts in `dist/` and `docs/templates/` are rebuilt from
the final tree in the verification commit. The PR targets
`release/0.3.18`.

---

## 4. Workstreams

Each workstream is one commit, pushed, with `PROGRESS.md` in the same commit.
Targeted tests are run before each commit; the full suite is run at the final
checkpoint without `abc2midi` (twice when time allows, as required by
AGENTS.md).

### W0 — baseline and plan

**Files:** `docs/PLAN_0.3.19_FEEL.md`, `PROGRESS.md`.

**Change:** branch `feature/0.3.19-feel` from `origin/release/0.3.18` at
`ef18b8a`; tag `pre-0.3.19-feel`; push branch and tag. Write `PROGRESS.md`
with branch, plan path, baseline, suite status and next item W1. No code.

**Tests:** none; baseline suite 766 passed, 7 skipped, 37 subtests passed in
242 s on the baseline before the branch.

**Done when:** branch and baseline tag pushed; `PROGRESS.md` names W1.
**Checkpoint:** C0 `pre-0.3.19-feel`.

### W1 — arrangement air: `answer_bars` and `--air-policy` (F01, F02)

**Files:** `scripts/arrange.py`, `scripts/intake_lyrics.py`,
`references/arrangement.md`, `references/inputs.md`, `SKILL.md`,
`tests/test_answer_bars.py` (new), `PROGRESS.md`.

**Change:**

- `arrange.py`: validate `answer_bars` maps (dict, known line ids, positive
  ints), count them separately, include them in section `bars` and total
  seconds, copy them to `form_plan.json` (section and top level), scan, budget
  and skeleton; `total_bars` in options includes them; add `--air-policy` and
  `_with_answer_bars`; new option rows carry `answer_bars`, `air_policy`,
  `ceiling_use_pct`; `apply` summary prints sung, answer and other
  instrumental bars.
- `intake_lyrics.py`: `build_plan_sections` reads `answer_bars`, subtracts
  their total from the vocal span, inserts empty bars after each line, and
  keeps `same_as`/copy paths working; `_sync_followers` copies `answer_bars`;
  `_section_total_bars` includes them.
- Docs: `arrangement.md` documents the field and policy; `inputs.md` documents
  skeleton empty answer bars and `write_ins` pickup; `SKILL.md` step 3 shows
  the air option and review step. No change to default options.

**Tests:** new `tests/test_answer_bars.py`:
- `--air-policy couplet` and `line` options have answer maps, total bars =
  line_bars + answer_bars + lead/tail/interlude, tempo seconds and ceiling
  percentages are consistent; default `none` options still have no
  `answer_bars`.
- apply a couplet-answer arrangement; form plan section `bars`, `vocal_bars`,
  `answer_bars` agree; skeleton has exactly the inserted empty bars after the
  chosen lines; `author_fill` + `write_ins` + `compile --strict` succeed and
  the instrument fills at least one answer bar through `on: instrumental`.
- invalid answer maps (unknown line, zero, string, not a dict) exit non-zero
  naming the field and leave existing files untouched.
- budget/skeleton/scan carry the maps; trade cost still uses sung bars only.
- targeted: `pytest -q tests/test_answer_bars.py tests/test_arrangement.py
  tests/test_breath_option.py tests/test_form_plan.py`.

**Done when:** targeted tests green; docs read clean; answer bars survive the
full pipeline. **Checkpoint:** C1 `feel-rc1`.

### W2 — melody phrase review and hook guidance (F04, F07, F08)

**Files:** `scripts/author_fill.py`, `scripts/sketch_melody.py`,
`assets/craft_cards.json`, `references/vocal_craft.md`,
`references/inputs.md`, `tests/test_phrase_review.py` (new),
`tests/test_craft_cards.py` (only if text assertions need it), `PROGRESS.md`.

**Change:**

- `author_fill.py`: add `phrase_review()` helper using the skeleton key and
  the normalized pitches; print a `[phrase review]` block only for `--check`:
  within-line totals, each flagged step-walk line, repeated-text pair
  similarities and flags below 0.35. Never change exit status.
- `sketch_melody.py`: add a short "phrase reminder" to the card: start some
  lines with a rest/pickup, repeat a pitch then leap, keep a returning hook's
  head and vary its tail/cadence. No new file, no default contour.
- `assets/craft_cards.json` text only: `changed_return` (keep the head/hook,
  vary the tail/ornament/cadence), `short_syllabic_values` (name where short
  values and movement live), `pitch_motion` (repeat then leap). Same eight
  card ids; same sources/witnesses.
- `vocal_craft.md`/`inputs.md`: explain the review block and the hook rule.

**Tests:** new `tests/test_phrase_review.py`:
- a synthetic melody/2 with a step-walk line and a repeated-note-plus-leap
  line prints the summary, flags the step-walk line, and does not fail;
- identical-text chorus lines with similar vs dissimilar pitch lists print
  pair similarities and flag the low pair;
- `melody.json` valid remains exit 0 with `--check`; writing path unchanged;
- `sketch_melody` output contains the phrase reminder and still writes no
  `melody.json`;
- card test still sees eight cards and no numeric `%`/`>=` in questions.
- targeted: `pytest -q tests/test_phrase_review.py tests/test_author_fill.py
  tests/test_melody_check.py tests/test_melody_rhythm.py
  tests/test_craft_cards.py tests/test_inputs_page.py`.

**Done when:** targeted tests green; `--check` review works on the bundled
fixture and a real melody; no mechanical behaviour changes. **Checkpoint:**
C2 `feel-rc2`.

### W3 — second-voice elbow room (F05)

**Files:** `scripts/write_ins.py`, `references/arrangement.md`,
`references/inputs.md`, `references/vocal_craft.md`,
`tests/test_second_voice.py`, `PROGRESS.md`.

**Change:**

- `parse_cell`: allow 1–8 bars; reject more than 8 with a named error.
- Section rules accept optional `gap_min`/`gap_max` (positive beats) only for
  `vocal_gaps`; filter eligible rest spans by the bounds before density
  selection; zero matches is a named error; keep all existing keys working.
- Add `instrument_summary(resolved)` used by `write_ins` at the end of a real
  run and as a final `[dry-run] instrument summary` line: active bars,
  distinct bar strings, most repeated share, longest consecutive active run
  (per section or whole skeleton; report both simple counts).
- Docs: 8-bar cell example, gap bounds example, dry-run summary meaning;
  no new mode.

**Tests:** extend `tests/test_second_voice.py`:
- an 8-bar cell fills an 8-bar interlude through `on: all` density 4; a 9-bar
  cell fails naming the limit.
- with one 0.5-beat gap and one 1-beat gap, `gap_min: 1` skips the small gap
  and places the 1-beat cell only in the large gap; `gap_max` works; no
  eligible gap fails naming section and bounds.
- dry-run and real run print the instrument summary with the expected active
  bar count and distinct bar count.
- targeted: `pytest -q tests/test_second_voice.py tests/test_arrangement.py
  tests/test_breath_option.py`.

**Done when:** targeted tests green; a composed 8-bar interlude and a
length-aware gap answer are expressible without breaking old specs.
**Checkpoint:** C3 `feel-rc3`.

### W4 — review block, cards and docs close-out (F03, F06, F07)

**Files:** `scripts/validate_and_inspect.py`, `scripts/audit_score.py`,
`assets/craft_cards.json`, `SKILL.md`, `README.md`,
`references/arrangement.md`, `references/inputs.md`, `references/metrics.md`,
`references/vocal_craft.md`, `references/gates.md`, `references/package.md`,
`references/judge.md` (only if a sentence would otherwise contradict),
`agents/composer.md` (only if step text changes),
`CHANGELOG.md`, `tests/test_feel_review.py` (new),
`tests/test_craft_cards.py` (text assertions if needed),
`tests/test_audit_truth.py` (new output assertions), `PROGRESS.md`.

**Change:**

- `validate_and_inspect.py`: add the review computations described in D5 to
  `build_report`; copy `review` and `review_questions` into the compact report;
  append dropped-style questions; print `REVIEW (questions, not gates)` in the
  default card; keep `--json` and `--verbose` keys additive and
  `ok`/exit status unchanged. Use actual seconds from duration when present.
- `audit_score.py`: add `review_questions` to stats and print
  `REVIEW (questions, not gates)` after observations; JSON includes the same
  list; HARD rows and exit code unchanged.
- Cards: update `breath_and_answer`, `second_voice_character`,
  `meter_tempo_choice`, `small_chorus_lift` text; keep eight ids.
- Docs: SKILL loop step 3 (air policy), step 4 (phrase review), step 5
  (8-bar cell, gap bounds, dry-run summary), step 6 (review questions before
  packaging, no gate); README examples; metrics/gates/package wording; an
  `Unreleased` CHANGELOG entry. Fix any old wording that says craft rows are
  the whole review or that a 2-bar cell is the maximum.
- No `VERSION`, `SKILL.md` version, or release tag change; the artifacts are
  rebuilt later in the verification commit (D7).

**Tests:** new `tests/test_feel_review.py` plus audit assertions:
- a fixture score with low ceiling use, a low-similarity returning line, a
  step-walk line, a repeated instrument bar and a non-final vocal peak yields
  `review` keys and `review_questions` in `report.json` while `ok` stays true
  and `package_out` still packages;
- a well-shaped score yields no low-similarity / ceiling-use question for the
  same conditions (or fewer questions), proving conditions are data-driven;
- `audit_score.py` text and JSON include the review list and HARD status /
  exit code unchanged;
- `craft_cards.py init` still writes eight cards; docs tests and SKILL
  contract pass.
- targeted: `pytest -q tests/test_feel_review.py tests/test_craft_cards.py
  tests/test_audit_truth.py tests/test_craft_report.py tests/test_live_docs.py
  tests/test_skill_md_contract.py tests/test_artifact_truth.py
  tests/test_package_out.py tests/test_release_versions.py`.

**Done when:** targeted tests green; docs read without rot or contradiction;
no gate changed. **Checkpoint:** C4 `feel-rc4`.

### Final verification

Run the full suite without `abc2midi`, fix any failures, then rebuild the four
artifacts from the tree (D7) so the source archive matches. Run the full suite
twice without `abc2midi` after the rebuild. Open one PR against
`release/0.3.18` with the plan, the commits and the verification commands. Do
not tag `v0.3.19`.

---

## 5. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` and `git ls-remote origin` must
pass. Never print the token, write it into a file, a commit message,
`PROGRESS.md` or a remote URL.

**1. Branch and baseline first.** Branch `feature/0.3.19-feel` from
`origin/release/0.3.18` at `ef18b8a`; tag the base `pre-0.3.19-feel`; push
branch and tag. If the tree is dirty, commit or restore it first.

**2. One commit per workstream item.** Message:
`W1: arrangement air and answer bars [suite: targeted green]`. Never one big
commit at the end.

**3. Push after every commit.** `git push -u origin feature/0.3.19-feel`. A
step that is not pushed is not done.

**4. Green at every checkpoint.** Run targeted tests for the workstream before
its commit. Run the full suite at the final checkpoint (twice when time
allows) and record the exact result. If an intermediate full-suite run is not
possible, say so in `PROGRESS.md`; do not claim it.

**5. `PROGRESS.md` in the same commit.** Keep `Branch`, `Plan`, `Last
updated`, `Tests`, `Last` and `Next` accurate.

**6. Resume protocol.** `git fetch`; read `git log --oneline -20` and
`PROGRESS.md`; run the targeted suite or full suite; continue at `Next`. Do
not redo finished items.

**7. Never rewrite pushed history.** No force-push, squash or rebase of the
shared branch. Fix a wrong commit with a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after
every step run `git bundle create ../abc-score-writer-<item>.bundle --all`.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `judge.md`, `__pycache__`, `local_workspace/`, audio, or test-created
`budget.json` / `dist` drift. Restore tracked binaries if a test rewrites
timestamps.

**10. Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch + plan/progress | `pre-0.3.19-feel` |
| C1 air | W1 | `feel-rc1` |
| C2 phrase review | W2 | `feel-rc2` |
| C3 instrument | W3 | `feel-rc3` |
| C4 review and docs | W4 | `feel-rc4` |
| C5 PR | verification | no tag (PR to `release/0.3.18`) |

**11. No question between steps.** The plan is approved once this document is
approved. Run W0 to W4 without asking between workstreams or commits. Stop
only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §3;
3. a push you cannot fix;
4. a release tag (not created here).

A question answerable from the plan or the code is answered there, written
into `PROGRESS.md`, and the work continues.

**Stop rule for a session.** If context is nearly used, finish the current
commit, run the targeted/full suite, push, and write the next item into
`PROGRESS.md`. Never stop with a half-edited file and no commit.

---

## 6. Execution order

W0 baseline → W1 arrangement air → W2 phrase review → W3 instrument elbow room
→ W4 review, cards and docs → full verification → PR.

W1 is independent of W2 and W3. W2 and W3 are independent of each other. W4
reads the new review fields and docs; it does not depend on optional runtime
state from the earlier commits but benefits from their tests and docs.
Final verification needs all of them.

---

## 7. Out of scope

- Cross-bar ties and unequal melisma subdivision in `melody/2` (needs a
  `melody/3` or compatible schema change); no `melody.json` schema bump here.
- Adding a `phrases` map / `once` placement mode to `ins/2`; the 8-bar cell
  plus existing rules is the first step, and explicit placement can follow.
- Removing or renaming `poem_breath`; it stays as the section-level special
  case. Air-policy options are additive.
- Changing `VERSION`, `SKILL.md` metadata version or creating `v0.3.19`. The
  existing `0.3.18` artifacts are rebuilt only to keep source-archive truth
  green (D7).
- Adding a new craft card id or changing `craft_cards.py init` from eight to
  nine cards.
- Making any craft row, style row, review question or audit observation a
  gate; changing `package_out.py` to read audit/review; changing numeric
  thresholds in `craft_thresholds.json`.
- Copying reference notes, rhythms, lyrics or dataset numbers into the skill
  as templates or targets.
- Adding chords/harmony, a new renderer, audio/MIDI output, or a `--reference`
  comparison CLI. `audit_score.py` still has no corpus/reference verdict.
- Fixing the optional `abc2midi` availability policy.

---

## 8. Definition of done

- [ ] `answer_bars` is validated, counted, written to `form_plan.json`, copied
      to scan/budget/skeleton, inserted as empty skeleton bars after chosen
      lines, and filled by `write_ins` through `on: instrumental`.
- [ ] `arrange options --air-policy couplet|line` prices answer bars and
      reports `ceiling_use_pct`; default `none` keeps existing options.
- [ ] `author_fill.py --check` prints within-line repeat/step/leap totals,
      step-walk flags and returning-line similarity flags without failing.
- [ ] `ins/2` accepts 1–8-bar cells and `gap_min`/`gap_max` on `vocal_gaps`;
      `write_ins` dry-run and real run print the instrument summary.
- [ ] `report.json`, default validate output and `audit_score.py` carry
      `review` / `review_questions` as report-only questions; `ok`, HARD rows
      and `package_out.py` are unchanged.
- [ ] Eight craft cards keep their ids; the corrected text asks for line-level
      breath, hook-preserving return, slowest-tempo test and instrument
      character.
- [ ] Docs, SKILL, README and CHANGELOG read clean with no contradiction;
      targeted tests pass; full suite result is recorded in `PROGRESS.md` and
      the PR body.
- [ ] The four `0.3.18` artifacts are rebuilt from the final tree and the full
      suite is green twice without `abc2midi`; one PR is open against
      `release/0.3.18`; no release tag `v0.3.19` is created.
