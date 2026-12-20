# Implementation Plan — 0.3.17: decisions at the step, a priced breath, honest records

**Date:** 2026-12-20
**Status:** plan only; no code, skill, gate, test, version or release change has
been made from this plan yet.
**Base:** the v0.3.16 release (`origin/release/0.3.16`, commit `f9c088c`; at
the time of writing `main` is at 0.3.15, so merge the v0.3.16 release first if
it is not on `main` yet). Branch `release/0.3.17` from that baseline; baseline
tag `pre-0.3.17`.
**Release tag:** `v0.3.17`.
**One sentence:** put the contracts, tools, cards and examples where the
composer decides, price a real full-bar breath in the form options, make the
craft record and style claims honest mirrors for the judge, and label a
self-written judge as a self-review; no taste gate and no numeric target from
any reference or dataset.

The facts here come from the first v0.3.16 three-model run on the same 44-line
Ajam qasida (429 syllables, 5:00 ceiling): packages are in
`research/v0316_output/`, measurements and causes in
`research/FACTS_0.3.16.md`, the feedback intersection in
`research/FEEDBACK_0.3.16.md`, and compare reports in
`research/v0316_output/diff_claude.md`, `diff_ds.md`, `diff_nsuper.md`. The
key numbers and shortfalls are copied into §1 so this plan stands alone. The
reference `y` is the same SheetSage2 transcription
`research/v0315_output/REFERENCE/ajam_f9cb7bf5.abc` used in v0.3.15 and
v0.3.16; it is a direction, not a template.

---

## 0. In plain words

v0.3.16 fixed real mechanics. All three models still delivered valid scores:
44 lines, 429/429 syllables, 100% Ajam, tonic close, under 300 seconds. The
new judge page and craft cards are present, and two models chose 2/4 and built
interludes. So the mechanical layer is sound and must stay.

The same run also shows where the skill still misses the music:

1. **The composer still has to do code's counting.** All three models wrote a
   throwaway generator just to check `melody.json` counts because no tool
   checked the cells before `author_fill.py`. The scan knows every syllable's
   heavy/light weight, but the card never shows it beside the bars. The schema
   examples sit in `references/` while `SKILL.md` only names fields.
2. **The cards are still answered after the music.** All three wrote the
   answers after `melody.json` and `ins.json` existed. Nemotron answered six
   of the eight cards and packaged an invalid JSON record; nothing checked
   the file, so its judge still listed the answers.
3. **Breath is still not a real choice.** No candidate wrote a full-bar vocal
   rest inside a sung section; all three have `phrasing` below. DeepSeek and
   Nemotron had time to spare (252 and 256 seconds of 300) and still did not.
   The option menu now has `poem_interludes`, but the breath card sits in the
   melody step, not at the form choice, and no option prices a full-bar breath
   inside a sung section.
4. **Rhythm and the second voice still fall into a default.** Distinct bar
   rhythms are 10 / 41 / 7 against 76 in the reference; instrument under the
   vocal is .436 / .776 / .244 against .089. The rhythm menu tool
   `rhythm_menu.py` is shipped but not named in `SKILL.md`; the second-voice
   schema still lets a cell sit on `all` with no dry-run showing where it
   lands. The model reads visible thresholds such as `variation 0.28` and
   edits toward them.
5. **The style ledger rewards words over evidence.** Because every
   `style.txt` phrase needs a ledger row, models mark words kept or scheduled
   that the two-voice score cannot back: Nemotron kept `melismatic` with 429
   vocal notes for 429 syllables, kept `symphonic metal` and `massive choir`
   with one monophonic instrument track; DeepSeek had to rewrite rows claiming
   quarter-tone ornaments in a 12-tone score.
6. **The judge is still a self-review in single-agent mode.** All three
   packages were review-alone with no reference and no audio, and the judge
   page was written by the same agent after composing. It reads the invalid
   Nemotron record without noticing. The page never says it is a self-review.
7. **Small friction still burns runs.** `craft_cards.py` prints
   `(before before ...)`; `SKILL.md` says `--engine <skill>` while
   `arrangement.md` says `--engine .`; the step commands use 72 BPM,
   60–150, and 90–115 while the owner said 90–110; the validator says 209
   bars while compile/audit say 210 because it silently trims the native stop
   bar.

This plan does not add a taste gate, a beauty score, a numeric target from
`y` or the dataset, a required reference, or an audio renderer. It moves
information to the decision, gives code the counting, makes the records the
judge reads truthful, and keeps every musical choice with the composer and the
owner's ear.

---

## 1. Facts and defect register

### 1.1 What the v0.3.16 run measured

Reference `y` is a SheetSage2 transcription of a Suno track made from the same
prompt, style and lyrics. Its 68% Ajam fit, `Dm` key spelling and off-tonic
ending are likely transcription artifacts; it is a direction, not a template.
The three packages validate `ok: true`, match 429/429 syllables, use 100%
Ajam and end on tonic F. DeepSeek and Nemotron `input.txt` are byte-identical
to the reference `.txt`; Claude's `input.txt` is the same `a8eab53e...` file
as its v0.3.15 package and matches the reference after stripping tashkeel.

