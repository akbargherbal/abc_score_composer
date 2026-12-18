# Retraction: Baghdad candidates compared with an Antara/Kurd reference

**Date:** 2026-12-18

## What was wrong

`research/compare_v0.3.13/samples/y/kurd_982e3dca.abc` is a SheetSage2
transcription of track `982e3dca-3146-43b6-9c73-e2a810c128a6`: the Antara poem
`اقتحام الحرب وشكوى وبكاء الجواد الأدهم`, 28 lines, maqam Kurd, about 294.4
seconds (`arabmaqamrock/datasets/five_stars/{manifest,lyrics}.jsonl` line 107;
the 28 lyric lines match `tests/fixtures/antara_lyrics.txt`).

The two candidate packages `samples/y-telda/ds_out.zip` and
`samples/y-telda/nsuper_out.zip` were written for a different poem, `Baghdad`
(24 lines), a different maqam (`nahawand`) and a different style prompt. So
`samples/y` is not a reference for those packages.

## Retracted

- `research/compare_v0.3.13/diff_deepseek.md`
- `research/compare_v0.3.13/diff_nvidia.md`
- `research/CEILING_v0.3.13.md`

Their `y` versus `y'` differences and "why the gap exists" causes compare two
different songs. They are kept as history and must not be cited as same-song
evidence.

## What remains valid

- The reference ABC itself: valid Antara/Kurd transcription; kept at its
  existing path and used for the matching redo.
- The two candidate packages: valid Baghdad/Nahawand packages; their own facts
  stand, but they need a standalone read, not this reference.
- The judge compare-mode method; it now carries a reference-identity guard.
- Release 0.3.12/0.3.13 and `assets/benchmark_profile.json`: not part of this
  mix-up (the reference was originally the Antara reference for the 0.3.12
  fixture).

## Redo

See `research/PLAN_reference_error.md` and `research/redo_982e3dca/`: the redo
uses the 28 Antara lines and the dataset style block, and the owner reruns
DeepSeek and Nvidia Super on that input.
