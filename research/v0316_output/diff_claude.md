# Diff judge: y vs Claude y' (Ajam v0.3.16)

**Identity check:** verified same song: 44-line Ajam qasida, 429 syllables. Claude's `00_lyrics.txt` (sha256 `a8eab53e...`, same as the v0.3.15 Claude package) matches the reference `.txt` Arabic tokens after stripping tashkeel. Reference `y` is `research/v0315_output/REFERENCE/ajam_f9cb7bf5.abc` (sha256 `70e3475c...`), a SheetSage2 transcription of the same-prompt Suno track. Same maqam; key `Dm` in `y` is likely a transcription artifact.

**Verdict:** Claude writes a valid, tonal Ajam score with a real chorus hook and real rhythm variety, but the singer never takes a full-bar breath, the instrument plays under almost every sung bar, and there is no instrumental-only break. The reference breathes, speaks on repeated notes, and lets the instrument be a separate voice.

**What y does that we want** (direction, not notes to copy)
- Breathes in full-bar silences and lets the instrument answer: 39 full-bar rests, 32/39 answered; inner rest 52 beats; rest share in sung bars .193; longest vocal run 13 beats/10.8 s (bars 50–56). [score fact]
- Repeats and jumps as well as walks: repeat .381, step .498, leap .12; 1.66 notes/beat; 76 distinct bar rhythms over 135 sung bars. [score fact]
- Gives the second voice space and its own tune: 187 notes in 44 active bars (.253); under vocal .089; opens alone bars 1–9 and plays the 8-bar interlude 126–133. [score fact]
- Keeps lifts modest and blocks varied: chorus lift +2 st (74→76), density 1.83→1.86; intro 1–9, verse 10–25, chorus 26–102, bridge 103–109, chorus 110–125, interlude 126–133, verse 134–146, chorus 147–174. [score fact]

**What y' does instead**
- 4/4 at 110, key F, 134 bars, 575 vocal and 544 instrument notes; all 134 bars carry vocal, 0 full-bar rests; 24 in-bar gaps (22 answered); inner rest 30 beats; rest share in sung bars .056; longest run 107 beats/58.4 s (bars 8–34). [score fact]
- Repeat .110, step .688, leap .202; 1.07 notes/beat; 41 distinct bar rhythms; 6 leaps ≥8 st (largest 12); range 31 st F3–C6. [score fact]
- Instrument active 104/134 bars (.776), under vocal .776, 544 notes, 7 pitch classes, 0 interludes; craft `phrasing` below, other four rows pass (`variation` .306, `tessitura` +6, `counterpoint` 5/5, `climax` bar 97 C6); register-flat flag. [score fact]
- Form: intro 1–6, verse_1 7–12, chorus 13–25, verse_2 26–54, verse_3 55–84, chorus_2 85–97, verse_4 98–126, outro 127–134; chorus lift +7 st (69→76), density 1.09→1.10; words only in `11_song.validation.abc` (38 `w:` lines). [score fact]

**Top differences**
1. Breath: y rests a whole bar 39 times and keeps its longest run to 10.8 s (50–56); y' never rests a full bar and sings 58.4 s straight (8–34). [score fact] Likely sounds airless across verses 2–4 (26–54, 55–84, 98–126). [likely ear]
2. Second voice: y is silent under 91% of sung bars and enters as its own line (1–9, 126–133); y' plays under the vocal in 78% of bars, including 180 instrument notes in verse_2 (26–54), with no instrumental-only break. [score fact] Likely sounds like a backing track rather than a second character. [likely ear]
3. Motion and memory: y repeats .38 and steps .50 with 76 bar rhythms; y' repeats .11, steps .69 and has 41 bar rhythms. [score fact] The chorus hook is a strength, but much of the verse still walks by steps. [likely ear]
4. Form and lift: y alternates short scenes, a bridge and an 8-bar interlude, lifting +2 st; y' has 29–30-bar verses, one lift of +7 st (69→76) and no instrumental-only section. [score fact] The larger lift and low verse_4 (98–126) are real contrast, but long blocks delay a change of scene. [likely ear]

