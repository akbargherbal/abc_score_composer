# Diff judge: y vs DeepSeek y' (Antara/Kurd matching redo)

**Identity check:** verified against dataset row 107: same 28 lines / 385 syllables (`00_lyrics.txt` sha256 `f9195e58...`); brief sets Dm, Kurd, 4/4, 108 BPM. Reference `y` is track `982e3dca-3146-43b6-9c73-e2a810c128a6`.

**Verdict:** DeepSeek writes the right song and follows the style ledger: Kurd flat second, melisma, chorus lift +5 st, tonic close. The largest real gaps to `y` are breath only at line ends, mostly stepwise motion with almost no repeated notes, reused rhythm cells, and a two-cell second voice playing under 29% of sung bars.

**What y does that we want** (direction, not notes to copy)
- Breathes inside phrases: 37 sung bars have a rest ≥0.5 beat (0.5–3.5 beats); longest continuous run is 12.0 s (bars 109–115). [score fact]
- Repeats notes and mixes motion: 30% repeats, 55% steps, 15% leaps; range C4–Bb5 (22 semitones); rhythm variety 0.63 (56/89 sung bars). [score fact]
- Gives the instrument space: 5.6% under-voice, 97% of gaps answered, three interludes with 159 notes, 8 pitch classes, 33-semitone range. [score fact]
- Moves through varied blocks: 9 sections (23/12/13/9/25/6/18/13/6 bars), three chorus-like returns and three instrumental breaks. [score fact]

**What y' does instead**
- 532 vocal notes over 385 syllables (1.38/syllable, 142 melisma rows), range Eb3–Eb5 (24 st), chorus median 72 vs verses 65–67 (+5 st), ends tonic D; Kurd 100% (flat 2nd 12.2%, natural 2nd 0%). [score fact]
- Rests only at line ends: one 1–1.5 beat rest in each of 28 lines (bars 14, 18, … 126), none inside a line; sung-bar rest share 0.091; longest run 8.33 s (bars 75–78). [score fact]
- Motion 83% step / 14% leap / 2% repeat; rhythm variety 0.182 (20/110); 8 named cells over 28 lines; craft `phrasing`, `variation`, `climax` report below. [score fact]
- Instrument: 324 notes, 51 active bars, 29.1% under-voice, 7 pitch classes, range 50–74 (24 st); two cells (`motif`, `answer`); interludes (bars 43–50 and 83–86) repeat the same motif. [score fact]
- Form: intro 1–10, verse 1 11–42, interlude 43–50, verse 2 51–82, interlude 83–86, verse 3 87–110, chorus 111–126, outro 127–129; all sung lines are 4 bars. [score fact]
- Words only in `11_song.validation.abc`; `09_song.abc` has no `w:` lines, same split as the shared scan. [score fact]

**Top differences**
1. Breath: `y` rests inside phrases (37 sung bars, max run 12.0 s); `y'` rests only at line ends (max run 8.33 s, bars 75–78). [score fact / likely ear]
2. Memory and rhythm: `y` has 0.30 repeats and 0.63 rhythm variety; `y'` has 0.02 repeats, 0.83 steps and 0.182 variety with 8 cells for 28 lines. [score fact / likely ear]
3. Second voice: `y` stays out of 94% of sung bars with three varied interludes; `y'` plays under 29% and loops the motif in bars 43–50 and 83–86. [score fact / likely ear]
4. Form: `y` alternates changed blocks and breaks; `y'` has two 32-bar verses before one late 16-bar chorus (bars 111–126). [score fact / likely ear]
5. Ornament: `y'` has 127 quarter-beat notes vs 29 in `y`, and 107 notes of 1.5 beats vs 3; busier melisma than the reference. [score fact / needs ear]

**Side by side**
| Lens | y (desired) | y' (DeepSeek) | Gap and likely ear effect | Confidence |
|---|---|---|---|---|
| Words and breath | No lyrics; rest share 0.19; run 12.0 s | Validation `w:` only; 28/385 matched; rest 0.091; line-end only; run 8.33 s | `y'` likely sounds like one breath per line, no breath inside | score fact / likely ear |
| Melody motion and memory | 0.30 / 0.55 / 0.15; 22 st | 0.02 / 0.83 / 0.14; 24 st | Mostly a scale walk with few hooks to hum | score fact / likely ear |
| Rhythm and time | Variety 0.63; 2/4 breaks | Variety 0.182; 8 cells; 4/4 only | `y'` likely sounds boxier and more metronomic | score fact / likely ear |
| Form and contrast | 9 varied blocks, 3 returns/breaks | 8 blocks; two 32-bar verses; one late chorus; +5 st | Real final lift, but long equal verses delay contrast | score fact / likely ear |
| Second voice | 5.6% under voice; 3 interludes, 159 notes; 8 pcs; 33 st | 29.1% under; 2 cells looped; same motif both breaks; 7 pcs; 24 st | Instrument likely feels looped and busier under the voice | score fact / likely ear |
| Maqam, pitch grammar and words fit | E natural 19.8%, no flat 2nd; non-tonic end | Kurd 100%, flat 2nd 12.2%, natural 2nd 0%; tonic end | `y'` follows the requested Kurd colour and closes settled; `y`'s natural 2nd is likely transcription spelling | score fact / hypothesis |

