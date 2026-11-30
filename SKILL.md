---
name: abc-score-writer
version: "0.2.7"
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

**Loop:** `intake -> Blueprint -> compile -> inspect -> patch Blueprint -> release`.
After the first clean compile, fix every variety and `TARGET edited`/`DURATION`
flag by editing **only the flagged lines or bars**. A round is one patch, one
recompile, one inspect: after **two** rounds stop and report the remaining style
flags instead of hunting for a passing variant. Chasing a number with random
variants fits the metric, not the music. Hard gates still must be clean.

## 1. Intake

```bash
python3 <skill>/scripts/intake_lyrics.py --in prompt.txt -o intake.json \
  --skeleton blueprint_skeleton.json
```

Read the printed table: each line gets an id (`verse_1.L1`), role (`sadr`/
`ajuz`), bayt number and bar budget. Roles come from a trailing `...`, else
alternate. Tashkeel is counted; unvocalized lines are `estimated`.

The skeleton has sections, bars, `ch`, `syl` and `meta.targets` as **defaults**.
`ch` is the target profile's chord vocabulary at a two-bar harmonic rhythm — a
starting progression, not a fixed loop.

**Lyric duration cap.** Intake counts Arabic letters (`Lo`, U+0600–U+06FF;
tashkeel/digits excluded) and caps the skeleton at `0.371 × N` seconds at the
score's meter/tempo (four-bar rounding) — arabmaqamrock's natural sung pace.
This is a **maximum, not an exact length**: a shorter form is left untouched,
an overlong one is trimmed in instrumental bars or short intro/outro lines.
The four-bar shatr and eight-bar bayt stay intact. The printed `p95`
(`111.1 + 0.3126 × N` s) is a looser bound. A form plan wins (cap reported, not
enforced); `--no-fit-duration` keeps the header-derived form.

**Form plan.** Lyric headers are the default. For a bridge, a longer intro, a
metric break or a recomposed final chorus, pass `--form-plan plan.json`
(`form_plan/1`; full example in `tests/fixtures/form/goldfish_form.json`):

```json
{"schema":"form_plan/1","sections":[
 {"id":"intro","kind":"intro","source":"intro","bars":17,
  "instrumental_before":4,"vocal_bars":8,"instrumental_after":5},
 {"id":"verse_1","kind":"verse","source":"verse_1","bars":40},
 {"id":"chorus","kind":"chorus","source":"chorus","bars":24},
 {"id":"bridge","kind":"bridge","source":"verse_2","bars":9,
  "metric_break":{"bar":5,"meter":"1/4"}},
 {"id":"chorus_2","kind":"chorus","source":"chorus_2","bars":42,
  "copy_from":"chorus","tag_from_bar":41}]}
```

`instrumental_before`, `instrumental_after` and `pickup` carry no lyric;
syllables spread over `vocal_bars`, not four per line. `copy_from` copies bars
with `from`/`take`; tag bars are rewritten explicitly. Set `"recompose": true`
instead of `copy_from` to give a repeated chorus its own bars and `syl`. The
printed `target form` line is one-file evidence (`n=1`).

**Harmony plan.** Before filling bars, choose 6–9 chords from the target
vocabulary and a harmonic rhythm; override the default when the melody calls:

```bash
python3 <skill>/scripts/intake_lyrics.py --in prompt.txt -o intake.json \
  --skeleton blueprint_skeleton.json \
  --progression "Dm C Bb Gm Am F A" --harmonic-rhythm 2
```

## 2. Write `fill.json`

One compact file, not a full Blueprint:

```json
{"meta":{},"motifs":{"R1":{"ins":"1:.5 b2:.5 1:2"}},
 "fill":{"verse_1":[["1:1 b2:1 1:2","rest"],["4:1 b3:1 4:2","1:4"]]}}
```

One `[voc, ins]` row per skeleton bar in section order, or a dict with `voc`,
`ins`, `ch`, `syl`. Fill `voc`/`ins`; override `ch`/`syl` when the harmony,
words or cadence call for it. To vary a repeated chorus, pass
`--recompose chorus_2` to intake (repeatable or comma-separated); a form-plan
section may set `"recompose": true`. That writes a normal section with `bars` +
`syl`, so the usual fill rows apply. Do not fill an untouched `same_as` section.
`rest` fills a bar; `r:<beats>` is a timed rest. Write each line's own rhythm and
contour; do not loop one template over lines or sections.

**Grammar:** `degree:beats`. Degrees `1,b2,2,b3,3,4,b5,5,b6,6,b7,7` (also `#4`);
trailing `+`/`-` shift octaves. Durations are beats (`0.25`, `0.5`, `1`, `2`);
`~` ties. Full schema, `ch` lists, per-bar `meter`, errors:
`references/blueprint_schema.md`. Worked examples: `assets/example_fill.json`,
`assets/example_blueprint_skeleton.json`, `assets/phrase_bank.json`.

