# Diff judge: y vs DeepSeek y' (Ajam v0.3.16)

**Identity check:** verified same song: 44-line Ajam qasida, 429 syllables. DeepSeek's `16_work/input.txt` is byte-identical to the reference `.txt` (`43aa2f43...`). Reference `y` is `research/v0315_output/REFERENCE/ajam_f9cb7bf5.abc` (sha256 `70e3475c...`), a SheetSage2 transcription of the same-prompt Suno track. Same maqam; key `Dm` in `y` is likely a transcription artifact.

**Verdict:** DeepSeek chooses 2/4 and builds three interludes with an altered chorus, a strong formal shape, but the long verses sit on 10 bar rhythms, with no full-bar breath inside a sung section and the instrument under 44% of sung bars. The reference phrases shorter, repeats more notes, and keeps the second voice mostly out of the singer's way.

**What y does that we want** (direction, not notes to copy)
- Breathes in full-bar silences and lets the instrument answer: 39 full-bar rests, 32/39 answered; inner rest 52 beats; rest share in sung bars .193; longest vocal run 13 beats/10.8 s (bars 50–56). [score fact]
- Repeats and jumps as well as walks: repeat .381, step .498, leap .12; 1.66 notes/beat; 76 distinct bar rhythms over 135 sung bars. [score fact]
- Gives the second voice space and its own tune: 187 notes in 44 active bars (.253); under vocal .089; opens alone bars 1–9 and plays the 8-bar interlude 126–133. [score fact]
- Keeps lifts modest and blocks varied: chorus lift +2 st (74→76), density 1.83→1.86; intro 1–9, verse 10–25, chorus 26–102, bridge 103–109, chorus 110–125, interlude 126–133, verse 134–146, chorus 147–174. [score fact]

**What y' does instead**
- 2/4 at 100, key F, 209 bars (form/audit 210), 520 vocal and 428 instrument notes; 21 full-bar rests all structural (intro 1–4, interludes 21–24, 44–51, 152–155, tail 209), 21/21 answered; 12/12 in-bar gaps answered; inner rest 12 beats; rest share .032; longest run 71 beats/42.6 s (168–203). [score fact]
- Repeat .100, step .792, leap .108; 1.24 notes/beat; 10 distinct bar rhythms; 0 leaps ≥8 st (largest 7); range 19 st C4–G5; 16 named rhythm cells. [score fact]
- Instrument active 103/209 (.493), under vocal .436, 428 notes, 7 pitch classes, 2 distinct interlude blocks; craft 3 pass / 2 below (`phrasing`, `variation` .053; `tessitura` +5, `counterpoint` 7/7, `climax` bar 199 G5); register-flat flag. [score fact]
- Form: intro 1–12 (voice enters bar 5), verse_1 13–20, interlude_1 21–24, chorus_1 25–43, interlude_2 44–51, verse_2 52–91, verse_3 92–131, chorus_2 132–151, interlude_3 152–155, verse_4 156–199, outro 200–209; chorus lift +6 st (70→76), density 1.42→1.27; words only in `11_song.validation.abc` (53 `w:` lines). [score fact]

**Top differences**
1. Breath: y has 39 full-bar rests with a 10.8 s longest run (50–56); y' has full-bar rests only at boundaries and three interludes, 12 one-beat rests inside sung bars, and a 42.6 s run (168–203). [score fact] Likely sounds airless across verses 2–4 (52–91, 92–131, 156–199). [likely ear]
2. Rhythm: y has 76 distinct bar rhythms; y' has 10 across 188 sung bars, craft variation .053, and 2597 returning cells. [score fact] Long equal verses likely feel metronomic even as pitch moves. [likely ear]
3. Second voice: y is active .253 of bars and under vocal .089; y' is active .493 and under vocal .436 with 428 notes. [score fact] The three interludes are a strength and the instrument has real phrases, but answer echoes under 44% of sung bars may crowd the vocal. [likely ear]
4. Melodic memory: y repeats .38, steps .50, leaps .12, with 3 leaps ≥8 and a 22 st range; y' repeats .10, steps .79, leaps .11, with 0 leaps ≥8 (largest 7) and 19 st C4–G5. [score fact] Mostly stepwise lines with few repeated-note hooks; the altered chorus and interludes are the memory points. [likely ear]

