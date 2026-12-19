> **RETRACTED — 2026-12-18.** This report compared Baghdad/Nahawand candidate
> packages (`research/compare_v0.3.13/samples/y-telda/`) with a reference that
> belongs to a different poem and style (Antara/Kurd, `kurd_982e3dca.abc`).
> The comparison is void. See `research/compare_v0.3.13/RETRACTION.md` and
> `research/PLAN_reference_error.md`. Archived 2026-12-19 in
> `research/archive/retracted_compare_v0.3.13/`; the text below is kept as
> history and must not be cited as same-song evidence.

# Diff judge: y vs y'

**Verdict:** The biggest real gap is how the voice moves and breathes: `y` repeats notes in short phrases and leaves half-bar gaps, while `y'` mostly walks by steps through full four-bar lines and sings one stretch of bars 88–103 for 36.35 seconds without a breath. Behind that, `y'`'s second voice is a two-cell loop repeated everywhere, while `y`'s instrument has its own varied answers and scale runs.

**What y does that we want** (direction, not notes to copy)
- Repeats notes at phrase starts and inside phrases, e.g. the verse openings in `y` lines 36–44 (`A3AA2...`, `G3GG...`) and the chorus in lines 49–57 (`f4e2e2d2d4e2... d2d2d4...`). Measured repeat share 0.30, longest same-pitch run 9 notes. [score fact]
- Leaves real gaps between phrases: 1–2.5 beats of rest inside sung bars (e.g. bars 26, 29, 32, 35, 38, 41, 44 each hold 2–2.5 beats of rest); rest share in sung bars 0.19 vs 0.047 in `y'`; longest continuous vocal run 12 s (20 beats, bars 109–115) vs 36.35 s in `y'`. [score fact]
- Gives the second voice its own material: instrument stays out from under the singer (under-vocal share 5.6%) and answers in gaps (call-response share 0.97); the three interludes have 70/54/35 notes over 9/6/7 bars, with 14-note scale runs (`y` lines 68, 72), other varied figures (lines 114, 118, 205, 209), and 8 pitch classes in the intro. [score fact]
- Varies block sizes: 9 sections of 23/12/13/9/25/6/18/13/6 bars (inspector section table), with three chorus returns and three instrumental breaks. [score fact]

**What y' does instead**
- Mostly moves to the next note: 80% of moves are nearby steps, only 6% repeat a pitch (451 steps, 35 repeats of 566 moves; `y` is 0.55 step / 0.30 repeat). `08_melody.json` reuses the same openings and cadences, e.g. `verse_1.L3`, `L5`, `L7` all open `5- 1 2 b3` and end on the same `[b3 4 b3 2]` turn. [score fact]
- Sings bars 88–103 (verse_2.L7 through chorus_2.L2) without any rest of half a beat or more: 63 beats = 36.35 s (`12_report.json` note line 3258). Only 18 bars have a rest of a beat or more vs 30 in `y`; most rests are a single beat at a line end, and three cells (`v12b`, `v16b`, `ch14`) have no rest in their last bar. [score fact]
- Loops two instrument cells: `16_work/ins.json` has a 4-bar `motif` and a 2-bar `answer`; every section selects one of them. Interlude 1 (bars 55–62) and interlude 2 (bars 105–112) are the same 4-bar motif played twice; instrument plays under 29% of sung bars vs 6% in `y`, uses 7 pitch classes, and has no scale run. [score fact]
- Fits every one of the 24 lines into exactly 4 bars (`10_song.report.json` line_map; `04_form_plan.json` lines 73–98): two 33-bar verses, two 9-bar choruses, two 8-bar interludes, 12-bar intro and outro. [score fact]
- Good counterweight: `y'` lifts the chorus 5–6 semitones (verse median 64, chorus 70), drops to a low outro (median 55), ends on the tonic, and follows the source's outro request; `y` sits flat at median 74 in verse and chorus and does not end on the tonic. [score fact]
- Words sit only in `11_song.validation.abc` (`w:` lines, e.g. line 14), not in `09_song.abc`; the scan splits `بغداد` as `بَغْ / دَ / ادَ` (`05_lyrics_scan.json` lines 647–649; validation line 14). [score fact]

**Top differences**
1. Melodic memory: `y` builds phrases from repeated notes and returning cells (bars 24–35, 36–48) [score fact]; `y'` mostly steps between neighbours and reuses near-identical line openings/cadences (`08_melody.json`), so there is less to hum back. [likely ear]
2. Breath: `y` writes 2–2.5-beat pauses between phrases and never runs more than 12 s without one; `y'` runs 36.35 s straight in bars 88–103 and mostly leaves only a one-beat end gap. [likely ear]
3. Second voice: `y`'s instrument answers and takes two-octave runs with its own tune; `y'`'s instrument repeats two short cells and crowds 29% of sung bars. [likely ear]
4. Uniform boxes: `y`'s blocks vary from 6 to 25 bars and keep returning to chorus/interlude; `y'` casts every line into a four-bar box (1.12 beats per syllable by the recorded trade) and repeats 33-bar verse and 9-bar chorus shapes. [likely ear]

