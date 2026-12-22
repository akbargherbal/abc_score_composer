# Context: abc-score-writer 0.3.26

One page for a fresh session after `PROGRESS.md`. The long design record is in
`docs/archive/DELIBERATION_paradigm_shift.md`; this page is the working summary.

## What 0.3.26 is

0.3.26 is a small patch on 0.3.25. `intake_lyrics.py --scan` and
`song_budget.py` print summaries, warnings and flagged/`TRADE` lines by
default; their full tables need `--verbose` and stay in the JSON, and both use
the shared 4,000-character cap. The model chooses one fit row and
`arrange.py sections` writes `arrangement.json` with scan section ids and a
top-level trade when needed. `paper.py check-brief` runs after `brief.json` and
before arranging, and packaging still reruns it. Compile and arrange share one
duration clock including the stop bar: arrange reserves one stop bar in its fit
table (`file_seconds`) and `apply` ceiling check, so arrange cannot offer a
plan compile later rejects. The wording gaps (reopen scope after a hard pass,
owner-only ceiling assumptions, quoted pitch strings, verbatim `input.txt`,
compact `report.json` beside `song.report.json`, and the package next line) are
closed.

No music behavior, gate, threshold, target, schema, melodic rule, bar-box rule,
second-voice rule or required package slot changed in 0.3.26. 0.3.25 was the
lean unattended-runtime release: runtime agents read `SKILL.md`, the song
folder and the six short stage cards from `scripts/step_card.py`, not reference
pages or script source; default model-facing stdout is capped at 4,000
characters; mechanical failures print one compact error block naming the file,
where, expected, actual and rerun command; a failing validator writes no output
and reports at most five errors; `validate_and_inspect.py` ends with an explicit
`next:` line; composer repair is capped at two tries of the same error, then
song retries the composer once and marks the run failed with one line. The
installed pack has 54 skill files plus three agent cards: 14 assets, 12
references, 27 scripts.

The 0.3.23 native alignment remains current:

- `references/score_standards.md` is the installed source of truth for the
  header, body, section labels, chords, rests, ties and stop bar.
- `song.abc` section comments use only the seven native labels; exact section
  ids stay in `song.report.json` and the validation work copy.
- The compiler accepts the 15 native chord qualities (including `m(maj7)` and
  double-accidental roots/basses) and rejects `9`/`m9`/`maj9`/`5`.
- Accidentals are spelled explicitly wherever native letter-wide propagation
  would differ; the shared parser uses the same letter-wide state.
- Meters must be `N/D` with a power-of-two denominator up to 1024; output keys
  are standard major/minor spellings; tempo is a positive integer.
- `native_format_errors` checks the closed native rules, and a final chord-plus-
  rest bar gets a separate `Z|` stop bar in both voices.

The design record is `docs/PLAN_0.3.26.md`. The 0.3.25 plan is archived under
`docs/archive/PLAN_0.3.25.md`; the 0.3.24 plan is under
`docs/archive/PLAN_0.3.24.md`; the 0.3.23 plan is under
`docs/archive/PLAN_0.3.23.md`.

## The two failures this skill fixes

The 0.3.2 run was 7:00 and sounded regular.

1. **Length is arithmetic.** Time = bars × beats ÷ tempo. The interpreter
   starts the tempo from `song_budget.py --max-seconds <owner max>` and writes
   the owner ceiling into the brief; the lyric window is informational only. A
   length conflict prints one `TRADE` card. Lines have their own bar counts
   (`line_bars` maps), instrumental bars count in the total, and the composer
   spends up to the accepted ceiling.
2. **Monotony is composition.** The run sang for 231 s without a rest, used few
   bar rhythms, and kept the oud under every vocal bar. The craft reports
   measure stop, height, return, second line and peak; they guide writing and
   never block delivery.

The owner maximum is the one hard clock ceiling in `budget.json`; the lyric
window is informational. The numbers are evidence, not targets. They live in
the metrics reference and the decision log.