**Why the gap exists**
### 1. Breath stays at line ends
- **Likely cause:** conflicting instruction (shorter-line trade) + tool constraint (no inserted rests, optional line plan off) + no feedback.
- **Evidence:** `02_brief.json` records `shorter_line` ("4-bar lines keep the melisma room…"; 26 lines at 4 bars, 2 at 3; cost 1.14 beats/syllable); `06_intake.json` has no `line_plan`; `SKILL.md` line 108 says `author_fill.py` "inserts no rest"; `references/vocal_craft.md` lines 26–29 says rests are the composer's job; `references/metrics.md` line 94 says the default intake does not build the line plan. `12_report.json` reports craft `phrasing` below, but `references/gates.md` lines 38–46 say craft rows never block delivery. `08_melody.json` has no rest inside any cell.
- **Confidence:** high.

### 2. Melodic memory and rhythm stay generic
- **Likely cause:** model default + no feedback/selection.
- **Evidence:** `SKILL.md` line 15 says "Compose one sung bayt at a time, not a scale walked up and down"; `references/vocal_craft.md` lines 39–42 suggests a returning cell. Yet `08_melody.json` alternates 8 cells across 28 lines and pitch lists move by steps with almost no repeated degree. `12_report.json` reports variation 0.182 below 0.28 as advice only (`references/metrics.md` lines 191–202, 214–216; `references/gates.md` lines 43–46). No step compares to a reference or chooses among candidates (`SKILL.md` default loop; package `15_trace.jsonl` is packaging only).
- **Confidence:** high for missing feedback; medium for model-default reasoning.

### 3. The second voice is two looping cells
- **Likely cause:** tool/pipeline constraint + model default.
- **Evidence:** `scripts/write_ins.py` lines 200–207 accepts only `motif` and `answer`; lines 257–260 expand them cyclically (`ins[bi] = cell[k % len(cell)]`); `references/arrangement.md` lines 146–155 documents only those two cells. `16_work/ins.json` uses the same motif in both interludes and adds `motif` on `line_heads` in the chorus, giving 29.1% under-vocal coverage. `references/vocal_craft.md` lines 115–118 says the second voice is "not a continuous accompaniment under every syllable", but nothing checks it.
- **Confidence:** high for the schema limit; medium for how much more would vary.

### 4. The form has no chooser
- **Likely cause:** no feedback/selection.
- **Evidence:** `16_work/arrangement_options.json` offers 10 fits and picks no default; `16_work/arrangement.json` chooses 130 bars with two 32-bar verses and one 16-bar chorus. `SKILL.md` lines 162–165 says style targets and craft rows are reports; the default loop packages one pass. `y`'s blocks are a direction, not a template.
- **Confidence:** medium — the model chose a valid form with a real lift.

**What is not a real gap**
- `y`'s E natural (natural 2nd) 19.8% and lack of flat 2nd despite Kurd is probable SheetSage2 spelling noise; `y'` follows the requested Kurd colour. [score fact / hypothesis]
- `y`'s 2/4 switches and guessed section names/bar counts are probable transcription artifacts, not targets. [hypothesis]
- `y'`'s tonic close and +5 st lift are strengths; `y` ends non-tonic.

**What the score alone cannot settle**
- Pronunciation, timbre, tuning and how the renderer uses the validation `w:` copy instead of the main score.
- Whether the shared scan's syllable splits sound natural when sung.
- Whether `y'`'s faster quarter-beat melisma sounds like tarab or flicker.

**Listen for yourself**
1. `y` bars 109–115 vs `y'` bars 75–78 — does `y'` sound short of breath?
2. `y` bars 36–48 vs `y'` bars 111–126 — does `y'`'s chorus lift land, and does `y`'s repeated-note shape catch your ear more?
3. `y` bars 49–57 vs `y'` bars 43–50 — does `y'`'s interlude sound like a loop?

**Confidence**
- Strong on counts and bars from both scores. `y` has no lyrics/brief, so word-fit and breath-to-word alignment are weaker; some `y` traits may be transcription noise.
