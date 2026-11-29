---
name: abc-score-writer
version: "0.2.6"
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
`ajuz`), a bayt number, and a bar budget. The role comes from a trailing `...`,
otherwise it alternates. Arabic with *tashkeel* is counted from the vowel
marks; unvocalized lines are `estimated`.

`blueprint_skeleton.json` already contains sections, bars, `ch`, `syl` ranges
and `meta.targets`. These are **defaults**, not a fixed form. The default `ch`
is the target profile's chord vocabulary at a two-bar harmonic rhythm; it is a
starting progression, not a loop you must keep.

**Form.** Lyric headers are the default. When the brief or the target asks for
a longer intro, a bridge, a metric break, or a recomposed final chorus, write a
`form_plan/1` JSON and pass `--form-plan plan.json`:

```json
{"schema": "form_plan/1",
 "sections": [
   {"id": "intro", "kind": "intro", "source": "intro", "bars": 17,
    "instrumental_before": 4, "pickup": 0, "vocal_bars": 8,
    "instrumental_after": 5},
   {"id": "verse_1", "kind": "verse", "source": "verse_1", "bars": 40},
   {"id": "chorus", "kind": "chorus", "source": "chorus", "bars": 24},
   {"id": "bridge", "kind": "bridge", "source": "verse_2", "bars": 9,
    "metric_break": {"bar": 5, "meter": "1/4"}},
   {"id": "chorus_2", "kind": "chorus", "source": "chorus", "bars": 42,
    "copy_from": "chorus", "tag_from_bar": 41}
 ]}
```

`instrumental_before`, `instrumental_after` and `pickup` bars carry no lyric.
Syllables are spread over `vocal_bars`, not four per line. `copy_from` uses
bar-level `from`/`take` for the copied bars; the tag bars are explicit and may
be rewritten. `metric_break` / `meter_changes` set a per-bar meter. The printed
`target form` line is one-file evidence (`n=1`) until more labelled files exist.

**Harmony plan.** Before filling bars, choose 6–9 chords from the target
vocabulary and a harmonic rhythm. The default is the profile's progression at
two bars per chord. Override it when the melody calls for something else:

```bash
python3 <skill>/scripts/intake_lyrics.py --in prompt.txt -o intake.json \
  --skeleton blueprint_skeleton.json \
  --progression "Dm C Bb Gm Am F A" --harmonic-rhythm 2
```

## 2. Write `fill.json`

Write one compact fill file, not a full Blueprint:

```json
{"meta":{},"motifs":{"R1":{"ins":"1:.5 b2:.5 1:2"}},
 "fill":{"verse_1":[["1:1 b2:1 1:2","rest"],["4:1 b3:1 4:2","1:4"]]}}
```

One row per skeleton bar, in section order: `[voc, ins]`, or a dict with
`voc`, `ins`, `ch`, `syl`. Fill `voc` and `ins`; override `ch` and `syl` when
the harmony, words, or cadence call for it. Do not fill a `same_as` section; it
copies its source. `meta`/`motifs` are optional. `rest` fills a bar; `r:<beats>`
is a timed rest. Write each line's rhythm and contour for **its own words**; do
not loop one template over lines or sections.

**Note grammar:** `degree:beats`. Degrees `1,b2,2,b3,3,4,b5,5,b6,6,b7,7`
(also `#4`). Trailing `+`/`-` shift octaves. Durations are quarter-note beats
(`0.25`, `0.5`, `1`, `2`); trailing `~` ties to the next note. Full schema,
`ch` lists, per-bar `meter`, `same_as`, and all error codes:
`references/blueprint_schema.md`.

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
compiler inserts the missing breath. The grid is `L:1/16` unless a sub-1/16
value is inside a melisma or the Blueprint sets `meta.allow_1_32`.

- **Hard gates:** `bar_sum`, `syl_mismatch`/`no_syl`, `range`, `grid`,
  `bad_chord`, `bad_motif`, `bad_repeat`, `bad_group`, `bad_tie`, `bad_meter`,
  `bad_section`, `bad_verse_bars` (verses only), `breath_space`, any
  `abc2midi` error/warning, and `DURATION unrepresentable`.
