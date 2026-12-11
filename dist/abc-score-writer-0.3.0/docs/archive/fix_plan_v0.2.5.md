<!--
Provenance: copied verbatim from `fix_skill.zip` (`FIX_PLAN_v0.2.5.md`), the
brief supplied for the 0.2.5 work. This is a historical planning document; it
is not mandatory reading for the skill. Current status is in
`docs/progress_v0.2.5.md`.

SUPERSEDED: the authoritative plan for the next release is
`docs/fix_plan_v0.2.6.md`, based on `docs/fact_check_feedback_0.2.5.md`.
-->

# Fix plan: abc-score-writer v0.2.4 -> v0.2.5

For the AI agent that will implement it. This is a plan, not a patch: decide the code yourself, but meet the acceptance checks. Every claim carries a tag: **[M]** measured this session on the fixtures or the v0.2.4 source, **[R]** relayed from earlier sessions (not re-run), **[I]** inferred, **[U]** untested.

## 0. Goal and ground rules

**Owner's goal.** Lyrics plus a style brief in, a melody seed out, that makes Suno songs he rates 7.5 to 10 (like his LoRA's) instead of 5 to 6. **[R]** He is not a musician and cannot specify what he wants musically; he relies on you to make evidence-based musical defaults. Do not ask him musical questions.

**Core finding.** The skill's defaults and gates describe a *different* kind of song from the one the LoRA produces, and they push the agent further away. The same inspector that says the agent's score (`bear`) is "CRAFT OK" raises a CRAFT flag on **all four** LoRA transcriptions, telling the author to hold more long notes. **[M]**

**Rules**
1. Calibrate to the LoRA fixtures (section 2), not to the corpus alone. The corpus (670 SheetSage2 files, all styles, no lyrics) stays for structural statistics; it is not the target.
2. Four LoRA files is thin. Every new threshold is **provisional**: wide band, source named in the JSON, no fixture-specific numbers hard-coded in code. Build the tool that recomputes them from a folder of ABC files, so the owner can add more transcriptions later.
3. Keep: stdlib only, deterministic byte-identical recompiles, existing error codes, `abc2midi` guard, the 63 tests (2 skipped) passing. Baseline here: `python3 -m unittest discover -s tests` is OK once `abc2midi` is installed (8 failures without it). **[M]**
4. No schema break, so version 0.2.5. If you must break the Blueprint schema, stop and report.
5. Never claim the fix improves the owner's ratings. Offline checks show the skill no longer steers away from the LoRA's shape; only a Suno render shows the rating.

## 1. Inputs

- Skill zip `abc-score-writer-0_2_4.zip`.
- `fixtures/` (in the pack): five **cleaned** scores (section-label comments removed, Vocal lines grouped; parsed lines and features identical to the originals **[R]**) and `lyrics_only.txt` (the 28-line poem, no Style block).
  - `bear_agent_4-4_93bpm.abc` = the agent-written score (what the skill produced).
  - `goldfish_lora_2-4_74bpm.abc`, `shellfish_lora_4-4_77bpm.abc`, `vulture_lora_2-4_70bpm.abc`, `hog_lora_2-4_75bpm.abc` = SheetSage2 transcriptions of LoRA outputs.
- **Ask the owner for `wolf_lyrics_style.txt`** (lyrics plus the Style block). The pack has only the lyrics, so you cannot run intake on his real brief without it.

## 2. Evidence (all **[M]**, fixtures, skill's own parser and inspector)

| file | meter / BPM | sung s per lyric line | syllables per s (sung span) | notes held 1+ beat | rhythm variety* | inspector CRAFT |
|---|---|---|---|---|---|---|
| bear (agent) | 4/4, 93 | **11.7** | **1.22** | **61%** | **0.155** | **OK** |
| goldfish | 2/4, 74 | 7.2 | 1.97 | 3% | 0.454 | FLAG long-notes |
| shellfish | 4/4, 77 | 7.1 | 2.01 | 0% | 0.525 | FLAG |
| vulture | 2/4, 70 | 7.2 | 1.98 | 2% | 0.471 | FLAG |
| hog | 2/4, 75 | 8.0 | 1.78 | 1% | 0.325 | FLAG |