**Side by side**
| Lens | y (desired) | y' (DeepSeek) | Gap and likely ear effect | Confidence |
|---|---|---|---|---|
| Words and breath | No lyrics; 39 full-bar rests; rest .193; run 10.8 s | 429/429 syllables only in validation copy; structural full-bar rests only; 12 beat inner rests; rest .032; run 42.6 s | Likely airless long verses; no full-bar breath inside songs | score fact / likely ear |
| Melody motion and memory | Repeat .38 / step .50 / leap .12; 22 st; 3 leaps ≥8 | Repeat .10 / step .79 / leap .11; 19 st; 0 leaps ≥8 | Mostly scale walk with fewer repeated-note hooks | score fact / likely ear |
| Rhythm and time | 76 distinct rhythms; 2/4; 1.66/beat | 10 distinct rhythms; 2/4; 1.24/beat; variation .053 | Likely metronomic 40-bar verses | score fact / likely ear |
| Form and contrast | 8 varied blocks, 1 interlude; lift +2 | 11 sections, 3 interludes; 40–44-bar verses; chorus similarity .54–.69; lift +6 | Strong interludes and altered chorus, but long equal verses | score fact / likely ear |
| Second voice | Active .25; under vocal .09; 187 notes | Active .49; under vocal .44; 428 notes; 3 interludes, 2 blocks | Interludes give it real phrases; still too much under voice | score fact / likely ear |
| Maqam, pitch grammar and words fit | 68% Ajam; non-tonic end | 100% Ajam; tonic F; 429/429 syllables | y' follows Ajam and closes settled; y's fit/ending are likely artifacts | score fact / hypothesis |

**Why the gap exists**
### 1. No full-bar breath in sung sections
- **Likely cause:** the clock was not tight (252 s of 300 s), so this is model default plus a card not used before writing, a tool that inserts no rests, and no ear feedback.
- **Evidence:** `SKILL.md:112-113` says `author_fill.py` "inserts no rest"; `scripts/craft_checks.py:1005-1022` asks one full-bar rest per sung section; `16_work/craft_decisions.json` answers `breath_and_answer` after compiling; DeepSeek's feedback §8 says it never wrote a rest inside a verse line except the final `r:1`; `16_work/revision.md` is absent; `references/gates.md:44-46` never blocks `phrasing` below.
- **Confidence:** high.

### 2. Ten bar rhythms across 188 sung bars
- **Likely cause:** model default + no expanded 2/4 rhythm examples at the step + visible `variation` 0.28 threshold that still does not block; cards answered post hoc.
- **Evidence:** `16_work/build_melody.py` and `08_melody.json` use 16 cells, but the validator counts 10 distinct bar rhythms; `12_report.json` prints `variation` below .053 with 2597 returning cells; DeepSeek's feedback §8 names the metronomic risk and asks for 4 concrete rhythm-cell examples; `references/metrics.md:206-212`, `references/gates.md:44-50`.
- **Confidence:** high for the cells and the missing examples; medium for how much the printed threshold pulled.

### 3. Instrument matters too much under the voice
- **Likely cause:** schema allows line-head and line-end cells in every sung section, the counterpoint row only asks for one 3-pitch phrase per section, and under-vocal is report-only with no band.
- **Evidence:** `16_work/ins.json` uses `chug`/`chop` on `line_heads`, `verse_end` on `line_ends` and `gap_answer` on `vocal_gaps` across verses 2–4; `references/arrangement.md:184-202`; `references/metrics.md:169,211`; the three interludes (21–24, 44–51, 152–155) carry 2 distinct blocks and pass counterpoint 7/7, so the instrument has real material when alone.
- **Confidence:** high.

### 4. Melody stays mostly stepwise with no Ajam model
- **Likely cause:** missing Ajam vocal example + no reference/ear + post-hoc pitch card.
- **Evidence:** DeepSeek's feedback §8 says the melody is "mostly stepwise with a few repeated notes" and there is "no model of typical Ajam phrase shapes"; `assets/phrase_bank.json` has 2 `major-like` phrases of 48 and `provenance.json` is `[]`; `16_work/craft_decisions.json` answers `pitch_motion` after compiling; `references/gates.md:47-50`.
- **Confidence:** high for missing example; medium for how much the +5 st tessitura target shaped the range.

**What is not a real gap**
- 2/4 at 100 BPM, three interludes with two distinct blocks, an altered chorus (line similarity .54–.69), the tonic close and 252 s are strengths; `y`'s 72 BPM, 68% Ajam fit and off-tonic end are not targets. [score fact / hypothesis]
- The bar count 209 in the validator vs 210 in the form/audit is the native stop-bar trim, not missing music. [score fact]
- Words only in `11_song.validation.abc` matches the workflow split; 429/429 syllables matched. [score fact]

**What the score alone cannot settle**
- Whether 2/4 at 100 BPM feels firm or hurried, and whether the altered chorus lands as a return or as new material.
- Whether the Arabic prosody lands on long notes (43/44 lines unscanned) and how the 42.6 s stretch breathes when sung.
- How 428 monophonic instrument notes render against the requested metal, oud and choir sound.

**Listen for yourself**
1. y bars 50–56 vs y' bars 168–178 — does y' feel short of breath?
2. y bars 147–174 vs y' bars 132–151 — does y' chorus return feel changed but recognizable?
3. y bars 1–9 and 126–133 vs y' bars 44–51 — does y' interlude sound like a voice of its own?

**Confidence**
- Strong on counts and bars from both scores. `y` has no lyrics or brief, so word-fit and breath-to-word alignment are weaker; some `y` traits may be transcription noise.
