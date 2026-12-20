# Implementation Plan — 0.3.16: honest mechanics, craft standards and an independent judge

**Date:** 2026-12-19
**Status:** plan only; no code, skill, gate, test, version or release change has
been made from this plan yet.
**Base:** the v0.3.15 release (merged into `main` with the 177-row dataset);
branch `release/0.3.16` from `main` at this plan commit; baseline tag
`pre-0.3.16`.
**Release tag:** `v0.3.16`.
**One sentence:** fix the nine mechanical defects found in the v0.3.15 runs
first, then make the measures honest, give the model short behavior cards at
the decision steps, and run an independent read-only judge for the owner after
packaging; no taste gate and no numeric target from any reference or dataset.

The facts used here were measured on three matching v0.3.15 packages (DeepSeek
4.1 flash, Claude Sonnet, Nemotron Ultra 550B) on the same 44-line Ajam qasida
(429 syllables, 5:00 ceiling), on the reference `y` (`ajam_f9cb7bf5.abc`, a
SheetSage2 transcription of a liked Suno track), and on a coarse scan of the
177-row dataset. The evidence register is `research/FACTS_0.3.15.md` on the
`research` branch; key numbers and the defect register are copied into §1 so
this plan stands alone. Packages and reference are saved in
`research/v0315_output/` on that branch.

---

## 0. In plain words

v0.3.15 produces a valid, complete, cheap score. All three models passed the
mechanical gates, kept the words, and packaged a score. The owner still hears
something weaker than the liked tracks.

Two things are true at once:

1. **Some tools still mislead or contradict the docs.** A `Lyrics:` heading
   leaks into `style.txt` and makes the brief check demand a style row for
   nothing. A doc example fails its own validator. A melisma can get a zero
   duration. The budget message forbids a trade the skill sanctions. No step
   creates the `provenance.json` the packager demands. A missing maqam silently
   becomes Kurd. The form menu ignores the real poem and offers no instrumental
   bars. Contracts are listed only at the end of the skill. The audit has a
   hidden 2.5-second margin (297.5 s) under a 300 s brief.
2. **The quality loop rewards the wrong things.** The default targets ask for
   a call-response score that rewards echo noise, a chorus lift of 3
   semitones when the liked reference lifts 2, and a melisma number while the
   same skill says never add notes to raise it. The audit scores reference
   bands measured on a different song. The second voice is allowed to be a
   continuous pad. A singer can go 112 seconds without a full-bar breath and
   still ship, and the model is told a one-bar cell repeats when it fits. No
   step asks for a musical decision, no page requires the craft material that
   is already in the repo, and nothing listens after the score exists.

This plan repairs the mechanical layer first, then the quality layer:

- remove the contradictions and silent defaults, and make every measure report
  what the ear actually hears (separate full-bar breath answers from in-bar
  notes; no single success number; no foreign reference bands);
- put eight short **pattern cards** in front of the model at the decision
  steps: breath and answer, second voice as a character, each bar its own
  rhythm, a changed return, short syllabic values, speak on a pitch with
  repeats and leaps, a small chorus lift, and 2/4 as a normal meter. Each
  card gives a 2–4 bar witness, what to notice, what not to copy, and one
  decision question. The answer, or one written
  reason for departing, goes in the worksheet record;
- add an independent, read-only **judge** that runs automatically after the
  package is assembled and writes one plain page for the owner: what the score
  shows, what the ear should listen for, the weak places with bar references,
  and what the score alone cannot settle. It never edits the notes, never
  blocks delivery, and never becomes a target the composer chases;
- verify the result by re-running the same 44-line poem on the same three
  models and comparing with the same table.

What the plan does not do: no taste gate, no beauty score, no octave rule, no
copying of the reference notes, no dataset aggregate as an input or target, no
audio render, no new maqam textbook.

---

## 1. Facts and defect register

### 1.1 What the matching v0.3.15 run measured

Reference `y` is a SheetSage2 transcription of a Suno track made with the same
prompt, style and lyrics. It is a direction, not a template: its 68% Ajam
overlap (which fails our own HARD row), key spelling and off-tonic ending are
likely transcription artifacts. Dataset figures are shown only where they are
behavioral (breath, second voice, rhythm, structure); pitch figures from the
dataset are transcription-level.

| Measure | Reference `y` | Dataset 177 median | DeepSeek | Claude | Nemotron |
|---|---:|---:|---:|---:|---:|
| meter / tempo | 2/4 · 72 | 78 tracks 2/4, 99 4/4 | 4/4 · 110 | 4/4 · 110 | 4/4 · 108 |
| bars | 174 | — | 131 | 135 | 130 |
| vocal notes / instrument notes | 579 / 187 | — | 497 / 387 | 483 / 257 | 429 / 450 |
| repeated-pitch share (`repeat_ratio`) | 0.38 | 0.34 | 0.06 | 0.10 | 0.01 |
| stepwise share (`step_ratio`) | 0.50 | 0.50 | 0.88 | 0.80 | 0.86 |
| notes per beat (`onsets_per_beat`) | 1.66 | 1.85 notes/s | 0.95 | 0.89 | 0.83 |
| full-bar vocal rests | 39 | median 22 | 16 | 1 | 0 |
| inner-rest beats | 52.0 | — | 42.5 | 14.0 | 13.5 |
| instrument under vocal (`ins_under_vocal`) | 0.09 | 0.12 | 0.43 | 0.46 | 0.95 |
| distinct bar rhythms / sung bars | 76/135 = 0.56 | 0.54 | 36/115 = 0.31 | 16/134 = 0.12 | 4/118 = 0.03 |
| longest vocal run without full rest | 10.8 s | — | 21.0 s | 111.8 s | 37.5 s |
| chorus lift (semitones) | 2 | median 2; 106/177 ≤2, 113 ≤3 | 14 | 7 | 8 |
| median vocal note length | ~1.5/16 | 0.26 s | ~3.4/16 | ~4.0/16 | ~4.7/16 |
| craft `phrasing` | — | — | below | below | below |

Source: `validate_and_inspect.py` fields, `audit_score.py`, `report.json` craft
rows, and the 2026-12-19 coarse dataset scan (simple bar parser; exact tool
definitions not guaranteed). The reference is not a target.

### 1.2 Mechanical defects M01–M09

All are confirmed on the v0.3.15 tree; evidence and line numbers are in
`research/FACTS_0.3.15.md` §1. None is taste.

