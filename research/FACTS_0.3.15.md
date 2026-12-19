# v0.3.15 facts report

**Started:** 2026-12-19. **Baseline:** skill `0.3.15` (`git archive v0.3.15`).
**Status:** living register. Update it after every measurement; do not start a
new file for the same release.

This is the durable facts file for the v0.3.15 assessment. It records mechanical
defects and quality defects found in the three v0.3.15 model runs, with the
measurement and the file/line that proves each one. It is **not a plan** and
proposes no gate, target or release change. The research branch rules and the
charter in `docs/ai_tools_principles.md` still apply.

Linked from `research/CONTEXT.md` (§13 and the §10 table). Companion file:
`research/FEEDBACK_0.3.15.md` (the three `llm_feedback.md` intersection and
what was verified or rejected).

## How to update this file

- Keep the IDs. Add a new row or bullet when a fact is measured; do not reuse
  an ID for a different defect.
- Each entry needs: evidence (`file:line` or package field), which model hit it,
  and status (`confirmed`, `unconfirmed`, `fixed in <version>`).
- A fix is not done until re-measured on a fresh run; then change the status
  and add a line to the Update log.
- Keep taste out of the facts. Numbers are observations; the reference is a
  direction, never a template. Do not quote the retracted
  `research/archive/retracted_compare_v0.3.13/` reports.
- Session notes stay in `research/sessions/`; this file is the canonical facts.

## 0. What was measured

Inputs:

- v0.3.15 tree extracted with `git archive v0.3.15` into `/tmp/v0315skill`.
- Three v0.3.15 packages from `/content/v0315_output.zip`:
  `ds_l_v0315` (DeepSeek 4.1 flash), `claude_v0315` (Claude Sonnet),
  `nultra_v0315` (Nemotron Ultra 550B).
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
  (`craft_checks.py:1019`). After the 300 s ceiling, 429 syllables and the
  3-bar line trade, no bar is free; all three packages have `phrasing` below
  and `revision.md` in DeepSeek/Claude names the ceiling as the reason. The
  reference has 39 full-bar rests. Status: confirmed. This is a design
  conflict, not model failure.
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
  reason in `revision.md` and stopped. Status: confirmed.
- **Q10 — Default meter/tempo pulls away from the reference without a
  constraint.** Meter is supported (`arrange.py` parses any N/D) and 2/4 at 72
  fits 5:00 (reference 292 s), yet the intake default is `4/4`, the budget
  example is 4/4, and the menu prints 4/4; all three chose 4/4 at 108–110.
  No reference or style cue suggests the slow 2/4 pulse. Status: confirmed as
  default, not a hard tool limit.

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

## 4. What this means in one paragraph

The mechanical layer works and can be repaired (M01–M09 are small, specific
fixes). The quality gap is structural: the skill's numbers either ignore the
reference's traits (repeat speech, breath/answer, rhythm change), reward their
opposite (`call_response`, `chorus_lift`, `melisma`, repeatable cells), or are
disabled by the clock (`phrasing`). The bands themselves were taken from a
different reference (`kurd_982e3dca`). And because every craft/target row is
"observation only", the agent that leaves them below is following the skill.
No single gate or template is needed; the missing piece is the craft standard
and a feedback loop that can hear it.

## 5. Open threads for next sessions

- Decide the first correction: inverted metrics (`call_response`,
  `chorus_lift`, `melisma`) or the time budget that bans full-bar breath.
- Decide how the reference's behavior is given to the agent without becoming a
  template: a decision asked in the loop, short examples next to the step, a
  craft standard, or an ear/judge pass.
- Re-check M09 clocks and the unconfirmed `set-param` key issue.
- After any fix, re-run the same poem on at least two models and compare
  against the same table in §0.

## Update log

- 2026-12-19 — file created after the v0.3.15 run review. Sources: three
  packages in `/content/v0315_output.zip`, `REFERENCE/ajam_f9cb7bf5.abc`,
  v0.3.15 tree. M01–M09 and Q01–Q10 recorded; 4 items listed unconfirmed.
