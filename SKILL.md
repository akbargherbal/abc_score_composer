---
name: abc-score-writer
version: "0.2.23"
description: >-
  Compose a complete SheetSage2-style two-voice ABC score from Arabic lyrics
  and a style prompt. The model writes the music; deterministic Python tools
  handle notation math, bar sums, syllable alignment, maqam spelling and
  abc2midi validation. Use whenever the user asks to write, compose, generate
  or design a score, melody, song or .abc file from lyrics and a style.
  Do NOT use for editing an existing SheetSage2 transcription or for audio
  rendering.
---

# ABC Score Writer

Compose a **sung bayt**, not a scale walked up and down. You write the music;
Python checks the notation. Never hand-write ABC or edit `song.abc`.

**Loop:** `intake -> fill -> compile -> inspect -> package`.

**Division of labour.** You choose the tempo, meter, form, melody, rhythm,
rests and instrumental writing. The tools count letters and syllables, expand
the form, check bar sums, align voices, spell the maqam, and validate the ABC.
They report duration, non-vocal share and other measurements; reports are
information, not orders.

## 1. Intake

```bash
python3 <skill>/scripts/intake_lyrics.py --in prompt.txt -o intake.json \
  --skeleton blueprint_skeleton.json
```

Intake reads the lyrics and the brief. It gives every line an id
(`verse_1.L1`), a role (`sadr`/`ajuz`), a bayt number and a suggested bar
budget. Roles come from a trailing `...`, else alternate. Tashkeel is counted;
unvocalized lines are `estimated`.

The skeleton is a starting point, not a decision. Its sections, bars, `syl`,
`meta.tempo` and `meta.meter` are yours to change. If the brief names a tempo,
intake writes it as given. If it does not, intake writes a neutral placeholder
and marks it `tempo_placeholder`; set `meta.tempo` to the tempo you want. It
does **not** walk the tempo and does **not** cap the instrumental share.

Intake counts Arabic letters and reports a duration window (a reference, not a
gate). It also reports the non-vocal share of the form. To hit a window, change
the form or the tempo and re-run; the report shows the result. Nothing is
rejected for missing the window.

`--line-plan plan` prints an optional line card (start, breath, ending). It is
information; use it when the words ask for it.

**Form plan.** Lyric headers are the default. For a bridge, a longer intro, a
metric break or a recomposed final chorus, pass `--form-plan plan.json`
(`form_plan/1`; schema in `references/blueprint_schema.md`):

```json
{"schema":"form_plan/1","sections":[
 {"id":"intro","kind":"intro","source":"intro","bars":17,
  "instrumental_before":4,"vocal_bars":8,"instrumental_after":5},
 {"id":"chorus_2","kind":"chorus","source":"chorus_2","bars":42,
  "copy_from":"chorus","tag_from_bar":41}]}
```

`instrumental_before`, `instrumental_after` and `pickup` carry no lyric;
syllables spread over `vocal_bars`. `copy_from` copies bars with `from`/`take`;
tag bars are rewritten explicitly. Set `"recompose": true` instead of
`copy_from` to give a repeated chorus its own bars and `syl`.

## 2. Write `fill.json`

One compact file:

```json
{"meta":{},"motifs":{"R1":{"ins":"1:.5 b2:.5 1:2"}},
 "fill":{"verse_1":[["1:1 b2:1 1:2","rest"],["4:1 b3:1 4:2","1:4"]]}}
```

Write each line as one `{line: degrees}` string; `author_fill.py --derive-syl
--intake intake.json` cuts it into bars and writes `syl`. A `|` in the string
is a bar boundary: every group must fill its own bar. `--derive-syl` writes
`voc` and `syl` only; pass `--merge old_fill.json` to keep `ins`/`ch` from an
existing fill. Row-per-bar stays for hand edits. Fill `voc` and `ins`; override
`syl` when the words call for it.
`rest` fills a bar; `r:<beats>` is a timed rest. To vary a repeated chorus,
pass `--recompose chorus_2` to intake (repeatable or comma-separated), or set
`"recompose": true` in the form plan.

**Grammar:** `degree:beats`. Degrees `1,b2,2,b3,3,4,b5,5,b6,6,b7,7` (also
`#4`); trailing `+`/`-` shift octaves. Durations are beats (`0.25`, `0.5`, `1`,
`2`); `~` ties. Full schema, `ch` lists, per-bar `meter` and errors:
`references/blueprint_schema.md`. Worked examples: `assets/example_fill.json`,
`assets/example_blueprint_skeleton.json`, `assets/phrase_bank.json`.

Craft guidance — line shape, breath, motif, arc, recitation, worked examples:
`references/vocal_craft.md`. Read it before writing the fill.

## 3. Compile and inspect