| ID | Defect (short) | Fix in |
|---|---|---|
| M01 | `save_lyrics.py split_paste()` keeps a `Lyrics:` heading in `style.txt`; `paper.py` then demands a style-ledger row for `"Lyrics:"` (DeepSeek hit it) | W1 |
| M02 | `references/paper.md:73` kept example has no `where`/`why`; `paper.py:706-708` rejects it | W1 |
| M03 | `author_fill.py _degree_token_dur()` can give later melisma pitches `:0`; `compile_abc.py` later rejects `bad_duration` without line id | W3 |
| M04 | `song_budget.py` message says “do not cut bars to fit” while `SKILL.md` step 3 sanctions `shorter_line` (DeepSeek hit it) | W2 |
| M05 | `provenance.json` is required by `package_out.py` but no step creates it; `blueprint_schema.md` calls it optional and “never blocks” (DeepSeek and Claude wrote `[]` after a packaging error) | W1 |
| M06 | silent maqam default `kurd` in `sketch_melody.py` and `write_ins.py` when brief has no maqam (Claude saw `maqam kurd` on an Ajam song) | W2 |
| M07 | `arrange.py options` is six fixed tuples, returned two options (`epic_arc`, `plain`), both `trade=yes`, `instrumental_bars=0`; preset sections ignore the real poem map | W2 |
| M08 | contracts are incomplete at steps 2–5 (brief/melody/ins/arrangement shapes only listed at the end of `SKILL.md`); model churn: brief 4–6 rewrites, ins up to 5, melody up to 4 | W2 |
| M09 | audit HARD limit is 297.5 s (`--max-seconds 299` × `duration_margin 0.995`) while the brief ceiling is 300 s; hidden 2.5 s; clocks disagreed in an intermediate Claude pass | W3 |

### 1.3 Quality defects Q01–Q10

These are the reasons the ear hears the candidates below the reference. The
design cause in v0.3.15 is named with each; none becomes a numeric gate.

| ID | Defect (short) | Fix in |
|---|---|---|
| Q01 | The desired tone is not named or shown; the skill does not use repeated-pitch share, leap share, notes/beat or note length as a behavior to aim at (only the melisma number is a target) | W4, W5 |
| Q02 | `call_response` measures the opposite: default `>= 0.5` counts in-bar echoes and misses full-bar silences; reference measures 0.18; candidates reach 0.86–0.93 with 0–16 full-bar rests | W4, W5 |
| Q03 | The skill asks for breath but the clock forbids it: `phrasing` wants a full-bar rest per sung section; 300 s ceiling + 3-bar `shorter_line` trade leaves no free bar; all three leave `phrasing` below and ship | W3, W4, W5 |
| Q04 | Melody surface targets conflict: default `melisma >= 1.4` vs “never add notes to raise a melisma number”; candidates write long held values (notes/beat 0.83–0.95 vs 1.66) and lower the target | W4, W5 |
| Q05 | The loop teaches repetition of the rhythm cell: “a one-bar cell repeats when it fits” / “repeats across the line”; distinct bar rhythms 31/12/3% vs 56%; longest run up to 112 s | W5 |
| Q06 | `chorus_lift` chases an octave: default `>= 3 st`, audit band 3.0, while the reference lifts 2 st and keeps density; candidates lift 14/7/8 st | W4, W5 |
| Q07 | The second voice is allowed to be a bed: default `ins_under_vocal` max 0.5 and audit band 60%, reference 9%; craft prose asks for a character but no step requires it; candidates 43/46/95% | W4, W5 |
| Q08 | Reference bands come from a different song (`kurd_982e3dca.abc`); the Ajam reference matches only 6/8 of them; DeepSeek scored 7/8 while sounding unlike the desired reference | W4 |
| Q09 | The definition of done excludes all of this: craft/style/bands are observations that never block; step 6 reads only its own reports; no ear or judge is in the loop | W5, W6 |
| Q10 | Default meter/tempo pulls away from the reference without a constraint: intake/budget/menu default 4/4; all three chose 4/4 at 108–110; 2/4 at 72 fits 5:00 and 78/177 dataset tracks are 2/4 | W4, W5 |

### 1.4 Agreed design facts D01–D06

From `research/FACTS_0.3.15.md` §6; these are conclusions, not implementation
decisions.

- **D01 Roles and done:** the skill designer owns the definition of done and
  the craft standard; tools guard counting and mechanics; the agent makes
  musical choices inside them. v0.3.15 defines done as valid ABC plus HARD
  gates; leaving craft below is compliant.
- **D02 Missing category:** between a hard gate and an ignored observation
  there is no “craft standard”: expected, deviable only with a written reason,
  not a mechanical blocker.
- **D03 Craft knowledge is already on the shelf:** `references/vocal_craft.md`,
  `references/arrangement.md` and `assets/example_craft_fill.json` contain the
  right prose and an example, but no step asks for the named decisions.
- **D04 Mind / code / ear split:** model makes and explains craft choices from
  a short brief and short examples at the decision point; code owns counting,
  budgets, schemas and mechanical checks; the ear/judge owns whether breath
  feels natural, whether the second voice is a character or a pad, whether a
  deviation reason is good, and whether the score has anything worth hearing.
  No textbooks, long dumps or flattery.
- **D05 Reference is a direction, not a template:** aim at the behaviors in
  §1.1; never copy notes or turn them into a gate. The owner's decision below
  extends this: do not assume a reference score always exists; the skill
  states the desired behavior from evidence.
- **D06 External library discipline:** borrow decision-forcing fields,
  testable rules/self-checks, separate compliance from machine-tell count,
  written reasons for legitimate deviation and evidence tiers. Reject the 82
  threshold, 17-condition gate language, pop form, mixing/Suno layers and the
  full ARR-SPEC schema.

### 1.5 Dataset witnesses and pattern-card evidence

The 177-row dataset (`datasets/177_abc_lyrics_dataset_enriched.pkl` on `main`)
is a SheetSage2 transcription of Suno audio. It is evidence of **behavior**
(breathing, answering, second-voice activity, rhythm variety, phrase return),
not proof of maqam, key spelling, meter or exact pitch. A coarse scan found
166/177 tracks with a full-bar vocal rest followed within the next bar by a
short instrument phrase while vocal rests. These figures are reviewer and
design evidence; they are never an input, template or numeric target for the
agent.

Candidate witnesses (rows are listed in `FACTS_0.3.15.md` §7–§8):

| Card / witness | Dataset row and track | Bars and behavior | Shortfall |
|---|---|---|---|
| Breath and answer | row 4, `5a30fe55-88d8-4939-86c0-b8ebfaa07f75` (Ajam column, 2/4, Q67, K:Dm note: transcription spelling unreliable) | bars 42–45: vocal `f2e2dddd` / `de2Ac2cB`, full-bar rest (`Z`) while ins answers `z2bbbz2g`, then vocal re-enters late and ins finishes and rests | Q02, Q03 |
| Second voice is a character | row 2, `541050d9-0dde-4f90-a650-2352ab8a0b19` (Ajam, 4/4, Q75, K:Cm) | interlude bars 36–39: four bars of vocal rest with a four-bar instrument melody; at verse 2 bar 40 vocal returns (`z2EFG2AG3G2c4`), ins plays `e2z12z2`, then bars 41–43 silent | Q07, Q05 |
| Each bar its own rhythm | row 2, verse 1 bars 7–9 | vocal `E2E2E2DC3CDE3G` / `F2z8C2D2EF-` / `F2FFF2EG2F2DF3G`: three rhythm patterns, inner rest in bar 8 | Q05 |
| The return is changed | row 2, chorus 1 bar 27 vs chorus 2 bar 49; bar 30 vs bar 52 | `e2e3de2eddd3cc-` vs `e2e3de2e2ddc2cc-`; `e2e2BAAGG4z4` vs `e2e2BAGGG4z4`: recognizable return, changed rhythm and ending | Q05, Q09 |
| Short syllabic values | row 2, verse 1 bar 7; dataset median note length 0.26 s | short values carry each syllable; notes/sec median 1.85 (behavioral reference only) | Q04, Q01 |
| Small chorus lift | rows 23 (`bb17d099...`, 2/4, Q71) and 26 (`60d31c7c...`, 4/4) | medians 74→75 and 74→76 semitones, density 2.19→2.17 and 2.23→2.23; dataset median lift 2 st (106/177 ≤2, 113 ≤3) | Q06 |
| 2/4 is normal | rows 2 (4/4, Q75) and 38 (`c35b1038-50c1-448e-80c0-7db40b0b8a8b`, 2/4, Q72) | both breathe and vary rhythm; row 38 bars 42–44 are `G8` / rest with ins `zEFGABcG` / `G2e2edcz`; 78/177 tracks are 2/4 (big-picture only) | Q10 |