| Measure | Reference `y` | DeepSeek | Claude | Nemotron |
|---|---:|---:|---:|---:|
| meter / tempo | 2/4 · 72 | 2/4 · 100 | 4/4 · 110 | 2/4 · 96 |
| bars (validator; audit) | 174 (175) | 209 (210) | 134 (135) | 204 (205) |
| full-bar vocal rests | 39 | 21 (all structural) | 0 | 28 (all interludes) |
| inner rest beats / in-bar gaps | 52.0 / 68 | 12.0 / 12 | 30.0 / 24 | 42.0 / 42 |
| longest vocal run | 13 b · 10.83 s | 71 b · 42.6 s | 107 b · 58.36 s | 15 b · 9.38 s |
| repeat / step / leap share | .381 / .498 / .121 | .100 / .792 / .108 | .110 / .688 / .202 | .164 / .741 / .096 |
| distinct bar rhythms | 76 | 10 | 41 | 7 |
| instrument active share | .253 | .493 | .776 | .348 |
| instrument under vocal | .089 | .436 | .776 | .244 |
| chorus lift | +2 | +6 | +7 | +1 |
| craft rows pass / below | — | 3 / 2 | 4 / 1 | 1 / 4 |
| provenance entries | — | 0 | 0 | 0 |

Craft rows: all three have `phrasing` below. DeepSeek also has `variation`
below (.053); Nemotron also has `variation` below (.04), `counterpoint` below
(5/7) and `climax` below. The three `09_song.abc` files have no `w:` lines;
words sit only in `11_song.validation.abc`. All three `provenance.json` are
`[]`. Nemotron has seven interludes but one distinct 4-bar block and a
verbatim `chorus.L4` / `chorus_2.L4` pair (similarity 1.0). DeepSeek's three
interludes carry two distinct blocks; Claude has none. Claude's record has 8
answers + 1 deviation (its judge says "seven answered"); DeepSeek's has 8 + 0;
Nemotron's has 6 + 5 and is invalid JSON (trailing comma at line 49, never
parsed by any tool). All three `judge.md` pages are review-alone, self-written,
with no reference or audio; Nemotron's judge says abc2midi notation passed
though the packaged report has no `abc2midi` record.

Feedback intersection (three `llm_feedback.md` files):

- 3/3: `melody.json` hardest and each wrote a generator; prosody weights not
  tied to durations or pitches (1/44 scanned, 43 free); contracts buried off
  the step; cards answered after writing; required style ledger produces
  padding or unbacked claims; no ear/reference and hidden numbers pull;
  `provenance.json` empty and no Ajam vocal melody example.
- 2/3: melisma equal-split rule undocumented at the step; duplicate
  `(before before ...)` card label; `--engine` syntax ambiguous.
- Package/tool friction: bar count differs by one because the validator trims
  the final double-rest stop bar; `craft_decisions.json` is never parsed;
  Nemotron counted six cards while `assets/craft_cards.json` has eight.

### 1.2 Defect register V01–V12

These are the v0.3.16 shortfalls that this plan addresses. None is taste and
none becomes a new hard gate on music. Evidence line numbers are in the
v0.3.16 tree (`origin/release/0.3.16`).

| ID | Shortfall (short) | Fix in |
|---|---|---|
| V01 | No dry-run check of `melody.json`; all three wrote generators to count syllables/bar sums before `author_fill.py` | W1 |
| V02 | Prosody H/L weights exist in the scan but are not shown beside the bar boxes; 43/44 lines scan `free`; no map from weights to durations/pitches | W3 |
| V03 | Contracts are named at the step but shapes live only in `references/` (brief template/`paper.py init`, craft record, melisma split, `ins` fields); examples in `SKILL.md` use conflicting tempo ranges | W1 |
| V04 | Small tool/doc friction: duplicate "before" card label; `--engine <skill>` vs `.`; validator/compile/audit bar counts differ by one because of the native stop-bar trim | W1, W2 |
| V05 | Cards are answered after the music; no record template; invalid JSON is packaged and ignored; Nemotron missed 2 of 8 cards yet judge listed them | W2 |
| V06 | No full-bar vocal rest inside any sung section even with time to spare; `arrange.py options` has no priced breath variant; `lead_bars`/`tail_bars` exist but are not offered; breath card is at the melody step, after form | W3 |
| V07 | Rhythm falls to a few cells (10 / 41 / 7 distinct vs 76); `rhythm_menu.py` is shipped but unmentioned; visible variation threshold pulls the composer | W4, W5 |
| V08 | Second voice stays a bed or a loop (under-vocal .436 / .776 / .244 vs .089); `ins/2` allows `all`; no dry-run shows where rules land; `write_ins.py` has no placement preview | W4, W2 |
| V09 | No Ajam vocal material at the melody step; phrase bank is wired for `ins`; only 2 of 48 phrases are `major-like`; all provenance empty | W4 |
| V10 | Style ledger is a coverage gate that rewards unbacked claims and padding; no post-score mirror puts the claim beside the measured behavior | W5 |
| V11 | Composer is told to read numeric craft rows and rerun passes; DeepSeek removed a peak to satisfy `climax`, and called it reverse-engineering | W5 |
| V12 | Single-agent judge is written by the composer, unlabelled as self-review; it cannot be independent and had no reference/audio; invalid record read without warning | W6 |

### 1.3 What the evidence can and cannot promise

The evidence measures shape and counts on written scores; it does not judge
pronunciation, tuning, timbre, mix or whether a phrase is beautiful. The
reference contains transcription noise. The three packages had no audio and
their judge pages were self-written. This plan can make the work record
truthful, put behavior examples and counting tools at the decision, and make
the judge honest about its mode; it cannot guarantee a score the owner likes,
and it must not try to do that with a new gate or a reference number.

---

## 2. What changes at a glance

1. **Contracts and a dry-run tool at the decision.** `author_fill.py --check`
   validates `melody.json` counts, bar sums, cell bars and rest fit and writes
   nothing. `SKILL.md` steps name the exact reference shape (or print a minimal
   template), document the melisma split rule, use placeholders for the
   owner's tempo range, and fix `--engine` and the card label. All tools print
   both written bars and musical bars.
