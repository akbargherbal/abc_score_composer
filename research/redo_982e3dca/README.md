# Redo 982e3dca — matching input for the Antara/Kurd reference

Prepared 2026-12-18. The reference stays at
`research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`; the owner reruns the two
model sessions on this input.

## Files

- `source.json` — dataset line 107, track ID, hashes, style provenance and the
  two run records.
- `input.txt` — exact copy of the owner's file `/content/kurd_982e3dca.txt`
  (sha256 `4e9643d8525dec90a0d0864c459cffcdae5d862913f661dcebf23c7030699925`):
  one style line, then `[Lyrics]` and the 28-line Antara fixture verbatim.
- `samples/` — fill with `<model>/out.zip` from the two runs; record sha256 in
  the W3 commit.

## Run prompt

Use the v0.3.13 skill and the same two models as the old study (DeepSeek V4.1
Flash low thinking; Nvidia Super VL):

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

DeepSeek run started by the owner 2026-12-18 (workspace `v0313_ds_l_02`,
model shown `DeepSeek V4.1 Flash 1214 Free · low`). Nvidia Super pending.
