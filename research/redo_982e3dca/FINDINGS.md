# Findings: matching v0.3.13 redo on Antara/Kurd (track 982e3dca)

**Date:** 2026-12-18
**Question:** When v0.3.13 is given the words and style of the song that the
reference `y` actually belongs to, what does it write, and what still prevents
it from sounding like `y`?
**Scope:** read-only research. No skill, gate, threshold or release change.
Old Baghdad-vs-Kurd reports stay retracted and are not used here.

## Identity and inputs

- Reference `y`: `research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`,
  sha256 `fd2f7fc2...`, track `982e3dca-3146-43b6-9c73-e2a810c128a6`, Antara
  poem, 28 lines, 5 sections, maqam Kurd, 294.408 s, dataset line 107.
- Shared input: `research/redo_982e3dca/input.txt`, sha256 `4e9643d8...`,
  28 lyric lines matching `tests/fixtures/antara_lyrics.txt` and dataset line
  107; one-line Antara/Kurd style brief from `/content/kurd_982e3dca.txt`.
- Packages: `samples/deepseek/out.zip` (run `v0313_ds_l_02`, model shown
  DeepSeek V4.1 Flash 1214 Free · low) and `samples/nvidia_ultra/out.zip`
  (Nvidia Ultra; owner correction: not Super). Both strict-validate with
  `ok: true`, `errors: []`, and fresh `validate_and_inspect.py --strict` exit 0.
- Both keep all 28 lines / 385 syllables unchanged (`00_lyrics.txt` sha256
  `f9195e58...`). Both put `w:` lyrics only in `11_song.validation.abc`;
  `09_song.abc` has none, as does `y`. `y` has no lyrics at all, so word-fit
  cannot be compared to `y`.

## Facts side by side

| Fact | y (desired) | DeepSeek | Nvidia Ultra |
|---|---|---|---|
| Bars / tempo / length | 125 bars, 100 BPM, ~295 s | 129 bars, 108 BPM, ~289 s | 125 bars, 105 BPM, ~288 s |
| Lyric lines / syllables | none in file | 28 / 385 | 28 / 385 |
| Vocal notes | 483 | 532 (1.38/syllable, 142 melisma rows) | 385 (1.00/syllable, 0 melisma rows) |
| Vocal range | C4–Bb5 (22 st) | Eb3–Eb5 (24 st) | D4–D5 (12 st) |
| Step / leap / repeat | 0.55 / 0.15 / 0.30 | 0.83 / 0.14 / 0.02 | 0.69 / 0.29 / 0.02 |
| Rests in sung bars | 0.191 share; 37 bars with rest ≥0.5 beat | 0.091; 28 bars, all line-end only (1–1.5 beats) | 0.0; no rest in any sung bar |
| Longest vocal run | 12.0 s (bars 109–115) | 8.33 s (bars 75–78) | 91.43 s (bars 9–48) |
| Rhythm variety | 0.629 (56/89 bars) | 0.182 (20/110) | 0.051 (5/98) |
| Chorus lift (median) | section medians move 65–76 | +5 st (65/67→72) | +4 st (65→69) |
| Instrument under voice | 5.6% | 29.1% | 61.2% |
| Instrument notes / range / pitch classes | 293 / 33 st / 8 | 324 / 24 st / 7 | 369 / 8 st / 6 |
| Interludes | 3 blocks, 159 notes, varied | 2 blocks, same motif, 96 notes | 2 blocks, exact 8-bar repeat, 54 notes |
| Maqam spelling | Dm with E natural 19.8%, no flat 2nd | Kurd b2 12.2%, natural 2nd 0% | Kurd b2 7.5%, natural 2nd 0% |
| Ending | non-tonic | tonic D | tonic D |
| Form blocks | 23/12/13/9/25/6/18/13/6 | 10/32/8/32/4/24/16/3 | 14/18/16/8/18/16/8/24/3 |

`y`'s section names are SheetSage2 guesses; its 2/4 switches and natural-second
spelling are probable transcription noise, not targets. Both candidates follow
the requested Kurd flat second and close on tonic; those are real strengths.

## What the matching redo says

1. **The wrong-song excuse is gone; the structural gaps remain.** Both agents
   write the right 28-line Antara poem. Both share the same main weak spots
   against `y`: little breath inside phrases, few repeated-note hooks, a small
   set of rhythm cells, and a two-cell looping second voice. DeepSeek is closer
   on ornament and motion density; Nvidia is closer on having three chorus
   returns but loses melisma and breath completely.