Card rules (from `FACTS_0.3.15.md` §7):

- Cards are **craft standards**: expected, not a hard gate, not a note
  template. The agent writes one reason if it departs.
- Each card has: a name in ear words; a 2–4 bar witness with vocal and
  instrument side by side; what to notice; what not to copy (notes, rhythm
  cell, key spelling) plus the SheetSage2 caveat; and one decision question
  asked **before** `melody.json` or `ins.json`.
- Dataset witnesses are used for behavior only. For a pitch-sensitive card,
  use the verified reference `y` if a witness is shown, or label the source
  “transcription, maqam unverified.” Never quote a dataset ABC as maqam
  authority or copy its key signature.
- The skill states the desired behavior; it does **not** assume a reference
  score exists in the run and does **not** require one. No dataset aggregate
  appears in a card as a number to reach.

### 1.6 What the evidence can and cannot promise

- Fixing M01–M09 makes the tools honest and removes contradictions; it raises
  the floor.
- Fixing Q01–Q10 changes what the skill asks for and measures, and adds an ear
  for the owner; it does not make the model a better composer by itself.
- The distance to `y` is still musical choice, breath, second-voice character,
  short syllabic writing and the model's taste. `y` contains transcription
  noise.
- No statistic from `y`, the dataset or any fixture becomes a target,
  threshold or gate.

---

## 2. What changes at a glance

| Workstream | Main change | Defects / decisions |
|---|---|---|
| W0 | Baseline branch, archive 0.3.15 progress, write 0.3.16 progress, tag `pre-0.3.16` | — |
| W1 | Input split, paper example and provenance slot made consistent | M01, M02, M05 |
| W2 | Budget message, no silent maqam, real form menu, contracts at each step | M04, M06, M07, M08 |
| W3 | No zero-duration melisma; one owner ceiling shared by brief/arrange/compile/audit; check stale key bug | M03, M09 |
| W4 | Honest observation rows; no inverted targets or foreign reference bands; no default 4/4/kurd; no pass certificate | Q01, Q02, Q04, Q06, Q07, Q08, Q10 |
| W5 | Eight craft cards, decision record, written reasons, breath and second-voice guidance, role line | Q03, Q05, Q07, Q09; D1, D4, D6, D8 |
| W6 | Independent read-only judge for the owner, automatic after packaging; craft standard in done rules | Q09; D2, D5, D7, D9 |
| W7 | Full docs and examples sweep; one home per fact; contract tests | all |
| W8 | Version 0.3.16, build, deterministic acceptance, owner three-model rerun comparison, tag | all |

---

## 3. Decisions

**D1. Craft standard = short card before, advisory review after, reason if
departed.** Before writing `melody.json` and `ins.json` the model reads the
relevant pattern cards and answers each decision question in the work record
(`16_work/craft_decisions.json`). If it chooses another musical path it writes
one plain reason. Nothing in the card blocks delivery; cards are not a note
template and not a numeric target. The post-writing review is the independent
judge in D2.

**D2. The advisory review is an independent, read-only judge for the owner.**
It reads the finished package after it is assembled (not the composer's next
prompt), writes one phone-readable page `judge.md` beside `out.zip`, and
stops. It does not edit notes, the package or the tools; it does not block
delivery; its notes never return to the composer as targets. It keeps two
questions separate: **compliance** (“did the score follow the brief, gates and
craft cards, and if not, what reason was written?”) and **the ear** (“is there
something worth hearing; where are the weak places; what should the owner
listen for?”). It never merges them into one score, grade or percentage.

**D3. Repair order: mechanical first, then quality.** W1–W3 fix M01–M09 before
W4–W6 touch targets, measures, cards and judge. Docs and release follow.

**D4. Behavior, not an assumed reference.** The skill states the desired
behaviors with short cards and evidence. It must not assume a reference score
exists in a run. `y` is evidence only; cards do not require it. Dataset
witnesses are behavioral only; SheetSage2 caveat stays with every dataset
witness. For pitch-sensitive rules, use a verified reference witness or label
the source transcription-level. No dataset aggregate is given to the composer
as an input or target.

**D5. Honest measures and no inverted targets.** `call_response` reports
answered full-bar rests and in-bar gap answers separately (no single
`>= 0.5` default success number). `chorus_lift >= 3`, `melisma >= 1.4`,
`ins_under_vocal <= 0.5`, and the `kurd_982e3dca` reference bands are removed
from target/band behavior. Tone measures (repeated pitch, step/leap, notes per
beat, note length, full-bar rests, distinct bar rhythms, longest run, verse/
chorus medians and density) are printed as observation rows with their
definitions in `references/metrics.md`; they are sanity checks after writing,
never inputs or gates. `audit_score.py` prints HARD rows and plain
observations, never “FEEL rows passed” or a matched-bands score.

**D6. One clock and breath is craft.** The owner maximum (300 s in the v0.3.15
brief) is the only hard ceiling, stored once in `budget.json` and compared by
`check-brief`, `arrange.py`, `compile_abc.py`, `validate_and_inspect.py` and
`audit_score.py`. Remove the hidden 297.5 s margin. The budget message names
the real options: a no-trade fit, a wider tempo range, or an explicitly priced
`shorter_line` trade with cost; never silently delete a breath to fit. The
flow must allow a full-bar vocal rest with an instrument answer inside the
ceiling (for example a 2/4 72 plan); the card asks where the breath is and
what answers it. No forced rest count; no automatic rest insertion.

**D7. Tool truth before eloquence.** No silent `kurd` default; a missing maqam
stops with `[missing_maqam]` naming the field. `arrange.py options` uses the
actual poem/scan section and line map, prices instrumental bars in the total,
shows at least one option with instrumental bars when the brief asks for
interludes, and still chooses no default form or tempo. The full accepted
shape of every hand-written file is named at the step where the model writes
it. `provenance.json` has one consistent rule: a required delivery slot; the
loop creates it as `[]` when there is no reuse (or `corpus_use.py` writes
receipts); content never blocks a score.

**D8. Mind / code / ear split is visible in one short line.** The top of
`SKILL.md` says who does what: model chooses and explains; Python counts,
budgets, formats and checks; the independent judge reports to the owner.
Details live on the reference pages named at the step, not in basic-music
textbooks or long dumps.

**D9. Borrow discipline, not repertoire.** From the external library take
forced decision fields, self-checkable rules and written reasons, and the
separation of compliance from ear in the judge page. Reject the 82 threshold,
17-condition gate language, pop form, mixing/Suno layers and the full schema.

