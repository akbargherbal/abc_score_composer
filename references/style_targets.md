# Style targets

A style word becomes a promise the score can prove. The interpreter keeps the
word, adapts it to the nearest deliverable thing, schedules it in a named
section, or drops it with a reason and a replacement. The code table in
`scripts/style_targets.py` is the source; this page is its readable copy.

| Style word | Target key | Default | Direction | What it measures |
|---|---|---:|---|---|
| melismatic | `melisma` | 1.4 | min | vocal notes per syllable over the whole song |
| belting / soaring chorus | `chorus_lift` | 3 st | min | chorus mean minus verse mean |
| call and response | `call_response` | 0.5 | min | share of real vocal rest spans inside sung bars answered by an instrument onset (not silent bars alone) |
| tender / sparse | `ins_under_vocal` | 0.5 | max | share of sung bars where the instrument also plays |
| backing vocals / choir | — | — | — | two voices cannot carry it; schedule, adapt or drop it and say why |
| microtonal | — | — | — | the score is 12-tone; adapt or drop it and say why |

A target without a direction is not a target: `0.5` alone does not say whether
the score is too high or too low. `check-brief` rejects an unknown key, a value
outside the table's range and a `kept` term with no number.

An `adapted` row may name a target, or none. When there is no number to measure,
the `why` must say what is delivered instead: `massive choir` becomes "the
two-voice answer line carries the choir". A word with no number is never
waived; it has a row that says what the score does instead.

The number is the interpreter's declared target. It is measured as `met` or
`below` in the report. A `below` row is advice with a number, never a gate and
never a reason to refuse delivery; see `references/gates.md`.
