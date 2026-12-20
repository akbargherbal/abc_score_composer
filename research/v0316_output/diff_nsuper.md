# Diff judge: y vs Nemotron y' (Ajam v0.3.16)

**Identity check:** verified same song: 44-line Ajam qasida, 429 syllables. Nemotron's `16_work/input.txt` is byte-identical to the reference `.txt` (`43aa2f43...`). Reference `y` is `research/v0315_output/REFERENCE/ajam_f9cb7bf5.abc` (sha256 `70e3475c...`), a SheetSage2 transcription of the same-prompt Suno track. Same maqam; key `Dm` in `y` is likely a transcription artifact.

**Verdict:** Nemotron comes close on breath length and keeps the instrument mostly out of the singer's way, with 2/4 meter and seven interludes. But seven copies of one 4-bar block and a 7-rhythm vocal stamp make long verses sound like one pattern; the melody is mostly stepwise with no repeated-note hooks, and the instrument is narrow and repetitive.

**What y does that we want** (direction, not notes to copy)
- Breathes in full-bar silences and lets the instrument answer: 39 full-bar rests, 32/39 answered; inner rest 52 beats; rest share in sung bars .193; longest vocal run 13 beats/10.8 s (bars 50–56). [score fact]
- Repeats and jumps as well as walks: repeat .381, step .498, leap .12; 1.66 notes/beat; 76 distinct bar rhythms over 135 sung bars. [score fact]
- Gives the second voice space and its own tune: 187 notes in 44 active bars (.253); under vocal .089; opens alone bars 1–9 and plays the 8-bar interlude 126–133. [score fact]
- Keeps lifts modest and blocks varied: chorus lift +2 st (74→76), density 1.83→1.86; intro 1–9, verse 10–25, chorus 26–102, bridge 103–109, chorus 110–125, interlude 126–133, verse 134–146, chorus 147–174. [score fact]

**What y' does instead**
- 2/4 at 96, key F, 204 bars (audit 205), 429 vocal and 200 instrument notes (one note per syllable, no melisma); 28 full-bar rests all in seven 4-bar interludes (28/28 answered); 42 in-bar gaps (41 answered); inner rest 42 beats; rest share .119; longest run 15 beats/9.38 s (45–52). [score fact]
- Repeat .164, step .741, leap .096; 1.05 notes/beat; 7 distinct bar rhythms across 176 sung bars; 13 leaps ≥8 st (largest 17), some at section joins (e.g. bar 13); range 23 st F3–E5. [score fact]
- Instrument active 71/204 (.348), under vocal .244, 200 notes, 4 pitch classes, range 65–74; 7 interludes but 1 distinct block; craft 1 pass / 4 below (`phrasing`, `variation` .04, `counterpoint` 5/7, `climax` bar 134 +2); `tessitura` pass +2 (first to last −14). [score fact]
- Form: intro 1–8, interlude_1 9–12, verse_1 13–20, interlude_2 21–24, chorus 25–40, interlude_3 41–44, verse_2 45–84, interlude_4 85–88, verse_3 89–128, interlude_5 129–132, chorus_2 133–148, interlude_6 149–152, verse_4 153–192, interlude_7 193–196, outro 197–204; chorus lift +1 st (69→70), density 1.22→1.22; chorus.L4 vs chorus_2.L4 similarity 1.0; words only in `11_song.validation.abc` (51 `w:` lines). [score fact]

**Top differences**
1. Rhythm: y has 76 distinct bar rhythms over 135 sung bars; y' has 7 across 176 sung bars (8 named cells), craft variation .04 and 3618 returning cells. [score fact] Verses 2–4 (45–84, 89–128, 153–192) likely feel like one stamped pattern. [likely ear]
2. Form loop and return: y alternates varied blocks, one 8-bar interlude and a +2 lift; y' repeats the same 4-bar interlude 7 times (1 distinct block), repeats chorus line 4 verbatim (similarity 1.0), and lifts only +1 st with unchanged density. [score fact] Breaks give air (longest run 9.38 s, near y's 10.8 s), but the same block seven times likely sounds like a loop, not a scene change. [likely ear]
3. Motion and memory: y repeats .38 / steps .50 / leaps .12 with 3 leaps ≥8; y' repeats .164 / steps .741 / leaps .096, with 13 leaps ≥8 (largest 17, some at section joins such as bar 13) and 429 syllabic notes with no melisma. [score fact] Likely stepwise with sudden wide jumps rather than repeated-note hooks. [likely ear]
4. Second voice: y is active .253 of bars, under vocal .089, with 187 notes, 8 pitch classes and a 27 st range (62–89); y' is active .348, under vocal .244, with 200 notes, 4 pitch classes, a 10 st range (65–74), 3 cells, the same motif in all interludes and counterpoint 5/7. [score fact] Sparse, but narrow and looped; likely a small tag rather than a second tune. [likely ear]