**D10. Verification means the same poem on the same three models.** After
W8's deterministic acceptance, the owner runs the same 44-line Ajam qasida
(429 syllables, 5:00 ceiling) on DeepSeek, Claude and Nemotron. The comparison
table uses the same rows as §1.1 and is recorded in
`docs/archive/E2E_0.3.16.md` (or a linked evidence page). Numbers are
observations only.

**D11. Definition of done.** Hard mechanical rules block delivery as before.
Craft cards are expected standards: answer each card question, and write one
reason in `16_work/craft_decisions.json` when departing from a card; leaving a
card unanswered is visible to the judge, not a delivery blocker. The judge page is for the owner and
never gates `--strict`, `package_out.py`, `verify` or `done`. Passing
mechanics is not a claim that the score is good.

**D12. Release.** The repair ships as `0.3.16`; `v0.3.16` is the release tag.
No taste, similarity, corpus, dataset or reference gate is added.

---

## 4. Workstreams

Each workstream is one commit (or a small sequence of commits where named),
pushed, with `PROGRESS.md` in the same commit. Every last commit of a
workstream has the full suite green, run twice without `abc2midi`.

### W0 — baseline and plan

**Files:** `PROGRESS.md`, `docs/archive/PROGRESS_0.3.15.md` (new archive of
the current page), `docs/PLAN_0.3.16.md` (already on `main`).

- Branch `release/0.3.16` from `main` at this plan commit; tag the base
  `pre-0.3.16`; push branch and tag.
- Archive the 0.3.15 progress page; write the 0.3.16 page (branch, plan, last
  item, next item, suite result).
- Run the suite at baseline and record the actual count in `PROGRESS.md`
  (reference baseline on v0.3.15: 683 passed, 7 skipped, 37 subtests passed
  without `abc2midi`; main also carries the reference dataset).
- Commit the archive/progress page after the baseline tag.

**Done when:** branch and `pre-0.3.16` are pushed; `PROGRESS.md` names 0.3.16
and `Next: W1`. **Checkpoint:** C0 `pre-0.3.16`.

### W1 — input, example and package truth (M01, M02, M05)

**Files:** `scripts/save_lyrics.py`, `scripts/package_out.py`,
`scripts/corpus_use.py` (only if an init helper is added),
`references/paper.md`, `references/blueprint_schema.md`,
`references/package.md`, `references/gates.md`, `SKILL.md` (package step
only), `agents/composer.md` (package step only), and tests:
`tests/test_save_lyrics.py`, `tests/test_paper.py`,
`tests/test_package_out.py`, `tests/test_package_v3.py`,
`tests/test_corpus_reuse.py`, `tests/test_examples.py`,
`tests/test_live_docs.py`.

**Change:**

- **M01 input split.** `save_lyrics.py split_paste()` strips a standalone
  `Lyrics:` heading line (case-insensitive, optional colon) from the style
  part; it keeps the verbatim `input.txt` untouched and writes only the style
  text to `style.txt`. `paper.py` then never demands a ledger row for
  `"Lyrics:"`. Keep the existing `---`/header split and its clear failure on
  ambiguity.
- **M02 paper example.** `references/paper.md:73` kept row gets a non-empty
  `where` or `why`; add a test that runs the documented example through
  `paper.py check-brief`/`paper check` so it cannot rot again.
- **M05 provenance.** Pick one rule and make code and docs agree: delivery
  requires `provenance.json` as a slot, and the loop creates it before
  packaging (`[]` when no corpus reuse; `corpus_use.py` writes or appends
  receipts when material is reused). If the workstream adds a helper, make
  the CLI explicit and tested. `package_out.py` missing-file error names the
  file and prints the exact fix. `blueprint_schema.md`/`package.md`/`gates.md`
  stop calling it both optional and required; content is never judged and
  never blocks, only the slot must exist. Add a step sentence to `SKILL.md`
  step 7 / `agents/composer.md` step 8.

**Tests:**

- A paste with `Lyrics:` before `---` saves the exact words, excludes the
  heading from `style.txt`, and passes `check-brief` without a `Lyrics:` row;
  an ambiguous paste still fails without writing.
- The `references/paper.md` kept example validates on a current fixture.
- Packaging a package without `provenance.json` fails naming the file and the
  fix; `[]` passes; a real receipt reaches `14_provenance.json`.

**Done when:** tests green twice; no doc calls provenance optional in
delivery. **Checkpoint:** C1 `v0.3.16-rc1`.

### W2 — tool truth: messages, defaults, menus, contracts (M04, M06, M07, M08)

**Files:** `scripts/song_budget.py`, `scripts/arrange.py`,
`scripts/sketch_melody.py`, `scripts/write_ins.py`, `scripts/paper.py`
(contract error text only if needed), `SKILL.md` (steps 2–5),
`agents/composer.md`, `agents/interpreter.md`, `references/arrangement.md`,
`references/inputs.md`, `references/blueprint_schema.md`,
`references/paper.md`, and tests: `tests/test_song_budget.py`,
`tests/test_arrangement.py`, `tests/test_form_plan.py`,
`tests/test_default_mode.py`, `tests/test_second_voice.py`,
`tests/test_brief_contract.py`, `tests/test_errors.py`,
`tests/test_error_tags.py`, `tests/test_reading_load.py`,
`tests/test_skill_md_contract.py`, `tests/test_live_docs.py`.

**Change:**

- **M04 budget message.** Rewrite the `TRADE`/budget guidance to match the
  sanctioned path: prefer a no-trade fit; if none fits, widen the tempo range,
  accept an explicitly priced `shorter_line` trade naming each cut line and
  cost, or an owner-approved longer ceiling. Never say “do not cut bars to
  fit” while the skill sanctions `shorter_line`; never silently cut a line.
- **M06 no silent maqam.** Remove the `kurd` fallback from `sketch_melody.py`
  and `write_ins.py` (and any other runtime fallback found). A missing brief
  maqam exits with `[missing_maqam]` naming `brief.json parameters.maqam` and
  writes no output; a valid Ajam brief never prints Kurd.
- **M07 real form menu.** `arrange.py options` builds its table from the
  actual `lyrics_scan.json`/`brief.json` section and line map, not six preset
  tuples; it supports `2/4` and `4/4` (any supported meter), prices
  instrumental bars in the total, and offers at least one option with
  instrumental bars when the brief asks for interludes/instrumental sections.
  It still chooses no default form, meter or tempo; the model writes
  `arrangement.json` with per-line `line_bars` and any trade. No hidden preset
  line map remains.
- **M08 contracts at the step.** At steps 2–5 list the complete accepted shape
  and a short valid fragment or exact key list, not only a file name:
  `brief.json` (`parameters`, `duration`, `spine`, `targets`, `lines`, ledger
  row `status`/`where`/`why`), `arrangement.json` (`sections`, per-line
  `line_bars` map, `trade` cost formula, meter/tempo fields), `melody/2`
  (`rhythm_cells` grammar, bar sums, explicit `r:<beats>`), `ins/2` (`cells`,
  `sections` rules, `on`, `density`, optional `rest_bars`, `vocal_gaps`).
  Tool errors name the field and the doc anchor. Keep `SKILL.md` within its
  reading-load guard; trim duplicated prose instead of adding a second copy.

