> **RETRACTED — 2026-12-18.** This report compared Baghdad/Nahawand candidate
> packages (`research/compare_v0.3.13/samples/y-telda/`) with a reference that
> belongs to a different poem and style (Antara/Kurd, `kurd_982e3dca.abc`).
> The comparison is void. See `research/compare_v0.3.13/RETRACTION.md` and
> `research/PLAN_reference_error.md`. Archived 2026-12-19 in
> `research/archive/retracted_compare_v0.3.13/`; the text below is kept as
> history and must not be cited as same-song evidence.

# Diff judge: y vs y'

**Verdict:** The candidate sings one long, even stream of notes in fixed four-bar boxes, while the reference breathes in short phrases, varies its rhythm and melody, and gives the instrument its own lines. The biggest real gaps are breath, melodic/rhythmic variety, a through-written second voice, and section growth.

**What y does that we want** (direction, not notes to copy)
- `[score fact, y bars 24–35, 58–82]` Leaves room to breathe: 19.1% of beats in sung bars are rests, and the longest continuous vocal run is about 12 seconds, not minutes.
- `[score fact, whole score]` Repeats notes (30% of moves), mixes steps with leaps (15%), varies bar rhythms widely (56 distinct patterns in 89 sung bars), and holds or rests at phrase ends.
- `[score fact, interlude bars 64–76, 83–88, 120–125]` The instrument has its own through-written remarks and runs, not one stock answer: 293 instrument notes, a 33-semitone range, 159 notes in interludes.
- `[score fact, y sections]` Sections change size and job: intro 23 bars, verse 12, chorus 13, interlude 9, second chorus 25, interlude 6, verse 18, chorus 13, interlude 6.

**What y' does instead**
- `[score fact, y' bars 9–56]` Sings 48 bars without one rest inside a bar: 0% rest in sung bars, longest vocal run 192 beats / 105.69 seconds; every sung line is exactly 4 bars.
- `[score fact, whole score]` Almost never repeats a note (2% repeat ratio); 342 vocal notes for 342 syllables (no melisma); four rhythm cells cover all lines; only 2 bar-rhythm patterns in 88 sung bars (ratio 0.023).
- `[score fact, y' bars 57–60, 101–104]` The instrument repeats one answer cell at every line end and plays two bars of the same motif in each four-bar interlude; range only 8 semitones (62–70), 36 instrument notes across both interludes.
- `[score fact, y' bars 49–56 vs 93–100, 57–60 vs 101–104]` Chorus 2 is note-for-note Chorus 1; Interlude 2 copies Interlude 1; Verse 1 and Verse 2 are both 32 bars with the same rhythm cells and close pitch vocabulary.

