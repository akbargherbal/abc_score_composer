# Research branch context

**Read this first.** This file is the durable memory for the `research` branch.
It exists because sessions are stateless: a future agent will not remember the
conversation that produced `REPORT.md`. If you are asked about the report, the
owner's preliminary research, or the "why is the score mediocre?" question,
start here, then open the file named in the relevant section.

---

## 1. Why this branch exists

The owner develops `abc-score-writer` through release branches. On those
branches the owner sets the direction and the agents implement it: plans,
workstreams, commits, tests, releases.

The `research` branch is deliberately different:

- The job is to **question assumptions**, **find blind spots**, and **envision
  the future** of the project.
- The output is thinking, not release work. Do not implement a feature, change a
  gate, or ship a release here unless the owner explicitly asks.
- The owner will use this branch to go through `REPORT.md` bit by bit and decide
  what, if anything, should change.
- The owner is not a musician. Translate music terms into plain process or ear
  terms. Ask one question at a time.
- The `llm-limits-investigator` skill is vendored at
  `.opencode/skills/llm-limits-investigator/` for this branch. Use it when a
  new "why is the AI struggling?" question appears; do not re-derive the
  existing report from scratch.

The branch was created from `main` at **0.3.8** on **2026-12-13**. 0.3.8 is the
same skill as 0.3.7 plus project-scaffolding features; the skill itself did not
change. On **2026-12-17** the branch merged `main` at **0.3.12**; on **2026-12-18**
`release/0.3.13` was merged into `main` and `main` into the branch; the skill
and code were 0.3.13 at that merge, while the research files are unchanged
apart from the judge work below. On 2026-12-19 `main` reached **0.3.15**; the
research checkout's `VERSION` still says 0.3.13 until main is merged.
`origin/release/0.3.16` exists at `f9c088c` and the first v0.3.16 run was
recorded on 2026-12-20. See §13 for v0.3.15 and §14 for the latest v0.3.16
facts.

---

## 2. The question we are working on

The owner gives the skill Arabic lyrics plus a style prompt. The skill writes an
ABC score. That score is used as a **seed** for Yue2 with the LoRA
`akbargherbal/arabmaqamrock-blend-yue2-lora`.

The score is valid. It compiles. It passes the skill's craft gates. But the
owner hears it as **worse than the LoRA alone**. The LoRA, with no score to
guide it, gives a repeatable **7.5/10**; 8s and 9s happen, but by luck, not on
demand. That is the baseline the score is supposed to beat: the point of the
ABC seed is to take the 7.5 and push it up by one or two points. Instead, the
AI-written score lands around **6–6.5/10**. The lyrics feel out of sync, and
the score forces the model to pronounce words wrongly — something the LoRA
alone usually handles. A SheetSage2 transcription of a LoRA track is a fair
7.5/10 reference; the AI-written ABC is below it. So the problem is not "the
score is merely average." The score is **subtracting** from the baseline.

The report (`research/REPORT.md`) investigates why. Its first shorthand was
"two averaging machines in a row." That captures why the melody is generic, but
it misses the direction of the effect: the LoRA is the 7.5 baseline, and the
bad score is a **drag** below it, not just another average. Validity is solved;
**choosing** is missing, and the score must stop subtracting before it can add.

### The size of the answer this branch is for

The owner's target is **multiples**, not percentages: 5x, 100x, "500% and
10000%". A plan shaped like "close the gap with an average human" is the wrong
size for this branch. Before proposing a step, ask what would change the order
of magnitude, not what would add ten percent.

The owner deliberately kept the Claude session general. It never names ABC,
Yue2, the LoRA, or this project. That was on purpose: naming the domain invites
canned answers ("LLMs were not trained on ABC") that add nothing. So read that
session as a mirror for assumptions, not as a discovery. The part a
general-domain plan cannot see is the project's own assets: the corpus, the
LoRA, the 177 liked scores, the transcriptions, and the owner's ear.

---

## 3. What the example score actually showed

The example is `baghdad_score` from the 0.3.7 run. The durable numbers are in
`research/case_study/MEASUREMENTS.md`. The short version:

- **96 musical bars** (97 in the file with the native stop bar), D minor /
  Nahawand, 4/4, 92 BPM, two voices.
- **418 vocal notes**, 395 moves between notes.
- About **97 of every 100 moves are a whole step or less**.
- About **3 in 100 are leaps**.
- About **6 in 100 repeat the same pitch**.
- About **16 in 100 beats are rests**.
- The instrumental line is silent for **61 of 97 bars**. In the chorus it plays
  a literal D pedal (`D,16`, `D,2D,2D,2D,2D,8`).
- `chorus_2` is set to `copy_from: "chorus"` with `tag_from_bar: 5`.
- The vocal lines fit **14–15 syllables into four bars**, and the melisma target
  is **1.2**; the measured value is **1.222**, so the setting is almost
  syllabic.
- All **9 craft tests pass**. Variation is **0.482** against a **0.28** target;
  chorus lift is **+5 semitones**; the climax is at bar 47.

The reference bands in `references/metrics.md` say steps should be at most about
0.69, repeats at least about 0.25, and rests at least about 0.23. The score is
far outside all three. That gap is the report's central piece of evidence.

The earlier ALPHA report said 104 bars. That is wrong. It also spent most of its
space on counting and tokenization, which the deterministic tools have largely
solved. The report corrects both points.

---

## 4. The report's four causes

1. **The model takes the safest melodic path.** Built in. It writes small
   steps, avoids repeats and silence, and produces a scale walk. Evidence:
   measured numbers above; Zhou et al. (ISMIR 2024); Kader et al. (2026);
   typicality bias / mode collapse.