**Tests:**

- Budget output for a tight poem names no-trade/wider-range/priced-trade
  options and never the old contradiction; a real `shorter_line` applies.
- Missing maqam fails with `[missing_maqam]` and no output for sketch and ins;
  an Ajam brief never shows `kurd`.
- `arrange.py options` on a non-preset poem shows its real sections, includes
  instrumental bars when asked, prices the bars, supports 2/4, and writes no
  chosen arrangement; preset section names do not appear.
- Contract tests/error tests check the named shapes and keys at the step that
  needs them; `test_reading_load.py` stays within the documented guard.

**Done when:** tests green twice; no silent default or contradictory message
remains. **Checkpoint:** C2 `v0.3.16-rc2`.

### W3 — melody durations and one clock (M03, M09, unconfirmed key check)

**Files:** `scripts/author_fill.py`, `scripts/compile_abc.py`,
`scripts/audit_score.py`, `scripts/paper.py`, `scripts/arrange.py`,
`scripts/song_budget.py`, `scripts/validate_and_inspect.py`,
`references/gates.md`, `references/metrics.md`, `SKILL.md` (clock example
only), and tests: `tests/test_author_fill.py`,
`tests/test_melody_rhythm.py`, `tests/test_duration_gate.py`,
`tests/test_arrangement.py`, `tests/test_paper.py`,
`tests/test_song_budget.py`, `tests/test_error_tags.py`, `tests/test_default_mode.py`, plus a new clock consistency test.

**Change:**

- **M03 zero melisma duration.** Fix `_degree_token_dur()` so no pitch token
  ever receives `:0`: split duration by exact allowed grid units and, where
  the grid cannot hold all pitches, fail early naming line, bar, pitch count
  and duration; `compile_abc.py` stays a backstop but receives no bad-duration
  melisma from `author_fill.py`. Test a melisma with more pitches than base
  units fails cleanly or splits into positive units, never `:0`.
- **M09 One clock.** Remove the hidden `0.995` margin or make it an explicit
  single shared constant that every tool compares against the owner ceiling;
  300 s in the brief means 300 s allowed by audit, inspect, compile, arrange
  and budget; the SKILL example passes the owner maximum (not 299). Compare
  bar/duration arithmetic across arrange, compile report and audit for the
  same fixture. Update `references/gates.md`/`metrics.md` wording.
- **Unconfirmed `set-param`/key check.** Add a regression test that runs
  `paper.py set-param key=F` on a fixture with `blueprint_skeleton.json` and
  asserts every downstream key matches (or the command refuses with a named
  error). If the bug reproduces, fix it here; if not, record the result in
  `PROGRESS.md` and the update note, not as a defect.

**Tests:**

- A melisma with too many pitches produces no `:0` and either a valid
  positive split or a named early error with line/bar; `compile_abc --strict`
  passes a legal melisma.
- A 300 s fixture passes audit/inspect/compile with the 300 s maximum; 300.5
  s fails HARD naming duration; the old 297.5 s hidden edge is gone; all
  tools agree on bars and duration for the same score.
- `set-param key` changes the skeleton key or fails clearly; no stale key
  survives.

**Done when:** tests green twice; one ceiling everywhere. **Checkpoint:**
C3 `v0.3.16-rc3`.

### W4 — honest musical observations and no inverted targets (Q01, Q02, Q04, Q06, Q07, Q08, Q10)

**Files:** `scripts/score_metrics.py`, `scripts/measure_targets.py`,
`scripts/validate_and_inspect.py`, `scripts/audit_score.py`,
`scripts/style_targets.py`, `scripts/craft_checks.py`,
`scripts/song_budget.py`, `scripts/intake_lyrics.py`, `scripts/arrange.py`,
`assets/target_profile.json`, `assets/benchmark_profile.json`,
`references/style_targets.md`, `references/metrics.md`, `references/gates.md`,
`references/arrangement.md` (measure text only), and tests:
`tests/test_honest_metrics.py`, `tests/test_targets.py`,
`tests/test_target_fixtures.py`, `tests/test_target_compare.py`,
`tests/test_metrics_doc.py`, `tests/test_craft_report.py`,
`tests/test_arrangement.py`, `tests/test_default_mode.py`,
`tests/test_defaults_golden.py`, `tests/test_example_craft.py`.

**Change:**

- **Q01 behavior observations.** Ensure the compact report and verbose card
  contain the behavior rows measured on the finished score: repeated-pitch
  share, step and leap shares, notes per beat, median vocal note length,
  full-bar vocal rests and inner-rest beats, instrument under vocal share,
  distinct bar rhythms, longest vocal run, verse/chorus medians, chorus lift
  and density. Define each in `references/metrics.md`. They are observations
  only; no row becomes a target or gate.
- **Q02 honest call-response.** Replace the single misleading ratio with a
  breakdown: `full_bar_rest_count`, `full_bar_rest_answered`,
  `full_bar_answer_ratio`, `in_bar_gap_count`, `in_bar_gap_answered`,
  `in_bar_gap_answer_ratio`. A score with answered full-bar rests and no gap
  echoes reports the full-bar answer honestly; a score with no rest spans
  reports `null`/absent, never 1.0. Remove the `call_response_min` default
  target from `style_targets.md`/`target_profile.json`; keep the numbers as
  observation. The "breath and answer" card in W5 asks for the behavior.
- **Q04 melisma.** Remove `melisma >= 1.4` from the default target table and
  its minimum/target behavior; keep melisma fully supported and report notes
  per syllable, notes per beat and note-length distribution as descriptive
  rows. A model may write a melisma when the words call for it; it is never
  asked to add notes to raise a number. Update `style_targets.md` and
  `target_profile.json` tests/golden accordingly.
- **Q06 chorus lift.** Remove `chorus_lift >= 3 st` default minimum,
  `chorus_lift_min_st` audit band and the forced chorus tessitura target;
  report verse/chorus medians, lift and density as observations. A 2 st (or
  smaller) chorus lift is not marked below or failed.
- **Q07 second-voice bed default.** Remove `ins_under_vocal_max` default and
  audit percentage band as acceptance behavior; report under-vocal share,
  instrument active share and interlude blocks as observations. Keep the
  vocal-craft prose; the decision moves to the card in W5.
- **Q08 foreign bands.** `assets/benchmark_profile.json` came from
  `kurd_982e3dca.abc` and the v0.3.12 study, not the desired Ajam reference.
  Remove those reference-band rows from audit verdict/score and remove the
  “FEEL rows passed / reference bands matched” certificate. Keep HARD
  mechanical rows and the honest observation block; if the JSON file keeps a
  legacy note, label it “legacy reference from another song — not a verdict
  and not a target.” No band from `y` or the corpus is invented as a
  replacement.
- **Q10 meter/tempo default.** Remove hardcoded `4/4` defaults from
  intake/budget examples and `arrange.py options` output; accept any supported
  meter (2/4 is normal) and show the chosen meter's room table. The composer
  chooses meter and tempo from the poem and style; a missing assumption is
  recorded in `brief.json`, never silently filled as 4/4 at 110. Update
  examples that show a default to show an explicit choice.

**Tests:**