**Side by side**
| Lens | y (desired) | y' (Claude) | Gap and likely ear effect | Confidence |
|---|---|---|---|---|
| Words and breath | No lyrics; 39 full-bar rests; rest .193; run 10.8 s | 429/429 syllables only in validation copy; 0 full-bar rests; rest .056; run 58.4 s (8–34) | Likely airless long stretches; no whole-bar breathing space | score fact / likely ear |
| Melody motion and memory | Repeat .38 / step .50 / leap .12; 1.66/beat | Repeat .11 / step .69 / leap .20; 1.07/beat | Verse mostly stepwise; chorus hook is the memory point | score fact / likely ear |
| Rhythm and time | 76 distinct rhythms; 2/4 | 41 distinct rhythms; 4/4 | More varied than a single cell, still more regular than y | score fact / likely ear |
| Form and contrast | 8 varied blocks, bridge and interlude; lift +2 | 8 sections, 29–30-bar verses, no interlude; lift +7 | Long blocks delay contrast; lift is large, not small | score fact / likely ear |
| Second voice | Active .25; under vocal .09; own intro/interlude | Active .78; under vocal .78; 544 notes; 0 interludes | Instrument likely reads as constant bed, not a voice | score fact / likely ear |
| Maqam, pitch grammar and words fit | 68% Ajam; non-tonic end | 100% Ajam; tonic F; 429/429 syllables | y' follows Ajam and closes settled; y's fit/ending are likely artifacts | score fact / hypothesis |

**Why the gap exists**
### 1. No full-bar breath
- **Likely cause:** conflicting ceiling (300 s forced mostly 3-bar lines) + tool that never inserts rests + card answered after the fact + no ear feedback.
- **Evidence:** `SKILL.md:112-113` says `author_fill.py` "inserts no rest"; `scripts/craft_checks.py:1005-1022` asks one full-bar rest per sung section; Claude's brief traded 44 lines into 134 sung bars (292 s) and `16_work/craft_decisions.json` records a deviation on `breath_and_answer`; `references/gates.md:44-46` never blocks it. `16_work/revision.md` leaves `phrasing` below because all 44 lines needed their bars to fit 300 s.
- **Confidence:** high for the clock and missing-rest tool; medium on whether another cut could have fit a rest.

### 2. Second voice plays as a bed
- **Likely cause:** schema allows a cell on every bar and the counterpoint row asks only for one 3-pitch run per section; no ear to hear the overlap.
- **Evidence:** `16_work/ins.json` puts `riff` on `all` in verses 1–2, `turn`/`pedal` on `all` in verses 3–4, `arp` on `all` in intro/outro, at `density` 2–3; `references/arrangement.md:184-202`; `references/metrics.md:211`; `12_report.json` passes `counterpoint` 5/5 and reports under-vocal .776. `02_brief.json` marks `symphonic metal`/`rhythm guitar`/`electric oud` as `scheduled` though only generic notes exist.
- **Confidence:** high.

### 3. Rhythm and motion stay generic
- **Likely cause:** model default + no reference or Ajam vocal example + visible report thresholds.
- **Evidence:** `16_work/make_melody.py` builds 44 lines from 41 cells by index arithmetic and the feedback says rhythm was not tied to prosody; `05_lyrics_scan.json` leaves 43/44 lines `free`; `references/metrics.md:206-212` prints `variation`/`tessitura`/`climax` thresholds; `assets/phrase_bank.json` has 2 `major-like` phrases of 48 and `provenance.json` is `[]`.
- **Confidence:** high for missing guidance and prosody link; medium for how much the hidden 0.28 target drove the cell choice.

### 4. Form has no instrumental break
- **Likely cause:** the option menu returned one 4/4 `poem` option with no instrumental bars; the model picked 4/4 without comparing 2/4; no reference or ear.
- **Evidence:** `16_work/arrangement_options.json` has 1 option (`poem`, 132 bars, 0 instrumental); Claude's feedback §2 says it never tried 2/4; `SKILL.md:55-56` calls 2/4 normal but equally valid; `scripts/arrange.py` picks no default.
- **Confidence:** high for the menu; medium that 2/4 alone would have produced an interlude.

**What is not a real gap**
- `y`'s 68% Ajam fit, `Dm` key spelling and off-tonic ending are probable SheetSage2 artifacts; `y'` fits Ajam 100% and ends on tonic. [score fact / hypothesis]
- `y'`'s +7 st chorus lift, variation pass (.306), counterpoint pass and bar-97 climax are genuine strengths; the reference's +2 lift is a direction, not a rule. [score fact]
- Words only in `11_song.validation.abc` matches the workflow split; 429/429 syllables matched, so no word was lost. [score fact]

**What the score alone cannot settle**
- Whether the Arabic long-vowel melismas (3–8 notes on line-final `-ā`) sound like tarab or a repeated trick, and how the choruses breathe when sung.
- Voice type, tuning, timbre, and whether 544 instrument notes render as a metal/oud texture or a mushy pad.

**Listen for yourself**
1. y bars 50–56 vs y' bars 26–34 — does y' sound short of breath?
2. y bars 1–9 and 126–133 vs y' bars 1–6 and 127–134 — does y' miss a moment where the instrument speaks alone?
3. y bars 110–125 vs y' bars 85–97 — does y' chorus lift land as lift, or as a jump?

**Confidence**
- Strong on counts and bars from both scores. `y` has no lyrics or brief, so word-fit and breath-to-word alignment are weaker; some `y` traits may be transcription noise.
