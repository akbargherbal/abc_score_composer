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
- `15_trace.jsonl` and any `16_work/` files except local history

Optional in delivery: `song.report.json`, `craft.json`, `lines.json`,
`arrangement.json`, `arrangement_options.json`, `ins.json` and other helper files. They travel under `16_work/`. Local recovery copies under
`16_work/history/` stay in the song folder and are not put into `out.zip`
unless `--include-history` is passed. No new required slot was added for the
model-written choices.
Host session/token logs and `status.json`/`RUN.md` stay outside the zip.
Retry archives (any `*.zip` file left in the song folder) are not packed; keep
retries in the folder or outside it, and only the target `-o` archive is
written. Delivery does not write or require `brief.md`, `shape.json`,
`shape.md`, `plan.json`, `record.json`, `record.md`, `read_back.json` or
`read_back.md`; paper files that happen to sit in the folder are left out of a
delivery zip. A stray old top-level review page is ignored and never packed.
Validation's folded `audit` rows and observations are reports, not package
slots.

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
- `duration`, `tempo`, `meter`, `bars` / `bar_count`, `file_bars` (written bars including the native stop bar);
- `lines` and `syllables` totals beside the scan totals, plus `line_totals`;
- the real `word_table` rows and `word_table_summary`;
- the five `craft` rows as `pass` / `below` (or `waived`);
- declared style targets as observation rows (the four behavior keys have no
  default target and no `below` verdict), plus `style_audit` and
  `style_audit_summary` beside measured behavior (report only, including
  `kept_non_notatable` notes);
- the scan's `prosody` summary;
- `leap_report` (leaps, suspected octave markers, locations), `observations`
  (rests, bar rhythms, repeated-line pairs, second-voice cells, interlude
  blocks, under-vocal share), `behavior` (repeat/step/leap, notes/beat,
  median note length, rests, bar rhythms, verse/chorus medians and density),
  and `call_response_breakdown` (full-bar rest answers and in-bar gap answers
  separately);
- `audit`: the folded HARD rows for duration, maqam membership and final
  tonic, with the same thresholds and report-only policy as the old audit
  path. `audit_card_lines` prints them on the default card;
- `review` (ceiling use, within-line melodic counts, instrument repetition,
  line-gap air and final-line peak) and `review_questions` (plain questions
  for the composer; report only, never read by `package_out.py`);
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
not false and whose `errors` list is empty. Every package (delivery and full
review) runs `paper.py check-brief <song-dir> --require-parameters
--require-duration --require-style`; full review also requires `paper.py
check` to pass. It runs the source-word check (`check_lyrics.py`), requires
`source.json` and `provenance.json`, and refuses an empty-file `{}` provenance.
The loop creates `provenance.json` with `corpus_use.py init <song-dir>` (`[]`
when nothing was reused; `import`/`record --out` appends receipts). Content is
never judged; a missing slot fails naming the file and the exact fix. A missing
file, broken words, incomplete brief, broken mechanical report or broken
full-review check writes no zip and prints one line.

`song_state.py verify` checks hashes, not just presence: every zip member must
match its manifest entry in `15_trace.jsonl` (bytes and sha256), the packed
`09_song.abc` and `12_report.json` must equal the folder files, and
`report.json` must have `ok` true with no errors. A tampered package fails and
names the member. Craft and reference rows remain reports and never fail
verify.

## Work files and history

`package_out.py` packs every agent-written file under `16_work/` except the
local recovery copies in `16_work/history/`. Pass `--include-history` when a
debug archive needs them. `--allow-craft` and `--require-craft` are accepted
no-ops for old callers and print one deprecation line. Craft rows, the folded
audit rows and style targets are reports; a `below` row never blocks a package.

`15_trace.jsonl` records the mode, skill version, input hashes, gate results
(`check_lyrics`, `check_brief`, `report`), every slot's size and sha256, and
every packed `16_work/` file. Model-facing stdout is capped at 4,000
characters; the full member list stays in `15_trace.jsonl` inside the zip.

## 0.3.26

- `intake_lyrics.py --scan` and `song_budget.py` print summaries, warnings and
  flagged/`TRADE` lines by default; full tables require `--verbose`; both stay
  under the shared 4,000-character cap.
- `arrange.py sections` writes `arrangement.json` with scan section ids and a
  top-level `trade`; `paper.py check-brief` is required in the default loop;
  arrange and compile share one duration clock including the stop bar.
- Wording gaps closed for reopen scope, owner-only ceiling assumptions, quoted
  pitch strings, verbatim `input.txt`, compact `report.json` beside
  `song.report.json`, and the package next line.
- Installed pack is 54 skill files plus three agent cards (14 assets, 12
  references, 27 scripts).

## 0.3.25

- Stage cards, bounded 4,000-character default output and compact error blocks
  with named rerun commands.
- Validation caps five errors and prints an explicit `next:` line; failed
  validators write no output; composer/song repair caps are unchanged by music
  gates.
- Installed pack is 54 skill files plus three agent cards (14 assets, 12
  references, 27 scripts).

## 0.3.24

- The shared ABC parser applies group-boundary `K:` changes to later bars, so
  validation matches the strict YuE2 helper on mid-song key changes.
- Version, docs, artifacts and template are 0.3.24; the installed pack is
  53 skill files plus three agent cards.

## 0.3.23

- `references/score_standards.md` is the installed YuE2 native ABC reference.
- `song.abc` uses canonical section labels, the native chord vocabulary and
  explicit accidentals; a final chord-plus-rest bar gets a `Z|` stop bar.
- `validate_and_inspect.py` runs the closed native-format check. External bare
  ABC notes stay informational.
- The installed skill carries 53 skill files plus three agent cards.

## 0.3.22

- Lean default loop: no Judge role, no standalone audit, no revision or craft
  decision record, no mandatory mirror/dry-run duplicate passes.
- The two useful audit HARD rows (maqam membership and ending on tonic) are
  folded into `validate_and_inspect.py` and its compact `report.json`.
- `16_work/history/` stays local unless `--include-history` is requested.
- The installed skill carries 52 skill files plus three agent cards.
