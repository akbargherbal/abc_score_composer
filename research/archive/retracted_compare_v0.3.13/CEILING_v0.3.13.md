> **RETRACTED — 2026-12-18.** This summary rests on comparing Baghdad/Nahawand
> candidate packages with a reference from another poem and style
> (Antara/Kurd, `kurd_982e3dca.abc`). Its comparison claims and causes are void.
> See `research/compare_v0.3.13/RETRACTION.md` and
> `research/PLAN_reference_error.md`. Archived 2026-12-19 in
> `research/archive/retracted_compare_v0.3.13/`; kept as history, do not cite
> as same-song evidence.

# The qualitative ceiling of abc-score-writer 0.3.13

A reference note for the `research` branch. It compares the desired score `y`
with two scores written by AI agents under v0.3.13, and explains what in the
current skill produces that ceiling.

Inputs:

- `y` — `kurd_982e3dca.abc` at
  `research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`. A SheetSage2
  transcription of a good Suno render made from the same words, prompt and
  style. It shows the melodic direction and scoring style we want, not a
  note-for-note template.
- `y'` DeepSeek — `research/compare_v0.3.13/samples/y-telda/ds_out.zip`
  (DeepSeek Flash 4.1 low thinking).
- `y'` Nvidia — `research/compare_v0.3.13/samples/y-telda/nsuper_out.zip`
  (Nvidia Super VL).
- Full per-candidate reports: `research/archive/retracted_compare_v0.3.13/diff_deepseek.md` and
  `research/archive/retracted_compare_v0.3.13/diff_nvidia.md`.

Caveat on `y`: it has only the ABC file, no lyrics, brief, or report. It can
contain SheetSage2 mistakes. Exact notes, bar counts and odd holds are not the
target; the traits they show are.

---

## 1. What `y` does that we want

- **It breathes inside phrases.** In sung bars, about 19% of beats are rests.
  Short 1–2.5 beat gaps split phrases; the longest continuous vocal run is
  about 12 seconds. (Score fact.)
- **It repeats notes.** Repeat share is about 0.30; repeated-note openings and
  cells give the ear something to hold. Step share is 0.55, leap share 0.15.
  (Score fact.)
- **It varies rhythm.** It mixes note lengths, bar shapes and phrase endings
  instead of one rhythm skeleton. (Score fact.)
- **Its second voice has its own material.** The instrument stays mostly out
  from under the voice (under-vocal share about 5.6%) and answers in gaps
  (call-response about 0.97). Interludes are written lines with runs and
  different lengths, not one stock loop. (Score fact.)
- **Its form develops.** Nine sections of different sizes (23, 12, 13, 9, 25,
  6, 18, 13, 6 bars), three chorus returns, three instrumental breaks. The
  later chorus is longer and fuller. (Score fact.)

## 2. What `y'` does instead

- **Almost no breathing in the sung line.**
  - DeepSeek: rest share in sung bars about 0.047; one unbroken run of
    36.35 seconds (bars 88–103); most rests are a single beat at a line end.
  - Nvidia: zero rests inside sung bars; one continuous vocal run of 105.69
    seconds (bars 9–56); every sung line is exactly four bars.
- **Mostly a scale walk with little repetition.**
  - DeepSeek: 80% steps, 6% repeats; many lines share the same opening and
    cadence shape.
  - Nvidia: 71% steps, 2% repeats, 342 vocal notes for 342 syllables (no
    melisma); four rhythm cells cover 24 lines; two bar-rhythm patterns cover
    88 sung bars.
- **A looped second voice.**
  - Both use `ins/1` with one `motif` and one `answer`, then repeat them by
    the section rules.
  - DeepSeek repeats a fixed two-bar answer and plays the same four-bar motif
    in both interludes; instrument under the voice about 29% of sung bars.
  - Nvidia repeats one short answer at every line end, writes only 36
    instrument notes across both interludes, and copies Interlude 1 into
    Interlude 2.
- **Uniform boxes and weak development.**
  - Both put all 24 lines into exactly four bars.
  - Nvidia copies Chorus 1 into Chorus 2 and Interlude 1 into Interlude 2;
    DeepSeek keeps equal-length 33-bar verses and 9-bar choruses and repeats
    the same instrument answer.
- **Words and style are thin.**
  - Both put `w:` lyric lines only in the validation copy, not the main
    `song.abc`; the scan splits Baghdad (`بغداد`) into three pieces in both
    packages.
  - DeepSeek carries a full 21-row style ledger and four active targets in
    `brief.json`, yet still has almost no breath and few repeats.
  - Nvidia's `brief.json` has `style_terms: []` and no `spine` or `targets`
    despite a style prompt asking for melisma, tarab, ornaments and call and
    response. Its style request did not reach the music at all.

