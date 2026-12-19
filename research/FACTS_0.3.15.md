# v0.3.15 facts report

**Started:** 2026-12-19. **Baseline:** skill `0.3.15` (`git archive v0.3.15`).
**Latest update:** 2026-12-19 (discussion synthesis: §6 D01–D06 added;
Q03/Q04/Q09 strengthened; §4 and §5 rewritten; §7 dataset-example method
and first card added; §8 witness candidates mapped to the three agents'
shortfalls added; packages saved in `research/v0315_output/`; §9 owner
decisions for the 0.3.16 plan added).
**Status:** living register. Update it after every measurement; do not start a
new file for the same release.

This is the durable facts file for the v0.3.15 assessment and the evidence base
for the next repair plan. It records mechanical defects, quality defects and
the design facts agreed in discussion, each with the measurement and the
file/line that proves it. It is **not itself a plan** and proposes no gate,
target or release change; decisions belong in the repair plan. The research
branch rules and the charter in `docs/ai_tools_principles.md` still apply.

Linked from `research/CONTEXT.md` (§13 and the §10 table). Companion file:
`research/FEEDBACK_0.3.15.md` (the three `llm_feedback.md` intersection and
what was verified or rejected).

## How to update this file

- Keep the IDs. Add a new row or bullet when a fact is measured; do not reuse
  an ID for a different defect.
- Each entry needs: evidence (`file:line`, package field, or measured fact),
  which model hit it (where applicable), and status (`confirmed`,
  `unconfirmed`, `fixed in <version>`). Discussion entries use `agreed` or
  `open` and say so explicitly.
- A fix is not done until re-measured on a fresh run; then change the status
  and add a line to the Update log.
- Keep taste out of the facts. Numbers are observations; the reference is a
  direction, never a template. Do not quote the retracted
  `research/archive/retracted_compare_v0.3.13/` reports.
- D entries record agreed diagnosis and design facts from discussion. They are
  not gates, targets or plan items.
- Session notes stay in `research/sessions/`; this file is the canonical facts.

## 0. What was measured

Inputs:

- v0.3.15 tree extracted with `git archive v0.3.15` into `/tmp/v0315skill`.
- Three v0.3.15 packages saved in `research/v0315_output/` on this branch
  (copied from `/content/v0315_output.zip`): `ds_l_v0315` (DeepSeek 4.1
  flash), `claude_v0315` (Claude Sonnet), `nultra_v0315` (Nemotron Ultra
  550B), plus `REFERENCE/ajam_f9cb7bf5.abc`.
- All three on the same poem: 44 lines, 429 syllables, 5:00 ceiling, Ajam.
- Reference `y`: `REFERENCE/ajam_f9cb7bf5.abc` from the same zip. It is a
  **SheetSage2 transcription** of a Suno track made with the same prompt, style
  and lyrics. Not written by a human or an AI. Likely transcription noise in
  the key/meter/ending; treat it as a direction.
- Analyzer: `validate_and_inspect.py --json --abc2midi none` on all four ABCs;
  `audit_score.py` on the three candidates and on `y`.

### Score facts side by side

| Measure | Reference y | DeepSeek | Claude | Nemotron |
|---|---:|---:|---:|---:|
| meter / tempo | 2/4 · 72 | 4/4 · 110 | 4/4 · 110 | 4/4 · 108 |
| bars | 174 | 131 | 135 | 130 |
| vocal notes / instrument notes | 579 / 187 | 497 / 387 | 483 / 257 | 429 / 450 |
| repeated-pitch share (`repeat_ratio`) | 0.38 | 0.06 | 0.10 | 0.01 |
| stepwise share (`step_ratio`) | 0.50 | 0.88 | 0.80 | 0.86 |
| overlap with Ajam set | 68% (fails HARD) | 100% | 100% | 100% |
| notes per beat (`onsets_per_beat`) | 1.66 | 0.95 | 0.89 | 0.83 |
| full-bar vocal rests | 39 | 16 | 1 | 0 |
| inner-rest beats | 52.0 | 42.5 | 14.0 | 13.5 |
| rest share in sung bars | 0.19 | 0.09 | 0.03 | 0.03 |
| instrument under vocal (`ins_under_vocal`) | 0.09 | 0.43 | 0.46 | 0.95 |
| instrument active share of bars | 0.25 | 0.50 | 0.47 | 0.95 |
| call_response (tool definition) | 0.18 | 0.88 | 0.86 | 0.93 |
| distinct bar rhythms / sung bars | 76 / 135 = 0.56 | 36 / 115 = 0.31 | 16 / 134 = 0.12 | 4 / 118 = 0.03 |
| longest vocal run without full rest | 13 beats (10.8 s) | 38.5 b (21.0 s) | 205 b (111.8 s) | 67.5 b (37.5 s) |
| chorus lift (semitone) | 2 | 14 | 7 | 8 |
| verse → chorus median / density | 74→76 · 1.83→1.86 | 63→77 · 1.12→1.02 | 67→74 · 0.92→0.83 | 65→73 · 0.83→0.81 |
| audit reference bands matched | 6/8 | 7/8 | 3/8 | 2/8 |
| craft `phrasing` | — | below | below | below |