## The unattended run

The owner pastes lyrics and style into a session whose default agent is `song`,
then leaves. The run ends with `out.zip` and the two return files.

```text
owner pastes lyrics + style
  -> song writes input.txt and status.json
  -> interpreter saves source lyrics, scans, runs the budget card and writes brief.json
  -> song runs check-brief after brief.json (required before arranging)
  -> composer writes the score and out.zip
  -> song validates and verifies
  -> song writes status.json done and RUN.md
  -> owner opens out.zip
```

`song` is a primary agent. `interpreter` and `composer` are subagents. The
parent passes paths, not file contents. The composer never reads `input.txt` or
`style.txt`.

## The default loop

```text
save lyrics -> scan + budget + brief -> check-brief -> arrange options + cards
+ sections -> apply -> sketch + melody cards + melody.json -> author_fill
(validate + phrase/mirror review + write) -> second-voice card + ins.json +
write_ins -> compile -> validate (mechanical + folded audit rows + review
questions) -> package
```

`save_lyrics.py` saves the source and working copy. The scan reports syllables,
prosody weights, metre/foot cuts or free fallback and offered rhythm settings
(advice only). `arrange.py options` writes the compact fit table with per-line
maps. The model chooses one fit row; `arrange.py sections` writes
`arrangement.json` with scan section ids and a top-level trade when needed, and
the model edits only tempo or a trade reason (hand-writing stays legal but is
not taught). `arrange.py apply` validates it and builds `form_plan.json`,
`intake.json` and `blueprint_skeleton.json`, updates `budget.json`, and keeps
local history snapshots under `16_work/history/` (with `--default-form` as the
literal-tag fallback). `sketch_melody.py` prints melody data, breath
opportunities and prosody weights (memory only) and writes no file; cards print
once through `craft_cards.py show` and need no record.
The model writes `melody.json` (`melody/2`: pitches, named rhythm cells,
explicit rests). `author_fill.py` validates and prints `[phrase review]` and
`[mirror]` before writing `fill.json`; `--check` is optional. The model writes
`ins.json` (`ins/2`: named cells, section rules, `vocal_gaps`); `write_ins.py`
expands and checks the second voice. The compiler and inspector write
`song.abc`, its validation copy and the compact `report.json` with leap
locations, `behavior`, `style_audit`, observations, the folded `audit` HARD
rows and review questions; compile's `song.report.json` stays beside it.
`package_out.py` runs the brief and lyric gates and delivers the default slots;
local history is omitted unless requested.
Mechanical facts gate; craft cards, craft rows, behavior observations, style
targets, review questions and the mirror block are advice/reports, never gates.
Missing creative fields exit with a named fix; no tool inserts a default
pattern, rhythm, breath, form or tempo.

`brief.json` `mode: full_review` or `package_out.py --full-review` adds
`shape.json`, `plan.json`, `record.json`, `read_back.json` and the owner pages,
and runs `paper.py check`.

## Paper artifacts and sources (full review)

| Artifact | JSON | Page | Who writes it |
|---|---|---|---|
| Brief | `brief.json` | `brief.md` | interpreter |
| Shape | `shape.json` | `shape.md` | composer |
| Form plan | `form_plan.json` | — | composer |
| Plan | `plan.json` | — | composer |
| Record | `record.json` | `record.md` | composer |
| Read-back | `read_back.json` | `read_back.md` | composer |

`paper.py` owns the format: `init`, `add`, `scan-lyrics`, `form-plan`, `plan`,
`measure-readback`, `render`, `check`, `render-brief` and `check-brief`.
`check-brief` validates the brief schema, its assumed fields, its duration
ceiling against `budget.json`, its style ledger against the interpreter's own
source text, scheduled sections, anchored line ids, `where`/`why` rows and
assumptions before the composer starts. `package_out.py` always runs the same
gate before writing a zip. `check` resolves citations and the
form plan in full review; `check --craft` also compares the stated read-back
with the measured craft report. Plan agreement is a consistency check, not a
claim that the plan predicted the notes.

