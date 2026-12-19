# Context: abc-score-writer 0.3.x

One page for a fresh session after `PROGRESS.md`. The long design record is in
`docs/archive/DELIBERATION_paradigm_shift.md`; this page is the working summary.

## What 0.3.13 is

The tools count, expand, format and check; the model writes the small creative
choices. The default delivery loop goes from the saved lyrics to `out.zip`
using one compact `report.json`: `arrange.py options` computes the fit table
and the model writes `arrangement.json` (form, tempo, bars, trade) for
`arrange.py apply`; `sketch_melody.py` prints melody options only and the model
writes `melody.json` (`melody/2` pitches and named rhythm cells with explicit
breaths); the model writes `ins.json` (`ins/1` motif, answer and section map)
for `write_ins.py` to expand and check; `audit_score.py` reports HARD/FEEL rows
against `assets/benchmark_profile.json` as a report. The full-review paper
artifacts (`brief.md`, `shape.json`, `plan.json`, `record.json`, `read_back.json`
and their pages) are opt-in. There are no default targets, no default chords,
no hidden creative defaults and no similarity gate.

## The two failures this skill is fixing

The 0.3.2 run was 7:00 and sounded regular.

1. **Length is arithmetic.** Time = bars × beats ÷ tempo. The run made 147 bars
   at 84 BPM. The interpreter sets the tempo, runs `song_budget.py`, and writes
   the lyric's derived ceiling into the brief; a length conflict prints one
   `TRADE` card. The composer spends up to the accepted ceiling.
2. **Monotony is composition.** The run sang for 231 s without a rest, used few
   bar rhythms, and kept the oud under every vocal bar. The craft reports
   measure stop, height, return, second line and peak; they guide writing and
   never block delivery.

The numbers are evidence, not targets. They live in the metrics reference and
the decision log.

## The unattended run

The owner pastes lyrics and style into a session whose default agent is `song`,
then leaves. The run ends with `out.zip` and two return files.

```text
owner pastes lyrics + style
  -> song writes input.txt and status.json
  -> interpreter saves source lyrics, scans, runs the budget card and writes brief.json
  -> song gates the brief
  -> composer writes the score and out.zip
  -> song validates, verifies and writes RUN.md
  -> owner opens out.zip
```

`song` is a primary agent. `interpreter` and `composer` are subagents. The
parent passes paths, not file contents. The composer never reads `input.txt` or
`style.txt`.

## The default loop

```text
save lyrics -> scan + budget -> arrange options + model arrangement -> apply
-> melody options + model melody.json -> fill -> model ins.json + write_ins
-> compile -> report + audit -> package
```

`save_lyrics.py` saves the source and working copy. The scan reports syllables,
prosody weights, metre/foot cuts or free fallback and offered rhythm settings
(advice only). `arrange.py options` writes the fit table; the model writes
`arrangement.json`; `arrange.py apply` validates it and builds `form_plan.json`,
`budget.json`, `intake.json` and `blueprint_skeleton.json` (with
`--default-form` as the literal-tag fallback). `sketch_melody.py` prints the
melody options card and writes no file; the model writes `melody.json`
(`melody/2`: pitches, named rhythm cells, explicit rests). `author_fill.py`
expands and checks it; the model writes `ins.json` (`ins/1`: motif, answer,
section map); `write_ins.py` expands and checks the second voice; the compiler
and inspector write `song.abc`, its validation copy and the compact
`report.json`; `audit_score.py` prints the HARD/FEEL report; `package_out.py`
delivers the default slots. Mechanical facts gate; craft rows, FEEL rows and
style targets report. Missing creative fields exit with a named fix; no tool
inserts a default pattern, rhythm, breath, form or tempo.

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
`check-brief` validates the brief schema, its assumed fields, its duration and
its ceiling before the composer starts. `check` resolves citations and the
form plan in full review; `check --craft` also compares the stated read-back
with the measured craft report. Plan agreement is a consistency check, not a
claim that the plan predicted the notes.

## The song folder

One song, one folder, fixed names. Default delivery carries `lyrics.txt`,
`source.json`, `lyrics_working.txt`, `brief.json`, `budget.json`,
`lyrics_scan.json`, `form_plan.json`, `intake.json`,
`blueprint_skeleton.json`, `melody.json`, `fill.json`, `song.abc`,
`song.validation.abc`, `report.json`, `provenance.json`, `15_trace.jsonl` and
`16_work/` (including `arrangement_options.json`, `arrangement.json` and
`ins.json`). Full review adds the
paper slots. The run also writes `input.txt`, `style.txt`, `status.json` and
`RUN.md`. Full lists: `references/package.md`, `docs/ROLES.md` and `README.md`.

## Roles

Three roles are live:

- **Song** owns the run and the handoff. It never composes.
- **Interpreter** reads the paste and writes the brief.
- **Composer** reads the brief and writes the score and `out.zip`; in full
  review it also writes the shape, plan, record and read-back.

Two more are additive later: a **critic** (reads the score and writes a page)
and a **manager** (fans work out across song folders). Neither changes the live
contracts.

## Hard gates

Mechanical facts block delivery: bar sums, syllable resolution, grid, range,
an optional chord/motif/repeat/group/tie that does not resolve, a bad meter or
section, an empty score, the two voices covering the same bars, the native
format, source words changed, an accepting trade for an over-ceiling length,
and any abc2midi error or warning. The closed list is `references/gates.md`.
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

No candidate selection (E6), no critic, no manager, no separate fill context,
and no new musical gate, band or threshold.

## Datasets

`datasets/177_abc_lyrics_dataset_enriched.pkl` (177 rows, 24 columns) is the
enriched dataset of ABC scores, words, section maps, style prompts,
measurements and word/line alignments; see `datasets/README.md`. It is
reference/source material for example study, not an agent input, template or
gate, and no runtime script reads it.

## Where the design lives

The design record and migration notes are archived beside the 0.2.x log:
`docs/archive/DELIBERATION_paradigm_shift.md` and
`docs/archive/MIGRATION_NOTES.md`. The release plans are `docs/PLAN_0.3.13.md`
and the archived earlier plans. Live decisions are in `docs/DECISIONS.md`.
