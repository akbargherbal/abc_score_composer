# Context: abc-score-writer 0.3.x

One page for a fresh session after `PROGRESS.md`. The long design record is in
`docs/archive/DELIBERATION_paradigm_shift.md`; this page is the working summary.

## What 0.3.16 is

The tools count, expand, format and check; the model writes the small creative
choices; the independent read-only judge writes one owner page after
packaging. The default delivery loop goes from the saved lyrics to `out.zip`
using one compact `report.json`: `arrange.py options` computes the fit table
from the poem's own section and line map and the model writes
`arrangement.json` (form, tempo, per-line `line_bars` maps, trade) for
`arrange.py apply`; meter is required and 2/4 is as normal as 4/4; the owner
maximum is the one hard clock ceiling, tracked once in `budget.json` and copied
to the brief, with the lyric window informational. `sketch_melody.py` prints
melody options and the short craft cards; `arrange.py options` and
`SKILL.md` point to the meter/tempo, chorus-lift and second-voice cards. The
model writes `melody.json` (`melody/2` pitches, named rhythm cells, explicit
rests) and `ins.json` (`ins/2` named cells, section rules and `vocal_gaps`
answers) for `write_ins.py`, and records card answers or departure reasons in
`16_work/craft_decisions.json`; cards are expected craft standards, not gates
or templates. `check-brief` checks the source style ledger, schedule and
anchors mechanically and `package_out.py` always runs it. `audit_score.py`
reports HARD rows and an `OBSERVATIONS (not targets)` block with no pass
certificate; the four style behavior keys are observation-only, with no
default number and no `below` verdict. Mechanical repairs cover verbatim words
and `Lyrics:` tags, `paper.md` row recovery, `corpus_use.py init`, one clock
including the 1.0 s audit margin, named missing-maqam and budget messages,
fixed menu construction and step-local contract keys. The independent judge
runs automatically after verify, writes `judge.md` beside `out.zip` and never
inside the zip, and never blocks delivery or `done`; it has no numeric score,
grade, gate or target, and its Compliance, Craft and Ear sections stay
separate. Delivery integrity is mechanical: verbatim `input.txt`, history
copies under `16_work/history/`, section ids kept in runtime ABC comments, and
`song_state.py verify` re-hashes every zip member and report. One optional
plain composer review note (`16_work/revision.md`) sits before packaging. The
full-review paper artifacts remain opt-in. There are no default targets, no
default chords, no hidden creative defaults and no taste, similarity or corpus
gate. The plan is `docs/PLAN_0.3.16.md`.

## The two failures this skill is fixing

The 0.3.2 run was 7:00 and sounded regular.

1. **Length is arithmetic.** Time = bars × beats ÷ tempo. The interpreter sets
   the tempo, runs `song_budget.py --max-seconds <owner max>`, and writes the
   owner ceiling into the brief; the lyric window is informational only. A
   length conflict prints one `TRADE` card. Lines have their own bar counts
   (`line_bars` maps), instrumental bars count in the total, and the composer
   spends up to the accepted ceiling.
2. **Monotony is composition.** The run sang for 231 s without a rest, used few
   bar rhythms, and kept the oud under every vocal bar. The craft reports
   measure stop, height, return, second line and peak; they guide writing and
   never block delivery.

The numbers are evidence, not targets. They live in the metrics reference and
the decision log.

## The unattended run

The owner pastes lyrics and style into a session whose default agent is `song`,
then leaves. The run ends with `out.zip`, `judge.md` beside it when the judge
writes it, and the two return files.

```text
owner pastes lyrics + style
  -> song writes input.txt and status.json
  -> interpreter saves source lyrics, scans, runs the budget card and writes brief.json
  -> song gates the brief
  -> composer writes the score and out.zip
  -> song validates and verifies
  -> judge reads the package read-only and writes judge.md beside out.zip
  -> song records the judge outcome, writes status.json done and RUN.md
  -> owner opens out.zip (and judge.md when present)
```

`song` is a primary agent. `interpreter`, `composer` and `judge` are
subagents. The parent passes paths, not file contents. The composer never
reads `input.txt`, `style.txt` or `judge.md`. A missing or failed judge page is
recorded in `status.json`/`RUN.md` and never blocks delivery.

## The default loop