```bash
python3 <skill>/scripts/compile_abc.py \
  --skeleton blueprint_skeleton.json --fill fill.json -o song.abc \
  --intake intake.json --report song.report.json \
  --validation-out song.validation.abc --strict
python3 <skill>/scripts/validate_and_inspect.py song.abc \
  --report song.report.json --validation song.validation.abc
```

`--check` reports every bar error; `--verbose` adds the measurements. Compile
for the final check. The grid is `L:1/16` unless a sub-1/16 value is inside a
melisma or `meta.allow_1_32` is set. The compiler never adds a breath or
shortens a note: write `r:<beats>` yourself when a line needs one.

### Output format (compiler-owned)

`song.abc` is written in the YuE2 native two-voice layout: paired
`V: Vocal` / `V: Ins` groups, one music line per voice, 1–4 bars per line,
plain `|`, `M:` fields for meter changes, and no `]`. This is a serialization
choice; your fill still controls the melody, rhythm, harmony, form and tempo.

The compiler also appends a **final full-bar rest** (`Z|`) to both voices when
the last bar is not already a rest. It is a technical stop bar, not a musical
edit: the cadence stays where you wrote it, and the file is one bar longer.
The report keeps `bars` and `predicted_seconds` for the music and adds
`native.stop_bars`, `native.file_bars` and `native.file_seconds`.

`song.validation.abc` is auxiliary: it keeps the lyric `w:` rows and the older
line layout for abc2midi. It is not the runtime score.

**Hard gates (technical, closed):** `bar_sum`, `syl_mismatch`/`no_syl`,
`grid`, `range` (only when the owner sets `meta.vocal_range`), every `bad_*`
(`chord`, `motif`, `repeat`, `group`, `tie`, `meter`, `section`, `fill`,
`meta`, `syl`, `duration`), `empty_section`/`empty_song`, the inspector's
`voice`/`bar_count`/`native_format`, any `abc2midi` error/warning, and
`DURATION unrepresentable` (a notation limit, not the lyric window).
`native_format` is compiler-owned: if it fires, fix the Blueprint/fill and
recompile; never hand-edit `song.abc`.

Fix hard gates. Everything else — duration, non-vocal share, repeat/step,
rhythm variety, register — is a report. There are no default targets. If the
owner declares a target in `meta.targets`, `--strict` can fail it; do not
invent one. `references/metrics.md` defines every measurement.

`ACCEPTED` marks a style flag declared in `meta.flag_exceptions` in the
JSON/verbose card. Hard errors cannot be accepted away.

## 4. Patch the Blueprint, not the ABC

Change the smallest unit — one bar, motif or section reference — then recompile.
Reports are questions, not patch orders.

## 5. Deliver `out.zip`

Package once, after the last clean inspect:

```bash
python3 <skill>/scripts/package_out.py --intake intake.json \
  --skeleton blueprint_skeleton.json --fill fill.json --abc song.abc \
  --report song.report.json --validation song.validation.abc \
  [--form-plan plan.json] [--provenance provenance.json] -o out.zip
```

Fixed order prefixes (a skipped optional file leaves a gap, never a
renumbering): `00_form_plan.json` (only if used), `01_intake.json`,
`02_blueprint_skeleton.json`, `03_fill.json`, `04_song.abc`,
`05_song.report.json`, `06_song.validation.abc`, and optional
`07_provenance.json`.

Present the absolute path of `out.zip`, for example
`Delivered /home/me/out/out.zip`. Do not rezip after a report.

## Corpus and reuse

The owner's corpus is 670 Suno-generated **4–5/5-star Arabic pop** songs (599
after dedup; 596 with a usable vocal), transcribed by SheetSage2. It is
**source material**: copy, adapt, remix and reuse it. Intake prints optional
`SEED` phrases from `assets/phrase_bank.json` by default (`--seeds 0` opts out);
`scripts/corpus_use.py list|show|import` retrieves them. Record reuse in
`meta.provenance`, or write `provenance.json` with `corpus_use.py` and pass
`--provenance` when packaging. Provenance is a receipt, not a warning. Details:
`references/corpus.md` and `assets/PROVENANCE.md`.

## Ground rules

- The model composes; tools measure.
- Never hand-write ABC; never edit `song.abc`.
- Stdlib only, plus `abc2midi`.
- If `abc2midi` is missing: `apt-get update && apt-get install abcmidi`,
  `brew install abcMIDI`, or set `ABC2MIDI=/path/to/abc2midi`.

**References:** `references/vocal_craft.md` (craft), `references/metrics.md`
(measurements), `references/blueprint_schema.md` (fill/form schema),
`references/maqam.md` (degrees), `references/corpus.md` (source and reuse),
`assets/` (examples).