\*Distinct bar rhythms divided by sung bars, via `craft_checks.analyse_variety` on one whole-song section. Sung span = first note onset to last note end. Syllable total 399 (28 lines) **[R]**.

What the table says:
- **The gap is speed, not syllable fit.** Notes per syllable are similar (agent 1.14; LoRA about 1.16 to 1.25 **[M]**). The LoRA delivers about 2 syllables a second; the agent about 1.2. That is where the held notes, the 5:41 length and the sparse line come from.
- The skeleton builds this in: 4 bars per shatr, 4/4 hard-coded (`intake_lyrics.py` line 397), tempo = corpus p50 = 93, about 4 syllables per bar. That is 16 beats and about 10.3 s per line before the agent adds anything. Three of four LoRA files are 2/4 at 70 to 77 BPM: about 8 to 10 beats and 7 to 8 s per line.
- The skill's own variety flag already exists (`rhythm_variety_min` 0.20, `craft_checks.py` `analyse_variety`) but passes the bear: per kind it reads verse 0.23 and chorus 0.29 (my section boundaries, approximate), because it is computed per section kind with small denominators, and the threshold is uncalibrated. **[M]**
- Corpus-band flags also fire on LoRA files: `vocal_active_ratio` 0.90 and 0.84 (band tops out at 0.768), `onsets_per_beat` 1.97 and 1.75 (p90 1.65), others. **[M]** Those flags rewarded the agent's 16-bar interlude. **[R]**

## 3. Work items

The first three must land **together**: speeding the line up trips the long-note floor and the band flags, and the agent will chase them back toward the old shape.

### W0. Measurement harness (do first)
- Add a stdlib script (suggest `scripts/measure_targets.py`) that, for a folder of ABC files plus the lyrics, reports per file: meter, tempo, sung seconds per lyric line, syllables per second of sung span, notes per second (sung span), long-note share (1+ beat, ties merged), whole-song rhythm variety, longest unbroken vocal run, total minutes. Reuse `abc_common.parse_abc`. Apply key signature and in-bar accidentals.
- It also writes `assets/target_profile.json` (new): min/max/median per metric, `status: provisional`, `source: <files>`, and a `why` string in the style of `craft_thresholds.json`.
- Do **not** edit `corpus_profile.json` (its provenance is documented in `assets/PROVENANCE.md`).
- *Accept:* running it on `fixtures/` reproduces the table in section 2 within rounding.

### W1. Pace: budget lines in time, not bars; stop adding length
**Problem.** `est_bars_for` (`intake_lyrics.py`) returns 2 bars for 8 syllables or fewer, otherwise 4, whatever the meter or tempo. Meter defaults to 4/4 (line 397) and tempo to the corpus p50 (`parse_style`, and again near line 496). Every line in the owner's brief has 14 to 16 syllables, so the 2-bar option never applies. **[M]**
**Required outcome.**
- Intake derives the default tempo and meter from `target_profile.json` (LoRA-like), not from the corpus p50. A tempo in the brief (`tempo_hint`) still wins.
- The line budget is chosen so sung seconds per line land in the LoRA band for the line's syllable count. Choose the mechanism: e.g. default 2/4 with 4 bars per shatr at about 74 BPM (this reproduces the goldfish/vulture/hog shape), or 4/4 with 2 bars per shatr. Whole-bayt rules (`verse_bars_mod`, `bad_verse_bars`) must keep working. State your choice and why.
- Do not add an interlude (or any non-lyric section) by default. Remove the interlude from the "common form" nudge in `SKILL.md` ("Common form: intro-verse-chorus-interlude-..."; "149 bars median" pools 4/4 and 2/4 files, so bar counts are not comparable). Interludes become opt-in when the brief asks for one.
- The inspector prints total minutes and sung seconds per line, and adds a **PACE** advisory flag when syllables per second fall outside the provisional band. Treat PACE like the existing DURATION flag in `SKILL.md` (fix flagged lines, not a rewrite).
**Accept.**
- Intake on `lyrics_only.txt` (any Style block) gives sung seconds per line about 6.5 to 8.5 and a skeleton total well inside 200 to 290 s with no extra sections. Give the numbers.
- Inspector on the bear fixture raises PACE; on the four LoRA fixtures it does not.
- Intake on `tests/sample_prompt.txt` and the three `tests/prompts/*` still works.

