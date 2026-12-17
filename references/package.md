# Package: default delivery and full review

`package_out.py` zips one song folder into `out.zip`. The default `mode` is
`delivery`; a brief may set `"mode": "full_review"` and the CLI flag
`--full-review` overrides it. Every archive name carries a two-digit slot
prefix so the zip lists in pipeline order.

## Default delivery slots

Required:

- `lyrics.txt`, `source.json`, `lyrics_working.txt`
- `brief.json`, `budget.json`
- `lyrics_scan.json`, `form_plan.json`, `intake.json`,
  `blueprint_skeleton.json`
- `melody.json`, `fill.json`
- `song.abc`, `song.validation.abc`
- `report.json`, `provenance.json`
- `15_trace.jsonl` and any `16_work/` files

Optional in delivery: `song.report.json`, `craft.json`, `lines.json`,
`arrangement.json`, `arrangement_options.json`, `ins.json` and other
helper files; they travel under `16_work/`. No new required slot was added for the
0.3.13 model-written choices. Delivery does not write or require `brief.md`,
`shape.json`, `shape.md`, `plan.json`, `record.json`, `record.md`,
`read_back.json` or `read_back.md`; paper files that happen to sit in the
folder are left out of a delivery zip. `audit_score.py` writes no file; its
HARD/FEEL table is a report and is not a package slot.

Archive order:

```text
00_lyrics.txt            00_source.json
01_lyrics_working.txt
02_brief.json            02_budget.json
04_form_plan.json
05_lyrics_scan.json
06_intake.json
07_blueprint_skeleton.json
08_melody.json           08_fill.json
09_song.abc
10_song.report.json      10_craft.json          (when present)
11_song.validation.abc
12_report.json
14_provenance.json
15_trace.jsonl
16_work/...
```

## Compact report

`validate_and_inspect.py` writes `report.json` by default beside a song folder's
report, or wherever `--compact-out PATH` names it. It carries:

- `skill_version`, `mode`, `source.sha256` and `source_sha256`;
- mechanical `ok`, `errors`, `warnings`;
- `duration`, `tempo`, `meter`, `bars` / `bar_count`;
- `lines` and `syllables` totals beside the scan totals, plus `line_totals`;
- the real `word_table` rows and `word_table_summary`;
- the five `craft` rows as `pass` / `below` (or `waived`);
- declared style `targets` as `met` / `below` (or `waived`);
- the scan's `prosody` summary;
- `waivers`, `notes` and the required `package_slots`.

The full `song.report.json` and `craft.json` remain available for verbose and
full-review inspection.

## Full review slots

`mode: "full_review"` or `package_out.py --full-review` requires the delivery
payload plus the paper slots:

- `brief.md`, `shape.json`, `shape.md`, `plan.json`
- `record.json`, `record.md`, `read_back.json`, `read_back.md`
- `craft.json`, `song.report.json`

It runs both `check_lyrics.py` and `paper.py check`. Paper commands stay
available for full review; they are not part of the default loop. Owner pages
are rendered only in full review. A full-review zip uses the historical slots,
including `04_plan.json`, `10_craft.json`, `12_record.json`, `12_record.md`,
`13_read_back.json` and `13_read_back.md`.

## Gates and provenance

Delivery requires the fixed files and a `report.json` whose mechanical `ok` is
not false and whose `errors` list is empty. Full review also requires
`paper.py check` to pass. Every package runs the source-word check
(`check_lyrics.py`), requires `source.json` and `provenance.json`, and refuses
an empty-file `{}` provenance. A missing file, broken words, broken mechanical
report or broken full-review check writes no zip and prints one line.

`--allow-craft` and `--require-craft` are accepted no-ops for old callers and
print one deprecation line. Craft rows and style targets are reports; a
`below` row never blocks a package.

`15_trace.jsonl` records the mode, skill version, input hashes, every slot's
size and sha256, and every `16_work/` file. `16_work/` holds every other
agent-written file that is not a slot.