**Side by side**
| Lens | y (desired) | y' (candidate) | Gap and likely ear effect | Confidence |
|---|---|---|---|---|
| Words and breath | No `w:` lines at all; long inner rests (rest-in-sung-bars 0.19); longest run 12 s (bars 109–115) | Words only in validation ABC; split `بَغْ دَ ادَ`; rest-in-sung-bars 0.047; 36.35 s run (bars 88–103) | Words cannot be compared; `y'` likely sounds breathless/rushed in long stretches | score fact / needs ear |
| Melody motion and memory | Repeat 0.30, step 0.55, leap 0.15; range C4–Bb5; repeated-note hooks (`y` lines 36–44, 49–57) | Repeat 0.06, step 0.80, leap 0.14; range E3–D5; same step turn reused across lines | `y'` reads as a scale walk with few hooks and a lower centre; `y` has more repeated-note shape | score fact / likely ear |
| Rhythm and time | Mostly 1/2- and 1-beat notes with 1–2.5-beat rests; rhythm variety 0.63 | More 1.5-beat notes and 140 quarter-beat (0.14 s) notes vs 29 in `y`; rhythm variety 0.44 | `y'` has fast flickering melisma notes and fewer pauses; `y` breathes between phrases | score fact / likely ear |
| Form and contrast | 9 varied blocks (23/12/13/9/25/6/18/13/6), 3 choruses, 3 interludes, ends instrumental | 8 fixed blocks (12/33/9/8/33/9/8/12), all lines 4 bars, 2 choruses, 2 interludes, low tonic outro | `y'` has stronger chorus lift and close; `y` avoids long equal blocks | score fact |
| Second voice | 40 active bars/293 notes; under-vocal 5.6%; call-response 0.97; 8 pitch classes; varied interludes with scale runs | 55 active bars/412 notes; under-vocal 29.2%; call-response 1.0; 7 pitch classes; every interlude is the same 4-bar motif twice | `y'`'s instrument likely sounds looped and busier under the voice; `y`'s answers have their own tune | score fact / likely ear |
| Maqam, pitch grammar and words fit | Named `kurd` but uses E natural, no Eb; built on Nahawand plus 2 C# colour notes | Strictly Nahawand 7 degrees (brief `maqam: nahawand`); ends on tonic | Not a real maqam gap; `y` has a small C# colour `y'` lacks | score fact / hypothesis |

**Why the gap exists**
### 1. Melodic memory: guidance exists, but the score's own motion numbers never reach the composer
- **Likely cause:** model default + no feedback/selection.
- **Evidence:** `SKILL.md` line 15 says "Compose one sung bayt at a time, not a scale walked up and down", and `references/vocal_craft.md` lines 39–42 suggests a returning cell with a varied ending and a higher ajuz. But `scripts/sketch_melody.py` lines 81–94 prints only degrees and "your ear decides" and chooses no contour. The exact measures that show the gap (`step_ratio`, `repeat_ratio`, `leap_ratio`) are listed as "Verbose/JSON only; no order" in `references/metrics.md` lines 150–152; the default card shows only hard gate, duration and range (`metrics.md` lines 8–10), and the composer is told "Never read ... p50s, target bands or the reviewer view" (`agents/composer.md` lines 48–49). Craft rows "never change `ok` or `--strict` and never block a package" (`metrics.md` lines 214–216; `references/gates.md` lines 38–55). The workflow runs one composer pass for errors, not a comparison or chooser (`agents/song.md` lines 76–99; `composer.md` lines 93–100).
- **Confidence:** high for the missing feedback loop; medium for calling the model's choice the default, since the trace does not record its reasoning.

