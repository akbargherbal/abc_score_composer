# Reviewed pack 0.3.4: the baseline

This is the evidence bundle for the 0.3.4 owner run, rebuilt as test input from
`docs/PLAN_0.3.5.md` §3. It is not generated output; it is the fixture the
suite reads.

- `song.abc` — 104 bars, 96 sung bars, 62 distinct bar patterns.
- `song.report.json` — the compiler report: 369 vocal notes / 342 syllables
  (1.08), 24 lyric lines.
- `lyrics.txt`, `lyrics_scan.json` — the 24-line scan: 120 bars in the form,
  342 syllables, 504 Arabic letters, ceiling 265 s.
- `craft.json` — the measured craft report. The five ear tests are 2 pass
  (tessitura, climax) / 4 fail (phrasing, variation, counterpoint, melisma);
  the declared `chorus_lift` target also passes, so the full row summary is
  3 pass / 4 fail / 0 waived.

Measured baseline:

| Measure | Value |
|---|---|
| Notes per syllable | 1.08 |
| Distinct bar patterns | 0.65 |
| Verse means, verse 1 / verse 2 | 66.2 / 67.6 = +1.4 st |
| Full-bar rests in the sung verses | 0 |
| Instrument answer | 2 pitches (D, E), no 3-pitch phrase |
| Tessitura | PASS, chorus +5.0 st |
| Peak | bar 45, 77 MIDI, +3 st over the next bar |

The two instruments are D and E only, which is why the counterpoint test fails
and the read-back says "2 pitches". The score is deliberately plain; it exists
to keep the owner's reported faults reproducible.
