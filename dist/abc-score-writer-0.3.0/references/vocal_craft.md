# Vocal craft: setting a bayt, not a scale

The corpus tells you what a finished Arabic pop transcription looks like. It
cannot tell you whether the tune follows the words, because the corpus has no
lyrics. These notes cover the missing layer. They are written in Blueprint
language: scale degrees, beats, bar counts and lyric-line ids. Nothing here
asks you to write ABC.

The failure this prevents has a name in both traditions:

| Arabic | English | What it sounds like |
|---|---|---|
| التصييم اللحني | prosodic text-setting | the melody is cut to the words |
| الصدر / العجز | sadr / ajuz (antecedent / consequent) | two halves that answer each other |
| الجملة الدورية | periodic phrasing | a question phrase, then a closed answer |
| الموتيف | motif | a short cell the ear can follow |
| التسلسل اللحني | melodic sequence | the cell repeated a step higher or lower |
| التضاد الإيقاعي | rhythmic contrast | short notes; a hold only on a heavy syllable |
| القوس الطبقي | register arc | the verse climbs before the chorus |
| التجوال السلمي | aimless scalar noodling | notes move, nothing arrives |

The line plan (optional information)

Intake can print a `LINE PLAN` card with `--line-plan plan`. It groups each
line's words, marks heavy syllables and suggests a start, an inner breath and an
ending. It is information: use it when it helps, ignore it when the words ask
for something else. The score is still the sum of your rows:

| line | role | bars | close | motif | register |
|---|---|---:|---|---|---|
| `verse_1.L1` | sadr | 4 | an open degree or the maqam's colour note | open with the cell | low |
| `verse_1.L2` | ajuz | 4 | `5`, or `1` at a section end | same cell, varied ending | higher |

`intake_lyrics.py` infers `role`, `bayt` and a four-bar budget from the trailing
`...` mark (or alternates when the mark is absent). That budget is the default,
not a law. A form plan may give the intro, bridge or final chorus a different
budget; a short line may take two bars. Let the form plan override section
lengths.

A short passage can be an interlude or a bridge; a section kind is not a
quality judgement.

## Four rules, with the reason

### 1. Cut the melody to the line

Four or five bars per shatr and eight or ten per bayt is the default: a bayt
whose lines average 13 syllables or more takes five, so the words get longer
note values instead of a faster tempo. A very short line may take two bars, and
a form plan may give a section a longer intro or a bridge. Never squeeze a whole
bayt into four. The listener needs a stable amount of time
per line to know which line is being sung; the plan, not a fixed rule, sets that
budget.

### 2. Take the breath you want

A rest you write is kept exactly. The compiler never inserts one and never
shortens a note to make room. Put a `rest` or `r:<b>` in the line's last bar
when the line should breathe; a `hold` or a run-on ending needs no gap. Do not
end every line the same way.

### 3. Build a cell, then develop it

Use a four-to-six-note motif with a clear rhythm. State it in the first sadr.
Bring it back in the ajuz or the next verse with one of the Blueprint
transforms, or with a changed ending:

```json
"motifs": {
  "V1": {"voc": "(1:.5 b2:.5) (1:.5 b2:.5) 1:2"},
  "V2": {"voc": "V1 vary:end-4"}
}
```

Literal repetition is the other failure: the same phrase opening in every line
sounds mechanical. Keep the cell recognisable, vary its tail or sequence it.

### 4. Make an arc, and contrast the rhythm

"Deep" is timbre, not an octave. A verse can sit high and narrow for tarab or
operatic delivery; starting low is a default for a low-target style, not a law.
A chorus can lift by median, by peak or by density. The whole song should still
fit one singer.

Rhythm carries the same story. Give each line its own pattern of note values;
do not loop one template over the lines. A hemistich may recite on one note for
several syllables and fall at the end; a repeated note is declamation, not
literal repetition. Length follows syllable weight: mix short and long values,
hold on a heavy syllable and at a phrase end. About 1 to 1.3 notes per syllable
is a default, not a rule.

## Worked bayt: eight bars (notation demo)

This bayt is a notation demo. The rests are written by the composer, not
inserted by the compiler. `verse_1.L1` is the sadr (16 syllables),
`verse_1.L2` the ajuz (12). The cell is `1 b2 1 b2`; the ajuz lifts the same
intervals to `1+ b2+ 1+ b2+`.

