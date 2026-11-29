---
name: abc-score-writer
version: "0.2.5"
description: >-
  Compose a complete SheetSage2-style two-voice ABC score from Arabic lyrics
  and a style prompt (Arabic maqam, tarab, symphonic metal, etc.). The model
  writes a compact musical Blueprint; deterministic Python tools handle
  notation math, bar sums, voice alignment, maqam spelling, and abc2midi
  validation. Use whenever the user asks to write, compose, generate, or
  design a score, melody, song, or .abc file from lyrics and a style, even if
  they do not say "ABC" or "Blueprint". Do NOT use for editing an existing
  SheetSage2 transcription or for audio rendering.
---

# ABC Score Writer

Compose a **sung bayt**, not a scale walked up and down. You write the
Blueprint; Python does the notation math and validation. Never hand-write ABC.

**Loop:** `intake -> Blueprint -> compile -> inspect -> patch Blueprint -> release`

After the first clean compile, fix every **variety flag** and
`TARGET edited`/`DURATION` flag by editing **only the flagged lines or bars**:
at most **2** rounds. Authoring fixes are exempt. If the same structural
problem survives one round, stop and report it.

## 1. Intake

```bash
python3 <skill>/scripts/intake_lyrics.py --in prompt.txt -o intake.json \
  --skeleton blueprint_skeleton.json
```

Read the printed table. Each line gets an id (`verse_1.L1`), a role (`sadr` or
`ajuz`), a bayt number, and a budget: **4 bars per shatr, 8 per bayt**. The
role comes from a trailing `...`, otherwise it alternates. Arabic with
*tashkeel* is counted from the vowel marks; unvocalized lines are `estimated`.

`blueprint_skeleton.json` already contains the sections, bars, `ch`, `syl`
ranges and `meta.targets`, including `same_as` for a repeated chorus. These are
**defaults**: fill `voc`/`ins`, and override `ch` or `syl` per bar when the words
or cadence call for it (see `blueprint_schema.md`). Do not edit `meta.targets`.

## 2. Write `fill.json`

Write one compact fill file, not a full Blueprint:

```json
{"meta":{},"motifs":{"R1":{"ins":"1:.5 b2:.5 1:2"}},
 "fill":{"verse_1":[["1:1 b2:1 1:2","rest"],["4:1 b3:1 4:2","1:4"]]}}
```

One row per skeleton bar, in section order: `[voc, ins]`, or a dict with
`voc`, `ins`, `ch`, `syl`. Do not fill a `same_as` section; it copies its source.
`meta`/`motifs` are optional. `rest` fills a bar; `r:<beats>` is a timed rest.
Write each line's rhythm and contour for **its own words**; do not loop one
template over lines or sections.

**Note grammar:** `degree:beats`. Degrees `1,b2,2,b3,3,4,b5,5,b6,6,b7,7`
(also `#4`). Trailing `+`/`-` shift octaves. Durations are quarter-note beats
(`0.25`, `0.5`, `1`, `2`); trailing `~` ties to the next note. Full schema,
`same_as`, and all error codes: `references/blueprint_schema.md`.

## 3. Compile and inspect

```bash
python3 <skill>/scripts/compile_abc.py \
  --skeleton blueprint_skeleton.json --fill fill.json -o song.abc \
  --intake intake.json --report song.report.json \
  --validation-out song.validation.abc --strict

python3 <skill>/scripts/validate_and_inspect.py song.abc \
  --report song.report.json --validation song.validation.abc
```

Compile writes `song.abc` when bar sums and voice alignment pass.
`--strict` requires `syl` on every vocal bar. The delivered ABC has no `w:`
lines. A verse that is not whole bayts fails with `bad_verse_bars`; the
compiler inserts the missing breath. Card: one line on success; `--verbose`
prints the corpus card.

- `ERRORS` are structural (`bar_sum`, `syl_mismatch`, `bad_chord`, `range`,
  `grid`, `bad_motif`, `bad_verse_bars`). Fix the Blueprint and recompile.
- `FLAGS` are musical. Corpus-band notes are verbose-only, never a reason to add or remove sections.
- `CRAFT` checks line length, breath, cadence, long-note ceiling, register, and PACE. Advisory unless `meta.targets.craft` is true and you pass `--strict`.
- `VARIETY` adds a whole-song rhythm ratio; a bar-identical repeat prints `INFO`.
- `NOVELTY` is advisory and never fails a build.
- Any `abc2midi` `Error`/`Warning`, or `DURATION unrepresentable`, is a hard failure.

## 4. Patch the Blueprint, not the ABC

Change the smallest unit: one bar, one motif, one section reference, then
recompile the whole file. Never edit `song.abc` with `sed`, Python, or piecemeal
edits. If a CRAFT flag appears, change only the affected bars; do not rewrite
the whole Blueprint. Fixes: `references/vocal_craft.md` (read it when a flag
appears).

## 5. Release

Deliver `song.abc` when:

- `abc2midi` **and** the representability guard report nothing;
- every bar sums, both voices align, and every pitch is in range;
- `syl` covers the vocal bars and no intake line is unused;
- CRAFT is advisory: mention any flag, do not chase it;
- variety flags are fixed or explicitly reported as accepted; no `TARGET edited`
  unless the owner asked;
- the chorus is above the verse and the vocal span fits one singer;
- the file has the corpus header and no `w:` lines.

## Five prosody rules

1. **Line shape:** one shatr = 4 bars, one bayt = 8; a short line (≤8 syllables) may take 2 bars.
2. **Cadence:** sadr ends on `2`, `4`, or `5`; ajuz on `5`, or `1` only at a section end. Do not end both halves on the same degree.
3. **Breath:** half a bar (`r:1` in 2/4; `r:1.5`/`r:2` in 4/4).
4. **Motif:** state a 4–6 note cell, then repeat it with `vary:end-`, `+oct`, or `shift:<n>`; avoid literal copies.
5. **Arc and rhythm:** start the verse low, lift the ajuz 4–7 semitones, save an octave for one climax. Use mostly short notes (1–1.3 per syllable); hold only a cadence word.

**Maqam:** Kurd on D uses `b2`, `b3`, `b6`, `b7`, and cadences on `1`, `4`, `5`; if MAQAM fit is below 80%, a natural `2`/`3` probably replaced `b2`/`b3` (`references/maqam.md`). The label only picks the key and feeds this check; it does not shape the melody.

## Corpus

All-style medians (not the target): 149 bars, 93 BPM, 14 st span, 1.17
onsets/beat. Common form: intro–verse–chorus–verse–chorus–outro; interlude only
if the brief asks. Pace comes from the LoRA target profile. Details:
`references/corpus.md`. Maqam spelling: `references/maqam.md`.

## Rules

- The model composes; the tools measure. Never hand-write ABC or hand-compute bars.
- No third-party Python. Only stdlib and `abc2midi`.
- No `w:` lines in the delivered file; validation may use them temporarily.
- Do not patch `song.abc`; patch the Blueprint and recompile.
- If `abc2midi` is missing, install it (`apt-get install abcmidi`,
  `brew install abcMIDI`) or set `ABC2MIDI=/path/to/abc2midi`.
