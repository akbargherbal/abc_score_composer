# Diff judge: y vs Nvidia Ultra y' (Antara/Kurd matching redo)

**Identity check:** verified by words/source against dataset row 107: same 28 lines / 385 syllables (`00_lyrics.txt` sha256 `f9195e58...`); `16_work/style.txt` holds the Maqam Kurd brief. The brief itself is incomplete: `02_brief.json` has `style_terms: []`, no `targets`/`spine`/`lines`, and only `meter`/`tempo` in `parameters` (no `key`, `maqam`). The score is still Dm with Kurd flat-second degrees. Reference `y` is track `982e3dca-3146-43b6-9c73-e2a810c128a6`.

**Verdict:** Nvidia writes the right words, Kurd colour, tonic close and a three-return form, but misses most of `y`'s shape: no rest anywhere inside sung bars (one 91-second run), exactly one note per syllable, five bar-rhythm patterns in 98 sung bars, and a narrow second voice playing under 61% of sung bars with an identical repeated interlude.

**What y does that we want** (direction, not notes to copy)
- Breathes inside phrases: 37 sung bars have a rest ≥0.5 beat (0.5–3.5 beats); longest continuous run is 12.0 s (bars 109–115). [score fact]
- Repeats notes and mixes motion: 30% repeats, 55% steps, 15% leaps; range C4–Bb5 (22 semitones); rhythm variety 0.63 (56/89 sung bars). [score fact]
- Gives the instrument space: 5.6% under-voice, 97% of gaps answered, three interludes with 159 notes, 8 pitch classes, 33-semitone range. [score fact]
- Moves through varied blocks: 9 sections (23/12/13/9/25/6/18/13/6 bars), three chorus-like returns and three instrumental breaks. [score fact]

**What y' does instead**
- 385 vocal notes over 385 syllables: exactly one note per syllable, 0 melisma rows; range D4–D5 (12 semitones). [score fact]
- No rest ≥0.5 beat in any sung bar; every line `end_rest` is 0.0; longest continuous run is 160 beats = 91.43 s (bars 9–48). [score fact]
- Motion 69% step / 29% leap / 2% repeat; rhythm variety 0.051 (5 distinct bar patterns in 98 sung bars); 10 named cells over 28 lines; 14 lines at 3 bars, 14 at 4. [score fact]
- Instrument: 369 notes, 61.2% under-voice, 6 pitch classes, range 62–70 (8 st); both interludes (bars 49–56 and 91–98) are the exact same 8-bar block; 54 interlude notes total. [score fact]
- Form: intro 1–14, verse 1 15–32, chorus 1 33–48, interlude 49–56, verse 2 57–74, chorus 2 75–90, interlude 91–98, chorus 3 99–122, outro 123–125; chorus median 69 vs verse 65 (+4 st); ends tonic D4; Kurd flat 2nd 7.5%, natural 2nd 0%, in maqam 100%. [score fact]
- Words only in `11_song.validation.abc`; `09_song.abc` has no `w:` lines, same split as the shared scan. [score fact]

**Top differences**
1. Breath: `y` has rests in 37 sung bars and max run 12.0 s; `y'` has zero rests in sung bars and runs 91.43 s continuously (bars 9–48). [score fact / likely ear]
2. Melisma/ornament: `y'` is strictly syllabic (385 notes / 385 syllables, no melisma) while the style asks for "melismatic … microtonal ornaments … tarab"; `y` has quick figures and varied lengths. [score fact / likely ear]
3. Rhythm and memory: `y` has 0.63 variety and 0.30 repeats; `y'` has 0.051 variety, 0.02 repeats and one octave D4–D5. [score fact / likely ear]
4. Second voice: `y` stays out of 94% of sung bars and varies three interludes; `y'` covers 61.2% of sung bars, spans 8 st, and repeats one 8-bar interlude. [score fact / likely ear]
5. Style reach: `y'`'s brief lost the style ledger and key/maqam; the delivered `check-brief` call fails. [score fact]

**Side by side**
| Lens | y (desired) | y' (Nvidia Ultra) | Gap and likely ear effect | Confidence |
|---|---|---|---|---|
| Words and breath | No lyrics; rest share 0.19; run 12.0 s | Validation `w:` only; 28/385 matched; rest 0.0; run 91.43 s | Likely run-on and unphrased; the singer gets no gap | score fact / likely ear |
| Melody motion and memory | 0.30 / 0.55 / 0.15; 22 st | 0.02 / 0.69 / 0.29; 12 st; one note/syllable | Narrow band, no melisma, few repeated hooks | score fact / likely ear |
| Rhythm and time | Variety 0.63; 2/4 breaks | Variety 0.051; 5 patterns / 98 bars | Likely sounds like a metronomic grid | score fact / likely ear |
| Form and contrast | 9 varied blocks, 3 returns, 3 breaks | 9 blocks, 3 choruses, 2 identical interludes; +4 st; tonic close | Real returns/lift, but copied interlude and uniform boxes flatten contrast | score fact / likely ear |
| Second voice | 5.6% under; 3 interludes, 159 notes; 8 pcs; 33 st | 61.2% under; 2 cells cycled; identical breaks 49–56/91–98; 6 pcs; 8 st | Narrow loop sitting under the voice | score fact / likely ear |
| Maqam, pitch grammar and words fit | E natural 19.8%, no flat 2nd; non-tonic end | Kurd 100%, flat 2nd 7.5%, natural 2nd 0%; tonic end | Follows requested mode and closes better; `y`'s natural 2nd is likely transcription spelling | score fact / hypothesis |