```text
save lyrics -> scan + budget -> arrange options + cards + model arrangement
-> apply -> melody cards + model melody.json -> fill -> second-voice card +
model ins.json + write_ins -> compile -> report + audit -> optional revision.md
-> package -> read-only judge.md beside out.zip
```

`save_lyrics.py` saves the source and working copy. The scan reports syllables,
prosody weights, metre/foot cuts or free fallback and offered rhythm settings
(advice only). `arrange.py options` writes the fit table with per-line maps;
the model writes `arrangement.json`; `arrange.py apply` validates it and builds
`form_plan.json`, `budget.json`, `intake.json` and `blueprint_skeleton.json`
with the same map and history snapshots (with `--default-form` as the
literal-tag fallback). `sketch_melody.py` prints melody cards pointing to
`assets/craft_cards.json` and writes no file; the model writes `melody.json`
(`melody/2`: pitches, named rhythm cells, explicit rests) and records card
answers or departure reasons in `16_work/craft_decisions.json`. `author_fill.py`
expands and checks it; the model writes `ins.json` (`ins/2`: named cells,
section rules, `vocal_gaps`); `write_ins.py` expands and checks the second
voice and saves the previous fill under `16_work/history/`; the compiler and
inspector write `song.abc`, its validation copy and the compact `report.json`
with leap locations, `behavior` and observation rows; the audit prints HARD
rows and `OBSERVATIONS (not targets)` plain numbers (the full-bar and in-bar
answer ratios are separate). `package_out.py` runs the brief gate and delivers
the default slots. Mechanical facts gate; craft cards, craft rows, behavior
observations, leap observations, style targets, the optional review note and
the read-only judge page are advice/reports, never gates. Missing creative
fields exit with a named fix; no tool inserts a default pattern, rhythm,
breath, form or tempo.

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
`ins.json`, `craft_decisions.json`, history snapshots and optional
`revision.md`). The judge writes `judge.md` beside `out.zip`, never inside the
zip. Full review adds the paper slots. The run also writes `input.txt`,
`style.txt`, `status.json` and `RUN.md`. Full lists: `references/package.md`,
`docs/ROLES.md` and `README.md`.

## Roles

Four roles are live:

- **Song** owns the run and the handoff. It never composes.
- **Interpreter** reads the paste and writes the brief.
- **Composer** reads the brief and writes the score and `out.zip`; in full
  review it also writes the shape, plan, record and read-back. It may write one
  optional plain review note before packaging; no report row is a gate.
- **Judge** reads the finished package read-only after packaging and writes one
  `judge.md` page beside `out.zip` for the owner. It has no numeric score,
  grade, gate or target, never edits the score or feedback to the composer, and
  never blocks delivery or `done`.

A **manager** (fans work out across song folders) is additive later and never
changes the live contracts.

## Hard gates

Mechanical facts block delivery: bar sums, syllable resolution, grid, range,
an optional chord/motif/repeat/group/tie that does not resolve, a bad meter or
section, an empty score, the two voices covering the same bars, the native
format, source words changed, an accepting trade for an over-ceiling length,
the brief memory gate and delivery hashes/report status, and any abc2midi
error or warning. The closed list is `references/gates.md`.
Bands, p50s, craft rows, prosody and target comparisons are reports, never
gates.

## Reader split

- Default card and `--verbose`: technical. Bar count, errors, the section
  table, the shape evidence.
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
renderer, and no new musical gate, band or numeric threshold. The judge is a
read-only owner page, not a gate or a ruler.

## Datasets

`datasets/177_abc_lyrics_dataset_enriched.pkl` (177 rows, 24 columns) is the
enriched dataset of ABC scores, words, section maps, style prompts,
measurements and word/line alignments; see `datasets/README.md`. It is
reference/source material for example study, not an agent input, template or
gate, and no runtime script reads it.

## Where the design lives

The design record and migration notes are archived beside the 0.2.x log:
`docs/archive/DELIBERATION_paradigm_shift.md` and
`docs/archive/MIGRATION_NOTES.md`. The current release plan is
`docs/PLAN_0.3.16.md`; `docs/PLAN_0.3.14.md` records the 0.3.14/0.3.15
repair, and earlier plans are archived. Live decisions are in
`docs/DECISIONS.md`.
