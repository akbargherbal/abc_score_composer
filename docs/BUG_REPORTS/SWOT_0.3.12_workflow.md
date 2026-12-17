# SWOT: the v0.3.12 score-writing workflow

This report documents the workflow that ships in `abc-score-writer` v0.3.12 and
the result of three separate runs by three language models. It is the basis for
writing a fix plan for v0.3.13. It uses `SKILL.md`,
`docs/ai_tools_principles.md`, and the three packages kept in
`docs/BUG_REPORTS/evidence/v0312_three_models/`.

SWOT means four questions: what works now (Strengths), what is weak
(Weaknesses), what we can use next (Opportunities), and what can go wrong
(Threats).

## The evidence: three models, one shape

Three v0.3.12 packages were compared. All three ran the default loop on the same
Arabic poem (24 lines, 342 syllables), in D minor / Nahawand, 4/4, with two
voices. Their obvious numbers differ, but their shape is close and their total
length is almost the same:

| | Claude | DeepSeek | Nvidia |
|---|---|---|---|
| tempo | 96 | 104 | 109 |
| form bars | 116 | 128 | 132 |
| bars per sung line | 4 or 5 | 4 or 5 | 5 |
| file duration | 4:52.5 | 4:55.4 | 4:52.8 |
| vocal notes | 518 | 535 | 487 |

The duration is almost identical (292.5 / 295.4 / 292.8 seconds) even though
the tempo differs by 13 BPM, because the tools trade bars against tempo to fit
the same ~299 s ceiling.

What is identical or close:

- **The first four instrumental bars are literal clones in all three:**
  `D6E2D2C2D4|D4E2F2G4F2G2|G2A2G2F2E4F2E2|A4G2F2A8|`.
- **The instrument voice (`V: Ins`)**: 80–91% of bars match exactly between
  pairs (ordered bar-sequence ratio 0.91 / 0.82 / 0.80).
- The same accompaniment pattern `C2D2C2B,2A,4B,2A,2` repeats 18 times in each
  score; the same fast rhythm pattern repeats 16–19 times.
- **The vocal melody is not identical**, but it lives in a narrow shared frame:
  - exact pitch at the same syllable: ~59% Claude–DeepSeek, 10–13% with Nvidia;
  - no complete vocal line is identical;
  - same line rhythm label in 17–21 of 24 lines;
  - line first notes match in 20/24 and line last notes in 20/24 for
    Claude–DeepSeek, and 0–4/24 with Nvidia.
- **The model overwrote every melody line.** Comparing each `08_melody.json`
  with a fresh deterministic run of `sketch_melody.py` gives 0/24 unchanged
  lines in all three packages. The draft did not save the model from writing
  pitches; it fixed the frame.

Each package under `evidence/v0312_three_models/` holds the same folder shape:
`00_lyrics.txt`, `01_lyrics_working.txt`, `02_brief.json`, `02_budget.json`,
`04_form_plan.json`, `05_lyrics_scan.json`, `06_intake.json`,
`07_blueprint_skeleton.json`, `08_melody.json`, `08_fill.json`, `09_song.abc`,
`10_song.report.json`, `11_song.validation.abc`, `12_report.json`,
`14_provenance.json`, `15_trace.jsonl`, and `16_work/arrangement.json`.

## The current workflow

| Step | Tool | Who fills the decision | Nature | What it controls |
|---|---|---|---|---|
| Save words | `save_lyrics.py` | code | mechanical | exact text and working copy |
| Scan and budget | `intake_lyrics.py`, `song_budget.py` | code | mechanical | syllables, bars, duration, speed table |
| Form and arrangement | `arrange.py suggest/apply` | code chooses, model may edit | creative | section order, form type, bars per line, speed-and-bars trade, instrumental breaks |
| Melody draft | `sketch_melody.py` | code | creative | draft pitch and rhythm per line |
| Melody edit | model writes `melody.json` | model | creative | pitch per syllable and rhythm label |
| Fill and note lengths | `author_fill.py` | code | creative | note lengths, breaths, bar filling |
| Second voice | `write_ins.py` | code | creative | short oud lead-in, line replies, fast rhythm, instrumental breaks |
| Compile and inspect | `compile_abc.py`, `validate_and_inspect.py` | code | mechanical | ABC syntax, sums, gates, report |
| Audit and package | `audit_score.py`, `package_out.py` | code | mechanical / advice | advice report (not a gate), zip |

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
  test, not a target for the composer.
- **Quality becomes unstable.** Stronger freedom exposes differences between
  models; weak models may write worse form or rhythm. Validity checks should
  catch errors, but taste must stay with the ear.
- **Over-correction.** Dropping v0.3.12's real gains in arithmetic and
  formatting would repeat the old failure. The fix is the boundary, not a
  rollback.

## Inputs for the v0.3.13 fix plan

The plan should preserve:

- all counting, arithmetic, scanning, bar filling, ABC formatting, validation,
  hard gates and packaging tools;
- the unattended run contract and the owner's return files;
- the tests and the simple package layout.

The plan should change:

- choose which creative cells return to the model first;
- keep computed fit tables and option lists, but let the model make the choice
  instead of filing a default;
- make the smallest identity-carrying object the model writes (a motif, a map,
  a choice), with scripts expanding and checking it;
- remove hidden defaults from creative cells;
- do not add a numeric similarity threshold or taste gate.

**Acceptance check for the plan:** run the same poem on the same three models.
The three scores should become clearly different while token use stays near
v0.3.12 and all gates pass. Similarity is only a diagnostic for the test, never
a target shown to the composer.

The clearest first test is the second voice (`write_ins.py`), because it is
almost identical across the three scores. If freeing one cell makes the scores
clearly different without a token jump, the boundary is right. If they stay the
same, the cause is elsewhere. If token use jumps, the model is being asked to
write too much instead of making a small choice.
