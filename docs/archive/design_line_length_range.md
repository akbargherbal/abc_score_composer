# Design: a line-length range for generated scores

Status: proposal for 0.2.17. **No code in this document.** Stage 3B waits for
the user's approval. (It was reserved for 0.2.15; the user moved it to 0.2.17.)

This document follows the plan's rule: measured facts, unknowns and judgments
are kept apart. Words that describe music are explained the first time they
appear.

## Current behaviour

- A **hemistich** is one sung line (half of a bayt, the two-line unit of a
  classical Arabic poem). A **bar** is the short fixed-length section between
  two barlines; it is the unit every count in this document uses.
- `scripts/intake_lyrics.py::est_bars_for` gives a line **2 bars when it has
  8 syllables or fewer, otherwise 4 bars**. Nothing else is consulted: not the
  meter, not the tempo, not the target pace.
- The skeleton then writes exactly that many bars for the line, each carrying
  the line's `syl` (syllable) range. A section's bar count is the sum of its
  lines plus instrumental bars.
- The agent fills `fill.json`, one `[voc, ins]` row per skeleton bar. It cannot
  add or remove bars there: the bar count is fixed by the skeleton (or by the
  agent's own Blueprint if it writes one instead of using `--skeleton`).
- `scripts/compile_abc.py` is the only module that knows the compiled bars. Its
  `line_report` already counts, per line, how many bars carry that line.
- No hard gate checks a single line's length. The only structural gate is
  `bad_verse_bars`: a verse section must have a bar count divisible by 8
  (whole bayts), and only when an intake line map exists.
- `scripts/craft_checks.py` flags line lengths outside
  `line_bars_allowed = [2, 4]`, but only when a compiler report exists
  (0.2.13, S1.2).

Measured (session 5, v0.2.8 agent output): **138 of 138 sung lines were exactly
4 bars**. That uniformity is the defect this design targets.

## Proposed behaviour

- The allowed range lives in the skeleton as
  `meta.line_bars = [min, max]`, written by `intake_lyrics.py` from a new
  option `--line-bars MIN-MAX` (default `3-6`, the user's example).
- `intake_lyrics.py` chooses each line's length **inside** that range from the
  line's syllable count and the target pace, not from a fixed 8-syllable rule:
  estimate the line's seconds as syllables ÷ target syllables-per-second, divide
  by the bar length at the score's meter and tempo, round, then clamp to the
  range. Short and long lines therefore land on different bar counts, and the
  same range can be reused for every section.
- `--line-bars 2-4` reproduces today's layout closely enough to keep the 0.2.8
  compatibility files meaningful (see Tests).
- **What the agent writes in `fill.json`: nothing new.** The bar grid is owned
  by the skeleton; letting `fill.json` change bar counts would break `bar_sum`
  and the syllable alignment. The agent chooses lengths by setting the range
  (or by editing the skeleton's line allocation) **before** filling. A
  per-line override is an open question, not part of this proposal.

## Who counts the bars

- `intake_lyrics.py` **proposes** lengths. It does not enforce them: it cannot
  see the compiled result, and a form plan can change the bar grid.
- `compile_abc.py` **counts** them. `line_report` already records
  `bars` per line from the bars that carry that line's `syl`. The count is
  promoted from report data to a hard gate there and nowhere else.
- `validate_and_inspect.py` only reads the count. It does not re-derive line
  lengths, so a bare ABC and a compiled score are treated the same way.

## Validation of lengths

- New hard gate `bad_line_bars` in `compile_blueprint`: for every line of kind
  `verse` or `chorus` recorded in a compiler report, if its bar count is
  outside `meta.line_bars`, raise a `CompileError` naming the line, its count
  and the range. It runs wherever `bad_verse_bars` runs today, so `--check`
  reports it without writing an ABC.
- The gate only applies when an intake line map is present, exactly like
  `bad_verse_bars`; an external ABC has no line map and is unaffected.
- `bar_sum` and `syl_mismatch` stay unchanged. A line that is too long or too
  short by bars is rejected before those per-bar checks could give a misleading
  message.
- The advisory craft flag keeps its role for compiled scores and reads the same
  range from the report (next section).

## Verse and section totals

Today a verse must be a whole number of 8-bar bayts. With a 3-6 range a
sadr+ajuz pair can total 7, 8, 9, 10 or 11 bars, so a fixed 8-bar bayt cannot
honour the full range. Decision 2 keeps a compiler check for skeleton scores;
what it becomes is the open choice:

- **Option A (recommended): the bayt becomes a pair, not a fixed 8 bars.** A
  verse still consists of sadr/ajuz pairs; each line must sit in the range, and
  each pair's total must lie between `2 x min` and `2 x max`. The verse total is
  the sum of its pairs, so it is no longer forced to be a multiple of 4. The
  `bad_verse_bars` message becomes "verse has N bars; each sadr+ajuz pair must
  total X-Y bars"; its code name stays for compatibility.
- **Option B: keep the 8-bar bayt.** Then only 3+5, 4+4 and 5+3 are valid; a
  6-bar line can never appear inside a bayt, so the upper half of a 3-6 range
  is dead. This is simpler but does not deliver the user's example range.

Choruses follow the same rule. A form plan's explicit `vocal_bars` still wins
over the automatic budget; instrumental head/tail bars are unaffected.

## Craft check changes

- `craft_checks.py` currently reads `line_bars_allowed` from
  `assets/craft_thresholds.json` (`[2, 4]`). It will prefer
  `compiler_report.meta.line_bars` when present and fall back to the threshold
  key for older reports and bare ABCs. The measured `line_lengths` stay in the
  JSON either way.
- `references/metrics.md` gains the report-derived range and keeps the
  threshold row as the fallback. The threshold's default stays `[2, 4]` so old
  reports keep their meaning.
- No change to the flag text beyond the range it prints.

## Tests that will change

These are predictions; every edit will be logged (the plan's section 7 pattern)
before it is made.

- `tests/test_defaults_golden.py`: its four byte-for-byte tests regenerate
  skeletons and compiled files from default options. A new default range
  changes them. Recommended: pass `--line-bars 2-4` in these tests, so they
  keep proving that the old layout is reproducible on request instead of being
  regenerated silently. If the user prefers new goldens, they need a reviewed
  diff.
- `tests/test_intake_kinds.py`: asserts 24 bars for 6 lines (6 x 4).
- `tests/test_lyric_duration.py`: several helpers assume `est_bars` is 2 or 4
  and that a verse total is divisible by 8.
- `tests/test_metrics_doc.py`: checks the `line_bars_allowed` doc row.
- `tests/test_integration.py::test_card_words`: only if a flag message changes
  the example card.
- New tests: the range is written to the skeleton; chosen lengths stay inside
  it; the compiler rejects an out-of-range line; Option A's pair rule; a 3-6
  skeleton compiles end to end.

## Must-pass set impact

- The sixteen good fixtures and the six weak ones are **external ABCs**. No
  generation code runs for them, so Stage 1 and Stage 2 results should not move.
  The check is the existing verifier: `--stage 2` must still print 0 FAIL, and
  `tests/test_must_pass_set.py` must stay green.
- The advisory craft line-length flag is already suppressed for scores without
  a compiler report (0.2.13, S1.2), so the new range cannot introduce a style
  line on those sixteen.
- Stage 3C measures fresh output from the new skill. It reports step ratio,
  repeat ratio, line-length histogram and per-section bars; it does not move a
  threshold.

## Open questions for the user

1. **Range by meter.** At 2/4 and 74 BPM a 6-bar line lasts about 9.7 s, close
   to the 12 s phrase target. At 4/4 and 90 BPM it lasts 16 s, over that
   target. Should the upper bound shrink with the meter (for example 6 bars in
   2/4, 4 in 4/4), or stay a single 3-6 range with the pace check catching the
   long lines?
2. **Bayt total:** Option A (variable pair total, verse no longer divisible by
   4) or Option B (fixed 8-bar bayt, 3-5 effective range)?
3. **Short lines:** if the floor is 3 bars, an 8-syllable line stretches. Keep
   a 2-bar exception for very short lines, or make 3 the true floor?
4. **Who chooses per line:** is one global range enough, or does the agent need
   a per-line override (and if so, where: skeleton only, or a new intake
   option)?
5. **Scope:** does the range apply to choruses and to form-plan sections with
   explicit `vocal_bars`, or only to verses?
