# Context: abc-score-writer 0.3.x

One page for a fresh session after `PROGRESS.md`. The long design record is in
`docs/archive/DELIBERATION_paradigm_shift.md`; this page is the working summary.

## What 0.3.x is

The model writes the music; the tools measure it. The composer works from a
brief and a shape, writes one sung bayt at a time, and delivers a song folder
with four owner pages. There are no default targets, no default chords and no
form built from lyric headers.

## The loop

```text
brief -> shape -> form plan -> words -> write -> inspect -> read-back + record -> package
```

The shape comes before a note. The form plan is generated from the shape and is
mandatory. The fill works anchors first, then fills, then subtracts.

## Four paper artifacts

| Artifact | JSON | Page | Who writes it |
|---|---|---|---|
| Brief | `brief.json` | `brief.md` | interpreter |
| Shape | `shape.json` | `shape.md` | composer |
| Record | `record.json` | `record.md` | composer |
| Read-back | `read_back.json` | `read_back.md` | composer |

`paper.py` owns the format: `init`, `add`, `form-plan`, `render`, `check`.
`paper.py check` resolves citations only: every `serves` is a `-`, a `B#` or an
`R#`; every bar exists; the plan matches the shape.

## The song folder

One song, one folder, fixed names. JSON is for tools; Markdown is for the owner.
The archive keeps the pipeline order with `00`–`14` prefixes. Full list:
`docs/ROLES.md` and `README.md`.

## Roles

Two roles are live:

- **Interpreter** reads the request and writes the brief.
- **Composer** reads the brief and writes the shape, the score, the record and
  the read-back.

Two more are additive later: a **critic** (reads the score and writes a page)
and a **manager** (fans work out across song folders). Neither changes the two
live contracts.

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

- **Brief** — the interpreter's reading, with key, maqam, metre, tempo and the
  numbered lines.
- **Shape** — the page the owner hears: sections, bars, voice split, relations,
  anchors, cut.
- **Bayt** — one poem unit: sadr (first hemistich) and ajuz (second).
- **Anchor** — the opening, peak or return bar fixed before the fill.
- **Subtraction** — the pass that removes notes which only decorate.
- **Maqam** — the melodic mode; the score spells its degrees.
- **Form plan** — the shape translated for the tools: order, bars, voice
  split, metre changes, copy/tag. No density or intensity.

## Non-goals

No candidate selection (E6), no critic, no manager, no separate fill context,
and no new gate, band or threshold in this release.

## Where the design lives

The design record and migration notes are archived beside the 0.2.x log:
`docs/archive/DELIBERATION_paradigm_shift.md` and
`docs/archive/MIGRATION_NOTES.md`. The release plan is
`docs/PLAN_0.3.0.md` until it is archived at release.