### W2. Long notes: replace the floor with a band
**Problem.** `long_note_share_min` is 0.17, calibrated on one file (`excellent.txt`, 0.26) against three defective scores (0.03 to 0.08) (`craft_thresholds.json`). The corpus has 7.0% of notes at 1+ beat; the LoRA files have 0 to 3%; the agent's score has 61%. The text pushes it: "Hold key words and line endings" (`SKILL.md` rule 5), `vocal_craft.md` lines 84 to 86 and the flags table (line 149). **[M]**
**Required outcome.**
- `analyse_craft` stops flagging a *low* long-note share and flags a *high* one: a ceiling between the corpus 7% and the agent's 61% (suggest 0.10 to 0.15; derive from `target_profile.json`).
- Rewrite the advice in `SKILL.md` and `vocal_craft.md` to match the LoRA shape: mostly short notes, about 1 to 1.3 notes per syllable, short melisma on cadence words only, holds are rare. Remove "let the important words ring" and the "turn repeated `:.5` notes into `:1` or `:2`" fix.
**Accept.** Inspector on the four LoRA fixtures prints no long-note flag; on the bear it does. The floor cannot tell the "aimless scalar" defect fixtures (`tests/fixtures/07`, `11`, `16`: 0.03 to 0.09) from the LoRA files (0.00 to 0.03). Those defects are also caught by many structural flags (verse not whole bayts, line lengths outside 2/4, register flat), so dropping the floor keeps `test_craft_separates_good_from_bad_fixtures` meaningful. **[M]** Tests that pin the old floor must change deliberately, and you say which: `tests/test_roundtrip.py` line 208 (shipped example must reach 0.17) and line 220 (fixture 07 must show "held for a beat"); keep the 3-or-more-flags check on 07/11/16.

### W3. Corpus-band flags that fight the target
**Problem.** `validate_and_inspect.py` (around lines 413 to 442) flags values outside the corpus p10 to p90 band, including `vocal_active_ratio`, `onsets_per_beat`, `rest_ratio`, `ins_active_ratio`. The corpus is all styles; the LoRA files sit outside several bands. **[M]**
**Required outcome.** Make band flags informational (printed under `--verbose` only, never listed among things to fix), or widen each band to include the LoRA envelope. Whichever you choose, the compact card on the four LoRA fixtures shows no band flag. Update `SKILL.md` so band flags are never used as a reason to add or remove sections.
**Accept.** As above, plus a note in `CHANGELOG.md` saying which flags changed status.

### W4. Rhythm variety: calibrate and measure whole song
**Problem.** The flag exists but is per section kind, uncalibrated, and passed the bear (section 2). **[M]**
**Required outcome.** Compute the ratio over the whole song (repeated sections counted once, as now) in addition to per kind, and set the floor from the fixtures (LoRA 0.33 to 0.53, bear 0.155; suggest about 0.28, provisional). Keep it advisory but inside the existing "fix flagged lines" loop. Note the denominator changes with meter, so say how you handle 2/4 vs 4/4.
**Accept.** Bear flagged; four LoRA fixtures not. `test_variety.py` still passes (its varied fixture must stay unflagged).

### W5. Verbatim repeat of the chorus (lowest evidence; keep small)
**Problem.** `chorus_2 same_as chorus` copies 24 bars exactly. The bear has 22 exactly repeated 4-bar windows; LoRA files have 0 to 5. **[M]** Whether that hurts Suno is the owner's "no personality" hypothesis, **[U]**. `analyse_variety` deliberately counts a repeated chorus as one piece of music, so this is a documented design choice: do not reverse it silently.
**Required outcome.** Keep `same_as` as the cheap default, and add an information line (not a flag) when a repeated section is bar-for-bar identical, pointing to the bar-level `from`/`take` override with explicit `voc` that the compiler already supports. Add one sentence to `SKILL.md`.
**Accept.** Bear-style repeat prints the information line; compile output is unchanged for existing inputs (byte-identical).

