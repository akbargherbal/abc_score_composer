# Case study: the `baghdad_score` measurements

This sheet is the durable evidence behind `research/REPORT.md`. The complete
v0.3.7 package is now committed on the owner's request as the case study:
`research/case_study/baghdad_score_v0.3.7/` (including `09_song.abc` and every
input). The repo rule is "do not commit generated output"; this package is a
deliberate exception the owner asked for. The numbers and the quoted bars below
are the record. The method at the bottom reproduces them.

## The file

- Source: `v0.3.7_output/baghdad_score/09_song.abc` (session workspace,
  2026-12-12). Now committed at
  `research/case_study/baghdad_score_v0.3.7/09_song.abc`.
- Header: `M:4/4`, `L:1/16`, `Q:1/4=92`, `K:Dm`, two voices (`Vocal`, `Ins`).
- **96 musical bars**, plus one native stop bar in the file = **97 bars**.
- Duration: 96 bars × 4 beats ÷ 92 BPM ≈ **250 seconds**.

## The headline numbers

| Measurement | Value | Reference band | What it means |
|---|---:|---:|---|
| Vocal notes | 418 | — | The sung line. |
| Moves between notes | 395 | — | A move is not counted across a rest. |
| **Step share** (whole step or less) | **0.97** | max 0.69 | Almost every move is a small step. |
| **Leap share** (more than a whole step) | **0.03** | max 0.21 | Almost no leaps. |
| **Repeat share** (same pitch) | **0.06** | min 0.25 | Almost no repeated notes. |
| **Rest share** (vocal beats) | **0.157** | min 0.23 | The voice rarely stops. |
| Instrument silent bars | **61 / 97** | — | The oud is absent most of the time. |
| Instrument bars under the vocal | — | max 0.23 | The craft report says 0.294. |
| Melisma | **1.222** | target 1.2 | Barely more than one note per syllable. |
| Craft tests passed | **9 / 9** | — | Validity is not the problem. |
| Variation | **0.482** | min 0.28 | Passes, but the gate is pitch-blind. |
| Chorus lift | **+5 semitones** | min +3 | The chorus is higher. |
| Climax | bar **47** | — | The peak exists. |

The reference bands are from `references/metrics.md`: `step_ratio` max 0.69
(n=22 rated fixtures), `leap_ratio` max 0.21 (n=4), `repeat_ratio` min 0.25
(n=4), `rest_ratio` min 0.23 (n=4). The n=4 figures are provisional.

## The shape of the line

The vocal line is a narrow walk around the mode. The most common moves are
**−2 and +2 semitones**: the mode's whole steps. The distribution of moves:

| Move (semitones) | Count |
|---:|---:|
| −2 | 146 |
| +2 | 123 |
| −1 | 50 |
| +1 | 46 |
| 0 | 30 |
| +7 | 5 |
| −3 | 5 |
| other | 20 |

That is a scale walk with occasional octave/fifth jumps. It is not a melody
with a contour; it is a melody with a direction.

## The form and the accompaniment

- `03_shape.json` sets `chorus_2` to `"copy_from": "chorus"` and
  `"tag_from_bar": 5`. The second chorus is designed as a near-copy.
- The chorus instrument is a literal D pedal:

```abc
V: Ins
D,16|D,2D,2D,2D,2D,8|B,2B,2B,2B,2B,8|z12E2F2|
```

- 61 of 97 instrumental bars are `Z` (silent). The instrument speaks in short
  answers, then disappears.
- The vocal lines fit 14–15 syllables into four bars. At 92 BPM that is about
  one syllable per beat. The setting is almost syllabic, so the poem's long and
  short syllables are not audible as rhythm.

## The craft report

`10_craft.json` shows all nine tests passing:

| Test | Value | Target |
|---|---:|---:|
| phrasing | 7 full-bar rests | 1 |
| tessitura | +5.0 st | +3.0 |
| variation | 0.482 | 0.28 |
| counterpoint | 2 sections | 2 |
| climax | bar 47 | 2.0 margin |
| call_response | 1.0 | 0.5 |
| chorus_lift | +5.0 | 3 |
| ins_under_vocal | 0.294 | ≤0.5 |
| melisma | 1.222 | 1.2 |

Two notes:

1. The variation gate counts distinct **bar rhythms** (`(type, duration)`), not
   pitches. A copied bar counts once; a narrow melody can still pass. This is
   why 0.482 and a scale walk can coexist.
2. `ins_under_vocal` has a target of **0.5**, while the reference band says
   **0.23**. The gate is looser than the music the owner likes.

## The correction to the earlier report

The ALPHA report said **104 bars**. The compiler report and the inspector both
say **96** musical bars. The ABC file has **97** because the compiler appends a
native stop bar (`Z|`) to both voices. The stop bar is a technical signal, not
music; the inspector trims it before measuring. Use **96** in any discussion.

## How to reproduce

If the score is available, parse the `V: Vocal` body, split on `|`, and:

- Count note tokens (`[_=^]?[A-Ga-g][,']*` plus a duration).
- Convert each note to a semitone value (`C=0, D=2, ...`, lowercase +12,
  `'` +12, `,` −12, `^` +1, `_` −1).
- Walk the notes in order, **breaking at every rest** (`z` or `Z`).
- A move is a step if its size is 0, 1 or 2 semitones; a leap if it is 3 or
  more; a repeat if it is 0.
- Rest share = rest beats ÷ all beats in the vocal voice.

The numbers above use that method. The exact counts depend on whether a tie or
a rest breaks the walk; the direction (very high steps, very low repeats) does
not.

## What this sheet does not prove

- It does not prove the score sounds bad. That is the owner's ear.
- It does not prove the reference bands are right for Arabic qaṣīda. They are
  n=4 and provisional.
- It does not prove the LoRA will render a different score better. That needs an
  A/B render.

It proves one thing: **the score is valid, and its melody is a narrow scale
walk with almost no repeats, leaps or silence.** That is the gap the report is
talking about.