## 3. What is not a real gap

- **The label `kurd` in `y`'s filename.** `y` uses E natural, not E-flat; it
  sits in the same D natural-minor/Nahawand pitch world as the candidates. Its
  two C# notes are a small colour, not a missing mode.
- **Exact notes, exact bar counts, and odd holds in `y`.** SheetSage2 can
  misread time, octave or endings. Its non-tonic final note and fast instrument
  runs may be transcription noise. The direction is an instrument that speaks
  and an ending that settles, not a literal copy.
- **`y` has no lyrics.** Its word fit and syllable splits cannot be compared;
  this is a SheetSage2 input limit, not a target for the composer.
- **Candidate strengths `y` lacks.** DeepSeek lifts the chorus clearly and
  ends low on the tonic; Nvidia aligns 342 syllables and ends on the tonic.
  The gap is not "everything is bad".

## 4. What caused the gap

These causes act together. Some are instructions that were never given, some
are instructions and schemas that actively produce the candidate shape, and
some are model defaults that the skill does not catch.

### 4.1 What the deterministic tools make hard or inevitable

These are not model choices alone. The current toolchain narrows the space a
score can occupy.

- **The four-bar box, once the trade is chosen.** `arrange.py` computes fit
  options and chooses no default; `arrange.py apply` records a
  `shorter_line` trade when `line_bars` goes below the scan floor. Both models
  wrote `shorter_line` (all 24 lines at four bars, 1.12 beats per syllable) to
  fit a 265–300 second ceiling. Once that choice enters `form_plan.json` and
  `blueprint_skeleton.json`, every line has a fixed four-bar box. The box
  does not forbid rests or varied rhythms, but it leaves very little room for
  a 15–16 syllable line to breathe. The guard is a reason string, not a
  refusal.
- **The tool inserts no breath.** `SKILL.md` and `references/inputs.md` say
  `author_fill.py` "inserts no breath, ending rest or note length"; the model
  must write `r:<beats>` itself. The old line-plan card that could suggest
  inner breaths is optional and has "no hidden default"; the default intake
  does not build it. The skill checks the bar sum; a missing breath is not an
  error. The formal phrasing check passes with one full-bar rest anywhere in
  a sung section, which both candidates satisfy even while singing 36 or 105
  seconds without a pause.
- **`ins/1` holds only two cells.** The second-voice schema
  (`scripts/write_ins.py`, `references/arrangement.md`) accepts exactly
  `motif` and `answer` plus one rule per section (`cell`, `on`, `density`,
  optional `rest_bars`). The script expands the chosen cell cyclically with
  `cell[k % len(cell)]`. There is no field for a separate interlude phrase, a
  new answer per section, or a through-written run. With two cells and cyclic
  expansion, repeated answers and copied interludes are close to inevitable
  unless the model uses different rules on purpose — and both models used the
  same rule for both interludes.
- **The one-bar cell repeats across a line.** `sketch_melody.py` prints that a
  one-bar rhythm cell repeats when it fits every bar. That is a convenience,
  but both candidates followed it into shared rhythm skeletons; Nvidia ended
  with two bar-rhythm patterns in the whole song.
- **Main `song.abc` has no words by design.** `compile_abc.py` puts `w:` rows
  in `song.validation.abc` and calls it "not the runtime score"; the main
  score carries none. This is a pipeline decision, not a model slip.
- **The Arabic splitter breaks long vowels.** The scanner splits by its
  diacritic/token routine, so `بغداد` becomes `بَغْ / دَ / ادَ` in
  `lyrics_scan.json` and the validation line. That feeds the model one extra
  syllable for a word with a long vowel, and the melody and melisma follow the
  scanner's count.
- **Quality reports never block.** `variation`, `phrasing`, `hook` and the
  audit FEEL rows are reports ("never block delivery"). Both packages show
  below-target values (`variation` 0.023 for Nvidia) and still ship. The
  composer is told not to read target bands or p50s; the default card shows
  only hard gate, duration and range. The motion numbers that expose the gap
  (`step_ratio`, `repeat_ratio`, `leap_ratio`) are verbose/JSON-only.

### 4.2 What the skill asks for, and what it leaves open

The skill is explicit about validity, counts and small choices; it is mostly
silent about the specific musical behaviours in `y`.

- **Asked for:** correct bar sums, syllable resolution, meter, maqam spelling,
  a chosen form and tempo from the computed table, pitches and named rhythm
  cells, explicit rests if wanted, a motif/answer map for the second voice,
  `w:` words in the validation copy, valid ABC and packaging.