### W6. Optional, only if the owner approves (weakest evidence)
- `meta.maqam` only picks the key and feeds the post-hoc `maqam_fit` check; four maqam labels compile to byte-identical ABC. **[R]** Say so in `SKILL.md`/`maqam.md` instead of implying the label shapes the melody.
- The chord loop (`chord_loop`, 4 chords, no C for Dm) vs LoRA files with 6 to 9 chords all containing C. **[M]** Whether chords reach Suno is **[U]**. Do not change the loop without approval.

### W7. Docs, tests, version
- **Replace the shipped example.** `assets/example_fill.json`, `example_blueprint.json`, `example_song.abc` teach the agent the old shape (34% of notes held 1+ beat, 1.58 notes/s over the sung span **[R]**), and `test_roundtrip.py` asserts the example has no CRAFT flags. Under the new bands it would be flagged, so author a replacement inside the bands (short notes, about 1 to 1.3 notes per syllable) and regenerate the files that depend on it (`example_intake.json`, `example_blueprint_skeleton.json`, `example_prompt.txt` if needed). Tests that depend on the example (`test_cost.py`, `test_representable.py`, `test_roundtrip.py`, `test_integration.py`) are updated deliberately. Whether the agent copied the example's density is **[U]**; update it regardless.
- Add `tests/test_target_fixtures.py` using the fixtures: the expected flags matrix from W1 to W4, and a check that `target_profile.json` regenerates from the fixtures. Do not weaken existing tests; update golden files (`assets/example_*`) only if intake output changed, and say so.
- Update `CHANGELOG.md` (0.2.5), `VERSION`, `SKILL.md` front matter, `README.md`, `references/corpus.md` (add a short "target profile" section; explain that LoRA, not corpus, sets pace).
- Keep `SKILL.md` short; do not add mandatory reading.

## 4. Do not touch (and why)

- **Register and octave** (`vocal_octave`, `vocal_range`). LoRA median pitch is about 5 to 7 semitones above the agent's (74 to 76 vs 69 **[R]**), but SheetSage2's octave placement may be the cause. **[U]**
- `max_phrase_seconds` 12. The LoRA fixtures pass it (longest unbroken run 7.1 to 12.0 s). **[M]**
- Drums, quarter tones, Ins content, `%%MIDI`, the corpus fingerprints and phrase bank, the 2-round patch limit.
- Any LLM judge in the loop. A blind test showed Gemini, at three thinking levels, picked the agent's score over all four LoRA files in 8 of 8 runs, including the one pair the owner has heard (the goldfish seed rated 8/10, the bear seed "off in many ways"). It rewards the same tidiness the skill does. **[R]**

## 5. Verification without Suno

1. Baseline and final: `python3 -m unittest discover -s tests` all OK.
2. Inspector flags matrix on `fixtures/`: bear raises PACE, long-note and rhythm-variety; no LoRA fixture raises any of them or any band flag in the compact card.
3. Run intake on the owner's brief, then the full loop once end to end (write a `fill.json`, compile, inspect). This checks the pipeline, not musical quality. Report seconds per line, total minutes, flags.
4. Recompile twice and diff: byte-identical.

## 6. Report back

A table (before vs after) for the owner's brief: tempo, meter, bars, sung seconds per line, total minutes, flags. List each threshold with its source files and status. List the decisions you made (W1 mechanism, W3 option), anything you could not verify, and the questions for the owner (the Style-block file; W6 approval; any more LoRA transcriptions to widen the bands).

## 7. After the fix (owner's side)

Render one Suno song from a score made with the new defaults. If it still rates 5 to 6, the next step is a controlled change test: start from the goldfish score, change one thing at a time (note length, register, chorus copy, chord loop, length), render each blind twice. That says which difference matters. Do not skip to more rules before then.