Source: `validate_and_inspect.py` fields (`repeat_ratio`, `step_ratio`,
`onsets_per_beat`, `full_bar_vocal_rest_count`, `inner_rest_beats`,
`rest_ratio_sung`, `ins_under_vocal`, `call_response`, `distinct_bar_rhythms`,
`variety`, `longest_vocal_run`, `chorus_lift`, `verse_median`,
`chorus_median`); `audit_score.py` band count; `report.json` craft rows.
Reference is not a target; these numbers show what the ear hears.

## 1. Mechanical defects (M)

Unambiguous tool/doc defects. None is taste.

- **M01 — `Lyrics:` heading leaks into `style.txt`.** `save_lyrics.py`
  `split_paste()` keeps everything before `---` as style text, so a paste like
  `style...\nLyrics:\n---\nwords` leaves a `Lyrics:` line in `style.txt`.
  `paper.py` `_source_style_phrases()` then demands a style-ledger row for
  `"Lyrics:"`. Hit by DeepSeek. Status: confirmed.
- **M02 — `references/paper.md:73` invalid kept example.** The `kept` row has
  no `where`/`why`; `paper.py:706-708` requires one of them for every row.
  Status: confirmed by reading both files.
- **M03 — melisma pitches can get zero duration.** `author_fill.py`
  `_degree_token_dur()` (line 498) splits `dur*4` units among the pitches;
  when pitches > `dur*4` later pitches get `:0`. Only `compile_abc.py:245`
  later rejects it (`bad_duration`, no line id). `author_fill.py` also stops
  at the first bad line. Hit by DeepSeek. Status: confirmed.
- **M04 — budget message contradicts the sanctioned trade.**
  `song_budget.py:245` prints "widen the tempo range ...; do not cut bars to
  fit the ceiling" while `SKILL.md` step 3 sanctions `shorter_line` and says to
  prefer it when no untraded fit exists. Hit by DeepSeek. Status: confirmed.
- **M05 — `provenance.json` is required but no step creates it.**
  `package_out.py:98` lists it in `DELIVERY_REQUIRED`;
  `references/blueprint_schema.md:31` calls it optional and "never blocks a
  score"; `SKILL.md:177` mentions ownership only. DeepSeek and Claude both hit
  the packaging error and wrote `[]`. Status: confirmed.
- **M06 — silent maqam default `kurd`.** `sketch_melody.py:76-77` and
  `write_ins.py:505` fall back to `kurd` when the brief has no `maqam`, with
  no warning. Claude saw the sketch print `maqam kurd` for an Ajam song.
  Status: confirmed.
- **M07 — `arrange.py options` is a narrow menu.** Six fixed knob tuples
  (`arrange.py:332-334`). In all three runs it returned exactly two options:
  `epic_arc` and `plain`, both `trade=yes`, `sung_bars=132`,
  `instrumental_bars=0` at 106 BPM. A symphonic-metal/oud brief got no option
  with instrumental bars; the preset sections also ignore the poem's real
  structure (`verse_1` = lines 3–12, etc.). All three wrote their own maps.
  Status: confirmed.
- **M08 — contracts are incomplete at the step where they are needed.**
  Steps 2, 4, 5 name some fields, not the full accepted shape (`brief.json`:
  `spine`, `targets`, `lines`, per-row `status/target/where/why`; `melody/2`:
  cell grammar and bar sums; `ins/2`: cell string format, density 1–4,
  `rest_bars` list; `arrangement.json` trade cost formula). Schemas exist in
  `references/inputs.md`, `arrangement.md`, `paper.md`, `blueprint_schema.md`,
  but are only listed at the end of `SKILL.md` (lines 183-186), not at each
  step. Model churn (self-reported): brief rewritten 4–6 times, ins up to 5,
  melody up to 4. Status: confirmed as a docs gap; error messages are specific
  but one at a time.
- **M09 — audit ceiling is 297.5 s while the brief ceiling is 300 s.**
  `SKILL.md:114` runs `audit_score.py --max-seconds 299`; `audit_score.py:48`
  applies `duration_margin: 0.995`, so the actual HARD limit is 297.5 s.
  Nothing explains the hidden 2.5 s. Claude cut its interlude to 1 bar to pass;
  its final 135 bars / 297 s passes. Also the `arrange` clock, `compile`
  report clock and `audit` clock have differed on the same run (Claude:
  136 vs 137 bars in an intermediate pass). Status: math confirmed; the
  extra-bar count was not reproduced on the delivered ABCs (see Unconfirmed).