### 2. Breath: the shorter-line trade packs syllables into 4 bars and no breath cue is active
- **Likely cause:** conflicting instruction (line budget) + tool/pipeline constraint (no rests inserted, line plan off) + weak feedback.
- **Evidence:** `02_brief.json` lines 16–51 records `shorter_line`, `accepted_by: "assumption"`: "setting every hemistich in four 4/4 bars (96 sung bars, 1.12 beats per syllable)" keeps 124 bars under 300 s at 104 BPM; all 24 `line_bars` are 4, while the scan gives `est_bars: 5` (`05_lyrics_scan.json` lines 655–658) and `16_work/arrangement_options.json` lists `line_floors` of 5 for every line. `SKILL.md` lines 107–108 says `author_fill.py` "inserts no rest"; `references/vocal_craft.md` lines 26–29 says explicit `r:<beats>` rests are the model's job; the `LINE PLAN` card with inner-breath advice is optional and "The default intake does not build or print it" (`metrics.md` lines 86–94; `06_intake.json` has no `line_plan`). The phrasing check passes if a sung section has any full-bar rest (`scripts/craft_checks.py` lines 1013–1020); `y'` passes on the lead/tail bars 13, 54, 63, 104 (`12_report.json` lines 2481–2490), and `rest_ratio_sung` is "Information only; no band and no target" (`metrics.md` line 154). `08_melody.json` lines 3–19 shows the model's cells ending mostly in `r:1` and dense inside.
- **Confidence:** high. The 4-bar trade does not forbid rests, but it cuts the room per line and no default cue or report warning pushes back.

### 3. Second voice: `ins/1` only holds two fixed cells and repeats them by rule
- **Likely cause:** tool/pipeline constraint + model default.
- **Evidence:** `scripts/write_ins.py` lines 4–8 says the model writes "a short motif, a short answer" and the script "only expands those small cells"; `validate_spec` accepts only `motif` and `answer` (`write_ins.py` lines 200–207, 239–242) and maps selected bars cyclically with `ins[bi] = cell[k % len(cell)]` (lines 258–260); `on: all` picks from each four-bar block (lines 149–157). There is no field for a separate interlude phrase, a new answer per section, or a scale run. The model's `16_work/ins.json` lines 3–40 uses 4+2 bars in seven Nahawand degrees, and rules `{"cell":"motif","on":"all","density":4}` in both interludes (lines 26, 35) produce identical bars 55–62 and 105–112 (`09_song.abc` lines 76–80, 135–139). `audit_score.py`'s FEEL rows (7 pitch classes, 31-semitone range, 128 interlude notes, 29% under vocal) all pass and are advice only (`audit_score.py` lines 12–15; `SKILL.md` lines 132–134).
- **Confidence:** high for the schema limit; medium for whether the model would have written more varied cells if the schema allowed them.

### 4. Uniform form and word handling: the model picked a flat arrangement and the compiler/scanner fixes the text box
- **Likely cause:** model default (arrangement choice) + tool/pipeline constraint (syllable box and splitter).
- **Evidence:** `16_work/arrangement_options.json` offers 10 presets/knobs and says "Computed fit table only; no choice is made here"; the model then wrote a custom `arrangement.json` (`preset: "epic_arc"`) with all `line_bars` 4 (`16_work/arrangement.json` lines 14–101), which becomes the fixed 33-bar verses and 9-bar choruses in `04_form_plan.json`. Separately, the scan enforces one pitch per scanned syllable and `author_fill.py` rejects a line carrying more than one box or literal syllables (`author_fill.py` lines 16–19, 123–132; `compile_abc.py` lines 879–887); the splitter cuts Arabic words at diacritic chunks (`intake_lyrics.py` lines 102–169), producing `بَغْ / دَ / ادَ` in `05_lyrics_scan.json` lines 647–649. The main `song.abc` deliberately omits `w:` rows: `compile_abc.py` lines 1188–1192 says the validation ABC "keeps its `w:` rows" and "is not the runtime score", so `09_song.abc` carries none.
- **Confidence:** medium-high. The section map and line boxes are the model's pick; the scan split and validation-only lyrics are tool behaviour.

**What is not a real gap**
- `y` has no lyrics (`w:` lines) at all, so its text fit and prosody cannot be compared; this is the normal SheetSage2 input limit, not a target for the composer. [score fact]
- The filename says `kurd`, but `y`'s pitches are natural-minor (E natural present, no Eb); both scores sit in Nahawand and match the brief. `y`'s two C# notes are an ornament/colour, not a missing mode. [score fact / hypothesis]
- `y`'s exact bar counts, 3-chorus/3-interlude layout, and odd holds (4-beat hold at bar 81, 3.5-beat at bar 47) come from the transcription; the inspector also logs mismatched measure counts between voices in `y` (`native.diagnostics`), so note-for-note copying or bar counts are not the point. [score fact]
- `y'`'s fast quarter-beat melisma groups (140 notes vs 29 in `y`) are partly model default and partly the declared `melisma: 1.4` target (`02_brief.json` line 209; `12_report.json` lines 2635–2641 reports 1.655 met), even though `SKILL.md` line 159 says "never add notes to raise a melisma number". [score fact / hypothesis]

**What the score alone cannot settle**
- Voice, pronunciation (especially whether the split `بَغْ دَ ادَ` is heard as an extra syllable), tuning, timbre, mix, and how Yue2/LoRA renders repeated notes versus stepwise lines.
- Whether `y`'s high register, C# touch and 16th-note instrument runs are pleasant ornaments or SheetSage2 noise in the actual render.
- Whether `y'`'s looped instrument sounds like a deliberate bed or mechanical when heard.

**Listen for yourself**
1. `y` bars 24–35 vs `y'` bars 14–45 — Does `y` sound like short spoken phrases with repeated notes and pauses while `y'` sounds like one continuous line?
2. `y` bars 107–119 vs `y'` bars 88–103 — Does `y'` run out of breath before the phrase ends while `y` takes a clear break?
3. `y` bars 49–57 vs `y'` bars 55–62 — Does `y'`'s instrument sound like a repeated loop while `y`'s sounds like a separate answering voice?

**Confidence**
- `y` is only an ABC; it has no lyrics, brief or report, and its own voice alignment has native-format warnings, so the words, prosody and maqam-intent readings are weaker than for `y'`. The `y'` package is complete, and both sides were measured with the same counting tools. Tool-constraint causes are high confidence; model-intent causes are hypotheses supported by the files, not by a trace.