- **Not asked for, or only mentioned as advice:** a rest inside every phrase
  or every few bars; a target range for steps/leaps/repeats; note repetition
  as a hook; varied rhythm cells across lines; a different answer in each
  section; a through-written interlude; a non-copied second chorus; a style
  ledger that reaches the sound.
- **Exists only as prose:** `SKILL.md` says "Compose one sung bayt at a time,
  not a scale walked up and down", and `references/vocal_craft.md` describes
  returning cells, varied endings and a higher answer half. But the melody
  options card prints degrees and counts and then says "your ear decides"; it
  chooses no contour. Nothing in the default loop turns that prose into a
  concrete requirement or check.
- **The style ledger is words, not enforcement.** DeepSeek's interpreter kept
  and adapted 21 style rows, including "melismatic" and "tarab"; the melody
  still had almost one note per syllable and no inner rest. Nvidia's brief has
  an empty ledger and missing `spine`/`targets`; the package alone cannot show
  whether `check-brief --require-style` was bypassed, but the delivery still
  shipped. A filled ledger records intent; it does not shape a phrase.
- **One prompt, no selection.** The composer writes one score, fixes hard
  errors, and packages it. There is no shortlist, no comparison to the desired
  direction, no ear, and no chooser. `E6` selection was declared out of scope.
  So the skill cannot learn from `y` across runs: `y` is not an input the
  composer ever sees.

### 4.3 What is left to the model (and where it defaults)

Two different models produced the same structural song shape. That is the
signature of defaults, not of two coincidences.

- **Safe melodic motion:** move by a nearby step, avoid repeats and leaps,
  stay inside a narrow safe band. Even where melisma and rests were allowed,
  neither model chose them at scale.
- **Template reuse:** reuse one rhythm cell, repeat one answer, reuse the same
  interlude rule. The schema makes this cheap, and the model does not resist.
- **Local fixes instead of phrase design:** both write line by line inside the
  four-bar box; the box thinks for them at the bar level, and no step asks
  what the line sounds like as a whole.
- **Difference between the two models:** DeepSeek kept the style ledger and
  produced a chorus lift and low tonic close; Nvidia lost the ledger, copied
  chorus and interlude, and left zero rests. So the model matters at the
  margin, but it does not break the ceiling.

### 4.4 No feedback or chooser

The current skill can say "valid" or "not valid", and can print advisory
reports. It cannot say "this line breathes" or "this answer is the same again"
in a way that changes the delivery. The composer runs once; reports below
target do not cause a second pass; no candidate is chosen; no reference is
compared. This is why the same weak shape survives in both runs despite two
different models and despite the project already knowing the diagnostic
numbers.

---

## 5. The ceiling of the current skill

**What it can reliably give us:**

- a valid, complete two-voice score with correct bar sums, meter, maqam
  spelling, lyric syllable accounting and packaging;
- an explicit chosen form, tempo and line budget from the fit table;
- large-scale contrast when the model chooses it: a higher chorus, a low
  outro, a tonic ending, an intro/outro shape;
- a faithful record of assumptions, trades and style decisions (text).

**What it cannot reliably give us (the ceiling):**

- a melody that breathes inside phrases, with real rests and phrase lengths
  shorter than the line box;
- a melody with memorable repeated-note shapes, controlled leaps and a
  developed motif rather than a scale walk;
- rhythm variety across lines (both fell into one or two cells/patterns);
- a second voice with more than two ideas: varied answers, a through-written
  interlude, an instrument that does not loop or crowd the voice;
- a second chorus or later section that develops rather than copies;
- words that sit on the melisma correctly when Arabic long vowels are split
  by the scanner;
- a style request that reliably reaches the sound (one model kept the ledger,
  one lost it; neither got its breath/melisma behaviour);
- any guarantee that a score is musically worth rendering without a human or
  judge ear.

**The single sentence:** v0.3.13 reliably builds a correct, cheap, form-aware
two-voice skeleton and lets the model choose pitches and cells inside it; it
does not yet build a breathing, memorable vocal line or a through-written
second voice, because the four-bar trade, the no-rest-insertion rule, the
two-cell `ins/1` schema, the advisory-only quality reports, and the lack of a
comparison/chooser together set the ceiling.

## 6. Limits of this reference

- Two candidate packages from two models; one reference `y` with no package and
  no lyrics. Numbers for `y` are from its ABC transcription, not from audio.
- Causal claims marked "likely cause" in the diff reports are hypotheses from
  the files; model intent is not directly observable.
- No audio render was judged. Pronunciation, tuning, timbre, mix and how
  Yue2/LoRA treats each seed remain ear questions.
- This note records the ceiling. It is not a plan and does not change the
  skill or its gates.
