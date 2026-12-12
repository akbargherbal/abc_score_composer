# Reviewed pack fixture

This is test input, not generated output. It reproduces the baseline in
`docs/PLAN_0.3.5.md` §3 from the 0.3.4 owner run, so the craft report can be
checked without the original 200 KB pack.

- `song.abc` — 104 bars, 96 sung, 62 distinct bar patterns, a real chorus lift,
  a unique peak at bar 45, no full-bar vocal rest, two-note instrument answers.
- `song.report.json` — the compiler report the score would have produced:
  369 vocal notes / 342 syllables (1.08), 24 lyric lines, two cadence types.

The score is deliberately plain. It is here to fail the checks the owner heard:
phrasing, variation, counterpoint and the melisma target. Tessitura and climax
pass, because the 0.3.4 review found them real.