2. **Cards are created and answered before writing, but remain advisory.**
   `craft_cards.py init` creates the eight-card record template; `SKILL.md`
   shows the cards and answers before `arrangement.json`, `melody.json` and
   `ins.json`. `package_out.py` parses an existing record (JSON syntax only)
   and never gates missing answers or reasons.
3. **A priced breath option in the form.** `arrange.py options` offers a
   `poem_breath` variant that adds one paid instrumental bar (`tail_bars`) to
   each long sung section and shows the real seconds; `breath_and_answer` is
   shown before `arrangement.json`, not after. `author_fill.py` still inserts
   no rest; the composer writes `r:<beats>` or the breath bar.
4. **Prosody weights on the melody card.** `sketch_melody.py` prints each
   line's syllable weights grouped by bar box (from the scan), as memory only.
   No target and no gate.
5. **Short behavior examples and accessible material.** Surface the existing
   `rhythm_menu.py` at the melody step; add three or four short expanded
   2/4 rhythm examples and one changed-return before/after example; add a
   short Ajam phrase-shape section and optional `--seeds` from the existing
   phrase bank (caveated as transcription-level). Examples are not templates
   and never targets. Add `write_ins.py --dry-run` to show where rules land
   before writing.
6. **Style claims meet measurements after the score.** Add a `style_audit`
   observation list in `report.json`: every style row beside any measured
   behavior value; the judge cites contradictions. Keep the coverage gate on
   `style.txt` rows, but document honest `adapted`/`dropped` outcomes and stop
   pretending the ledger proves delivery.
7. **Numbers belong to the owner and judge.** Keep the measurements in
   `report.json`, but remove numeric thresholds from the composer's active
   review step; step 6 fixes hard errors and leaves musical numbers to the
   owner/judge. No rewrite loop to raise a row.
8. **Judge honesty.** The page states its mode: `independent` when a separate
   judge agent runs, `self-review (same agent)` in single-agent/claude.ai.
   `status.json`/`RUN.md` record the mode; optional same-song reference
   compare stays read-only and never assumed.
9. **Release and verification.** Ship `0.3.17`; rerun the same 44-line poem on
   the same three models and record observations in `docs/archive/E2E_0.3.17.md`
   without turning them into targets.

---

## 3. Decisions

**D1. Code owns counts and contracts at the step; the composer owns music.**
Add `author_fill.py --check` (a dry run that writes no file) for `melody.json`
counts, bar sums, cell bar-count fit and rest fit. Put the accepted shape or a
minimal template at `SKILL.md` step 2/4/5 with pointers to the reference page
for detail; do not add full worked songs or long dumps. This follows the
charter's costly-error test and `skill-creator`'s repeated-helper test: all
three runs wrote the same counter by hand.

**D2. Cards stay expected standards, not gates, and are written before the
file they shape.** `craft_cards.py init --song-dir` creates
`16_work/craft_decisions.json` with the eight card ids and questions (empty
answers) and never overwrites an existing file. `SKILL.md` shows the cards
and has the composer answer before `arrangement.json`, `melody.json` and
`ins.json`. A missing answer or written departure reason is visible to the
judge, not a delivery blocker. `package_out.py` validates JSON syntax and the
basic object shape when the file exists; it does not demand answers or judge
their reasons. This keeps the 0.3.16 card decision and closes the invalid-JSON
hole.

**D3. Breath is a priced form choice, not a rest inserted by code.** Add a
`poem_breath` option to `arrange.py options` that keeps the poem's sections
and adds one instrumental bar (`tail_bars: 1`) to each verse/chorus section
whose line-bar sum is 8 or more, charged in the option's total bars/seconds.
`breath_and_answer` is shown before `arrangement.json`; `sketch_melody.py` no
longer duplicates that card late. `author_fill.py` still inserts no rest. The
composer may use the bar, write its own `r:<beats>` rests, or choose another
form and write one reason in the record; no forced rest count and no gate on
phrasing. A test fixture proves a breath-bar + `on: instrumental` answer
compiles and shows a full-bar vocal rest inside the sung section.

**D4. Prosody weights are memory, never a target.** Show the per-line
syllable weight string beside the bar boxes on the `sketch_melody.py` card
(using `05_lyrics_scan.json`; token/weight arrays align one-to-one with the
syllable indices). Do not add a stress-fit score, threshold or gate. The
composer decides durations and pitches; the owner/judge can see the weights
in the package.

**D5. Examples and raw material are offered, not assigned.** Surface the
existing `rhythm_menu.py` and `assets/rhythm_vocab.json` at step 4 as optional
bar-rhythm material; add three or four short 2/4 examples covering rest,
dotted value, syncopation and a changed return in `references/vocal_craft.md`;
add a short Ajam phrase-shape section and an optional `--seeds` print of up to
two `major-like` phrases from `assets/phrase_bank.json`, always with the
transcription-level caveat. Examples never name a must-use rhythm, pitch list
or bar count; `provenance.json` remains a reuse receipt, never required for
using the raw material.

**D6. The style ledger stays a coverage rule; truth is a post-score mirror.**
`paper.py check-brief` continues to require a row for every `style.txt` phrase
(no silent dropping of style words). Reword the schema and docs so `adapted`
and `dropped` with what is delivered are normal, honest outcomes; add a
`style_audit` observation in `report.json` that puts each row beside any
measured behavior target (`melisma`, `chorus_lift`, `call_response` split,
`ins_under_vocal`, etc.). The judge cites contradictions (a `kept` word with
no delivered behavior, a row claiming quarter-tones in a 12-tone score). No
new gate on truth or taste; the model is not forced to invent a number.

