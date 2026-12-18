# Redo 982e3dca — matching input for the Antara/Kurd reference

Prepared 2026-12-18; matched runs received 2026-12-18. The reference stays at
`research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`.

## Files

- `source.json` — dataset line 107, track ID, hashes, style provenance and the
  two received run records (package hashes, lyrics hashes, strict status).
- `input.txt` — exact copy of the owner's file `/content/kurd_982e3dca.txt`
  (sha256 `4e9643d8525dec90a0d0864c459cffcdae5d862913f661dcebf23c7030699925`):
  one style line, then `[Lyrics]` and the 28-line Antara fixture verbatim.
- `samples/deepseek/out.zip` — DeepSeek package (supplied `ds_l_02.zip`,
  sha256 `c6a03bb0...`), workspace `v0313_ds_l_02`, model shown
  `DeepSeek V4.1 Flash 1214 Free · low`.
- `samples/nvidia_ultra/out.zip` — Nvidia package (supplied `nultra_02.zip`,
  sha256 `d3c313d8...`). Owner correction: the model was **Ultra**, not Super.

Both packages carry the unchanged 28-line lyric body (sha256 `f9195e58...`,
equal to the fixture and dataset line 107), and both strict-validate clean
(`12_report.json` `ok: true`, `errors: []`; fresh
`scripts/validate_and_inspect.py --strict` exit 0).

## Run prompt

```text
@abc-score-writer
Given:
@kurd_982e3dca.txt
BPM 90-110 – max. track duration 5 minutes
Write the abc score.
```

The style line is the owner's one-line Antara brief with Maqam Kurd (Phrygian
Mode); the dataset `style_prompt` descriptive block prepared earlier is
superseded and kept in `source.json` for audit only. All 28 lyric lines match
the dataset and the fixture; do not edit them.

## Status

- W3 complete: both packages stored and verified.
- W4 complete: matched compare-mode reports are `diff_deepseek.md` and
  `diff_nvidia.md`; the combined answer is `FINDINGS.md`.
- W5 complete: dated addendum in `research/sessions/2026-12-18.md`; suite
  `642 passed, 7 skipped, 33 subtests passed in 155.52 s`; handoff done.