**Side by side**
| Lens | y (desired) | y' (Nemotron) | Gap and likely ear effect | Confidence |
|---|---|---|---|---|
| Words and breath | No lyrics; 39 full-bar rests; rest .193; run 10.8 s | 429/429 syllables only in validation copy; 28 full-bar rests (interludes only); 42 beat inner rests; rest .119; run 9.38 s | Breath length is close, but whole-bar breaths happen only in repeated interludes | score fact / likely ear |
| Melody motion and memory | Repeat .38 / step .50 / leap .12; 22 st; 3 leaps ≥8 | Repeat .16 / step .74 / leap .10; 23 st; 13 leaps ≥8, largest 17; one note/syllable | Mostly stepwise with occasional wide jumps; few repeated-note hooks | score fact / likely ear |
| Rhythm and time | 76 distinct rhythms; 2/4; 1.66/beat | 7 distinct rhythms; 2/4; 1.05/beat; variation .04 | Likely a fixed litany; risky over 40-bar verses | score fact / likely ear |
| Form and contrast | 8 varied blocks, 1 interlude; lift +2 | 15 sections, 7 identical 4-bar interludes; 40-bar verses; verbatim chorus line; lift +1 | Repeated breaks and verbatim return may sound looped | score fact / likely ear |
| Second voice | Active .25; under vocal .09; 187 notes; 8 pcs; 27 st | Active .35; under vocal .24; 200 notes; 4 pcs; 10 st; 1 motif; counterpoint 5/7 | Sparse and respectful, but narrow and looped | score fact / likely ear |
| Maqam, pitch grammar and words fit | 68% Ajam; non-tonic end | 100% Ajam; tonic F; 429/429 syllables | y' fits Ajam and closes settled; style ledger claims kept melisma/metal/oud without them | score fact / hypothesis |

**Why the gap exists**
### 1. Seven bar rhythms across 176 sung bars
- **Likely cause:** model default ("litany" choice) + no expanded 2/4 rhythm examples at the step + visible `variation` 0.28 threshold that does not block; cards answered after writing.
- **Evidence:** `08_melody.json` has 8 cells matched to syllable counts; Nemotron's feedback §8 calls the cells "repetitive by design" and says it could not judge whether they work; `16_work/craft_decisions.json` records a variation deviation; `12_report.json` prints `variation` below .04 with 3618 returning cells; `references/metrics.md:209`, `references/gates.md:44-46`.
- **Confidence:** high.

### 2. The same 4-bar interlude seven times and a verbatim chorus line
- **Likely cause:** `poem_interludes` form with a single 4-bar interlude block repeated, one motif cell used in every interlude, a changed-return card answered after the music, and no ear or reference to hear the loop.
- **Evidence:** `16_work/arrangement.json` uses `poem_interludes` with 7 interlude sections of 4 bars; `16_work/ins.json` puts `motif` on `instrumental` in all seven; `12_report.json` repeated_line_pairs gives `chorus.L4` vs `chorus_2.L4` similarity 1.0; `16_work/revision.md` says the score is stable and leaves craft belows; `references/gates.md:47-50`.
- **Confidence:** high for the repetition; medium for how much the form menu suggested it.

### 3. Mostly stepwise melody with no Ajam model
- **Likely cause:** missing Ajam vocal example + unlinked prosody + no reference/ear; the `melismatic` style row is kept while the score is one note per syllable.
- **Evidence:** Nemotron's feedback §8 says every pitch was invented and asks for a vocal phrase bank; `02_brief.json` marks `melismatic` kept (target `melisma`) while `08_melody.json` gives 429 vocal notes for 429 syllables; `05_lyrics_scan.json` scans 1 line and leaves 43 free; `assets/phrase_bank.json` has 2 `major-like` of 48 and `provenance.json` is `[]`; `scripts/paper.py:635-640,891-915` enforces ledger rows without checking musical truth.
- **Confidence:** high.

### 4. A narrow, repeated second voice
- **Likely cause:** only 3 cells (motif, answer, gap); the schema allows reusing one cell in every section, counterpoint needs only one 3-pitch phrase per section, and there is no ear to hear the narrowness.
- **Evidence:** `16_work/ins.json` defines 3 cells and repeats `motif` in all seven interludes and `answer`/`gap` in sung sections; `12_report.json` shows instrument pitch classes 4 (audit), `counterpoint` below 5/7; `references/arrangement.md:184-202`, `references/metrics.md:211`; `references/gates.md:44-46`.
- **Confidence:** high.

**What is not a real gap**
- `y`'s 68% Ajam fit, `Dm` spelling and off-tonic ending are probable SheetSage2 artifacts; `y'` fits Ajam 100% and ends on tonic. [score fact / hypothesis]
- 2/4 at 96, 429 syllabic notes, 255–256 s under the ceiling, 28 full-bar rests and a 9.38 s longest run are genuine choices/strengths; the interludes do give real air even when repetitive. [score fact]
- The bar count 204 in the validator vs 205 in the audit is the native stop-bar trim, not missing music; no `w:` in the main score matches the workflow split. [score fact]

**What the score alone cannot settle**
- Whether 2/4 at 96 BPM sounds hypnotic or monotonous, and whether a syllabic setting serves the "melismatic/tarab" style words when sung.
- Whether the 13 leaps ≥8 st sound expressive or awkward, especially at section joins such as bar 13.
- How the 3-cell monophonic instrument renders against the requested symphonic-metal and choir sound.

**Listen for yourself**
1. y bars 1–9 and 126–133 vs y' bars 9–12 and 85–88 — do y' interludes sound like a loop by the third or fourth?
2. y bars 110–125 vs y' bars 133–148 — does y' chorus lift feel like a chorus or only a label?
3. y bars 10–25 vs y' bars 45–84 — do y' verses feel hypnotic or stuck?

**Confidence**
- Strong on counts and bars from both scores. `y` has no lyrics or brief, so word-fit and breath-to-word alignment are weaker; some `y` traits may be transcription noise. The packaged `craft_decisions.json` is invalid JSON (trailing comma), though its content is readable.