## 2. Quality defects (Q) — the main focus

These are the reasons the ear hears the candidates as below the reference,
with the design cause in v0.3.15.

### What the reference does (ear terms, with facts)

1. **The singer speaks on a pitch and jumps more than it walks.** 38% repeated
   pitches, 50% steps, 12% leaps, 1.66 notes/beat. The candidate norm is
   80–88% steps, 1–10% repeats, 0.83–0.95 notes/beat.
2. **Breath is real silence and the instrument answers in it.** 39 full-bar
   vocal rests of 174; instrument under vocal only 9% of bars; instrument
   active 25% of bars with its own melodic material (187 notes in 44 active
   bars). Candidate: 0–16 full-bar rests, 43–95% under-vocal, pads/arpeggios.
3. **Each bar has its own rhythm and phrases are short.** 76 distinct bar
   rhythms of 135 sung bars (56%); longest vocal run 10.8 s. Candidate: 3–31%
   distinct rhythms; runs 21–112 s.
4. **Power without an octave jump.** Chorus lift 2 semitones; verse/chorus
   median 74→76; density stays similar (1.83→1.86). Candidates lift 7–14 st.
5. **The second voice is a voice.** It rests under the singer and plays
   melodic blocks in intro/interludes/answers.

Not a feature to copy: the reference's key spelling / Ajam fit (68%) and its
off-tonic ending are likely artifacts of the Suno generation or the SheetSage2
transcription. The skill's own HARD rows would reject the reference ABC.
Direction, not template.

### Defects

- **Q01 — The reference's tone is not encoded anywhere.** The skill never
  shows the agent a reference score like y and measures none of traits 1–3.
  `SKILL.md:15` says "not a scale walked up and down" but there is no target
  or report for `repeat_ratio`, `onsets_per_beat` or leap share. The only
  melody target is `melisma` (notes per syllable). Result: all three walked
  the scale. Status: confirmed.
- **Q02 — `call_response` measures the opposite of the reference.**
  `style_targets.md:12` default `call_response >= 0.5`; the definition is
  "share of real vocal rest spans inside sung bars answered by an instrument
  onset". Reference measures **0.18** (it answers full-bar silences, which
  this definition misses). Candidates reach 0.86–0.93 by placing a 1-beat
  3-note echo in almost every in-bar gap (DeepSeek names it in its feedback)
  while having 0–16 full-bar rests. Status: confirmed.
- **Q03 — The skill asks for breath and the clock forbids it.**
  `phrasing` craft row wants a full-bar vocal rest per sung section
  (`craft_checks.py:1019`). The brief is 429 syllables under a 300 s ceiling;
  the audit's real HARD limit is 297.5 s (M09), and the sanctioned 3-bar
  `shorter_line` trade leaves no free bar. All three packages have `phrasing`
  below; DeepSeek and Claude name the ceiling in `revision.md`; all three
  packaged anyway because craft never blocks. The reference has 39 full-bar
  rests. This is a design contradiction, not model failure. Status: confirmed.
- **Q04 — Melody surface targets conflict.** `style_targets.md:10` default
  `melisma >= 1.4` (vocal notes per syllable over the whole song) vs
  `SKILL.md:150` "never add notes to raise a melisma number". DeepSeek and
  Claude lowered their declared target to 1.1; Nemotron wrote 0 melisma
  groups. The result is not about melisma: candidates average 0.83–0.95
  notes/beat vs 1.66, and their notes last ~3.4–4.7/16 vs 1.5/16. One audit
  row notices it (`vocal moves avg note <= 0.8 beat`: fails 0.84 / 1.02 / 1.18)
  but it is an observation; DeepSeek packaged at 0.84 without fixing it.
  Status: confirmed.
- **Q05 — The loop teaches repetition of the rhythm cell.** `SKILL.md:83` and
  `references/arrangement.md:146`: "a one-bar cell repeats when it fits" /
  "repeats across the line". `variation_bars` default 0.28 is report-only
  (`metrics.md:203`). Result: 36 / 16 / 4 distinct bar rhythms vs 76; longest
  runs 21 / 112 / 38 s vs 11 s. Status: confirmed.
- **Q06 — `chorus_lift` chases an octave, not the reference's lift.**
  `style_targets.md:11` default `chorus_lift >= 3 st` (min); audit band
  `chorus_lift_min_st: 3.0`; `tessitura_chorus: 3.0`. The Ajam reference lifts
  2 st. Candidates lift 14 / 7 / 8 st. Status: confirmed.