2. **Nothing in the loop chooses.** Setup. The composer writes the whole fill in
   one pass; the revision loop patches named failures; there is no shortlist,
   comparison, or ear. This is the owner's own line: "A script generates. A
   musician chooses."
3. **The checks can see the problem but do not use it.** Setup. The reference
   bands are advisory-only; the hard variation gate is pitch-blind; it counts
   distinct bar rhythms, so a copied bar counts once and a narrow melody passes.
4. **The form and accompaniment are set up to copy and drone.** Setup.
   `copy_from` for the second chorus; 61/97 silent instrumental bars; a D pedal
   in the chorus; 14-syllable lines compressed into four bars.

The report ranks these and gives Options A, B and C. Read the report for the
full argument.

---

## 5. The project's own philosophy — do not propose against it

This is the most important section for a future session. The owner has already
written a design charter. Read these before proposing anything:

### `docs/ai_tools_principles.md` (the charter)

The governing rule: **code owns counting and memory; the mind owns rhetoric.**
Tools exist to cover the model's weak exact counting and recall, not to impose
taste or invent an equation for beauty.

- A tool **may** solve: counting, arithmetic, syntax, exact reference rules,
  hallucination prevention for closed rule systems.
- A tool **may not** solve: rhetoric, plot, melodic beauty, or the difference
  between an acceptable 7/10 and a moving 8.5/10.
- Do not turn reference works into a template. A favourite work is a **ceiling
  for inspiration**, not a mandatory form.
- Do not measure taste with a ruler. Any numeric threshold that judges beauty,
  variety, rhythm or style is a **harmful tool** and should be removed or kept
  away from the agent.
- Statistics from liked works are for the **human reviewer** only. They are not
  passed to the agent as a target.
- Hard gates are only for **closed, complete, exception-free** references
  (programming syntax, file format). If a human expert could break the rule and
  produce something better, code must not block it.
- The four tests before adding a tool: cost of the error, completeness of the
  reference, whether an expert could break it, and separation of statistics from
  the agent.

The charter is in Arabic. If a future session needs the exact wording, read the
file; do not paraphrase it from memory.

### `docs/CONTEXT.md`

The 0.3.x working summary. Note its **non-goals**: no candidate selection (E6),
no critic, no manager, no separate fill context, and no new musical gate, band
or threshold in 0.3.3. These were deferred, not rejected forever. Treat them as
"not yet", and ask why before reopening.

### `docs/archive/MIGRATION_NOTES.md`

Two lines matter more than any other in the repo:

> "The same numbers after the score are a mirror; before it, they are a ruler."

And, on the selection machine:

> "N candidates, a blind structural filter, the owner's ear picks (E6). The
> filter may not judge taste."

This is the project's answer to the report's Option A. The report says "use the
bands to rank candidates." The charter says a number shown **before** the score
becomes a ruler the composer chases. The resolution to explore is: the bands are
a **diagnostic lens for the human** and a **blind structural filter** for
selection, never a target passed to the composer. The filter may reject a
candidate that is outside the human range; it may not rank by taste. The owner's
ear picks.

### `docs/archive/DELIBERATION_paradigm_shift.md`

The long design record. The E1–E6 experiments are the project's research
programme:

- **E1 Brief:** an interpreter-written brief changes form and shape.
- **E2 Shape:** a hand-written shape changes the section profile.
- **E3 Read-back:** the composer revises against the shape card.
- **E4 Corpus order:** removing target print and p50s changes the form.
- **E5 Model:** a stronger model with the same situation improves the ear.
- **E6 Selection:** N candidates plus a blind filter beat one sample.

E6 is "the one real machine" and "the missing environment shift." It was
deferred until after E1. The report independently arrives at E6. The research
branch should connect the two, not invent a new machine.

There is also a warning in the deliberation that applies directly to the
report's "turn the bands into a gate" idea:

> "Checklist or read-back? The five minimums are craft diagnostics, not hard
> gates. The moment the minimums become the freeze condition, the piece is
> checkbox music."

So: do not turn the report's reference bands into hard gates. That would be the
same disease the project already diagnosed.

### `docs/archive/PLAN_0.3.0.md`

E6 selection is explicitly **out of scope** for 0.3.0: "N candidates, blind
structural filter, the owner's ear. It is the one real machine and it comes
after E1." This is the prior decision the report reopens.

---

## 6. The central tension to discuss

The report's strongest practical suggestion — "best-of-five with the ruler you
already have" — contains a word the charter forbids: **ruler**.

The tension:

- The report measured the score against reference bands and found it far
  outside them. That is a **diagnosis**, and it is legitimate.
- If the same bands are shown to the composer **before** it writes, the composer
  will optimise the numbers. The existing variation gate is the proof: the score
  hits 0.482 against a 0.28 target while the melody is still a scale walk. The
  model learned to satisfy the proxy, not the music.
- Therefore the bands cannot be a target. They can be a **mirror after the
  fact** for the human, or a **blind filter** that removes candidates outside
  the human range. The filter must not judge taste, and the composer must not
  see it.

The research question for this branch: **What is the smallest blind filter that
removes obviously dead candidates without becoming a ruler?** Does it need
numbers at all, or can it use simple structural facts — "has a leap," "has a
rest," "has a return with a change," "the instrument speaks alone at least
once"? A filter that says "reject if 97% of moves are steps" is different from a
filter that says "prefer 0.69 steps." The first is a sanity check; the second is
a target.

A second tension: the report's Option C says "write the seed, not the song" —
a monophonic lead sheet. That might fit Yue2 better, but it gives up the
two-voice arrangement the skill currently controls. Is that a loss or a
liberation? The owner's goal is a seed, not a finished track. The LoRA may do
the arrangement better than the model. This is worth testing, not assuming.

