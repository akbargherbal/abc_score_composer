# Redo 982e3dca — matching input for the Antara/Kurd reference

Prepared 2026-12-18. The reference stays at
`research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`; the owner reruns the two
model sessions on this input.

## Files

- `source.json` — dataset line 107, track ID, hashes, style transform and input
  hash.
- `input.txt` — the paste: the reference track's descriptive style block, then
  `---`, then the 28-line Antara fixture `tests/fixtures/antara_lyrics.txt`
  verbatim.
- `samples/` — fill with `<model>/out.zip` from the two runs; record sha256 in
  the W3 commit.

## Run prompt

Use the v0.3.13 skill and the same two models as the old study (DeepSeek Flash
4.1 low thinking; Nvidia Super VL):

```text
@abc-score-writer
Given:
@research/redo_982e3dca/input.txt
BPM 90-110 - max. track duration 5 minutes
Write the abc score.
```

The reference track style block is taken verbatim from `genre`, `vocals`,
`production` and `instrumentation` in `lyrics.jsonl` line 107. The Suno control
headers and the `exclude_styles` negative list are stored in `source.json` for
audit and omitted from the paste. The 28 lyric lines match the dataset and the
fixture exactly; do not edit them.
