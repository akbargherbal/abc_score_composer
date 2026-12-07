# Plan 0.2.20: the frame, not the tempo

Baseline: 0.2.19 (commit 8cd24bd). Plan written 2026-12-07.

## Diagnosis

The 0.2.19 run on the owner's lyrics produced, at 66 BPM:

- 342 syllables over 96 sung bars = 3.56 syllables per bar, so almost every
  syllable is an eighth note (61% eighths, 32% sixteenths, 6% quarters);
- one rhythm template across the lines (14 eighths with a quarter in the
  middle), no rest inside a hemistich, longest vocal run 21.36 s;
- 24 instrumental bars (8 intro + 16 outro) at exactly the 20% share cap.

The reference take (`y`, 89 BPM) sits at 3.05 syllables per bar and carries
longer notes and inner rests.  The ladder that fixes the tempo is arithmetic,
not taste: four bars per hemistich plus a 20% non-vocal cap plus a duration
floor built on the p95 cap leave the tempo as the only free variable.  At 4
bars per line, a tempo of 89 would need a 38% non-vocal share.

So the owner's note ("the hardcoding of 66 is itself the problem") is right, but
the fix is not a different number: the tempo is the dependent variable.

## Decision

Keep the duration window driven by the words (owner's decision).  Make the
number of bars per hemistich follow the syllables, and let the tempo stay at the
meter default.  Do not allow a faster tempo: the owner asked for no fast
rhythm.

## Patches

1. **Syllable-driven grid.** A bayt whose two lines average 13 syllables or
   more takes five bars per hemistich (ten per bayt).  Short lines keep two
   bars.  The decision is per bayt, so sadr and ajuz stay symmetric.  The rule
   applies where the window applies; the legacy letter range and
   `--no-fit-duration` keep four bars byte-identical.
   Files: `scripts/intake_lyrics.py`, `scripts/lyric_duration.py`,
   `scripts/craft_checks.py`, `assets/craft_thresholds.json`, `SKILL.md`,
   `references/metrics.md`, `references/blueprint_schema.md`,
   `references/vocal_craft.md`, tests.
2. **Smallest instrumental block, four-bar furniture.** `instrumental_bars_for`
   returns the smallest block that reaches the floor instead of the largest one
   the share cap allows.  `grow_sections_to_bars` guarantees a four-bar lead-in
   and a four-bar tail (`MIN_INTRO_BARS`, `MIN_OUTRO_BARS`) and no longer dumps
   the remainder on one tail.
3. **Declamation text.** `references/vocal_craft.md` §4 no longer says short
   subdivision is the normal motion; a hemistich may recite on one note and fall
   at the end, and the notes-per-syllable figure is a default, not a rule.

Patches 1 and 2 ship in one commit: five-bar lines without the smaller block
would keep 24 filler bars and push the score to 262 s.

## Expected numbers on the y lyrics

| | 0.2.19 | 0.2.20 |
|---|---|---|
| tempo | 66 | 66 |
| sung bars | 96 | 120 |
| instrumental bars | 24 | 8 (4 intro + 4 outro) |
| total bars | 120 | 128 |
| duration | 218.2 s | 232.7 s |
| non-vocal share | 20.0% | 6.2% |
| syllables per sung bar | 3.56 | 2.85 |

## Measurement plan

Same lyrics, brief, model and settings as the 0.2.19 run.  Record the intake
fields, then from `04_song.abc`: distinct line rhythm patterns, note-value
histogram, vocal rest seconds inside the sung span, longest vocal run; plus the
line-end-rest share from `05_song.report.json` and the token counts
(input / output / reasoning / cache read).  Quality is the owner's listening
test.

0.2.19 baseline: 7.5/10, 46% of lines end with a rest, longest run 21.36 s,
61% eighths, no inner rests, 69,202 / 7,889 / 27,171 / 1,038,848 tokens.

Success is the owner's rule: better quality at the same cost, or the same
quality at a lower cost.