---

## 7. What is already working — do not throw it away

- **Validity:** bar sums, syllable resolution, maqam spelling, MIDI validation.
  This is the charter's first category, and it works.
- **Structure:** brief, shape, form plan, plan, read-back, record. The pipeline
  is sound.
- **The five ear questions:** stop, height, return, second line, peak. They are
  the right diagnostics, even when the score passes them.
- **The corpus and rhythm menu:** real bar shapes are the right material. The
  problem is that they are optional, not that they exist.
- **The owner's own research:** `research/source_materials/` contains the
  seven-pitfall framework and the lyric-to-melody notes. The report builds on
  them; it does not replace them.

---

## 8. What the report may have wrong, or still open

- **The reference bands are provisional.** They come from four SheetSage2
  transcriptions (n=4). The direction is clear; the exact cutoffs are not.
- **The LoRA may not reward a "better" score.** ABC conditioning in Yue2 is new.
  A/B render the current score against a selected score before claiming victory.
- **The model may not produce leaps and repeats on request.** It may need
  examples from the 177 liked scores, or a different decoding setting.
- **Arabic prosody is unstudied.** The tools compute it, but we do not know how
  much the model uses the computed skeleton. The "lyrics out of sync" complaint
  may be about stress and phrase shape, not syllable count.
- **The melisma target of 1.2 may be wrong.** A qaṣīda may want more stretching,
  or less. The current setting is almost syllabic.
- **The score's range is wide but the motion is narrow.** It spans about 29
  semitones because the outro drops low, yet most moves are small steps. Range
  is not the problem.
- **"Two averaging machines" is a shorthand, not the whole effect.** The LoRA is
  a 7.5 baseline; the bad score drags it to 6–6.5. The image explains the
  generic melody, but the direction is subtraction, not another average.
- **The report's Options A and B overlap with E6.** The branch should decide
  whether to call the next step "E6" and reuse the project's existing language,
  rather than adding a parallel vocabulary.

---

## 9. How to behave on this branch

- **Plain English.** Short sentences. No jargon without a plain gloss. The owner
  is not a musician.
- **One question at a time.** Do not bundle.
- **Locate the topic.** When the owner raises something, find it in
  `REPORT.md` or `OPEN_QUESTIONS.md`, restate the assumption in one sentence,
  then discuss.
- **Separate evidence from opinion.** Say "the measured score shows..." versus
  "I think..." and "the report argues..." versus "the project's charter says..."
- **Do not implement release work.** If a discussion produces a concrete change,
  write it as a proposal. The owner decides whether it becomes a plan.
- **Respect the charter.** If a proposal turns a statistic into a target, or a
  taste judgement into a gate, stop and name the conflict.
- **Do not re-litigate settled decisions without saying so.** If you want to
  reopen E6, say "this reopens the 0.3.0 out-of-scope decision" and explain why.
- **Keep the branch self-contained.** The session workspace may disappear. The
  durable material is in this branch.

---

## 10. Where things live