- **Q07 — The second voice is allowed to be a bed.** `style_targets.md:13`
  `ins_under_vocal` default max 0.5; audit band
  `instrument_under_vocal_max_pct: 60`; the reference is 0.089. Candidates
  0.43 / 0.46 / 0.95. `counterpoint_pitches` is report-only
  (`metrics.md:205`). `references/vocal_craft.md` has the right prose ("at
  least one phrase of three or more distinct pitches ... not a continuous
  accompaniment", lines 113–126) but no step requires it and the `ins/2`
  schema examples center cells/density. Result: arpeggio pads. Status:
  confirmed.
- **Q08 — Reference bands come from a different song.**
  `assets/benchmark_profile.json` says
  `"source": "reference kurd_982e3dca.abc and the v0.3.12 arrangement study"`.
  The Ajam reference itself matches only 6/8 of those bands (fails ">= 2
  interludes" and "interlude instrument notes >= 40", despite its instrumental
  interlude). DeepSeek scored 7/8 while its sound is not the reference the
  owner likes. Status: confirmed.
- **Q09 — The definition of done excludes all of this.**
  `SKILL.md:128` / `metrics.md:119,200-206` / `references/gates.md:84`:
  craft, style targets and reference bands are observations and "never block"
  delivery; step 6 review reads only the package's own reports and writes an
  optional `revision.md`; no audio or ear is in the loop. All three left
  `phrasing` below and packaged; DeepSeek and Claude wrote an arithmetic
  reason in `revision.md` and stopped; Nemotron packaged without a
  `revision.md`. The agent that follows the written instructions literally
  complies and ships. Status: confirmed.
- **Q10 — Default meter/tempo pulls away from the reference without a
  constraint.** Meter is supported (`arrange.py` parses any N/D) and 2/4 at 72
  fits 5:00 (reference 292 s), yet the intake default is `4/4`, the budget
  example is `4/4`, and the menu prints `4/4`; all three chose `4/4` at
  108–110. No reference or style cue suggests the slow 2/4 pulse. Status:
  confirmed as default, not a hard tool limit.

## 3. Unconfirmed / not a defect

- Nemotron says the options table prints `lines` as `[1,2,3,4]`; the actual
  `arrangement_options.json` uses `[first,last]` (`[1,2]`, `[3,44]`). Model
  misread.
- Claude says audit counted an extra bar (137 vs 136); the delivered
  `09_song.abc` audits 135 bars / 297 s. Likely a stale intermediate after the
  interlude cut. Keep as unconfirmed.
- `blueprint_skeleton.json` keeping `key: Dm` after `paper.py set-param key=F`
  (Claude). Not reproduced; if true, a real M bug. Check next session.
- "`paper.py set-param` syntax; `song_state.py verify` requires a positional
  path" (DeepSeek). Minor docs friction, low priority.
- The reference's Ajam fit and off-tonic ending: transcription artifact.

None of these was resolved in the 2026-12-19 discussion; the `set-param`/key
item still needs a check.

## 4. What this means in one paragraph

The mechanical layer works and can be repaired (M01–M09 are small, specific
fixes). The quality gap is structural, not a deficit of model knowledge: the
craft pages already exist in `vocal_craft.md`, `arrangement.md` and
`example_craft_fill.json`, but they sit on the shelf because no step asks for
a musical decision and nothing in acceptance requires one. The skill's numbers
either ignore the reference's traits (`repeat_ratio`, `onsets_per_beat`, leap
share), reward their opposite (`call_response`, `chorus_lift`, `melisma`,
repeatable cells), or are disabled by the clock (`phrasing`); the reference
bands come from a different song (`kurd_982e3dca`). Because craft and target
rows are observations that never block, the compliant agent leaves them below
and ships. What is missing is the third category between hard gate and
ignored observation — a craft standard — and an ear/judge feedback loop that
can hear whether a score meets it. No single gate or note-for-note template is
needed.

## 5. Threads for the next repair plan

The owner answered the design questions on 2026-12-19; decisions are in §9.
The remaining non-decision items are work for the 0.3.16 plan:

- **Re-check M09 clocks** and the unconfirmed `set-param`/`blueprint_skeleton`
  key issue (recorded in §3).
- **After the fix:** re-run the same 44-line poem on the three models and
  compare against the table in §0 (decision 9 in §9).

## 6. Agreed design facts from discussion (D)

These are conclusions reached on 2026-12-19 from the v0.3.15 evidence, the
three feedback files, and the external library quick survey. They are not
implementation decisions.

### D01 — Roles and the definition of done

Three roles: the skill designer sets the definition of done and the craft
standard; the tools guard counting and mechanics; the agent makes musical
choices inside them. In v0.3.15, `SKILL.md:128`,
`references/metrics.md:119` and `200-206`, and `references/gates.md:84`
define done as valid ABC plus hard gates;
craft, style and reference rows are observations that "never block". Step 6
review reads only the package's own reports and writes an optional
`revision.md`. Result: leaving craft below is compliant with the skill as
written, not model failure. Status: confirmed.

### D02 — The missing third category

Between a hard gate and an ignored observation there is no category "craft
standard": expected by the designer, may be deviated from only with a written
reason, and not a mechanical blocker. Today the skill has only gate versus
observation; all three left `phrasing` below and packaged. Status: agreed
diagnosis (2026-12-19); no implementation decided.