```json
{"ch": "Dm", "syl": "@verse_1.L1:1-4",
 "voc": "(1:.25 b2:.25) (1:.25 b2:.25) 1:.5 b2:.5", "ins": "rest"}
{"ch": "Gm", "syl": "@verse_1.L1:5-8",
 "voc": "b3:.5 (1:.25 b7-:.25) b2:.5 1:.5", "ins": "1:2"}
{"ch": "Bb", "syl": "@verse_1.L1:9-12",
 "voc": "b7-:.5 (1:.25 b7-:.25) (b2:.25 1:.25) b7-:.5", "ins": "rest"}
{"ch": "A", "syl": "@verse_1.L1:13-16",
 "voc": "b2:.25 1:.25 b2:.25 b3:.25 r:1", "ins": "r:1 5:1"}
{"ch": "Dm", "syl": "@verse_1.L2:1-3",
 "voc": "(1+:.25 b2+:.25) (1+:.25 b2+:.25) 1+:1", "ins": "rest"}
{"ch": "Gm", "syl": "@verse_1.L2:4-6",
 "voc": "(b2+:.25 1+:.25) (b2+:.25 1+:.25) b2+:1", "ins": "1:2"}
{"ch": "Bb", "syl": "@verse_1.L2:7-9",
 "voc": "(b2+:.25 1+:.25) (b2+:.25 1+:.25) b2+:1", "ins": "rest"}
{"ch": "A", "syl": "@verse_1.L2:10-12",
 "voc": "b2+:.25 1+:.25 5:.5 r:1", "ins": "r:1 5:1"}
```

What the ear gets:

- a `pickup` bar is instrumental only; it is not a vocal anacrusis;
- bars 1–4: the cell low, a mid-phrase turn, a `b3` close, then `r:1`;
- bars 5–8: the same intervals an octave higher, a `b2+` sequence, and a `5`
  close with `r:1`;
- every bar sums to 2 beats (2/4); the composer's rests decide which lines end
  with a gap.

The matching intro, chorus and outro are in
`assets/example_blueprint.json`; the compiled result is
`assets/example_song.abc`.

The `ins` line here demonstrates bar-filling grammar, not the reference
texture; see **Instrument texture** below.

## Instrument texture (reference)

The instrument is a respondent, not a bed. In a bar where the voice sings it
may rest, or answer in the rest the voice leaves at the bar's end. It speaks in
vocal gaps, at line ends, and in the vocal-silent bars between phrases. A pad
is a choice, not the default; name it in the brief when you want one.

Two bars (2/4):

```json
{"syl": "@verse_1.L1:1-2", "voc": "1:1 b2:1", "ins": "rest"}
{"syl": "@verse_1.L1:3-4", "voc": "5:.5 b6:.5 r:1", "ins": "r:1 5:1"}
```

The instrument rests under the first bar and answers the one-beat gap in the
second. `call_response` and `ins_under_vocal` in the inspector are references,
not orders; the owner's ear decides whether a bar wants a pad, a counterline or
silence.

### New worked line: pickup, inner rest, run-on ending (synthetic)

An optional line card for `verse_2.L1` (12 syllables, weights
`LHHHLLHHLLHL`) suggests `start pickup 0.5 | breath after 7 (1.0) | end run`.
A fill that takes the suggestion:

```json
{"syl": "@verse_2.L1:1-3", "voc": "r:0.5 1:.5 1:.5 2:.5"}
{"syl": "@verse_2.L1:4-6", "voc": "2:.5 b3:.5 b3:.5 r:.5"}
{"syl": "@verse_2.L1:7-9", "voc": "2:.5 r:1 1:.25 5:.25"}
{"syl": "@verse_2.L1:10-12", "voc": "5:.5 4:.5 1:1"}
```

Bar 1 starts after the 0.5-beat pickup; bar 3 takes the inner breath after
syllable 7; bar 4 runs on with no trailing rest. The repeated `1` and `b3` are
the repeated notes.

## What the inspector shows

The technical card (default) is the hard-gate result plus the lyric `DURATION`
result and the measured vocal range. Every other style measurement is in the
JSON and under `--verbose`, and `references/metrics.md` is the single source for
its definition. `--reviewer` adds corpus bands, p50s and the target comparison
for the owner. A measurement is a question, not a repair order. Fix a hard gate,
`TARGET edited` or `DURATION`; leave the rest for the review.

## Sanctioned overrides

The Blueprint, not `song.abc`, is the editable file. These are the legal
overrides inside it:

- `syl` (a literal token list or an `@line` range) when the skeleton's split
  does not match the words;
- `meta.allow_1_32` when a sub-1/16 value falls outside a melisma;
- the form plan (or `--recompose <section>`) for a different section budget or
  a varied repeat;
- `meta.flag_exceptions` for a declared trait the owner accepts, with a reason.

Everything else is a normal fill or skeleton edit. A hard error is never
accepted away.