| Path | What it is |
|---|---|
| `research/CONTEXT.md` | This file. The memory. |
| `research/REPORT.md` | The full investigation report. |
| `research/OPEN_QUESTIONS.md` | The bit-by-bit discussion agenda. |
| `docs/BUG_REPORTS/SWOT_0.3.12_workflow.md` | SWOT of the current v0.3.12 score-writing workflow, with three run packages under `docs/BUG_REPORTS/evidence/v0312_three_models/`. |
| `research/sessions/` | Dated session notes; the latest is `2026-12-18.md`. |
| `research/JUDGE_PROPOSAL.md` | Proposal for an ABC score judge skill (owner-only, read-only, post-score). The draft skill is `.opencode/skills/abc-score-judge/`. |
| `research/archive/retracted_compare_v0.3.13/` | **RETRACTED and archived 2026-12-19** comparison reports (`CEILING_v0.3.13.md`, `diff_deepseek.md`, `diff_nvidia.md`): compared Baghdad/Nahawand candidates with an Antara/Kurd reference. Kept as history; do not cite. See `research/compare_v0.3.13/RETRACTION.md`. |
| `research/PLAN_reference_error.md` | Plan to bound the wrong-reference damage and redo the experiment on the matching Antara/Kurd words and style. |
| `research/redo_982e3dca/` | Matching Antara/Kurd redo: input, source hashes, both verified packages, matching `diff_*.md` reports and `FINDINGS.md` (2026-12-18). |
| `research/PREP_0.3.14.md` | Preparation note for the 0.3.14 quality plan: evidence, charter check, candidate workstreams and open decisions. Not a plan. |
| `research/FACTS_0.3.15.md` | **Facts register for v0.3.15** (started 2026-12-19): mechanical defects M01–M09, quality defects Q01–Q10, agreed design facts D01–D06, the reference-vs-candidates measurement table, external library review, unconfirmed items, update rules and update log. Evidence base for the 0.3.16 plan. |
| `research/v0315_output/` | **v0.3.15 evidence packages** (saved 2026-12-19): DeepSeek, Claude and Nemotron zips, plus `REFERENCE/ajam_f9cb7bf5.abc` and `.txt`. The reference is reused unchanged for v0.3.16. See its `README.md`. |
| `research/FEEDBACK_0.3.15.md` | Intersection of the three models' `llm_feedback.md` (DeepSeek, Claude, Nemotron) and which claims were verified against the v0.3.15 tree. |
| `research/FACTS_0.3.16.md` | **Measurement record for the first v0.3.16 run** (started 2026-12-20): validator/audit tables against the same reference, package facts, changes from v0.3.15, causes with v0.3.16 source pointers, update log. |
| `research/v0316_output/` | **v0.3.16 evidence packages** (saved 2026-12-20): Claude, DeepSeek and Nemotron zips, `README.md` with hashes and same-song check, and compare reports `diff_claude.md`, `diff_ds.md`, `diff_nsuper.md` against the v0.3.15 reference. |
| `research/FEEDBACK_0.3.16.md` | Intersection of the three v0.3.16 `llm_feedback.md` files: 3/3, 2/3, verified package friction, claims checked with a caveat, and charter conflicts. |
| `main:datasets/177_abc_lyrics_dataset_enriched.pkl` | **On `main` since 2026-12-19** (commit `3adab8a`; docs in `main:datasets/README.md`): 177-row × 24-column pandas DataFrame of ABC scores, lyrics, section maps, style prompts, score measurements and word/line alignments. Reference/source material for mining examples; no runtime script reads it; not an agent template, gate or target. Next-session discussion. |
| `research/NOTES_ARRANGEMENT_0.3.13.md` | Notes on the first decisive step (step 10 form/tempo): uniform per-section `line_bars` as the root cause, unused budget bars, quality cost, repair candidates, defect register D01-D20 (§10) and FINDINGS coverage (§11). Notes for the future plan, not a plan. |
| `docs/PLAN_0.3.14.md` | Self-contained repair plan for 0.3.14 (docs-only, written 2026-12-19; does not refer to this branch; W0-W9, D01-D20, main AGENTS housekeeping). Not executed. |
| `docs/PLAN_0.3.17.md` | **Repair plan for 0.3.17** (docs-only, written 2026-12-20, plan not implemented): based on the v0.3.16 run; D1–D10, W0–W7, housekeeping in §5. Contracts/dry run at the step, cards before writing, priced breath, prosody memory, short examples/second-voice preview, style truth mirror, judge mode honesty, release/rerun. |
| `research/WORKFLOW_0.3.13.md` | Baseline trace of the v0.3.13 default workflow (steps 1–18, file origins, walkthrough log). A later session continues the step-by-step review from its first `pending` row. |
| `research/compare_v0.3.13/` | Live retraction record (`RETRACTION.md`), the valid reference `y` (`samples/y/kurd_982e3dca.abc`) and the standalone Baghdad packages (`samples/y-telda/`); the retracted reports themselves moved to `research/archive/retracted_compare_v0.3.13/`. |
| `docs/BUG_REPORTS/bug_report_0.3.10_line_box.md` (on `main`) | The line-box bug report: evidence from the v0.3.7 package, the cascade, reproduction, and fix direction for v0.3.10. Its evidence files sit beside it under `docs/BUG_REPORTS/evidence/baghdad_score_v0.3.7/`. |
| `research/case_study/MEASUREMENTS.md` | The durable evidence sheet for `baghdad_score`. |
| `research/case_study/baghdad_score_v0.3.7/` | The full v0.3.7 package (brief, shape, plan, intake, fill, score, craft, read-back, the agent's generators) and the next-session agenda in its `README.md`. |
| `research/source_materials/` | The owner's preliminary research, copied for permanence. |
| `.opencode/skills/llm-limits-investigator/` | The investigation skill, vendored for this branch. |
| `docs/ai_tools_principles.md` | The design charter (Arabic). |
| `docs/CONTEXT.md` | The 0.3.x working summary and non-goals. |
| `docs/archive/MIGRATION_NOTES.md` | "Mirror vs ruler"; the E6 selection definition. |
| `docs/archive/DELIBERATION_paradigm_shift.md` | The E1–E6 research programme. |
| `docs/archive/PLAN_0.3.0.md` | E6 declared out of scope. |
| `SKILL.md` | The live skill loop. |
| `references/metrics.md` | The reference bands and definitions. |

---

## 11. Short glossary

- **ABC notation** — a text music format: letters are pitches, numbers are
  lengths.
- **LoRA** — a small add-on that specialises a base model for one style.
- **Maqam / Nahawand** — the Arabic modal system; Nahawand is close to natural
  minor.
- **Seed / conditioning** — the score given to Yue2 to steer generation.
- **Craft gates** — the skill's checks: phrasing, height, variation,
  counterpoint, climax.
- **E6** — the project's name for the selection machine: N candidates, a blind
  structural filter, the owner's ear picks.
- **Mirror vs ruler** — the same numbers after the score are a mirror for the
  reviewer; before the score they become a ruler the composer chases.
- **Blind filter** — a structural screen that removes candidates without judging
  taste and without showing its numbers to the composer.

---

## 12. Session provenance

- The investigation was done in a separate session using the
  `llm-limits-investigator` skill.
- The report was written on 2026-12-13 and copied to `research/REPORT.md`.
- The branch was created from `main` at 0.3.8 on 2026-12-13.
- A general-domain Claude session (2026-12-14/15) is the seed for the current
  discussion. It is kept in the ignored `local_workspace/`, not in the repo. It
  is a source for assumptions, not a plan to execute.
- The owner will return to discuss the report bit by bit. The agenda is
  `research/OPEN_QUESTIONS.md`.
- The 2026-12-15 session discussed the plan, the shape, and the 177 corpus. Its
  notes are in `research/sessions/2026-12-15.md`; treat them as observations to
  test, not conclusions.
- The 2026-12-16 session recorded the owner's own concerns (the grid, breath,
  taste versus validity), and the finding that no line of `09_song.abc` is ever
  full: all 24 leave a rest of one beat or one bar. Notes are in
  `research/sessions/2026-12-16.md`. That finding contradicts the report's
  "compressed into four bars" wording; correct it when the report is reviewed.
  The session also fixed a method error: quote only a score file whose run is
  confirmed.
