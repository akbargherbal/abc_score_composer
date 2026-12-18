# Why the gap exists: cause categories

The owner asks: **"What prevents the agents from giving us something like
`y`?"** Answer with evidence from the skill, tools and package — not blame and
not guesses presented as facts.

Check categories in this order for each top difference.

## 1. Missing instruction

The skill or its references never ask for the trait.

- Evidence: show the place that should mention it and say it does not (quote
  the nearest related instruction).
- Example: no line tells the model to put rests inside a line, or how to shape
  a melody with repeats and leaps.

## 2. Conflicting instruction

The skill asks for the opposite, or a rule blocks the trait.

- Look for forced menus, allowed cells, line boxes, rhythm templates, range
  limits, required syllable/bar sums, duration ceiling, number of notes, form
  presets, style ledger translations.
- Evidence: quote the exact line and show how it pushes toward `y'`.
- This is the most important category: "the instruction asks for `y'`."

## 3. Tool or pipeline constraint

A script, schema, gate or menu cannot express the trait, or fills it
automatically.

- Read the relevant `scripts/*.py` for allowed values, defaults, transforms and
  validation. Check whether an empty field has a hidden default or a named fix
  that forces one shape.
- Evidence: file name, rule/constant/function, and the effect in the package.

## 4. Model default

The skill allowed the trait, but the model still chose the safe generic path.

- Evidence: the package shows the choice (melody draft, rhythm cell, second
  voice map); the tool did not force it.
- Example: a scale walk, the same answer at every line end, one rhythm for all
  lines, no instrument enters or leaves.
- Keep this as a hypothesis unless the trace or package proves it.

## 5. Lost in translation

The brief, style ledger, lyrics scan or parameters dropped what the style or
words asked for.

- Evidence: compare the brief/style decisions with the source words and style.
  Show where a word became a number or disappeared.
- Example: "melismatic, tarab, microtonal ornaments" becomes "melisma target
  1.4" and plain turns; "deep male voice" becomes a range that goes too high.

## 6. No feedback or selection

Nothing compares a finished score with an example, and nothing chooses among
candidates. The loop checks validity, not quality.

- Evidence: the workflow has gates/reports but no reference comparison and no
  chooser; no step gives the composer the target direction.
- This explains why the skill cannot learn from `y` across runs.

## 7. Transcription artifact

The apparent difference comes from SheetSage2, not from the music we want.

- Evidence: suspect it when `y` has an unusual rhythm, impossible leap, odd
  octave, broken bar, or missing lyric lines. Say "probable transcription
  artifact" and suggest how to check it (listen to the render).
- Do not use an artifact as a reason to change the composing skill.

## 8. Unknown / needs ear or render

The score alone cannot settle whether Yue2/LoRA treats the two scores as the
owner hears them.

- Mark as needs ear or needs render.

## Evidence rules

- Quote files accurately. Include section names and line numbers when useful.
- Distinguish **score fact** from **hypothesis**.
- Do not turn a cause into a fix order. State the blocker and its evidence; the
  owner decides what to change.
- If several causes act together, rank them by how much they explain the gap.