### D03 — Craft knowledge is already on the shelf

The v0.3.15 tree already contains `references/vocal_craft.md` (196 lines:
breath opportunities, a worked 2/4 line with inner breath, a full-bar answer
per sung section, a `vocal_gaps` example), `references/arrangement.md`
(234 lines) and `assets/example_craft_fill.json` (a craft example that passes
the checks). But the steps in `SKILL.md` ask for files and schemas, not named
musical decisions; the reference pages are listed only at the end of
`SKILL.md` (lines 183-186); agents work from the tools and scripts; no step
forces opening them. DeepSeek and Claude accepted `phrasing: below` in
`revision.md` with arithmetic reasons. Status: confirmed.

### D04 — What belongs to the model, the code, and the ear

The model has broad music and poetry craft in its weights, but recall is
probabilistic; exact counting, metrical precision and long-context detail are
unreliable (2024–2025 research check). Agreed split:

- **Model:** makes and explains craft choices from a short task brief and
  short examples at the decision point.
- **Code:** owns counting, budgets, schemas and mechanical checks.
- **Ear/judge:** owns whether breath feels natural, whether the second voice
  is a character or a pad, whether a deviation reason is good, and whether a
  score that passes mechanics has anything worth hearing.
- **Do not add:** full taf'ilat/balagha textbooks, long summary dumps, or
  "you are a large language model" flattery. Give a short role, the local task
  constraints, short examples, and feedback.

Status: agreed design fact; not a v0.3.15 measurement.

### D05 — The reference is a direction, not a template

`y` is a SheetSage2 transcription of a Suno track made from the same prompt,
style and lyrics. Its likely transcription artifacts include the 68% Ajam
overlap (fails our own HARD row), key spelling and off-tonic ending. Its
behavioral traits are the direction, not its notes: 38% repeated pitches, 50%
steps, 12% leaps, 1.66 notes/beat; 39 full-bar vocal rests; instrument under
vocal 9% and active 25% of bars with its own melodic material; 76/135 distinct
bar rhythms (56%), longest vocal run 10.8 s; chorus lift 2 semitones; second
voice enters as melodic blocks. Agreed: aim at these behaviors; never copy
notes or turn them into a gate. Status: confirmed.

### D06 — External library review: `music-composition-skills`

Source: `https://github.com/jtydhr88/music-composition-skills`, cloned
2026-12-19 at commit `e283141babb8806f2798d5fd2d9e833e75c1bd26`. It has 29
skills; skill bodies are Chinese and the README is English. It is built around
an ARR-SPEC for pop composition/arrangement and Suno/YuE2 compilation. Survey
scope: quick survey of all frontmatter/openings; full bodies of `mc-workflow`
§1–§4, `mc-ai-tell-audit` §2–§7 plus appendix, `mc-symbolic-score` §3–§7,
`mc-arrangement-arch` §1–§4, and `mc-development` §1–§3 plus the ten
operations. Not the full library.

Strong transferable design ideas (ranked):

1. **Decision-forcing must-fill fields** before writing: intent, climax,
   energy high/low, subtraction events, entries/exits.
2. **"A rule you cannot test is an opinion"** — every rule carries a
   self-check action or failure condition (their 20-question self-check).
3. **Separate compliance from machine-tell count:** "did it do what the spec
   said?" and "does it carry machine fingerprints?" are two numbers that are
   never merged. Their 82 threshold is calibrated to their pop corpus and is
   not adopted here.
4. **Boundary/ownership tables** ("one decision, one owner") and **one
   artifact, four uses** (handoff, A/B variable, compile source, acceptance
   baseline).
5. **Legitimate deviation with a written reason:** a failed item means change
   it, or write one sentence saying why this piece should be that way; nothing
   blocks delivery.
