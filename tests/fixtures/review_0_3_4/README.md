# Reviewed pack fixture

This is test input, not generated output. It reproduces the baseline in
`docs/archive/PLAN_0.3.5.md` §3 from the 0.3.4 owner run, so the craft report can be
checked without the original 200 KB pack.

- `song.abc` — 104 bars, 96 sung, 62 distinct bar patterns, verse means 66.2
  and 67.6 (+1.4 st), a unique peak at bar 45, no full-bar vocal rest, two-note
  instrument answers.
- `song.report.json` — the compiler report the score would have produced:
  369 vocal notes / 342 syllables (1.08), 24 lyric lines, two cadence types.
- `lyrics.txt` and `lyrics_scan.json` — the 24-line word scan: 120 bars in the
  form, 342 syllables, and 504 Arabic letters so the ceiling is 265 s. The text
  is repeated fixture words, not the owner's poem; the scan numbers are the
  reviewed pack's.

The score is deliberately plain. It is here to fail the checks the owner heard:
phrasing, variation, counterpoint and the melisma target. Tessitura and climax
pass, because the 0.3.4 review found them real.