## The song folder

One song, one folder, fixed names. Default delivery carries `lyrics.txt`,
`source.json`, `lyrics_working.txt`, `brief.json`, `budget.json`,
`lyrics_scan.json`, `form_plan.json`, `intake.json`,
`blueprint_skeleton.json`, `melody.json`, `fill.json`, `song.abc`,
`song.validation.abc`, `report.json`, `provenance.json`, `15_trace.jsonl` and
`16_work/` (including `arrangement_options.json`, `arrangement.json`,
`ins.json` and local history snapshots). History is not packed in `out.zip` by
default. Full review adds the paper slots. The run also writes `input.txt`,
`style.txt`, `status.json` and `RUN.md`. Full lists:
`references/package.md`, `docs/ROLES.md` and `README.md`.

## Roles

Three roles are live:

- **Song** owns the run and the handoff. It never composes.
- **Interpreter** reads the paste and writes the brief.
- **Composer** reads the brief and writes the score and `out.zip`; in full
  review it also writes the shape, plan, record and read-back.

A **manager** (fans work out across song folders) is additive later and never
changes the live contracts.

## Hard gates

Mechanical facts block delivery: bar sums, syllable resolution, grid, range,
an optional chord/motif/repeat/group/tie that does not resolve, a bad meter or
section, an empty score, the two voices covering the same bars, the native
format, source words changed, an accepting trade for an over-ceiling length,
the brief memory gate and delivery hashes/report status, and any abc2midi
error or warning. The closed list is `references/gates.md`.
Bands, p50s, craft rows, prosody, audit rows and target comparisons are reports,
never gates.

## Reader split

- Default card and `--verbose`: technical. Bar count, errors, the section
  table, the shape evidence, folded audit rows.
- `--reviewer`: corpus bands, p50s and the owner's target comparison.
- `--json`: every measurement.

The composer does not read seeds, p50s or target bands while writing.

## Vocabulary

- **Brief** — the interpreter's reading, with key, maqam, meter, tempo, the
  owner's duration (optional bounds), the derived ceiling and the numbered
  lines.
- **Shape** (full review) — the page the owner hears: sections, bars, voice
  split, relations, anchors, cut.
- **Bayt** — one poem unit: sadr (first hemistich) and ajuz (second).
- **Anchor** (full review) — the opening, peak or return bar fixed before the
  fill.
- **Subtraction** — the pass that removes notes which only decorate.
- **Maqam** — the melodic mode; the score spells its degrees.
- **Form plan** — the section order and bar counts translated for the tools.
- **Assumed** — a parameter the interpreter chose in an unattended run, with
  its reason recorded in `assumptions`.

## Non-goals

No candidate selection (E6), no manager, no separate fill context, no audio
renderer, and no new musical gate, band or numeric threshold. Musical quality
stays frozen at the 0.3.21 plateau; 0.3.23 and 0.3.24 are format-correctness
releases; 0.3.25 is a lean unattended-runtime release and 0.3.26 is a small
quiet-stage, arrange-route and clock patch on 0.3.25.

## Datasets

`datasets/177_abc_lyrics_dataset_enriched.pkl` (177 rows, 24 columns) is the
enriched dataset of ABC scores, words, section maps, style prompts,
measurements and word/line alignments; see `datasets/README.md`. It is
reference/source material for example study, not an agent input, template or
gate, and no runtime script reads it.

## Where the design lives

The design record and migration notes are archived:
`docs/archive/DELIBERATION_paradigm_shift.md` and
`docs/archive/MIGRATION_NOTES.md`. The current release plan is
`docs/PLAN_0.3.26.md`; earlier plans, reviews, bug reports and evidence are
under `docs/archive/` (`docs/archive/PLAN_0.3.25.md` is the previous plan).
Live decisions are in `docs/DECISIONS.md`.
