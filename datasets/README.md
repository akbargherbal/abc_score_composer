# Datasets

## `177_abc_lyrics_dataset_enriched.pkl`

A pickled pandas `DataFrame` (8.6 MB) with **177 rows and 24 columns**. Every
column is populated in all 177 rows. Added to the repository on 2026-12-19.

It combines ABC scores, the source lyrics, style prompts, section maps, score
analysis fields and word/line alignment data. Audio is referenced by URI and
hash; audio bytes are not inside the pickle.

### Columns

- **Identity, words and style:** `track_id`, `maqam`, `lyric_group_id`,
  `sections`, `plain`, `style_prompt`, `exclude_styles`, `id0`, `mp3`,
  `duration_s`.
- **ABC score and measurements:** `ABC_SCORE`, `score_key`, `score_beats`,
  `score_downbeats`, `score_chords`, `score_structure`,
  `score_melody_vocal`, `score_melody_instrumental`.
- **Alignment:** `alignment_words`, `alignment_lines`, `alignment_qa`.
- **External references:** `audio_uri`, `audio_sha256`, `alignment_uris`.

### Loading

Requires Python 3 with pandas:

```python
import pandas as pd

df = pd.read_pickle("datasets/177_abc_lyrics_dataset_enriched.pkl")
print(df.shape)  # (177, 24)
print(df.columns.tolist())
```

### Role in the project

This is reference and source material for studying real examples and mining
craft examples. No runtime script under `scripts/` reads it, and its
aggregates are **not** a template, gate or target for the composing agent. See
`docs/ai_tools_principles.md` and `references/corpus.md`.