**Top differences**
1. **Breath and phrase shape.** y bars 24–35 use inner rests and short phrases; y' bars 17–56 are an unbroken 105-second vocal line with no in-bar rest. `[score fact; likely ear: breathless delivery]`
2. **Melody and rhythm sameness.** y uses repeated notes, varied bars and phrase endings; y' walks mostly between 1–2–b3 in 3–6 pitches per line and reuses one of four rhythm cells (bayt_a in 12 of 24 lines); its chorus is the verse shifted up an octave. `[score fact; likely ear: hook does not stick]`
3. **Second voice is a loop, not a voice.** y's instrument answers in gaps and writes interlude lines; y' repeats `F2G2A4G2F2F4` in every verse line and `A4B2A2G4F4`/`G2F2E4D8` in every chorus line, often in the same bar as the singer (instrument under vocal 24% vs y's 5.6%). `[score fact; likely ear: mechanical echo]`
4. **Form does not develop.** y grows a 13-bar chorus into a 25-bar one and varies section lengths; y' keeps equal four-bar blocks and copies Chorus 2 and Interlude 2 verbatim. `[score fact; likely ear: second half feels like a repeat button]`

**Side by side**
| Lens | y (desired) | y' (candidate) | Gap and likely ear effect | Confidence |
|---|---|---|---|---|
| Words and breath | 19% rest in sung bars; longest run 12 s; no lyrics in file | 0% rest in sung bars; longest run 105.69 s; no `w:` lines in main score | No phrase breaks; singer cannot breathe between lines | score fact / likely ear |
| Melody motion and memory | repeat 30%, leap 15%, step 55%; 483 vocal notes; 22-st range | repeat 2%, leap 27%, step 71%; 342 notes = 342 syllables; 19-st range | Repeated notes and melisma are missing; line contour stays in a narrow neighbour pattern | score fact |
| Rhythm and time | 56 distinct bar patterns / 89 sung bars = 0.629; avg note 0.57 beats | 2 patterns / 88 = 0.023; 4 cells reused; avg note 1.12 beats; 28% notes ≥1 s | Mechanical grid instead of a breathing, varied line | score fact |
| Form and contrast | 9 sections, sizes 23/12/13/9/25/6/18/13/6; chorus grows | 8 sections, sizes 16/32/8/4/32/8/4/8; chorus 2 and interlude 2 copied | No second-half development or contrast | score fact |
| Second voice | 293 notes, 33-st range, 159 interlude notes; under vocal 5.6%; call-response 97% | 186 notes, 8-st range, 36 interlude notes; under vocal 24%; call-response 75% | Instrument loops two short cells instead of answering or carrying a run | score fact |
| Maqam, pitch grammar and words fit | D natural minor pitches; wide range; no lyrics to test stress | D natural minor pitches; 342/342 syllables aligned; no melisma/ornament; no stress check on y | Pitch world matches; ornament and word-weight fit cannot be compared | score fact / needs ear |

**Why the gap exists**
### 1. No breath: tight four-bar boxes plus no enforced rest
- **Likely cause:** conflicting instruction/tool pressure plus model default and no feedback.
- **Evidence:** `02_brief.json` `duration.trade.reason` says all lines were "compressed each sung line to 4 bars (scan floor is 5) … 1.12 beats per syllable"; `04_form_plan.json` sets every `line_bars` to 4. The instruction allows rests (`SKILL.md` L81–95; `references/inputs.md` L120–124; `references/vocal_craft.md` L27–34) but `author_fill.py` "inserts no breath, ending rest or note length" (`references/inputs.md` L106; `SKILL.md` L108). `08_melody.json` contains no `r:` tokens and `09_song.abc` has zero in-bar rests. `scripts/song_budget.py` L25–26 actually says "The clock is paid by tempo, never by cutting a line's bars… do not cut the words"; `02_budget.json` has `ceiling_seconds: 265`, below y's 295 s. `12_report.json` `craft` reports `phrasing` below, but `references/gates.md` L43–46 and `references/metrics.md` L183 say craft rows are reports and never block delivery.
- **Confidence:** high — confirmed by missing `r:` tokens and report row; the 265 s ceiling is the visible pressure behind the trade.

### 2. Flat melody and rhythm: style ledger empty, repeated cells allowed, no quality chooser
- **Likely cause:** lost in translation, model default, and no feedback/selection.
- **Evidence:** `16_work/style.txt` asks for "melismatic, microtonal ornaments, … tarab, … call and response" and "Maqam Nahawand"; `02_brief.json` has `"style_terms": []`, `06_intake.json` has `style: {raw: "", tags: []}`, and `12_report.json` has `"targets": []`. Melisma is allowed by a nested list (`SKILL.md` L82–83; `references/inputs.md` L90–92), but `08_melody.json` uses one pitch per syllable. `references/arrangement.md` L118 and `scripts/sketch_melody.py` L86–87 explicitly say a one-bar cell repeats across the line; the model reused `bayt_a`/`bayt_b` across most lines. `12_report.json` reports variation 0.023 below 0.28, and `references/metrics.md` L186–187 / `references/gates.md` L43–46 make variation a report, not a delivery gate.
- **Confidence:** high for the empty ledger and repeated cells; medium for how much the empty ledger caused the model's pitch choices.

### 3. Second voice cannot write a run or varied answer
- **Likely cause:** tool/pipeline constraint and conflicting instruction.
- **Evidence:** `references/arrangement.md` L128–160 and `SKILL.md` L110–113 define `ins.json` as only `motif`, `answer`, and one rule per section (`cell`, `on`, `density`). `scripts/write_ins.py` L4–5, L14–15, L200–206 require exactly those two cells; L143–179 `select_bars()` chooses only whole blocks or line edges; L231–252 rejects anything outside `cell`/`on`/`density`/`rest_bars` and limits density to 1–4. `16_work/ins.json` therefore gives Verse 1 and Verse 2 the same `answer` rule, both Choruses the same `motif` rule, and both Interludes the same `motif` rule. `16_work/arrangement.json` asks for "electric oud run | guitar answers", but the schema has no place for a through-written run.
- **Confidence:** high — the schema mechanically limits the candidate to repeated short cells.

### 4. Copied sections: model default with no instruction to change them
- **Likely cause:** model default, missing instruction, and no selection.
- **Evidence:** `16_work/arrangement.json` gives Chorus and Chorus 2 identical cues, Verse 1 and Verse 2 identical cues, and Interlude 1 and Interlude 2 identical cues; `08_melody.json` makes `chorus_2.L1/L2` identical to `chorus.L1/L2` (and chorus is `verse_1.L1/L2` raised an octave); `16_work/ins.json` repeats the same rules. `09_song.abc` bars 49–56 equal bars 93–100 and bars 57–60 equal 101–104; the validator records verbatim repeats of 8 chorus bars and 4 interlude bars. Delivery does not require a variation plan (`SKILL.md` L139–140, L167–175); the variation report is below but non-blocking (`references/gates.md` L43–46).
- **Confidence:** high for the copies; medium on whether any rule could have prevented them outside full review.

**What is not a real gap**
- `[score fact / needs transcription check]` y has no lyrics, brief, report, or style ledger, so its word setting and syllable splits cannot be judged, and some y rests or long notes may be SheetSage2 gaps rather than breaths.
- `[score fact]` y's filename says `kurd`, but its `K:Dm` score uses E natural, not E-flat; it sits in the same D natural-minor pitch world as the candidate's Nahawand. The label mismatch is not a musical target.
- `[probable transcription artifact]` y's very fast runs (e.g. bars 68–72) and its non-tonic final note (audit: `ends_on_tonic: false`) may be renderer/SheetSage2 noise; the direction is an active instrument voice and a settled ending, not those exact notes.
- `[score fact]` Candidate strengths y lacks or that are real wins: 342/342 syllables aligned, ends on tonic, fits its 249 s file inside the 265 s budget, and has a large chorus height lift (+12 semitones), though that lift is an octave copy rather than new material.

**What the score alone cannot settle**
- Voice, Arabic pronunciation, tuning/quarter-tone feel, timbre, mix, and how Yue2/LoRA renders either seed.
- Whether the renderer reads the `w:` lyrics from the validation copy, since `09_song.abc` has none while `11_song.validation.abc` has 28 `w:` lines.

**Listen for yourself**
1. y bars 24–35 vs y' bars 17–40 — Can you hear a place to breathe in either, and does y' feel like one continuous rush?
2. y bars 64–76 (interlude) vs y' bars 57–60 and 101–104 — Does the instrument say something of its own, or repeat the same short answer?
3. y bars 58–82 (long second chorus) vs y' bars 93–100 — Does the second chorus feel bigger or changed, or like the same block again?

**Confidence**
- Counts are from `scripts/validate_and_inspect.py` and `scripts/audit_score.py` on both ABC files, plus the full candidate package. y has only its ABC, which weakens words/breath comparison and leaves some y traits open to transcription noise.