6. **Evidence tiers from measured recordings** (62 arrangements: "strong
   rule / tendency / not a rule") with honesty about what was measured,
   including cases where an automated metric disagreed with ears.

Relevant sections for us: `mc-workflow` §3, `mc-ai-tell-audit` §2–§3,
`mc-symbolic-score` §3 and §6b, `mc-arrangement-arch` §2–§3; craft ideas in
`mc-development`, `mc-counterpoint`, `mc-texture-layering`, `mc-melody`,
`mc-vocal-direction`.

Not relevant to our two-voice Arabic qasida ABC score: pop style layers,
mixing/mastering, sound design, render/compile backends, Western functional
harmony/modulation/progressions, strict species counterpoint, lyric writing.

Do not import: verse–chorus–bridge form, 8-bar sections, "chorus sits higher",
"new material under half plus a return", the 82 threshold, the 17-condition
gate language, or the full ARR-SPEC schema. Take the discipline (forced
choices, testable rules, written reasons), not the pop repertoire.

Direct translation for our defects, for the repair plan to consider:

- **Breath vs clock:** time budget is code's job, breath is craft; never delete
  the breath to fit. Ask "where does the singer breathe?" and choose syllable
  density or phrase length instead.
- **Second voice as pad:** "is this line a character or bedding?" Name two of
  the four complementarity axes (rhythmic density, interval colour, motion
  type, staggered peaks) or it is still accompaniment; name where the voices
  do not overlap.
- **Repeated rhythm / long runs:** each section says what it does with prior
  material; criterion "the listener can recognize it came from before"; ask
  which bar repeats too long and what changes in the return.
- **Definition of done:** passing mechanical checks is not acceptance; ask
  "does this score contain something worth hearing? What is the one craft
  choice it makes?" Craft rows remain advisory with a reason field.

Status: external review, 2026-12-19; not a v0.3.15 measurement and not a
decision to borrow code or text.

## 7. Dataset examples and witnesses (method + first card)

Source: `datasets/177_abc_lyrics_dataset_enriched.pkl` on `main` (commit
`3adab8a`; 177 rows × 24 columns). `ABC_SCORE` is a SheetSage2
transcription of suno-generated audio. A coarse scan on 2026-12-19 (simple
bar parser; meter changes not handled) found **166 of 177** tracks with at
least one full-bar vocal rest followed within the next bar by a short
instrument phrase of 2–12 notes while vocal rests. That is a presence check,
not curation and not a target.

### SheetSage2 caveat (applies to every witness)

- Dataset examples are evidence of **behavior** (breathing, answering,
  second-voice activity, rhythm variety, phrase return), not proof of
  **maqam, key spelling, meter or exact pitch** accuracy.
- Do not quote a dataset ABC as an authority for maqam rules or copy its key
  signature as correct. If an example is used for a pitch-sensitive rule,
  label it "transcription, maqam unverified" and prefer a verified reference.
- Dataset aggregates stay reviewer/sanity-check material after the agent
  writes. They are never an input, template or target for the agent.

### Pattern card format (to use in the skill)

1. Pattern name in plain ear words (e.g. "breath and answer").
2. A short witness: 2–4 bars, vocal and instrument side by side.
3. **What to notice** — the behavior, not the notes.
4. **What not to copy** — notes, rhythm cell, key spelling, plus the
   SheetSage2 caveat.
5. One decision question asked **before** the relevant file (`melody.json`
   or `ins.json`), with the answer written in the worksheet/state, not kept
   only in the head.
6. If the agent departs from the suggested pattern, one written reason.

A pattern card is a craft standard: expected, not a hard gate, not a template.

### First card — breath and answer

Witness: row index 4, track `5a30fe55-88d8-4939-86c0-b8ebfaa07f75`, maqam
column `Ajam`, 2/4, `L:1/16`, `Q:1/4=67`, `K:Dm`. Chorus starts at bar 42
(`% chorus`). Bars 42–45:

| Bar | Vocal | Ins |
|---|---|---|
| 42 | `f2e2dddd` | rest |
| 43 | `de2Ac2cB` | rest |
| 44 | full-bar rest (`Z`) | `z2bbbz2g` |
| 45 | `z4zce2` | `bfgefz3` |

**What to notice:** the sung phrase finishes on `B` in bar 43; the singer is
silent for the whole of bar 44; the instrument answers there with a short
four-note figure (`b b b g`); the singer re-enters late in bar 45. The
melody is a phrase followed by real silence, not an uninterrupted chain.
In bar 45 the instrument continues its own line briefly while the singer
returns, then rests; it is not a continuous bed under the vocal.

**What not to copy:** the notes, the exact rhythm cell, `K:Dm` (the maqam
column says Ajam — transcription spelling is unreliable), and any claim
that this bar proves Ajam is correct.

**Decision question before writing `melody.json` / `ins.json`:** "Where
does the singer take one full-bar breath, and what short phrase answers it?"

Status: method added 2026-12-19 from the owner's discussion; witness scan
is a coarse 2026-12-19 measurement. Not yet tested in a skill run.

## 8. Witness candidates mapped to the v0.3.15 shortfalls

Added 2026-12-19 after the three packages were saved in
`research/v0315_output/` and a dataset scan. All dataset figures come from
a coarse 2026-12-19 scan of the 177-row pickle (`ABC_SCORE`,
`score_melody_vocal`, `score_structure`): bar parser, no meter-change
handling, exact tool definitions not guaranteed. They are observations and
direction, not targets. Pitch figures come from a SheetSage2 transcription:
use them for broad tendency only, and use the verified reference `y` for
pitch cards, never dataset notes for maqam rules.

### Dataset medians against the reference and the three agents

| Behavior | Reference y | Dataset (177 tracks) | DeepSeek / Claude / Nemotron |
|---|---:|---:|---:|
| full-bar vocal rests | 39 / 174 bars | median 22 | 16 / 1 / 0 |
| instrument under vocal | 0.09 | median 0.12 | 0.43 / 0.46 / 0.95 |
| distinct bar rhythms | 0.56 | median 0.54 | 0.31 / 0.12 / 0.03 |
| repeated pitches (`repeat_ratio`) | 0.38 | median 0.34 | 0.06 / 0.10 / 0.01 |
| stepwise share (`step_ratio`) | 0.50 | median 0.50 | 0.88 / 0.80 / 0.86 |
| median vocal note length | ~1.5/16 | 0.26 s | 3.4–4.7/16 |
| chorus median lift | 2 st | median 2 st; 106/177 ≤2, 113 ≤3 | 14 / 7 / 8 st |
| meter | 2/4 | 78 tracks 2/4, 99 tracks 4/4 | all 4/4 |

### W1 — Breath and answer (Q02, Q03, Q09) — row 38

Track `c35b1038-50c1-448e-80c0-7db40b0b8a8b`, maqam column Ajam, 2/4,
`L:1/16`, `Q:1/4=72`, `K:Cm`. Bars 42–44 (inside verse 1):

| Bar | Vocal | Ins |
|---|---|---|
| 42 | `G8` | rest |
| 43 | full-bar rest (`Z`) | `zEFGABcG` |
| 44 | `G2e2edcz` | rest |

Notice: the singer holds a long note, takes a whole-bar breath, the
instrument answers with its own seven-note phrase during that breath, then
the singer returns with a short phrase while the instrument is silent. The
instrument is not echoing every small gap.

How to explain it: "Where does the singer take a full-bar breath, and what
short phrase answers it? The breath is not free time to delete; shorten the
phrase if the clock is tight." The two agents' own `revision.md` say they
left `phrasing` below because the 300 s ceiling / 3-bar trade left no room.

### W2 — The second voice is a voice, not a bed (Q07) — row 2

Track `541050d9-0dde-4f90-a650-2352ab8a0b19`, Ajam, 4/4, `L:1/16`,
`Q:1/4=75`, `K:Cm`. Interlude bars 36–39 have 4 bars of vocal rest and a
4-bar instrument melody, starting:

| Bar | Vocal | Ins |
|---|---|---|
| 36 | full-bar rest | `c2cde2cdedc2D2E2` |
| 37 | full-bar rest | `F2fga3gagf2G,2A,2` |

Bar 38–39 continue the phrase. At verse 2 bar 40 the vocal returns
(`z2EFG2AG3G2c4`) and the instrument plays only `e2z12z2`, then `Z3` (bars
41–43 silent). Whole-track `ins_under_vocal` is 0.07.

How to explain it: "Is this line a character with its own melody, or a bed?
Name where the voices do not overlap and one instrument phrase of three or
more distinct pitches that answers a vocal rest." Agent examples of the
bed: Nemotron `D4A4^F4d4` every bar; Claude `F8A4c4` repeated under verse;
DeepSeek `z12f2ed` echo in almost every gap.

### W3 — Each bar has its own rhythm (Q05) — row 2

Track row 2, verse 1 bars 7–9:

| Bar | Vocal |
|---|---|
| 7 | `E2E2E2DC3CDE3G` |
| 8 | `F2z8C2D2EF-` |
| 9 | `F2FFF2EG2F2DF3G` |

Three different rhythm patterns, including an in-bar rest in bar 8. The
coarse scan gives 0.80 distinct bar rhythms for this track (dataset median
0.54); the three agents scored 0.31 / 0.12 / 0.03.

How to explain it: "Each bar makes its own rhythm; a cell that returns must
change something, not repeat unchanged across the line."

### W4 — The return is changed (Q05, Q09) — row 2

Chorus 1 bar 27 vs chorus 2 bar 49 of track row 2:

| | Bar | Vocal |
|---|---:|---|
| Chorus 1 | 27 | `e2e3de2eddd3cc-` |
| Chorus 2 | 49 | `e2e3de2e2ddc2cc-` |

Bar 4 of the same phrases: chorus 1 bar 30 `e2e2BAAGG4z4` vs chorus 2 bar
52 `e2e2BAGGG4z4`. The listener recognizes the return, but rhythm and pitch
are not copied exactly.

How to explain it: "Which phrase returns, and what changed in the return?
The listener should recognize it came from before, not hear a copy."

### W5 — Syllabic short values, not held blocks (Q04, Q01) — row 2

Track row 2 verse 1 bar 7 `E2E2E2DC3CDE3G` uses short values; the dataset
median vocal note length is 0.26 s and median notes/sec 1.85. (Rhythm is the
trustworthy part here; pitch is transcription-level.) The agents' notes per
beat are 0.83–0.95 vs reference 1.66, with notes lasting 3.4–4.7/16 vs
1.5/16; they lowered the melisma target to 1.1 or 0 instead of writing
short syllabic values.

How to explain it: "Say each syllable on a short note; do not hold every
word. Do not chase a melisma number by adding notes on one syllable."

### W6 — Chorus lift is small, energy comes elsewhere (Q06) — rows 23, 26

Across the 177 dataset tracks the median chorus-vs-verse pitch median is
+2 semitones (106/177 ≤2, 113 ≤3, 141 ≤4). Track row 23 (Ajam, 2/4, Q71)
medians 74→75 st with density 2.19→2.17 notes/sec; row 26 (Ajam, 4/4)
74→76 st with density 2.23→2.23. The agents lift 14 / 7 / 8 st and the
skill default asks `chorus_lift >= 3`.

How to explain it: "Lift the chorus a little; change energy by rhythm,
texture and phrase shape, not by an octave jump."

### W7 — 2/4 is normal, not exotic (Q10) — rows 2, 38

78 of 177 dataset tracks are 2/4 and 99 are 4/4. Both witness tracks row 2
(4/4, Q75) and row 38 (2/4, Q72) breathe and have rhythm variety; all three
agents defaulted to 4/4 at 108–110.

How to explain it: "Choose meter and tempo from the poem and style; do not
accept the menu default without a reason."

Status: witness candidates and explanations recorded 2026-12-19; not yet
placed in the skill, not gates, no numeric target adopted.

## 9. Owner decisions for the 0.3.16 plan (2026-12-19)

Agreed in discussion after the v0.3.15 assessment. These are directions for
the repair plan, not implementation and not gates or numeric targets.

1. **Craft standard placement:** a short decision card before writing
   (`melody.json` / `ins.json`), then an advisory review after writing. The
   agent writes one reason if it departs from the card. A card is a craft
   standard, not a gate and not a template.
2. **Advisory review:** an independent, read-only judge for the owner. It
   reads the finished package, writes what it sees, what the ear should listen
   for, the weak places and bar references. It does not edit notes, block
   delivery, or feed its notes back as agent targets.
3. **Repair order:** mechanical M01–M09 first (small and definite), then the
   quality core (inverted counts, clock that keeps breath, cards, judge).
4. **Behavior, not a reference:** the skill states the desired behavior from
   evidence (dataset witnesses and measurements). Do not assume a reference
   score always exists; `y` is evidence only. A pitch-sensitive card uses the
   verified reference if one is present; otherwise label the source
   transcription-level.
5. **External library:** borrow discipline only — forced decision fields,
   written reason, and keeping compliance ("did it follow the cards?") apart
   from the ear question ("is there something worth hearing?") in the judge
   page. Reject the numeric threshold (82), pop repertoire and full schema.
6. **Mind / code / ear split:** a short role line at the top of the skill and
   decision cards at the steps; no textbooks or long summaries.
7. **Judge timing:** runs automatically after the package is assembled, writes
   one page for the owner, and does not alter the package.
8. **Quality scope:** all Q01–Q10 are in the release — inverted counts
   (`call_response`, `chorus_lift`, `melisma`), a clock that keeps the breath,
   cards, judge, meter/tempo default (2/4 is normal), and removing or
   correcting the reference bands that came from a different song.
9. **Verification:** re-run the same 44-line poem on the same three models and
   compare with the §0 table.
10. **Release number:** `0.3.16`.

## Update log

- 2026-12-19 — file created after the v0.3.15 run review. Sources: three
  packages in `/content/v0315_output.zip`, `REFERENCE/ajam_f9cb7bf5.abc`,
  v0.3.15 tree. M01–M09 and Q01–Q10 recorded; 4 items listed unconfirmed.
- 2026-12-19 — discussion synthesis: added §6 D01–D06; strengthened Q03, Q04
  and Q09 with the discussion evidence; rewrote §4 and §5; recorded the
  external `music-composition-skills` review (commit `e283141`). No M/Q status
  changed; no fix applied.
- 2026-12-19 — added §7: dataset example method, SheetSage2 caveat, pattern
  card format, coarse scan (166/177 tracks), and first worked card (breath
  and answer, row 4 / track `5a30fe55...`, bars 42–45). Not yet tested in a
  skill run; no M/Q status changed.
- 2026-12-19 — saved the three v0.3.15 packages and reference in
  `research/v0315_output/`; added §8 dataset witness candidates W1–W7 for
  Q02/Q03/Q04/Q05/Q06/Q07/Q09/Q10 with row/track/bar evidence and short
  explanations. Coarse dataset scan statistics recorded; no M/Q status
  changed.
- 2026-12-19 — owner resolved the release design questions; §5 rewritten to
  leave only work items and §9 added with the ten 0.3.16 decisions (cards +
  adjudication, independent automatic judge after packaging, mechanical then
  quality, behavior not reference, library discipline only, short role line,
  full Q01–Q10 scope, three-model rerun, release 0.3.16). No M/Q status
  changed.