- New observation rows appear in JSON/compact output with stable names; no
  threshold/gate on them; an observation never changes `ok`/`--strict`.
- A score with answered full-bar rests and no in-bar gap answers reports
  `full_bar_answer_ratio` 1.0 / `in_bar_gap_answer_ratio` null; a score with
  echoes in every gap reports low full-bar and high gap separately; no rest
  gives null/absent, not 1.0.
- A score with no melisma and one with a melisma both pass mechanics; no
  default target requires melisma; a 2 st chorus lift passes observation; a
  pad second voice is reported high under-vocal but not failed; audit prints
  no FEEL pass certificate or matched-bands count.
- A 2/4 at 72 budget/arrange fixture plans inside 300 s; no menu/intake
  example forces 4/4; `test_defaults_golden.py` updated explicitly.

**Done when:** tests green twice; no inverted target or foreign reference
band remains. **Checkpoint:** C4 `v0.3.16-rc4`.

### W5 — craft standards: cards, questions, reasons, breath and second voice (Q03, Q05, Q07, Q09; D1, D4, D6, D8)

**Files:** new `assets/craft_cards.json`, new `scripts/craft_cards.py`,
`scripts/sketch_melody.py`, `scripts/write_ins.py`, `scripts/arrange.py`
(card pointer only if needed), `scripts/song_budget.py` (message only),
`references/vocal_craft.md`, `references/arrangement.md`,
`references/inputs.md` (card-record shape), `SKILL.md` (role line, step
questions, card pointers), `agents/composer.md` (cards and record),
`agents/interpreter.md` (no longer needs to invent missing maqam), and tests:
new `tests/test_craft_cards.py`, `tests/test_melody_rhythm.py`,
`tests/test_breath.py`, `tests/test_second_voice.py`,
`tests/test_arrangement.py`, `tests/test_default_mode.py`,
`tests/test_reading_load.py`, `tests/test_skill_md_contract.py`,
`tests/test_live_docs.py`, `tests/test_roles_contract.py`.

**Change:**

- **Eight cards in `assets/craft_cards.json`** using the witnesses in §1.5:
  1. `breath_and_answer` — row 4 bars 42–45; question: “Where does the singer
     take one full-bar breath, and what short phrase answers it?”
  2. `second_voice_character` — row 2 interlude bars 36–39 / verse 2 bar 40;
     question: “Is this line a character with its own melody, or a bed? Name
     where the voices do not overlap and one instrument phrase of three or
     more distinct pitches that answers a vocal rest.”
  3. `bar_rhythm` — row 2 verse 1 bars 7–9; question: “What rhythm does each
     bar make, and what changes in the bar that returns?”
  4. `changed_return` — row 2 chorus 1 bar 27 vs chorus 2 bar 49; question:
     “Which phrase returns, and what changed in the return?”
  5. `short_syllabic_values` — row 2 verse 1 bars 7–9 plus behavior
     observation only; question: “Which syllables get short values, and where
     is the motion rather than a held block?”
  6. `pitch_motion` — verified reference `y` verse opening
     `A4A2BA- | A2D2E3F | G4z4 | Z` (2/4 at 72): repeated `A`, leap, rest
     with instrument answer; note “direction, not template; key spelling and
     ending are transcription noise”; question: “Where does the line speak
     on a pitch, repeat it, or jump instead of only walking the scale?”
  7. `small_chorus_lift` — two 2–4 bar excerpts from verified reference `y`
     (verse opening vs chorus opening, direction not template); question:
     “How does the chorus feel bigger without an octave jump; what rhythm or
     texture carries the lift?”
  8. `meter_tempo_choice` — row 38 bars 42–44 / row 2 2/4 witness; question:
     “What meter and tempo does this poem ask for; why not the first menu
     row?” No aggregate number is shown as a target.
  Every card has an explicit SheetSage2/“what not to copy” caveat. The card
  file is static behavior evidence; the run needs no reference file.
- **Card printer and step placement.** Add `scripts/craft_cards.py` (allowlist
  it in `install.sh`) to print one or more cards in plain text. `SKILL.md`
  step 3 prints/points to the meter/tempo and chorus-lift cards before
  `arrangement.json`; `sketch_melody.py` prints the melody cards before
  `melody.json`; step 5 calls `craft_cards.py show second_voice_character`
  before `ins.json`. Keep output short; do not dump all cards at once or turn
  `SKILL.md` over the reading cap.
- **Decision record and written reason.** Add
  `16_work/craft_decisions.json` (agent-written, optional, packaged under the
  existing `16_work/` rule): each entry records `card`, `question`, `answer`
  and `where` (line/bar/file), and `deviations` records `card` + one plain
  `reason` when the agent departs. Shape documented in `references/inputs.md`
  and `references/vocal_craft.md`; no tool gate rejects a missing or deviating
  answer. The composer writes it before `melody.json` and `ins.json` and
  updates it if it changes those files.
- **Q03 breath and the clock.** Update `sound_budget.py`/`arrange.py` messages
  and the cards so a full-bar rest with an instrument answer is shown as a
  valid, priced form choice; the skill never says to delete a breath to fit
  the ceiling. Add a test that a melody cell with a full-bar vocal rest plus a
  short `vocal_gaps` answer compiles and passes all gates; `author_fill.py`
  still inserts no rest of its own. The optional `revision.md` note records
  why a section has no full-bar breath if the agent leaves `phrasing` below.
- **Q05 rhythm words.** Replace the “a one-bar cell repeats when it fits” /
  “repeats across the line” guidance in `SKILL.md` and
  `references/arrangement.md` with the card standard: each bar makes its own
  rhythm where the words allow; a returned phrase changes something and the
  listener recognizes it; a repeat is allowed with a written reason. Keep
  variation observations non-gating.
- **Q07 second voice.** Put the existing `vocal_craft.md` character prose at
  the step via the card and question; remove schema wording that presents
  continuous accompaniment as the normal center. No new gate.
- **Role line.** Add the short three-role line at the top of `SKILL.md` (D8)
  and align `agents/composer.md`/`agents/interpreter.md` wording; no textbook
  or long summary.
- **Q09 craft standard.** Add the craft-standard wording to `SKILL.md`,
  `references/gates.md`/`vocal_craft.md`: cards are expected standards; an
  unanswered card is visible to the judge, not a packaging failure.

**Tests:**

- `assets/craft_cards.json` validates: every card has name, witness (2–4
  bars, vocal and instrument), what-to-notice, what-not-to-copy + SheetSage2
  caveat, and exactly one decision question; dataset witness text matches the
  recorded rows/bars; no card gives a numeric target from `y` or the dataset.
- `craft_cards.py` prints a named card and exits cleanly on unknown id;
  `sketch_melody.py` shows the melody cards without writing `melody.json`;
  the skill step names the second-voice card before `ins.json`.
- A full-bar vocal rest + short instrument answer cell compiles; a cell with
  no rest stays rest-free; impossible rests still fail named.
- A repeated rhythm/return without a deviation reason is allowed (not a gate)
  and the decision record schema accepts both answers and reasons; missing
  record is visible as missing, not a failure.
- SKILL reading-load guard and doc links stay green; role line and step
  questions are asserted by contract tests.

**Done when:** tests green twice; eight cards are reachable at the decision
steps and no numeric target is added. **Checkpoint:** C5 `v0.3.16-rc5`.