**Why the gap exists**
### 1. No breath at all
- **Likely cause:** conflicting instruction (shorter-line trade) + tool constraint (no inserted rests, optional line plan off) + model default.
- **Evidence:** `02_brief.json` records `shorter_line`: lines compressed "from 5-bar floor to 3-4 bars" at 105 BPM, cost 1.02 beats/syllable. `08_melody.json` has no `r:` token; `10_song.report.json` `line_map` shows `end_rest: 0.0` for all 28 lines. `SKILL.md` line 108 says `author_fill.py` "inserts no rest"; `references/vocal_craft.md` lines 26–29 says the composer writes `r:<beats>`; `references/metrics.md` line 94 says default intake does not build the line plan. `12_report.json` reports `phrasing` below, but `references/gates.md` lines 38–46 say craft rows never block delivery.
- **Confidence:** high.

### 2. The style ledger was lost before the music
- **Likely cause:** lost in translation + gate not run in this delivery path.
- **Evidence:** `16_work/style.txt` has "melismatic, microtonal ornaments, belting, tarab, … call and response, … Maqam Kurd", while `02_brief.json` has `style_terms: []`, no `targets`/`spine`/`lines`, and parameters only `meter`/`tempo`; `06_intake.json` style is `raw: "", tags: []`; `12_report.json` `targets: []`; `08_melody.json` uses one pitch per syllable and `word_table_summary` says `melisma_rows: 0`. Running 0.3.13 `paper.py check-brief --require-parameters --require-duration --require-style` on the delivered package fails with `[brief] missing parameter: key, maqam` (DeepSeek's passes). `SKILL.md`'s direct default loop has no `check-brief` call; the intended orchestrator gate is `agents/song.md` lines 62–67; `package_out.py` lines 319–327 only runs `check_lyrics.py` and checks `report.json` in delivery. `references/paper.md` lines 187–189 calls a non-empty style ledger mandatory, but delivery does not enforce it.
- **Confidence:** high that the ledger is absent and packaging let it through; medium whether the interpreter or orchestrator missed it (no run log in zip).

### 3. The melody and rhythm use one grid
- **Likely cause:** model default + no feedback/selection.
- **Evidence:** `08_melody.json` has 10 named cells over 28 lines, but `12_report.json` reports only 5 distinct bar-rhythm patterns in 98 sung bars (verse 3/36, chorus 3/56); every line's notes are single degrees in one octave. `SKILL.md` line 15 forbids "a scale walked up and down"; `references/metrics.md` lines 214–216 and `references/gates.md` lines 38–46 make variation/phrasing reports, never blocks. The trace records packaging, not a comparison or chooser.
- **Confidence:** high for measurements; medium for model-default reasoning.

### 4. Two cells and a chorus-wide instrument rule
- **Likely cause:** tool/pipeline constraint + model default.
- **Evidence:** `scripts/write_ins.py` lines 200–207 accepts only `motif` and `answer`; lines 257–260 repeat them cyclically (`ins[bi] = cell[k % len(cell)]`). `16_work/ins.json` puts `motif` on `all` in all three choruses (61.2% under-voice) and uses the same motif on `all` in both interludes, making bars 49–56 and 91–98 identical. The motif spans D4–Bb4 (8 st) while `y`'s instrument spans 33 st and 8 pitch classes.
- **Confidence:** high for the schema and identical interludes; medium for how much more the model would write with a freer schema.

**What is not a real gap**
- `y`'s natural second (E natural) and no flat second is probable SheetSage2 spelling noise; `y'` follows the requested Kurd flat second. [hypothesis]
- `y`'s 2/4 meter switches and guessed labels are probable transcription artifacts, not targets. [hypothesis]
- `y'`'s tonic close and +4 st chorus lift are strengths; `y` ends non-tonic. Its three labeled choruses are a form choice, not a word error.

**What the score alone cannot settle**
- Pronunciation, tuning, timbre and how the renderer reads the validation `w:` copy.
- Whether the shared scan's syllable splits sound right when sung.
- Whether `y'`'s one-octave line sounds calm or flat, and whether the repeated interlude is heard as deliberate.

**Listen for yourself**
1. `y` bars 109–115 vs `y'` bars 9–48 — can you hear where `y'` should breathe?
2. `y` bars 24–35 vs `y'` bars 15–32 — does `y'` sound like a straight chant with one note per syllable?
3. `y` bars 49–57 vs `y'` bars 49–56 — does `y'`'s interlude sound too narrow and repeated, and its chorus bed too busy?

**Confidence**
- Strong counts and bars from both scores. `y` has no lyrics/brief, so word-fit is missing; `y'`'s brief is incomplete and run reasoning is not in the zip.
