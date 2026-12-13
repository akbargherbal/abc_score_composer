# Context: abc-score-writer 0.3.x

One page for a fresh session after `PROGRESS.md`. The long design record is in
`docs/archive/DELIBERATION_paradigm_shift.md`; this page is the working summary.

## What 0.3.x is

The model writes the music; the tools measure it. The composer works from a
brief and a shape, writes one sung bayt at a time, and delivers a song folder
with four owner pages. There are no default targets, no default chords and no
form built from lyric headers.

## The two failures this skill is fixing

The 0.3.2 run was 7:00 and sounded regular.

1. **Length is arithmetic.** Time = bars × beats ÷ tempo. The run made 147 bars
   at 84 BPM. The interpreter sets the tempo, runs `song_budget.py`, and writes
   the lyric's derived ceiling into the brief; the composer spends up to it.
2. **Monotony is composition.** The run sang for 231 s without a rest, used few
   bar rhythms, and kept the oud under every vocal bar. The five writing
   questions fix the stop, height, return, second line and peak.

The numbers are evidence, not targets. They live in `PROGRESS.md` and the
decision log.

## The unattended run

The owner pastes lyrics and style into a session whose default agent is `song`,
then leaves. The run ends with `out.zip` and two return files.

```text
owner pastes lyrics + style
  -> song writes input.txt and status.json
  -> interpreter writes lyrics.txt, style.txt and brief.json
  -> song gates the brief
  -> composer writes the score and out.zip
  -> song writes status.json done and RUN.md
  -> owner opens out.zip
```

`song` is a primary agent. `interpreter` and `composer` are subagents. The
parent passes paths, not file contents. The composer never reads `input.txt` or
`style.txt`.

## The composer loop

```text
brief -> scan -> shape -> form plan -> words -> write -> inspect -> read-back + record -> package
```

Scan the words before the shape so the machine sets each section's bar
budget. The shape comes before a note. The form plan is generated from the
shape and is mandatory; it re-scans, grows a short section and mirrors the
correction into the shape. The fill answers the five questions in `SKILL.md`
§5, then subtracts.

## Paper artifacts and sources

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
range and its ceiling before the composer starts. `check` resolves citations,
the form plan and the committed plan; `check --craft` also compares the stated
read-back with the measured craft report.

## The song folder

One song, one folder, fixed names. JSON is for tools; Markdown is for the
owner. The archive keeps the pipeline order with `00`–`14` prefixes. The run
also writes `input.txt`, `style.txt`, `status.json` and `RUN.md`. Full list:
`docs/ROLES.md` and `README.md`.

## Roles

Three roles are live:

- **Song** owns the run and the handoff. It never composes.
- **Interpreter** reads the paste and writes the brief.
- **Composer** reads the brief and writes the shape, the score, the record and
  the read-back.

Two more are additive later: a **critic** (reads the score and writes a page)
and a **manager** (fans work out across song folders). Neither changes the live
contracts.

## Hard gates

Only these block delivery: bar sums, syllable resolution, grid, range, an
optional chord/motif/repeat/group/tie that does not resolve, a bad meter or
section, an empty score, the two voices covering the same bars, the native
format, and any abc2midi error or warning. The closed list is
`references/gates.md`. Bands, p50s and target comparisons are reviewer view,
never gates.

## Reader split

- Default instructor card and `--verbose`: technical. Bar count, errors, the
  section table, the shape evidence.
- `--reviewer`: corpus bands, p50s and the owner's target comparison.
- `--json`: every measurement.

The composer does not read seeds, p50s or target bands while writing.

## Vocabulary

- **Brief** — the interpreter's reading, with key, maqam, meter, tempo, the
  owner's duration range, the derived ceiling and the numbered lines.
- **Shape** — the page the owner hears: sections, bars, voice split, relations,
  anchors, cut.
- **Bayt** — one poem unit: sadr (first hemistich) and ajuz (second).
- **Anchor** — the opening, peak or return bar fixed before the fill.
- **Subtraction** — the pass that removes notes which only decorate.
- **Maqam** — the melodic mode; the score spells its degrees.
- **Form plan** — the shape translated for the tools: order, bars, voice
  split, meter changes, copy/tag. No density or intensity.
- **Assumed** — a parameter the interpreter chose in an unattended run, with
  its reason recorded in `assumptions`.

## Non-goals

No candidate selection (E6), no critic, no manager, no separate fill context,
and no new musical gate, band or threshold in 0.3.3.

## Where the design lives

The design record and migration notes are archived beside the 0.2.x log:
`docs/archive/DELIBERATION_paradigm_shift.md` and
`docs/archive/MIGRATION_NOTES.md`. The release plans are
`docs/archive/PLAN_0.3.0.md`, `docs/archive/PLAN_0.3.1.md` and
`docs/archive/PLAN_0.3.3.md`. Live decisions are in `docs/DECISIONS.md`.