**D7. Measurements are for the owner and judge; the composer does not chase
them.** Keep the existing `report.json` fields and craft rows for tests,
owner and judge. Change `SKILL.md` step 6 and `references/metrics.md` so the
composer fixes only hard mechanical errors and writes an optional revision
note; do not rerun edits to raise a numeric row, and do not present target
numbers as writing goals. Add a plain composer-facing summary without
"target" labels; keep the numeric detail in the report the judge/owner reads.

**D8. Judge honesty about mode and evidence.** Every `judge.md` states
`**Review mode:** independent` only when a separate judge agent wrote it, and
`**Review mode:** self-review (same agent)` in single-agent/claude.ai hosts.
`song_state.py judge` records that mode in `status.json`/`RUN.md`. The judge
reads the card record (and names missing/malformed records), reads
`style_audit` when present, and never blocks delivery. Compare mode runs only
when the owner supplies a same-song reference and identity checks pass. The
judge is still not allowed to edit the score or pass notes back to the
composer.

**D9. Small truth fixes without scope creep.** Fix the duplicate "before"
label in `craft_cards.py`/cards data; make `--engine` mean the skill folder
containing `scripts/` in both docs and give a named error when that folder is
missing; make both command examples use placeholders for the owner's
meter/tempo range; print/write both written (`file_bars`) and musical (`bars`,
excluding the native stop bar) counts in compile/validator/audit and explain
the difference in `references/metrics.md`/`package.md`.

**D10. Verification and release.** Build `0.3.17`, run the suite twice without
`abc2midi`, and rerun the same 44-line poem on the same three models. Record
the result in `docs/archive/E2E_0.3.17.md` with the same rows as §1.1; numbers
are observations only. No taste, similarity, style, reference-band, dataset or
audio gate is added. Release tag `v0.3.17` after the owner's rerun table is
ready.

---

## 4. Workstreams

Each workstream is one commit (or a small sequence of commits where named),
pushed, with `PROGRESS.md` in the same commit. Every last commit of a
workstream has the full suite green, run twice without `abc2midi`.

### W0 — baseline and plan

**Files:** `docs/PLAN_0.3.17.md` (this plan), `PROGRESS.md` on the release
branch, version-check note.

**Change:** branch `release/0.3.17` from the v0.3.16 release baseline (merge
`release/0.3.16` into `main` first if needed); tag `pre-0.3.17`; push branch
and tag; write `PROGRESS.md` with branch, plan path, baseline, tests, next
item W1. Do not implement code in this commit.

**Tests:** none for docs; confirm working tree is clean and `git ls-remote`
access passes.

**Done when:** branch and tag pushed; `PROGRESS.md` names W1 as next.
**Checkpoint:** C0 `pre-0.3.17`.

### W1 — contracts, dry run and counting truth (V01, V03, V04)

**Files:** `scripts/author_fill.py`, `scripts/validate_and_inspect.py`,
`scripts/audit_score.py`, `scripts/compile_abc.py`, `scripts/arrange.py`,
`SKILL.md`, `references/arrangement.md`, `references/inputs.md`,
`references/paper.md`, `references/metrics.md`,
`references/vocal_craft.md`, `agents/composer.md`, `agents/interpreter.md`;
tests: `tests/test_author_fill.py`, `tests/test_clock_consistency.py`,
`tests/test_skill_md_contract.py`, `tests/test_live_docs.py`,
`tests/test_inputs_page.py`, `tests/test_reading_load.py`, new
`tests/test_melody_check.py`, new `tests/test_bar_counts.py`.

**Change:**

- Add `author_fill.py --check` for the `melody/2` path. With `--check`, require
  `--skeleton`, `--melody`, `--intake`; do not require `--out` and write no
  file. It runs the same normalization/expansion checks and prints one line
  per line/bar with syllable count vs duration count, bar sum vs meter, cell
  bar count vs line box, and any rest-fit error; exit 0 only when valid, 2
  with a named line/bar on failure. Update `SKILL.md` step 4 to run it before
  writing `fill.json`.
- Move the accepted-shape details to the step: step 2 names `paper.py init/add`
  or shows the minimal `brief.json` keys and points to `references/paper.md`
  for the full shape; step 4 documents that a nested melisma list splits the
  syllable's duration into equal quarter-beat units (remainder to earlier
  pitches), that a cell's bar count must equal or divide the line's bars, and
  that a short cell is legal only for `vocal_gaps`; step 5 points to
  `references/arrangement.md#second-voice-insjson` for `density`, `on`,
  `rest_bars`, the 1–4 range and the `ins/2` example.
