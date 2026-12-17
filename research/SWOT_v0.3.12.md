# SWOT: the v0.3.12 score-writing workflow

This report looks at the workflow that ships in v0.3.12. It is based on
`research/OPEN_QUESTIONS.md` item 11, the three compared packages in
`research/sessions/2026-12-17.md`, `docs/ai_tools_principles.md`, and the
default loop in `SKILL.md`.

SWOT means four questions: what works now (Strengths), what is weak
(Weaknesses), what we can use next (Opportunities), and what can go wrong
(Threats).

## The current workflow

| Step | Tool | Who fills the decision | What it controls |
|---|---|---|---|
| Save words | `save_lyrics.py` | code | exact text and working copy |
| Scan and budget | `intake_lyrics.py`, `song_budget.py` | code | syllables, bars, duration, tempo table |
| Form and arrangement | `arrange.py suggest/apply` | code chooses, model may edit | section order, form type, bars per line, speed-and-bars trade, instrumental breaks |
| Melody draft | `sketch_melody.py` | code | draft pitch and rhythm per line |
| Melody edit | model writes `melody.json` | model | pitch per syllable and rhythm label |
| Fill and note lengths | `author_fill.py` | code | note lengths, breaths, bar filling |
| Second voice | `write_ins.py` | code | short oud lead-in, line replies, fast rhythm, instrumental breaks |
| Compile and inspect | `compile_abc.py`, `validate_and_inspect.py` | code | ABC syntax, sums, gates, report |
| Audit and package | `audit_score.py`, `package_out.py` | code | advice report (not a gate), zip |

So the model writes one cell in a mostly fixed table: the vocal pitch list.
The other cells are computed or taken from fixed patterns.

## Strengths — what works now

- **Low token cost.** The model does not write long ABC by hand. Counting,
  bar sums, duration math and formatting are done by scripts.
- **Stable output.** The same inputs give a valid score with correct bar sums,
  syllable count, scale spelling (maqam) and two voices.
- **Fast and testable.** The loop has clear steps and a large test suite; a
  weak run does not derail the mechanics.
- **Good mechanical quality.** Gates catch syntax and format errors without
  asking the model to remember arithmetic.
- **The arrangement is no longer empty.** v0.3.12 gives the song an intro,
  instrumental breaks between sections, a second voice and an ending rest bar.
- **Unattended run is safe.** The owner can leave; the scripts do not stall
  waiting for a creative choice.

## Weaknesses — what is weak

- **Different models sound the same.** Three models wrote different vocal
  pitches, but the first four instrumental bars are literal clones, 80–91% of
  instrument bars match, and duration is 292.5 / 295.4 / 292.8 seconds.
- **The scripts own the creative cells.** Form, the speed-and-bars trade,
  rhythm, note lengths, breaths and the whole second voice come from code.
  This conflicts with `docs/ai_tools_principles.md`: tools may count and
  remember, not write melody or seize creative choice.
- **Fixed patterns repeat too much.** One accompaniment pattern repeats 18
  times and one fast rhythm pattern repeats 16–19 times in each score.
- **The melody draft did not save tokens.** All three models rewrote every
  melody line (0 of 24 unchanged from `sketch_melody.py`), so the draft mainly
  fixed the frame.
- **Rhythm is mostly labeled, not written.** The model picks `A`, `B` or `C`;
  the script chooses the actual note lengths from templates.
- **Same length trap.** Tempo and bars always trade to the same ~299 s ceiling,
  so different tempos still land on almost the same length.
- **The model is squeezed into one cell.** That makes runs cheap, but it also
  hides the difference between a weak and a strong model.

## Opportunities — what we can use next

- **Keep the calculation tools and return the choices.** Scanning, budget
  arithmetic, bar sums, ABC formatting, validation, packaging and reports can
  stay in code. Form, melody, rhythm, second voice and tempo choice can return
  to the model.
- **Let the model write the smallest identity-carrying object.** A short motif,
  a section map, or a tempo choice from the computed fit table costs few tokens;
  the script expands it, checks sums and formats ABC.
- **One-cell experiment.** Free one cell at a time across the same three models
  (instrument voice, rhythm/note lengths, or form/tempo) and compare similarity
  and token use. This tests the boundary without risking the whole loop.
- **No hidden defaults in creative cells.** If a creative cell is empty, the
  model fills it; the script does not quietly insert a fixed pattern.
- **The existing tests and gates remain the safety net.** More model freedom
  does not mean weaker validity; it means validity is checked, not composed.
- **Use the project's own material as memory, not as a target.** The corpus and
  liked scores can give the model options and examples; they are not numbers to
  chase.

## Threats — what can go wrong

- **Token burn returns.** If the scripts stop preparing the mechanical parts
  and the model has to write full ABC or long note lists, cost rises again.
- **The unattended run stalls.** If a required creative choice has no default
  and the model does not fill it, the run may stop instead of delivering.
- **Hidden defaults survive.** If the model is allowed to edit a cell but the
  script pre-fills it, many runs will accept the pre-filled pattern and the
  sameness stays.
- **A new ruler appears.** Turning similarity or variation into a numeric gate
  would violate the charter in a new way. Similarity is a diagnostic for this
  research, not a target for the composer.
- **Quality becomes unstable.** Stronger freedom exposes differences between
  models; weak models may write worse form or rhythm. Validity checks should
  catch errors, but taste must stay with the ear.
- **Over-correction.** Dropping v0.3.12's real gains in arithmetic and
  formatting would repeat the old failure. The fix is the boundary, not a
  rollback.

## The test that settles it

Pick one cell — the second voice is the clearest candidate because it is
almost identical across the three scores — return it to the model, and keep
every counting, validation and formatting script. Run the same poem on the
same three models. If the scores become clearly different while token use
stays near v0.3.12, the boundary is right. If they stay the same, the cause is
elsewhere. If token use jumps, the model is being asked to write too much
instead of making a small choice.