- **Style checks:** CRAFT, target deltas, Ins/melody/contour, variety, PACE.
  They are reported on the default card but do not fail a build unless
  `meta.targets.craft` is true and you pass `--strict`.
- `TARGET` prints the top three actionable deltas, or `TARGET matches profile`.
  `--verbose` prints the full comparison and keeps `BAND (info)` corpus notes
  as context. Corpus section-count bands are context; the lyric structure and
  the form plan decide sections. A bridge or a longer intro is allowed when
  the target profile or the brief asks for it.
- `ACCEPTED` marks a style flag declared in `meta.flag_exceptions`; `--strict`
  does not fail an accepted style flag. Do not use this to hide a hard error.

## 4. Patch the Blueprint, not the ABC

Change the smallest unit: one bar, one motif, one section reference, then
recompile the whole file. Never edit `song.abc` with `sed`, Python, or piecemeal
edits. If a CRAFT or TARGET flag appears, change only the affected bars; do not
rewrite the whole Blueprint. Fixes: `references/vocal_craft.md`.

## 5. Release

Deliver `song.abc` when every **hard gate** above is clean:

- `abc2midi` and the representability guard report nothing;
- every bar sums, both voices align, and every pitch is in range;
- `syl` covers the vocal bars and no intake line is unused;
- no `bad_*`, `grid`, `range`, or `bad_verse_bars` error remains;
- style flags are reported; fix them unless they are a declared target trait
  or an accepted exception;
- no `TARGET edited` unless the owner asked;
- the chorus may lift by median, peak, tessitura or density, and the vocal span
  fits the target singer;
- the file has the corpus header and no `w:` lines.

## Five prosody rules

1. **Line shape:** four bars per shatr and eight per bayt is the default, not a
   law. A short line (≤8 syllables) may take 2 bars; a form plan may set a
   longer intro, a bridge, or another budget. Keep each line's own words.
2. **Cadence:** sadr ends on `2`, `4`, or `5`; ajuz on `5`, or `1` only at a
   section end. Do not end both halves on the same degree.
3. **Breath:** half a bar (`r:1` in 2/4; `r:1.5`/`r:2` in 4/4).
4. **Motif:** state a 4–6 note cell, then repeat it with `vary:end-`, `+oct`, or
   `shift:<n>`; avoid literal copies.
5. **Arc and rhythm:** "deep" is timbre, not an octave. A high-tessitura verse
   is valid for tarab and operatic styles; starting low is a default for a
   low-target style, not a law. A chorus can lift by peak, tessitura, or
   density, not only by median. Save one climax. Use mostly short notes
   (1–1.3 per syllable); hold only a cadence word.

**Maqam:** Kurd on D uses `b2`, `b3`, `b6`, `b7`, and cadences on `1`, `4`,
`5`; if MAQAM fit is below 80%, a natural `2`/`3` probably replaced `b2`/`b3`
(`references/maqam.md`). The label only picks the key and feeds this check; it
does not shape the melody.

## Target and corpus

`assets/target_profile.json` (schema `target_profile/2`) is measured on the
owner's four LoRA transcriptions. It sets the default meter/tempo, vocal range
and span, tessitura, chord vocabulary, Ins density, melody ratios, and pace.
`assets/corpus_profile.json` remains the all-style structural context; its
p10–p90 notes are verbose-only. Details: `references/corpus.md`. Maqam
spelling: `references/maqam.md`.

## Rules

- The model composes; the tools measure. Never hand-write ABC or hand-compute bars.
- No third-party Python. Only stdlib and `abc2midi`.
- No `w:` lines in the delivered file; validation may use them temporarily.
- Do not patch `song.abc`; patch the Blueprint and recompile.
- If `abc2midi` is missing, install it (`apt-get install abcmidi`,
  `brew install abcMIDI`) or set `ABC2MIDI=/path/to/abc2midi`.