### W6 — independent judge and definition of done (Q09; D2, D5, D7, D9)

**Files:** new `agents/judge.md`, new `references/judge.md` (judge stance,
output shape, five lenses, plain-ear notes and evidence limits; port the
approved content from the research-branch `.opencode/skills/abc-score-judge/`
pages into the product, without runtime dependency on a reference score),
`agents/song.md`, `agents/composer.md` (do not read `judge.md`; role line),
`SKILL.md` (role line and judge pointer only), `scripts/song_state.py` (record
judge outcome/path without gating delivery), `install.sh` (allowlist
`references/judge.md`; `AGENT_FILES` adds `judge.md`), `scripts/build_release.py`
(`AGENTS` tuple), `scripts/build_claude_skill.py` if overlay needs judge text,
`references/package.md`, `references/gates.md`, `docs/ROLES.md` (judge role
sentence), and tests: new `tests/test_judge_contract.py`,
`tests/test_install.py`, `tests/test_install_agents.py`,
`tests/test_agents.py`, `tests/test_roles_contract.py`,
`tests/test_check_agents.py`, `tests/test_song_state.py`,
`tests/test_verify_integrity.py`, `tests/test_package_out.py`,
`tests/test_run_contract.py`, `tests/test_claude_skill.py`,
`tests/test_dist_truth.py`, `tests/test_skill_md_contract.py`.

**Change:**

- **Judge stance and page.** Add the read-only judge role. It reads the
  finished package (`out.zip` or the song folder, `report.json`,
  `16_work/craft_decisions.json`, brief/arrangement/melody/ins as needed) and
  writes one Markdown page `judge.md` beside `out.zip` in the song folder,
  outside the sealed zip. It never edits `song.abc`, the package, tools or
  source; it never runs a composer repair; it offers no overall score, stars,
  grade, percentage, gate or target. Every finding cites a bar or line range
  and is tagged **score fact**, **likely ear**, or **needs ear**; thin
  evidence names confidence. At most three listening checks, each a short
  range with one yes/no question.
- **Page shape.** One-sentence verdict; **compliance** (did it follow the
  brief, mechanical gates and card answers? quote what is there or state what
  is missing, read `craft_decisions.json`; never call a deliberate deviation
  a rule break); **craft/generic tells** (scale walk, no breath, copied
  chorus, pad second voice, no memory point — ask “choice or default?”);
  **ear/render** cannot be settled from the score (voice, pronunciation,
  tuning, timbre, mix, renderer). Review-alone is the default; compare mode
  only if the owner supplies a same-song reference, and it must verify same
  words/style before comparing. No reference is assumed.
- **Automatic run.** In `agents/song.md` after the composer returns and
  `song_state.py verify` succeeds (or after the package exists and verify
  outcome is recorded), spawn the `judge` subagent with the song folder path.
  The judge writes `judge.md`; song records its path/outcome in `status.json`
  and `RUN.md`, and answers the owner with both `out.zip` and `judge.md`
  paths. Judge failure never undoes delivery: record `judge: failed/missing`
  with one line and still finish `done`. Do not pass `judge.md` back to the
  composer; do not rerun composition because of it. For single-agent/claude.ai
  hosts, `SKILL.md` step after packaging says to read `references/judge.md`
  and write `judge.md` read-only; the same rules apply.
- **Definition-of-done wording.** Update `SKILL.md`, `agents/composer.md`,
  `references/gates.md`, `references/package.md`: mechanical gates block;
  craft cards are expected with answer/reason; judge page is owner advice and
  never blocks `package_out.py`, `verify` or `done`; passing mechanics is not
  acceptance. `docs/ROLES.md` names the judge beside critic/owner.
- **Compliance vs ear separation.** The judge page has two separate headings
  for compliance and ear/craft, never combined into one number (D9). The
  judge has no composer note and no instructions for the next run.

**Tests:**

- `test_judge_contract.py` runs the judge instructions on fixtures (good
  package, weak package, package with no `craft_decisions.json`, package
  missing optional files): every finding has a bar/line reference and a
  tag; no numeric score/grade; no gate/target words; at most three listening
  checks; compliance and ear sections separate; no “must fix” list.
- Song flow with a fake judge writes `judge.md` beside `out.zip`, `status.json`
  records done, `verify` still passes, and the zip members are unchanged; a
  judge failure still finishes delivery and records the failure; the composer
  never reads `judge.md` (permission/contract test).
- Installer lists/copies `judge.md` and `references/judge.md`; claude upload
  includes the judge reference; agent validation passes; build release
  includes the judge agent.
- No hard gate calls the judge; `package_out.py`, `verify` and `done` pass
  with or without `judge.md`.

**Done when:** tests green twice; judge page automatic, read-only and
non-blocking. **Checkpoint:** C6 `v0.3.16-rc6`.

### W7 — documentation, examples and contracts sweep

**Files:** `SKILL.md`, `agents/song.md`, `agents/interpreter.md`,
`agents/composer.md`, `agents/judge.md`, `references/*.md`, `README.md`,
`docs/CONTEXT.md`, `docs/DECISIONS.md`, `docs/ROLES.md`,
`assets/example_*`, `tests/test_examples.py`, `tests/test_live_docs.py`,
`tests/test_metrics_doc.py`, `tests/test_inputs_page.py`,
`tests/test_skill_md_contract.py`, `tests/test_reading_load.py`,
`tests/test_roles_contract.py`, `tests/test_template_workspace.py`,
`tests/test_example_craft.py`.

**Change:**

- Sweep every changed doc top to bottom; replace old text, never add a second
  version. Remove contradictions and stale defaults: `call_response >= 0.5`,
  `chorus_lift >= 3`, `melisma >= 1.4`, `ins_under_vocal` max defaults, 4/4
  default, silent Kurd, “provenance optional/required” conflict, foreign
  reference bands and “FEEL passed”; update to cards, decision record,
  written reasons, judge page, one clock and honest observations.
- One home per fact: `references/gates.md` is the single gate/standard policy
  page (mechanical gates vs craft standard vs judge advice); `references/metrics.md`
  defines every measure and honest call-response breakdown; `references/inputs.md`
  owns schemas including `16_work/craft_decisions.json`;
  `references/vocal_craft.md` holds the cards/worked example (or points to
  `assets/craft_cards.json`); `references/judge.md` owns judge rules;
  `references/package.md` owns slots (`judge.md` stays outside the zip);
  `README.md` and `docs/CONTEXT.md` describe 0.3.16 and link the plan.
- Update `assets/example_*` and `assets/craft_cards.json` so every kept
  example passes current strict checks and `tests/test_examples.py`; no wrong
  example remains. Read every changed `.md` top to bottom for rot,
  contradiction and confusion; replace old text.
- Add decision-log rows to `docs/DECISIONS.md` for M fixes, honest measures,
  cards, judge, no-taste-gate/no-new-target and owner decisions; update
  `docs/CONTEXT.md` "What 0.3.16 is".

**Tests:**

- `test_examples.py` runs every kept example with the commands the model is
  told to run; no stale schema/default/wrong example survives.
