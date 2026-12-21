# Evidence: three v0.3.12 runs by three language models

These are three separate v0.3.12 default-loop packages used by
`docs/BUG_REPORTS/SWOT_0.3.12_workflow.md`.

The runs share the same Arabic poem (24 lines, 342 syllables) and style. The
Nvidia copy of `00_lyrics.txt` differs only by a missing final newline.

| Name | Supplied archive | Extracted folder |
|---|---|---|
| Claude | `claude_sonnet_medium_thinkin.zip` | `claude_sonnet_medium_thinkin/` |
| DeepSeek | `deepskee_low_thinking.zip` | `deepskee_low_thinking/` |
| Nvidia | `nvidea_super.zip` | `nvidea_super/` |

The archive names are kept exactly as supplied. Each extracted folder holds the
default song folder produced by that run:

- source and working words: `00_source.json`, `00_lyrics.txt`,
  `01_lyrics_working.txt`
- brief, budget and form: `02_brief.json`, `02_budget.json`,
  `04_form_plan.json`, `05_lyrics_scan.json`, `06_intake.json`,
  `07_blueprint_skeleton.json`
- melody and fill: `08_melody.json`, `08_fill.json`
- score, report and provenance: `09_song.abc`, `10_song.report.json`,
  `11_song.validation.abc`, `12_report.json`, `14_provenance.json`,
  `15_trace.jsonl`
- working arrangement: `16_work/arrangement.json`

`16_work/input.txt` is present in each folder; `16_work/style.txt` is present
for DeepSeek and Nvidia. The JSON files are the machine record; the ABC files
are the final scores compared in the SWOT report.

Key measurements are summarized in the report. In short: the first four
instrumental bars are identical in all three, 80–91% of instrument bars match
between pairs, file duration is 292.5 / 295.4 / 292.8 seconds, and the vocal
notes differ while the line rhythm labels and phrase frame stay close.