2. **DeepSeek follows the style ledger; Nvidia's run loses it.** DeepSeek's
   `brief.json` has 22 style rows and 4 targets (`melisma 1.38` met, chorus
   lift +5 st, call-response 1.0, instrument under 0.29) and passes the 0.3.13
   `paper.py check-brief --require-parameters --require-duration
   --require-style`. Nvidia's delivered brief has `style_terms: []`, no
   `targets`, no `spine`, no `lines`, and omits `key`/`maqam`; the same
   check-brief fails with `[brief] missing parameter: key, maqam`. Its
   `16_work/style.txt` still contains the full style line, so the style was
   lost between the paste and the brief. Because `@abc-score-writer`'s direct
   default loop does not run `check-brief`, and `package_out.py` delivery only
   checks words plus `report.json` (lines 315–327), the incomplete brief still
   packaged.
3. **Line boxes and missing rests.** Both recorded `shorter_line` trades
   (scan floors: 24 lines at 5 bars, 4 at 4; DeepSeek writes 26 lines at 4 bars
   and 2 at 3, cost 1.14 beats/syllable; Nvidia writes 14 lines at 3 and 14 at
   4, cost 1.02). `author_fill.py` inserts no rest; the line-plan card is off
   by default (`references/metrics.md` line 94). DeepSeek wrote line-end rests
   only; Nvidia wrote none. Craft `phrasing` and `variation` are reports and
   never block delivery (`references/gates.md` lines 38–46).
4. **Second voice is limited by schema and model choice.** `write_ins.py`
   accepts only `motif` and `answer` and repeats them cyclically. Both use the
   same motif in both interludes; Nvidia puts the motif over every chorus bar,
   producing 61.2% instrument-under-voice and identical 8-bar interludes.
   `y` gives the instrument 5.6% under-voice space and three varied breaks.
5. **No step chooses a better candidate.** Both packages are one-pass outputs
   with advisory craft rows (`phrasing` and `variation` below in both). No
   reference comparison, shortlist or ear feeds back into the score. DeepSeek's
   own target (`melisma` target 1.35; `melisma` 1.38 met) may also have steered
   ornament: it has 127 quarter-beat notes vs 29 in `y`, so its decoration is
   denser than the reference's quick-note share; that needs the owner's ear,
   not a new target.

## What still prevents a score like y (evidence-based causes)

- **Breath:** shorter-line trade packs 28 lines into 3–4 bars; no tool inserts
  rests; optional breath advice is off; phrasing is only a report. High
  confidence.
- **Melodic memory and rhythm:** model writes one pass of degrees and a few
  named cells; the skill says "not a scale walked up and down" and suggests a
  returning cell, but no chooser or reference feedback reaches the composer.
  Both candidates show step dominance / few repeats / low rhythm variety. High
  for missing feedback, medium for model-default reasoning.
- **Second voice:** `ins/1` caps ideas at two cells and expands them cyclically;
  both models reuse the motif in both interludes; Nvidia also spreads it under
  the whole chorus. High for schema, medium for model choice.
- **Style reach / memory:** Nvidia's ledger disappears before the brief and no
  delivery gate rescues it; DeepSeek's ledger survives and its score meets all
  four declared targets. High that the loss happened; medium on whether the
  interpreter or orchestrator step missed it.
- **Words:** both scores keep all 28 lines / 385 syllables; `y` has no lyrics
  and neither runtime score carries the words (only the validation copy does).
  Word-setting quality and pronunciation remain needs-ear/needs-render.

## What remains unknown / next owner decision

- No audio render was judged here; breath, pronunciation, timbre, mix and how
  the renderer uses `w:` lines need the owner's ear.
- `y`'s natural second (E natural vs Kurd's flat second) and mixed 2/4 bars are
  likely SheetSage2 artifacts; the owner's ear on the source track settles
  whether the audio is truly Kurd or natural minor.
- The old comparison reports (`CEILING_v0.3.13.md`, `diff_deepseek.md`,
  `diff_nvidia.md`) are retracted history archived under
  `research/archive/retracted_compare_v0.3.13/`. Live research pointers now
  use this file and the two matching reports (`diff_deepseek.md`,
  `diff_nvidia.md`).
- Owner decision awaited: whether to continue the report agenda / 0.3.14
  discussion from these matching findings, and which lens (breath, memory,
  second voice, style plumbing, or selection) to take first. No change was
  implemented in this redo.