- On 2026-12-16 the owner supplied the complete v0.3.7 `baghdad_score` package
  from `/content/0307_baghdad_score.zip`; it is committed at
  `research/case_study/baghdad_score_v0.3.7/` (deliberate exception to "do not
  commit generated output"). It runs on 0.3.7. The branch merged `main` at
  0.3.12 on 2026-12-17; 0.3.12 adds the arrangement step (form plan, melody
  sketch, compose-tool writing, arrangement audit). Its `README.md` holds the
  agenda for the next session: what the workflow does that defeats the goal,
  which tools or constraints cause problems instead of enabling, and which
  assumptions may hurt the mission.
- The 2026-12-16 session 3 took agenda item 1, the line's size. Notes are in
  `research/sessions/2026-12-16-3.md`. The owner's principle: melody serves the
  words. The scan gives every line five bars; the form was cut to four to fit
  the ceiling, because `SKILL.md` freezes the tempo once the brief is written.
  Session outcome (not yet a repo decision): words untouched, five bars per
  line, ceiling quantile 0.975 (4:35), tempo 105 (4:34) chosen after the bars.
  The 177 duration check: median 4:20, p95 5:12, max 6:10. The chorus and the
  answer bar are still untouched. The `arabic-transliterate` repo was assessed:
  not a syllabifier; not added.
- The 2026-12-16 session 4 reviewed sessions 1–3 and wrote the cascade as a
  bug report for the v0.3.10 fix on `main`:
  `docs/BUG_REPORTS/bug_report_0.3.10_line_box.md`. Notes are
  in `research/sessions/2026-12-16-4.md`. The root cause is order: the tempo is
  fixed before the words' bar need is checked, then the skill freezes the tempo
  and the line box pays. The fix direction: words set the bars, tempo is chosen
  last, one owner for line size, and the breath/ending plan is used or removed.
- The 2026-12-17 session merged `main` at 0.3.12 and compared three v0.3.12
  scores from three different models. Finding: the instrument voice and form
  are mostly written by deterministic scripts, so the outputs share the same
  shape even though the models wrote different vocal pitches. The charter
  conflict and a proposed boundary are in `research/OPEN_QUESTIONS.md` item 11
  and `research/sessions/2026-12-17.md`; the SWOT of the workflow is in
  `docs/BUG_REPORTS/SWOT_0.3.12_workflow.md`.
- The 2026-12-18 session merged v0.3.13, overviewed the external
  `music-composition-skills` repo, and drafted the `abc-score-judge` skill and
  proposal (owner-only, read-only, post-score). Notes and first evaluation
  results: `research/sessions/2026-12-18.md`. The skill is a research asset,
  not wired into the writing loop or release build.
- Later on 2026-12-18 the owner supplied the v0.3.13 comparison samples:
  desired SheetSage2 score `y` and two agent packages. They are kept in
  `research/compare_v0.3.13/samples/`. The judge skill gained a compare mode
  (differences plus causes). The reports
  `research/archive/retracted_compare_v0.3.13/diff_deepseek.md`,
  `diff_nvidia.md` and `CEILING_v0.3.13.md` were later **retracted**
  (2026-12-18) and archived (2026-12-19): `y`
  belongs to the Antara/Kurd poem (28 lines), while the packages were written
  for Baghdad/Nahawand; they are not a same-song comparison. See
  `research/compare_v0.3.13/RETRACTION.md` and
  `research/PLAN_reference_error.md`.
- Later on 2026-12-18 a preparation note for the 0.3.14 quality plan was
  written: `research/PREP_0.3.14.md` (discussion only; not a plan). The owner
  then asked to step back and trace the current v0.3.13 workflow first, step
  by step, using the two candidate packages. That trace is
  `research/WORKFLOW_0.3.13.md` (18 steps from the shipped skill, file origins,
  and a pending walkthrough log).
- Matching redo complete (2026-12-18): `research/PLAN_reference_error.md` was
  executed through W4. Read `research/redo_982e3dca/FINDINGS.md` and the two
  matching reports (`diff_deepseek.md`, `diff_nvidia.md`); the reference stays
  at `research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`. The retracted
  reports in `research/archive/retracted_compare_v0.3.13/` must not be cited
  as same-song evidence. The workflow
  walkthrough and the 0.3.14 preparation note (`research/PREP_0.3.14.md`) now
  use the matching findings.
  Session closed 2026-12-18: all W0–W5 pushed, suite 642 passed / 7 skipped /
  33 subtests passed in 155.52 s. No skill, gate or release changed.
- Next session agenda (owner-set): study why the AI agent cannot write a
  high-quality score by tracing one matching package step by step through
  `research/WORKFLOW_0.3.13.md`, using the real matching case study
  `research/redo_982e3dca/` (`FINDINGS.md`, `diff_deepseek.md`,
  `diff_nvidia.md`). Reference `y` stays at
  `research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`. The trace uses the
  stronger matching package (DeepSeek by default; Nvidia Ultra available for
  comparison), explains each step in plain Arabic, wears the judge hat and
  uses `abc-score-judge` where useful, and keeps `docs/ai_tools_principles.md`
  in view. The archived reports in
  `research/archive/retracted_compare_v0.3.13/` are not the case study.
- Walkthrough progress (2026-12-18): tracing the matching DeepSeek package
  through `research/WORKFLOW_0.3.13.md`; row 1 done (input not byte-identical:
  packaged input adds `---`; words unchanged); rows 2–3 done indirectly from
  `out.zip` only: `status.json`/`RUN.md` are not delivery slots, so state and
  spawn cannot be checked from the supplied zip (artifact limit, not a run
  failure); interpreter outputs exist and DeepSeek's brief passes check-brief;
  row 4 done (words saved verbatim: 2508 B, sha `f9195e58...`, style 396 B;
  working copy later retagged by arrange); row 5 done (scan is fast and accurate:
  28 lines / 385 syllables / 136 bars; packaged file is the composer's later
  re-scan of the working copy, not the interpreter's original scan); row 6
  done (natural 206 s, card ceiling 275 s vs owner 300 s; 136 bars at 90-110
  BPM gives 363-297 s, no row fits 275; brief uses 300 s, tempo 108 and a
  shorter_line trade to 130 total bars / 110 sung bars, 1.14 bps; at 300 s,
  136 bars at 110 BPM would have fit without a trade); row 7 done (brief
  passes check-brief in 0.14 s; 22 style rows = 2 kept / 4 scheduled / 16
  adapted / 0 dropped; 4 targets later all met; 2 anchor lines; duration 300
  vs card 275; meter not in assumed). Owner clarification (2026-12-18): the
  5-minute value is a maximum, not a target; shorter is fine, so the
  quality-relevant point of the 108 BPM trade is the lost room per line (1.14
  vs 1.41 bps), not the 289 s length; row 8 done (clean re-run passes in
  0.14 s: parameters, duration, trade line_bars/cost, spine, lines, style
  rows, targets all structurally valid; it does not read style.txt, does not
  compare the brief ceiling 300 with the budget 275, and scheduled.where is
  text only; actual gate invocation is not logged in out.zip. Nvidia Ultra's
  brief fails the same check yet shipped); row 9 done (re-run scan + budget
  reproduces 28/385/136 and the same TRADE at ~0.4 s; packaged scan/budget
  are the post-arrange versions from step 10; `arrange.py apply` wrote the
  trade in brief from arrangement.json; step 9 has no separately visible file
  and no session log shows whether a send-back happened); row 10 done
  (options 0.42 s, apply 0.72 s; custom `epic_arc` arrangement: 8 sections,
  130 bars = 289 s at 108 BPM, 110 sung + 20 instrumental, 4-bar lines, 8/8/6
  line verses and a 4-line chorus; skeleton 130 boxes/110 syllable ranges, no
  notes; ceilings still disagree 275/280/284/300). Next pending row: 11
  Melody card + melody. The owner asked to keep the step-10 cause analysis in
  a dedicated note: `research/NOTES_ARRANGEMENT_0.3.13.md` (uniform `line_bars`
  per section is the direct cause; 5 bars were left unused at 108 BPM; 136
  bars at 110 BPM would fit 300 s without a trade; repair candidates listed
  as options, not decisions); row 11 done (8 rhythm cells, 4 duration values,
  28/28 lines, 532 notes = 1.382/syllable via 142 melisma groups (137
  two-note, 123 neighbor turns), rests only at line ends (0 inner), chorus
  +5 st but L1/L3 17/18 same pitches and L2/L4 16/19 same, verse_2.L7 =
  verse_3.L6; NEW: 44 octave-marker slips `b7->1`/-10 st, `1->b7`/+10 st,
  `b2-->1`/+11 st in intro/verse lines, eg ABC `c2D2c4` = C5-D4-C5; range
  inflated to 24 st; craft phrasing 0/variation 0.182/climax below, no
  errors or warnings). Cascading vs local recorded in the notes file: step-10
  uniform 4-bar boxes cascade into scan/budget/brief trade/form plan/skeleton
  and later boxes; step-11 octave slips are local data (melody -> fill -> ABC
  -> reports only; `write_ins.py` reads only skeleton + ins.json), fix = 44
  tokens + fill/compile re-run); row 12 done (author_fill.py reproduced in
  0.28 s / 23 MB: 130 bars, 110 vocal bars / 532 notes, 20 rest bars = 4
  intro lead + 12 interludes/outro, 28 embedded rests all line-end, 110
  markers; `--breath` not used, no inner rest; zip 08_fill.json 13,362 B is
  step-13 merged copy, its vocal column/markers identical to fresh fill; no
  pitch sanity check, so octave slips pass through); row 13 done (ins.json
  1,040 B; write_ins.py reproduced in 0.06 s / 14 MB, output fill dict-equal
  to package 08_fill.json; motif = 2 bars of straight ascending scale,
  answer = one 5-note bar; 51 instrument bars = 23 motif + 28 answer, 324
  notes, 24 st / 7 pitch classes; 29.1% under vocal (target <=55% met; y
  5.6%); 19/20 silent bars instrument-active; `call_response` 1.0 counts
  only fully silent bars and misses that answer plays inside the last sung
  bar; chorus line-heads cycle motif[0]/motif[1] across the 4 lines; all
  instrumental spaces reuse the same motif unchanged; responsibility: motif
  pitches + answer timing = composer, uniform reuse / 1-bar answer / whole-bar
  line_ends / 2-cell cap / no melody input = write_ins.py + schema,
  call_response gap definition = measure_targets.py, 29.1% overlap target =
  brief). SKILL.md role: line 15 forbids a scale walk (so motif = model
  failure), but the only ins.json example anchors the copied rule pattern,
  the answer cell is the example motif exactly, docs do not explain that
  line_ends is a whole vocal bar, vocal_craft's gap-answer example cannot be
  expressed by ins/1, and audit FEEL rows pass on the repeated scale run.
  Owner rule (2026-12-18): examples are correct or removed; §8 of the notes
  file audits the three touched examples (arrangement.md ins.json snippet =
  partial/wrong; vocal_craft gap example = right idea, old format; assets
  craft model = fails HARD maqam + 6/8 FEEL). Row 14 done (compile_abc.py
  reproduced byte-identically in 0.18 s / 23 MB; 130 bars, 532+324 notes,
  ok true, 0 errors/warnings; runtime ABC has no words, validation copy has
  `w:` rows; line_map shows the 4-bar boxes with 1.5-beat leftovers; 44
  octave slips pass strict because no interval check exists; `% verse` labels
  collapsed in ABC comments; inspector later trims final full-rest bar to
  129). Row 15 done (validate 0.65 s, 12_report byte-identical; audit
  0.08 s; all 4 targets, 3/3 HARD, 8/8 FEEL pass; craft 6/3 below:
  phrasing 0, variation 0.182, climax +1 st; under-report only, strict exits
  0; no leap row; call_response blind to overlap; duration window note
  advisory). Row 16 done (package_out.py reproduced in 0.32 s / 19.2 MB;
  22/22 members same order, 21 byte-identical, only trace timestamp line
  differs; provenance `[]`; gates check_lyrics + report ok; craft never
  blocks (deprecated no-ops); runtime ABC has no words, words only in
  validation copy). Row 17 done (validate rerun 0.44 s, report byte-identical;
  song_state.py verify 0.07 s, exit 0; verify is presence-only: no hash check
  against 15_trace.jsonl, no report.json ok check; tampered zip member still
  passes; status.json/RUN.md absent is expected). Row 18 done (done requires
  status.json from step 2; direct run on a zip-restored folder exits 1
  "missing status.json; run start first"; after start/stage/attempt rebuilt,
  done exits 0 in 0.07 s, writes status.json 372 B + RUN.md 440 B with the
  brief's assumed key/maqam/tempo; out.zip unchanged). ALL 18 ROWS DONE
  (2026-12-19). Evidence and repair notes: `research/NOTES_ARRANGEMENT_0.3.13.md`
  (§1–§10; §10 is the 18-defect classification table with importance,
  urgency P0-P3, pipeline step, cause, scope; §11 maps D01-D20 against
  FINDINGS.md: fixes raise the floor but do not guarantee a y-like score;
  D19 selection/feedback and ear/render unknowns remain). Next: owner's
  repair plan.
- The 2026-12-19 v0.3.15 session measured the three matching v0.3.15
  packages (`ds_l_v0315`, `claude_v0315`, `nultra_v0315`) against reference
  `REFERENCE/ajam_f9cb7bf5.abc` (SheetSage2, same poem) and recorded the
  defects in `research/FACTS_0.3.15.md` and the feedback intersection in
  `research/FEEDBACK_0.3.15.md`. Main is at **0.3.15**; the research checkout
  `VERSION` still says 0.3.13 until main is merged.
- The 2026-12-20 v0.3.16 session saved the three v0.3.16 packages in
  `research/v0316_output/` and compared them against the same reference
  (`research/v0315_output/REFERENCE/ajam_f9cb7bf5.abc`). Measurements and
  causes are in `research/FACTS_0.3.16.md`, the feedback intersection in
  `research/FEEDBACK_0.3.16.md`, and compare-mode judge pages in
  `research/v0316_output/diff_*.md`. `origin/release/0.3.16` is at `f9c088c`;
  main is still at 0.3.15.
- The branch's own commits do not change the skill, the gates, or a release.
  It is a research record. The skill in the tree comes from merges of `main`
  (currently 0.3.13), plus the research-only judge skill draft.

---

## 13. v0.3.15 facts (prior run)

The v0.3.15 assessment is **`research/FACTS_0.3.15.md`**; the later v0.3.16
run is in §14. `FACTS_0.3.15.md` is a living register:
mechanical defects M01–M09, quality defects Q01–Q10, agreed design facts
D01–D06, §7 dataset example method (SheetSage2 caveat, pattern card, first
breath-and-answer witness), §8 witness candidates W1–W7 mapped to the three
agents' shortfalls, and §9 owner decisions for the 0.3.16 plan, each with
evidence (`file:line`, package fields,
measured numbers against the Ajam reference) and a status. It was the evidence
base for the 0.3.16 plan, not the plan. Update it in place; do not open a new
file for the same release. `research/FEEDBACK_0.3.15.md` holds the three-model
feedback intersection and the claims that were rejected.

Headline facts from the 2026-12-19 measurements:

- Reference y (`ajam_f9cb7bf5.abc`, SheetSage2 transcription of a Suno track):
  2/4 at 72; 174 bars; 38% repeated pitches, 50% stepwise; 1.66 notes/beat;
  39 full-bar vocal rests; instrument under vocal 9%; 76 distinct bar rhythms
  (56%); chorus lift 2 semitones.
- Candidates (DeepSeek / Claude / Nemotron): 4/4 at 110/110/108; repeated
  pitches 6/10/1%; stepwise 88/80/86%; full-bar rests 16/1/0; instrument under
  vocal 43/46/95%; distinct bar rhythms 31/12/3%; chorus lift 14/7/8 st.
- The quality gap is structural: the skill's measures ignore the reference's
  traits, reward the opposite (`call_response >= 0.5` when y measures 0.18;
  `chorus_lift >= 3` when y lifts 2; `melisma >= 1.4` vs "never add notes";
  one-bar cells repeat across the line), or are disabled by the clock
  (`phrasing` asks a full-bar rest the 300 s ceiling + 3-bar line trade
  forbids). The audit's reference bands come from a different song
  (`assets/benchmark_profile.json`: `kurd_982e3dca.abc`), and the Ajam
  reference matches only 6/8 of them.
- The definition of done excludes all of this: craft rows, style targets and
  bands are observations that never block; review reads only self-reports; no
  ear or reference is in the loop.
- Discussion synthesis (§6 D01–D06): the gap is not missing model knowledge;
  craft pages already exist on the shelf but no step asks for a decision and
  nothing in acceptance requires craft. The missing piece is a craft standard
  between gate and ignored observation, plus an ear/judge loop. The skill
  designer owns done, tools guard mechanics, the agent makes choices. Do not
  dump basic-music textbooks; use a short brief, local examples, code counting
  and an ear. External `music-composition-skills` library: borrow its
  decision-forcing/testable-rule/written-reason discipline, not its pop form,
  threshold 82, gate language or Suno/mixing layers.
- 0.3.16 decisions (§9, 2026-12-19): short craft card before writing plus an
  advisory review after; independent read-only judge for the owner, run
  automatically after packaging; M01–M09 first then the quality core; the
  skill states desired behavior (no assumed reference; `y` is evidence only);
  borrow library discipline only; short role line plus step cards; fix all
  Q01–Q10; re-run the same poem on the three models; release number 0.3.16.
- New resource on `main` (2026-12-19, commit `3adab8a`):
  `datasets/177_abc_lyrics_dataset_enriched.pkl` (177 rows × 24 columns,
  pandas pickle) with ABC scores, lyrics, sections, style prompts, score
  measurements and word/line alignment; documented in `datasets/README.md` and
  linked from the main `README.md` and `docs/CONTEXT.md`. It is reference/source
  material for mining examples in the next session; no runtime script reads it.
  Use it for big-picture questions and as a sanity check after the agent
  writes, never as an input/target/template for the agent.
- Dataset witnesses (§7, added 2026-12-19): SheetSage2 examples are evidence
  of behavior only, never proof of maqam/key/meter; pattern cards ask one
  decision question before `melody.json`/`ins.json`; first card is breath and
  answer (track `5a30fe55...`, bars 42–45).
- Witness candidates (§8, added 2026-12-19): track row 38 (bars 42–44) for
  breath and answer; row 2 for second-voice blocks, rhythm variety, varied
  return and short values; rows 23/26 for small chorus lift; rows 2/38 for
  2/4. Coarse 177-track scan: median 22 full-bar rests, under-vocal 0.12,
  distinct rhythms 0.54, chorus lift 2 st; pitch is transcription-level,
  rhythm/second-voice/breath behavior is the usable evidence. Packages now
  saved in `research/v0315_output/`.

---

## 14. v0.3.16 first run facts (read before continuing)

The latest measurement record is **`research/FACTS_0.3.16.md`**. The packages
are in `research/v0316_output/` (`README.md` has outer/inner hashes and the
same-song check), the feedback intersection in
`research/FEEDBACK_0.3.16.md`, and compare reports in
`research/v0316_output/diff_claude.md`, `diff_ds.md`, `diff_nsuper.md`.
Baseline skill `origin/release/0.3.16` (`f9c088c`); the reference is still
`research/v0315_output/REFERENCE/ajam_f9cb7bf5.abc` (sha256 `70e3475c...`),
unchanged from v0.3.15. This is a record, not a plan; it proposes no gate,
target or release change.

Headline facts from 2026-12-20:

- Identity: all three runs use the same 44-line Ajam qasida (429 syllables,
  429/429 matched, `ok: true`, 100% Ajam, tonic close). DeepSeek's and
  Nemotron's `input.txt` files are byte-identical to the reference `.txt`;
  Claude's `input.txt` equals its `00_lyrics.txt` (`a8eab53e...`, same as the
  v0.3.15 Claude package) and matches the reference after stripping tashkeel.
- Validator table (reference / DeepSeek / Claude / Nemotron): meter·tempo
  2/4·72 / 2/4·100 / 4/4·110 / 2/4·96; bars 174 / 209 / 134 / 204 (audit is
  one higher: 175 / 210 / 135 / 205, because the validator trims the final
  double-rest stop bar); repeat·step·leap .381·.498·.121 / .100·.792·.108 /
  .110·.688·.202 / .164·.741·.096; distinct bar rhythms 76 / 10 / 41 / 7;
  full-bar rests 39 / 21 / 0 / 28; longest run 10.83 / 42.6 / 58.36 / 9.38 s;
  under-vocal .089 / .436 / .776 / .244; chorus lift +2 / +6 / +7 / +1.
- The new structure landed but the musical gap remains: two models chose 2/4,
  DeepSeek built 3 interludes (2 distinct blocks), Nemotron 7 identical 4-bar
  interludes, Claude none; all three still have `phrasing` below and no
  full-bar breath inside a sung section; all `provenance.json` are `[]`; all
  `09_song.abc` have no `w:` lines (words only in the validation copy).
- Contracts, prosody and the style ledger remain the friction (see
  `FEEDBACK_0.3.16.md`): no `melody.json` pre-check (all three wrote
  generators), 43/44 lines scan `free` and H/L weights are not linked to
  rhythm, cards are answered post-hoc, `scripts/package_out.py:329-333`
  forces the style ledger (rows claim sounds the two-voice score cannot back),
  and judge pages are post-hoc self-reviews with no reference or audio.
- Reference `y` artifacts are unchanged: 68% Ajam fit, `Dm` spelling,
  off-tonic ending and SheetSage2 block shapes are not gaps or targets.
- Repair plan for the next release: **`docs/PLAN_0.3.17.md`** (D1–D10,
  W0–W7; plan only, no implementation). It moves contracts, dry-run checks,
  cards, a priced breath option, prosody weights, short examples and
  second-voice preview to the decision steps; adds a post-score style truth
  mirror; labels single-agent judge pages as self-review; and keeps all
  musical choices outside hard gates.