- `test_metrics_doc.py`, `test_inputs_page.py`, `test_skill_md_contract.py`,
  `test_reading_load.py`, `test_live_docs.py`, `test_template_workspace.py`
  pass; no duplicate conflicting policy statements remain.
- Grep-style docs contract asserts removed defaults/contradictions are gone
  and new terms (cards, judge, one clock, observation rows) are present.

**Done when:** tests green twice; docs read clean top to bottom. **Checkpoint:**
C7 `v0.3.16-rc7`.

### W8 — release build, deterministic acceptance, live three-model rerun, tag

**Files:** `VERSION`, `SKILL.md` frontmatter, `CHANGELOG.md`, `README.md`,
`docs/CONTEXT.md`, `docs/DECISIONS.md`, `PROGRESS.md`,
`scripts/build_release.py`, `docs/templates/abc-song-template-0.3.16.zip`,
generated `dist/*`, `docs/archive/E2E_0.3.16.md` (new),
`tests/test_release_versions.py`, `tests/test_dist_truth.py`,
`tests/test_artifact_truth.py`, `tests/test_template_workspace.py`,
`tests/test_claude_skill.py`, `tests/test_e2e_acceptance.py`.

**Change:**

- Bump `VERSION` and `SKILL.md` frontmatter to `0.3.16`; write the changelog
  entry naming the mechanical fixes, honest observation/clock changes, craft
  cards, independent judge, unchanged no-taste-gate policy and no new numeric
  target. Update `docs/CONTEXT.md` and decision log rows.
- Build release artifacts with `python3 scripts/build_release.py`; verify the
  four artifacts and template match source; update `dist` and template
  binaries as tracked artifacts.
- Run deterministic end-to-end acceptance on a maintained fixture exercising
  the matching shape: `2/4` and `4/4` options, per-line `line_bars`, full-bar
  vocal rest with a short instrument answer and `ins/2` `vocal_gaps`, craft
  cards printed and `16_work/craft_decisions.json` written, honest report
  rows, `provenance.json` `[]`, package, `verify` hash check, `judge.md`
  beside `out.zip` not inside it, and `done`. Record in
  `docs/archive/E2E_0.3.16.md`: bars, duration, words intact, strict pass,
  observation summary (breath, second voice, rhythm variety, chorus lift,
  meter/tempo), judge page present, verify pass and tampered-package failure.
  No numeric quality gate or comparison score.
- Run the full suite twice without `abc2midi`; read every changed doc top to
  bottom; update `PROGRESS.md`.
- Live three-model acceptance (Decision 10): hand the built package to the
  owner to run the same 44-line Ajam poem (429 syllables, 5:00 ceiling) on
  DeepSeek, Claude and Nemotron. Add the comparison table to
  `docs/archive/E2E_0.3.16.md` (same rows as §1.1; observations only, no
  targets). After the rerun is recorded, open questions settled and suite
  green twice, tag `v0.3.16` and push the tag; stop for the release tag if
  the owner wants to inspect first.

**Done when:** artifacts match source; suite green twice; docs clean;
deterministic acceptance recorded; live rerun table recorded (or the owner
explicitly asks to inspect before the table is complete); `PROGRESS.md`
complete; `v0.3.16` pushed.

---

## 5. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** Branch `release/0.3.16` from `main` at this
plan commit; tag the base `pre-0.3.16`; push branch and tag. If the tree is
dirty, commit it first as `baseline: 0.3.15`.

**2. One commit per workstream item.** Message:
`W1: input, example and package truth [suite: green]`. Split only when a
change genuinely spans two ideas. Never one big commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.16`. A step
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
every step run `git bundle create ../abc-score-writer-<item>.bundle --all` and
save it in the shared outputs folder.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The binaries that belong are
`docs/templates/*.zip` and `dist/*.zip`. `judge.md` is a run output beside the
run's `out.zip`, not a tracked repo file.

**10. Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch + plan/progress | `pre-0.3.16` |
| C1 input/package truth | W1 | `v0.3.16-rc1` |
| C2 tool truth/menu/contracts | W2 | `v0.3.16-rc2` |
| C3 melody duration/one clock | W3 | `v0.3.16-rc3` |
| C4 honest observations/targets | W4 | `v0.3.16-rc4` |
| C5 craft cards/reasons | W5 | `v0.3.16-rc5` |
| C6 independent judge/done | W6 | `v0.3.16-rc6` |
| C7 docs/examples sweep | W7 | `v0.3.16-rc7` |
| C8 release build/acceptance | W8 | `v0.3.16` |

**11. No question between steps.** The plan is approved once this document is
approved. Run W0 to W8 without asking between workstreams or commits. Stop
only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §3;
3. a push you cannot fix;
4. the release tag (after the owner's three-model rerun table is ready).

A question answerable from this plan or the code is answered there, written
into `PROGRESS.md`, and the work continues.

**Stop rule for a session.** If context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

---

## 6. Execution order

W0 baseline → W1 input/package truth → W2 tool truth/menu/contracts → W3
melody duration/one clock → W4 honest observations/targets → W5 craft cards
and reasons → W6 independent judge and done rules → W7 docs/examples sweep →
W8 release build, deterministic acceptance, owner three-model rerun → `v0.3.16`.

---

## 7. Out of scope

- Audio/MIDI rendering, timbre, pronunciation, mix, or any ear judgement by
  code; the judge is a read-only text page for the owner.
- Changing `docs/ai_tools_principles.md` or turning craft, cards, judge rows,
  style observations, similarity, reference bands or dataset statistics into
  gates or numeric targets.
- Passing `y`, dataset statistics, or any reference file to the composer as a
  target or template; assuming a reference score always exists.
- Importing pop repertoire, Western functional harmony/progressions, the 82
  threshold, 17-condition gate language, mixing/Suno layers or the full
  ARR-SPEC schema from the external library.
- Moving `judge.md`, host session/token logs or `status.json`/`RUN.md` into
  `out.zip`; adding a required audio preview; moving the stop-bar trim or
  making `abc2midi` mandatory.

---

## 8. Charter check for the whole plan

1. **Costly error test.** Code owns counting, bar maps, one clock, per-line
   boxes, gap alignment, observation rows, card rendering, hashes and the
   judge's read-only checks. The model is never asked to count or remember
   these; it writes the small creative choices, answers the card questions
   and gives a reason when it departs. The judge never counts in its head or
   edits the score.
2. **Coverage test.** Every hard gate checks a closed mechanical rule (bar
   sum, syllable count, file/hash existence, source-text ledger, duration
   arithmetic). Open aesthetic questions (breath amount, melodic memory,
   second-voice character, development, lift size) remain craft standards,
   cards or judge advice; no numeric target is promoted into a gate.
3. **Human expert test.** An expert can choose 2/4 or 4/4, a different tempo,
   a shorter line with a recorded cost, a deliberate repeated rhythm with a
   written reason, a melisma where the words call for it, a chorus lift of 2
   or 12, a pad or a character second voice, or write a reason instead of a
   card answer; code does not forbid or score the choice.
4. **Separation test.** All statistics from `y`, the dataset and the fixtures
   stay in §1 and in owner/design reference material; no number from them
   enters the composer as a target, the cards as a number to reach, the audit
   as a new band, or the package as a gate. The judge page reports evidence
   with bar references and tags, never a single score.