## 3. Compile and inspect

```bash
python3 <skill>/scripts/compile_abc.py \
  --skeleton blueprint_skeleton.json --fill fill.json -o song.abc \
  --intake intake.json --report song.report.json \
  --validation-out song.validation.abc --strict
python3 <skill>/scripts/validate_and_inspect.py song.abc \
  --report song.report.json --validation song.validation.abc
```

The delivered ABC has no `w:` lines. A verse that is not whole bayts fails with
`bad_verse_bars`; the compiler inserts the missing breath. The grid is `L:1/16`
unless a sub-1/16 value is inside a melisma or `meta.allow_1_32` is set.

**Reading the ABC surface:** a whole-bar rest appears as `Z4|` / `Z2|`, and a
1.25-beat note is written as a tie. Both are correct. Step/repeat/interval
counts run across bar and section boundaries, so they can differ from a
per-bar hand count.

- **Hard gates:** `bar_sum`, `syl_mismatch`/`no_syl`, `range`, `grid`,
  `bad_chord`, `bad_motif`, `bad_repeat`, `bad_group`, `bad_tie`, `bad_meter`,
  `bad_section`, `bad_verse_bars` (verses), `breath_space`, any `abc2midi`
  error/warning, `DURATION unrepresentable` (not the lyric budget).
- **Style checks:** CRAFT, target deltas, Ins/melody/contour, variety, PACE,
  lyric `DURATION` (over the `0.371 × N` cap only, 10% tolerance). Patch the
  form — not the tempo — when it flags.
  Reported on the default card; fail only if `meta.targets.craft` is true with
  `--strict`. `TARGET` prints the top three deltas or `TARGET matches profile`;
  `--verbose` adds full comparison and `BAND (info)` corpus context. Corpus
  section bands are context; the form plan and lyric structure decide sections.
- `ACCEPTED` marks a style flag declared in `meta.flag_exceptions`; `--strict`
  does not fail it. Hard errors cannot be accepted away.
- **Flag priority and definitions:** fix hard gates, then form-level `PACE`/
  `DURATION`, then `TARGET edited`, then `rhythm_variety`, then Ins density vs
  rest ratio. Full order, formulas, bands and sources: `references/metrics.md`.

## 4. Patch the Blueprint, not the ABC

Change the smallest unit — one bar, motif or section reference — then recompile.
Never edit `song.abc` with `sed`, Python or piecemeal edits. Fixes:
`references/vocal_craft.md`.

## 5. Release

Deliver when every hard gate above is clean: abc2midi and representability
report nothing; bars sum, voices align, pitches are in range; `syl` covers vocal
bars and no intake line is unused; no `bad_*`/`grid`/`range`/`bad_verse_bars`
remains. Style flags are reported; fix them unless they are a declared target
trait or accepted exception. `TARGET edited` means `meta.targets` no longer
matches the values intake wrote (or the defaults): change a target only when the
owner asked. The chorus may lift by median, peak, tessitura or density; the
vocal span fits the target singer. No `w:` lines.

## Five rules

1. **Line shape:** 4 bars per shatr / 8 per bayt is the default, not a law;
   short lines may take 2, and a form plan may set another budget.
2. **Cadence:** sadr on the maqam's second (`2`, or `b2` for Kurd, Hijaz,
   Bayati, Saba, Huzam), `4` or `5`; ajuz on `5`, or `1` at a section end;
   do not end both halves alike.
3. **Breath:** half a bar (`r:1` in 2/4; `r:1.5`/`r:2` in 4/4).
4. **Motif:** state a 4–6 note cell, vary it with `vary:end-`, `+oct` or
   `shift:<n>`; avoid literal copies.
5. **Arc/rhythm:** "deep" is timbre, not octave; a high-tessitura verse is
   valid for tarab/operatic styles, starting low is a low-target default. A
   chorus can lift by median, peak or density. Save one climax. Use mostly
   short notes (1–1.3 per syllable); hold only a cadence word.

**Maqam:** Kurd on D uses `b2`, `b3`, `b6`, `b7`, cadencing on `1`, `4`, `5`;
a sadr may rest on the maqam's second (`b2` here), never on `1`. MAQAM fit
below 80% suggests a natural `2`/`3` replaced `b2`/`b3`
(`references/maqam.md`). `assets/target_profile.json` (`target_profile/2`) sets
meter/tempo, range, tessitura, chords, Ins and melody bands from the four LoRA
transcriptions; `assets/corpus_profile.json` is verbose-only context.

## Rules

- The model composes; tools measure. No hand-written ABC or hand-computed bars.
- Stdlib only, plus `abc2midi`. No `w:` lines in the delivered file.
- Patch the Blueprint and recompile, never `song.abc`.
- If `abc2midi` is missing: `apt-get update && apt-get install abcmidi`,
  `brew install abcMIDI`, or set `ABC2MIDI=/path/to/abc2midi`.