- Replace literal tempo/meter numbers in the two `SKILL.md` command blocks
  with placeholders tied to the owner's numbers (`--tempo <owner> --meter
  <owner> --tempo-min <owner-min> --tempo-max <owner-max>`), keeping the
  example values only in an example note. Fix `--engine`: both
  `SKILL.md:80` and `references/arrangement.md:25` say the argument is the
  skill folder containing `scripts/` (or `.` when already there); add a
  pre-check in `arrange.py` that exits with one named error if
  `<engine>/scripts/check_lyrics.py` is missing.
- Consistency of bar counts: add `file_bars` (all written ABC bars) and `bars`
  (musical bars after trimming the native double-rest stop bar) to
  `validate_and_inspect.py`'s report and summary; add/print the same two
  fields in `compile_abc.py` and `audit_score.py`; keep existing JSON keys
  backward-compatible (document the definition in `references/metrics.md` and
  `references/package.md`). Tests assert both fields agree across all three
  tools for a fixture with a native stop bar and for one without.

**Tests:**

- `author_fill.py --check` on valid `melody/2` prints the count table, exits
  0 and does not create or modify `fill.json`; on a wrong bar sum, wrong
  duration count, wrong cell bar count or bad rest it exits 2 naming the
  line/bar and still writes nothing.
- Contract/doc tests assert the step mentions the melisma split rule, the
  `ins` field pointer, `paper.py init/add` or the minimal brief keys, and no
  longer uses fixed conflicting tempo ranges in commands.
- `arrange.py apply` with a non-skill `--engine` path exits with the named
  error; a valid path works; the two docs agree.
- Bar-count tests cover compile/validator/audit agreement on `file_bars` vs
  `bars`, including a DS-like 210 written / 209 musical fixture.

**Done when:** tests green twice; no new musical gate; `SKILL.md` reading-
load and link checks stay green. **Checkpoint:** C1 `v0.3.17-rc1`.

### W2 — cards before writing and a valid record (V04, V05, V08 partial)

**Files:** `scripts/craft_cards.py`, `scripts/package_out.py`,
`SKILL.md`, `references/inputs.md`,
`references/vocal_craft.md`, `references/package.md`, `references/gates.md`,
`assets/craft_cards.json` (`when` values or renderer fix); tests:
`tests/test_craft_cards.py`, `tests/test_package_out.py`,
`tests/test_default_mode.py`, `tests/test_inputs_page.py`,
`tests/test_judge_contract.py`, new `tests/test_craft_record.py`.

**Change:**

- Fix the duplicate label: make `assets/craft_cards.json` `when` values name
  the target file without a leading "before" (or render without doubling) so
  `craft_cards.py show` prints `(before melody.json and ins.json)` once. Add a
  test over all eight cards.
- Add `craft_cards.py init --song-dir <dir>`: write
  `16_work/craft_decisions.json` with `answers` entries for all eight cards
  (`card`, `question`, empty `answer`, `where`) and `deviations: []`; never
  overwrite an existing file (print its path); create `16_work/` if needed.
- Put card reading and answering in numbered order before the file each card
  shapes: step 3 before `arrangement.json` shows `meter_tempo_choice`,
  `small_chorus_lift` (and W3 adds `breath_and_answer`); step 4 before
  `melody.json` shows the melody cards; step 5 before `ins.json` shows
  `second_voice_character`. Keep the wording short and point to the record
  shape in `references/inputs.md` §6. Do not make missing answers a gate.
- `package_out.py`: when `16_work/craft_decisions.json` exists, parse it;
  refuse with one named error if it is not valid JSON or not an object with
  list `answers` and list `deviations`; do not require any answer, reason or
  specific card, and do not fail when the file is absent. A missing file stays
  visible to the judge as missing.
- Update `references/vocal_craft.md`/`gates.md`/`SKILL.md` to say the record
  is an expected working file, answered before writing, and that the judge
  reports answered/missing/departed cards; no tool gates the content.

**Tests:**

- Every card label has one "before"; `craft_cards.py init` writes all eight
  card ids/questions and refuses to overwrite; `show` does not write files.
- `package_out.py` packages with a missing record (advisory) and with valid
  partial answers; refuses malformed JSON and wrong top-level shape naming the
  file; a valid record with missing cards still packages.
- `SKILL.md` contract test asserts card show/init precedes each write step and
  does not claim the judge is optional or the record is a gate.
- Judge fixture with a missing or invalid record reports it in Compliance
  without failing delivery.

**Done when:** tests green twice; missing answers remain non-blocking;
malformed record does not reach the judge silently. **Checkpoint:**
C2 `v0.3.17-rc2`.

### W3 — priced breath and prosody memory (V02, V06; D3, D4)

**Files:** `scripts/arrange.py`, `scripts/sketch_melody.py`,
`scripts/write_ins.py` (only if breath-bar answer needs an existing `on`
mode verified), `SKILL.md`, `references/arrangement.md`,
`references/vocal_craft.md`, `references/inputs.md`; tests:
`tests/test_arrangement.py`, `tests/test_breath.py`, `tests/test_prosody.py`,
`tests/test_melody_rhythm.py`, `tests/test_skill_md_contract.py`,
`tests/test_prosody_weight.py`.

**Change:**

- Add a `poem_breath` form to `arrange.py options` (available under
  `--form all` and `--form poem_breath`): keep the poem's section map and, for
  every verse/chorus section whose line-bar sum is 8 or more, attach
  `tail_bars: 1` as a full-bar vocal rest for the instrument to answer; expose
  the breath count and the written/instrumental bars and real seconds in the
  option row and `sections`; price it in the tempo table like any bar. Ensure
  `arrange.py apply` and `form_plan.json` preserve `lead_bars`/`tail_bars`
  (verify existing support; fix only if a gap appears). Do not select it by
  default; all options still choose nothing for the composer.
- Move `breath_and_answer` from the `sketch_melody.py` melody-card list to
  `SKILL.md` step 3 before `arrangement.json` (and keep the other melody cards
  in step 4). `references/arrangement.md` documents the breath option,
  `lead_bars`/`tail_bars`, and that `author_fill.py` inserts no rest; give one
  short legal `r:<beats>` / full-bar rest cell example.
- `sketch_melody.py`: for every line, read `lyrics_scan.json` line
  `prosody.tokens`/`prosody.weights` and print the syllable weights grouped by
  the same bar boxes as the skeleton (for example `box: H L H | H H`). If the
  scan lacks weights, fall back to `prosody_weight.weights(text)`. Label it
  "memory only; not a target"; print no score, ratio or pass/fail. Keep output
  compact under the reading budget.
- Second-voice preview belongs to W4; here only verify that `on: instrumental`
  can place a short answer in the added tail bar without failing the final
  outro rest rule.

**Tests:**

- `arrange.py options --form poem_breath` returns at least one fitting option
  (when one fits the ceiling) containing `tail_bars: 1` on every 8+
  verse/chorus section; applies cleanly to a skeleton; total bars/seconds
  match the tempo table; `poem` and `poem_interludes` remain unchanged.
- A fixture using the breath bar plus an `on: instrumental` answer compiles
  and `validate_and_inspect.py` reports a full-bar vocal rest inside the sung
  section (and `phrasing` passes for that fixture); a normal no-rest fixture
  still compiles with no inserted rest.
- `sketch_melody.py` prints weight strings aligned to syllable count per bar
  for a line with weights and still works when the scan lacks prosody; no new
  numeric target appears in `assets/craft_cards.json` or tests.
- Card-order contract: `breath_and_answer` shown before `arrangement.json`,
  not duplicated in the melody card list.

**Done when:** tests green twice; a breath choice fits the 300 s ceiling in a
fixture; no forced rest or new gate. **Checkpoint:** C3 `v0.3.17-rc3`.

### W4 — short examples, accessible material and second-voice preview (V07, V08, V09; D5)

**Files:** `scripts/sketch_melody.py`, `scripts/rhythm_menu.py` (docs/pointer
or compact output only), `scripts/write_ins.py`, `scripts/corpus_use.py`
(optional seed list pointer only), `SKILL.md`, `references/vocal_craft.md`,
`references/arrangement.md`, `references/corpus.md`, `assets/craft_cards.json`
(only if a witness note needs alignment); tests: `tests/test_rhythm_vocab.py`,
new `tests/test_rhythm_menu.py`, `tests/test_second_voice.py`,
`tests/test_examples.py`, `tests/test_skill_links.py`,
`tests/test_reading_load.py`.

**Change:**

- Surface `rhythm_menu.py` in `SKILL.md` step 4 and `references/arrangement.md`
  as an optional tool: it lists corpus bar rhythms that fit each sung bar's
  syllable count (`assets/rhythm_vocab.json`, 2/4 and 4/4). Keep its stance:
  raw material to copy, bend or ignore; not a template or target. Optionally
  `sketch_melody.py` prints a one-line pointer to the command and its output
  file; do not dump the whole menu into the card.
- Add to `references/vocal_craft.md` a short "Examples (behavior, not
  templates)" section: three or four 2/4 rhythm cells showing rest/breath,
  dotted value, syncopation and a changed return before/after; one short Ajam
  phrase-shape example (2–4 bars) using behavior (speak on a pitch, repeat,
  leap, close) with the SheetSage2/transcription caveat and no requirement for
  a reference file. Keep the wording short and local; do not add a full lyric
  template.
- Add `sketch_melody.py --seeds`: optionally print up to two `major-like`
  phrases from `assets/phrase_bank.json` in a readable degree/beat line with
  the explicit label "seed material; transcription-level, maqam unverified;
  adapt or ignore; not a template". No new corpus data; `provenance.json`
  remains a receipt when material is imported, not a gate.
- Add `write_ins.py --dry-run` (or `--explain`): with an existing
  `ins.json` and `fill.json`/skeleton, print the per-section, per-rule bar
  placement and whether each bar is vocal-silent (or a gap), and exit without
  writing `fill.json`. Do not print a target overlap percentage; the composer
  sees where the rules land before committing. Keep normal run behavior
  unchanged.
- Clarify in `SKILL.md` step 5 / `references/arrangement.md` that the
  second-voice card is shown before writing `ins.json` and that a bed is a
  choice the composer may defend in writing, not a tool default to follow.

**Tests:**

- `rhythm_menu.py` remains deterministic and optional; `SKILL.md` names it at
  step 4; its listed shapes include 2/4 and 4/4 and it writes nothing unless
  `--out` is given (existing behavior verified).
- `sketch_melody.py --seeds` prints at most two labelled phrases, exits 0 when
  the bank has no `major-like` phrase, and writes no melody file.
- Short example tests check no numeric target/reference band is added, the
  SheetSage2/transcription caveat is present, and docs stay under the reading
  budget.
- `write_ins.py --dry-run` writes no `fill.json`/changes no file, names the
  section/bars for `all`, `line_ends` and `vocal_gaps` rules, and normal run
  output is byte-identical to the existing fixture.

**Done when:** tests green twice; examples are reachable at the decision;
second-voice preview writes nothing. **Checkpoint:** C4 `v0.3.17-rc4`.

### W5 — honest style claims and owner-facing numbers (V10, V11; D6, D7)

**Files:** `scripts/validate_and_inspect.py`, `scripts/style_targets.py`
(only if a helper is needed), `scripts/paper.py` (only check-brief wording if
needed), `SKILL.md`, `references/style_targets.md`, `references/metrics.md`,
`references/package.md`, `agents/judge.md`, `references/judge.md` (judge
compliance wording; mode label is W6); tests:
`tests/test_honest_metrics.py`, `tests/test_craft_report.py`,
`tests/test_metrics_doc.py`, `tests/test_live_docs.py`,
`tests/test_skill_md_contract.py`, new `tests/test_style_truth.py`.

**Change:**

- Add a `style_audit` list to `report.json` (and a short summary line) built
  from `brief.json` `style_terms` and the measured report: for each row,
  record the term(s), status, declared target key/value if any, and the
  matching measured value(s) from the existing report fields (`melisma` rate,
  `chorus_lift`, `call_response_breakdown`, `ins_under_vocal`, etc.). If a
  row names a known unrepresentable style word (`massive choir`, `microtonal`
  in the style table) with `status: kept`, include a `claim_note` flag such as
  `kept_non_notatable`; do not change `ok`, do not fail `--strict`, do not
  block packaging. The judge reads `style_audit` and cites any contradiction
  in Compliance.
- Keep `paper.py check-brief --require-style` and `package_out.py`'s style
  coverage gate; update `references/style_targets.md`, `references/inputs.md`
  and `SKILL.md` step 2 wording: every `style.txt` phrase needs one honest row;
  `adapted`/`dropped` with what is delivered is normal; do not mark a word
  kept to satisfy a gate. Add a minimal style-row example with `dropped` +
  `replaced_by` and one with `adapted` + `why`.
- Number pull: change `SKILL.md` step 6 so the composer fixes only hard
  mechanical errors (from `validate_and_inspect --strict` / `compile_abc.py`),
  writes optional `16_work/revision.md` for musical choices, and does not
  re-edit notes to raise a numeric row; remove the three-pass number-chasing
  wording. In `validate_and_inspect.py`, print a short composer summary of
  craft observations as plain counts/words without the threshold/target
  numbers (the JSON report keeps its existing detailed rows for the owner and
  judge). Mark the threshold rows in `references/metrics.md` as owner/judge
  reference mirrors, not writing goals. No threshold value changes; no report
  field is removed.
- `references/judge.md` Compliance section: when `style_audit` exists, quote
  any kept claim the score does not deliver; still no rule-break language and
  no gate. The judge may say a deviation was a good choice.

**Tests:**

- Fixture with a `kept` style row and matching behavior shows the measured
  value in `style_audit`; fixture with `melismatic` kept and 1.0 notes per
  syllable / no melisma groups shows the measured value beside the kept row
  (the judge can call it a mismatch), but `ok: true`, no error and packages
  cleanly; a `massive choir` kept row gets the `claim_note` observation only.
- `check-brief --require-style` still refuses a missing style phrase and still
  accepts an honest `adapted`/`dropped` row; no new content gate.
- Composer summary stdout has no target/threshold numbers for craft rows;
  `report.json` retains the existing craft/target values; `SKILL.md` step 6
  no longer tells the composer to rerun to raise a row.
- Doc test: `references/metrics.md` says thresholds are owner/judge mirrors,
  not composer goals; no new reference/dataset number enters a card or gate.

**Done when:** tests green twice; style claims are visible beside measurements
without gating; composer review step is not a number chase. **Checkpoint:**
C5 `v0.3.17-rc5`.

### W6 — judge mode honesty and read-only compare (V12; D8)

**Files:** `SKILL.md`, `agents/judge.md`, `agents/song.md`,
`references/judge.md`, `scripts/song_state.py` (record mode if needed),
`references/package.md` (judge notes); tests: `tests/test_judge_contract.py`,
`tests/test_agents.py`, `tests/test_run_contract.py`,
`tests/test_song_state.py`, `tests/test_roles_contract.py`,
`tests/test_skill_md_contract.py`, `tests/test_install_agents.py`.

**Change:**

- Add a `**Review mode:**` field to the judge page shape in
  `references/judge.md`: `independent` when the judge subagent runs separately
  (the multi-agent `agents/song.md` path), `self-review (same agent)` in the
  single-agent/claude.ai step. Update `SKILL.md` step 7 to tell a
  single-agent host to write that label and to call the page a self-review;
  never call it independent there. `agents/judge.md` keeps the independent
  stance for the separate subagent, adds the mode line, and retains the
  read-only/no-gate/no-composer-note rules.
- `song_state.py judge --outcome ...` records `judge_mode` (`independent` or
  `self-review`) in `status.json`/`RUN.md` when known; never blocks delivery
  or `done`. `agents/song.md` spawns the judge subagent after packaging and
  records its mode; a judge failure/missing page is recorded and delivery
  still finishes.
- Judge reads `16_work/craft_decisions.json` and `style_audit` when present:
  reports missing cards, malformed/missing record, and style-claim
  contradictions in Compliance; never invents answers; treats a deliberate
  deviation with a reason as a choice.
- Compare mode stays optional and read-only: only when the owner supplies a
  same-song reference path; verify identity (same words/44 lines/429
  syllables/maqam/style) before comparing; if identity is unverified, say so
  and stop. No reference is assumed; no reference file is required for review
  alone; no notes feed back to the composer.
- `references/package.md`/`SKILL.md` keep the judge outside `out.zip`, never a
  package slot, never a gate.

**Tests:**

- Single-agent contract fixture produces a judge page with
  `Review mode: self-review (same agent)`; separate-agent fixture produces
  `independent`; both include all page headings, tags and ≤3 listening checks,
  no grade/percentage/gate/composer note.
- Song flow with fake judge records `judge_mode` in `status.json`/`RUN.md`,
  passes `verify` and `done`, and leaves `out.zip` members unchanged; missing
  or failed judge never blocks delivery.
- Judge sees a malformed `craft_decisions.json` and reports it in Compliance;
  an honest partial record lists missing cards; `style_audit` mismatch is
  cited without calling it a rule break.
- Compare mode refuses a mismatched reference identity and works with a
  same-song fixture only when one is supplied; review-alone works with none.

**Done when:** tests green twice; judge page always states its mode; no gate
or composer feedback added. **Checkpoint:** C6 `v0.3.17-rc6`.

### W7 — release build, acceptance and three-model rerun (D9, D10)

**Files:** version files (`VERSION`, package/skill metadata, `install.sh`/
`build_release.py` allowlists only if new files were added), `README.md`,
`docs/CONTEXT.md` or changelog as the release convention requires,
`docs/archive/E2E_0.3.17.md` (new evidence page), `PROGRESS.md`; tests:
`tests/test_release_versions.py`, `tests/test_dist_truth.py`,
`tests/test_e2e_acceptance.py`, `tests/test_install.py`,
`tests/test_template_workspace.py`, `tests/test_package_v3.py`,
`tests/test_judge_contract.py`.

**Change:**

- Bump the skill/release version to `0.3.17`; update the release notes/summary
  with the changed behavior (dry run, cards before writing, priced breath,
  prosody card, rhythm/seed examples, dry-run ins, style audit, judge mode).
  Include new scripts only through the explicit allowlist; no generated song
  folders, `out.zip`, `judge.md` or `__pycache__` in the repo.
- Build the release artifacts (`dist/*.zip` / skill bundle) as the repo
  convention requires; run deterministic acceptance on the example workspace
  and confirm install/claude-skill parity and the two full suite runs without
  `abc2midi`.
- After the owner runs the same 44-line poem on DeepSeek, Claude and
  Nemotron against v0.3.16's reference, write `docs/archive/E2E_0.3.17.md`
  with the same rows as §1.1 and the feedback intersection summary. Numbers
  are observations only; no pass/fail threshold and no reference target.
- Tag `v0.3.17` when the owner's rerun table is present and the plan is
  accepted; push the tag and report the release path.

**Tests:** full suite green twice without `abc2midi`; release checks,
installer allowlists, dist truth, version consistency and docs/live checks
green; archive page has no target/gate language.

**Done when:** `v0.3.17` built, accepted, pushed and tagged; `PROGRESS.md`
records the final suite result and next step. **Checkpoint:** C7 `v0.3.17`.

---

## 5. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** Branch `release/0.3.17` from `main` at the
v0.3.16 release commit (merge `release/0.3.16` first if `main` has not got it
yet); tag the base `pre-0.3.17`; push branch and tag. If the tree is dirty,
commit it first as `baseline: 0.3.16`.

**2. One commit per workstream item.** Message:
`W1: contracts, dry run and counting truth [suite: green]`. Split only when a
change genuinely spans two ideas. Never one big commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.17`. A step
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
| C0 baseline | branch + plan/progress | `pre-0.3.17` |
| C1 contracts/dry run/counts | W1 | `v0.3.17-rc1` |
| C2 cards/record | W2 | `v0.3.17-rc2` |
| C3 breath/prosody | W3 | `v0.3.17-rc3` |
| C4 examples/ins preview | W4 | `v0.3.17-rc4` |
| C5 style truth/numbers | W5 | `v0.3.17-rc5` |
| C6 judge mode | W6 | `v0.3.17-rc6` |
| C7 release | W7 | `v0.3.17` |

**11. No question between steps.** The plan is approved once this document is
approved. Run W0 to W7 without asking between workstreams or commits. Stop
only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §3;
3. a push you cannot fix;
4. the release tag (after the owner's rerun table is ready).

A question answerable from this plan or the code is answered there, written
into `PROGRESS.md`, and the work continues.

**Stop rule for a session.** If context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

---

## 6. Execution order

W0 baseline → W1 contracts, dry run and counts → W2 cards and record → W3
breath and prosody → W4 examples and ins preview → W5 style truth and numbers
→ W6 judge mode → W7 release build, acceptance, owner three-model rerun →
`v0.3.17`.

---

## 7. Out of scope

- Audio/MIDI rendering, timbre, pronunciation, mix, or any ear judgement by
  code; the judge stays a read-only text page for the owner.
- Changing `docs/ai_tools_principles.md` or turning cards, judge rows, style
  observations, similarity, reference bands or dataset statistics into gates
  or numeric targets.
- Passing `y`, dataset statistics or a reference to the composer as a target
  or template; assuming a reference file always exists.
- Replacing the 44-line poem or the same three models for the release
  verification run.
- Moving `judge.md`, host logs or `status.json`/`RUN.md` into `out.zip`;
  removing the native stop bar or changing its grammar; making `abc2midi`
  mandatory.
- Importing pop repertoire, Western functional harmony, the 82 threshold,
  17-condition gate language, mixing/Suno layers or the full ARR-SPEC schema
  from the external library.

---

## 8. Charter check for the whole plan

1. **Costly error test.** Code owns counts, bar mapping, cell validation,
   breath-bar pricing, prosody weight memory, style measurements, bar counts
   and judge record checks. It saves the model from arithmetic and lost detail;
   it does not choose melody, rhythm or words.
2. **Coverage test.** New hard checks are closed mechanical rules: JSON
   syntax/shape of a present record, missing `--engine` folder, bar-count
   fields, `author_fill --check` counts, and the existing bar/syllable/word
   gates. Open musical questions (breath amount, melodic memory, second-voice
   character, style truth, lift size) are cards, examples, observations or
   judge advice, never gates.
3. **Human expert test.** An expert can choose any meter/tempo/form inside
   the clock, skip the breath option and write a reason, answer or depart from
   any card, use, bend or ignore the rhythm menu and seed phrases, write a
   non-standard rhythm with a written reason, and leave a style word adapted
   or dropped; code does not forbid or score the taste.
4. **Separation test.** All reference and dataset statistics stay in §1 and
   in owner/judge reference pages; no number from them enters the composer as
   a target, a card threshold, an audit band or a package gate. The judge
   reports observations with tags and bar ranges, never one score.
