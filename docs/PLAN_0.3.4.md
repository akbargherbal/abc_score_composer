# Implementation Plan — 0.3.4: the rhythm plan

**Date:** 2026-12-12
**Status:** approved by the owner's instruction "do what's right here and
necessary"; the 0.4.0 deferral in `PLAN_0.3.2.md` is not binding.
**Base:** `main` at `3eb0602`, `VERSION` 0.3.3
**Source:** the 0.3.3 claude.ai run (`PROGRESS.md`, "The 0.3.3 claude.ai run —
evaluated")
**One sentence:** code chooses how long every note lasts; the model chooses the
pitch.

---

## 0. In plain words

The 0.3.3 score passed every gate and still sounded dull. The cause is in the
package, not in the gates: the model wrote every duration by hand, from a
four-item table it made up (`compose.py`). Seven notes in ten were a second or
more; eight bar rhythms covered 108 bars.

Three sources name the same fix, and one of them is the research already in this
repo: the program builds the rhythm, the model writes pitch against it. This
release builds that.

It is not a taste gate. It does not ask the model to try harder. It removes the
decision.

---

## 1. What changes

- New `scripts/rhythm_plan.py`: reads the skeleton and the lyric weights, writes
  `rhythm_plan.json` — one cell of durations per bar and, per line, a `voc`
  template whose pitches are holes.
- New `assets/rhythm_cells.json`: the cell library, as data. Meters, syllable
  counts, tags (`plain`, `dotted`, `sync`, `held`). Tuning happens here, not in
  code.
- `author_fill.py` gains `--rhythm rhythm_plan.json --pitch`: the line string
  carries degrees only, and the planned beats are applied. The model cannot type
  a duration.
- `compile_abc.py --check-rhythm rhythm_plan.json`: the fill must match the plan
  bar for bar; a changed duration is an error naming the bar.
- New `scripts/rhythm_diff.py`: plan versus fill, slot by slot, plus the two
  numbers that failed (variety, long-note share). This is the evaluation
  instrument.
- `SKILL.md` §5 and `references/blueprint_schema.md` teach the pitch-only line.
- `package_out.py` packs the whole song folder under `work/` and writes a real
  `provenance.json`; each script appends one line to `trace.jsonl`.

---

## 2. Decisions

1. **Rhythm is code-owned from 0.3.4.** The model writes degrees. This reverses
   the 0.4.0 deferral; the owner made the call, and 0.3.2 is not a credible
   reference for scope.
2. **`fill.json` keeps its schema.** The plan changes the *input* to
   `author_fill.py`, not the compiled artifact. Existing fills still compile.
3. **The plan is deterministic.** Same lyrics, same skeleton, same plan. Seeded
   by line id, not by wall clock or `hash()`.
4. **The plan is tunable data.** Cells and section bias live in
   `assets/rhythm_cells.json`.
5. **Line ends are held, not cut.** A line's last bar uses a `held` cell, so the
   "Stop" rule is satisfied by the note, not by an inserted rest.
6. **The numbers are for the owner.** `rhythm_diff.py` reports variety and
   long-note share; neither becomes a gate. The cheap way to raise variety is
   random short notes.
7. **The pack is the record.** No chat export is read. A pack that cannot name
   its own cause is incomplete.

---

## 3. Workstreams

### W0 — baseline

Branch `release/0.3.4` from `main` at `v0.3.3` (or `main` if the tag waits).
Tag `pre-0.3.4`. Suite recorded. Checklist written here.

### W1 — the cell library and `rhythm_plan.py` (P0)

`assets/rhythm_cells.json`: for 4/4, syllable counts 1–8, at least three
non-held cells and one `held` cell per count. Every cell sums to 4 beats. No
duration below `1/2`. `held` means the last note is `3/2` or longer.

`scripts/rhythm_plan.py`:

```bash
python3 scripts/rhythm_plan.py --skeleton blueprint_skeleton.json \
  --intake intake.json --out rhythm_plan.json
```

- Read every bar's `@line:a-b` syllable range and the line's weights from
  `prosody_weight.weights`.
- Pick a cell: hard filter (sum, `held` only at line end, heavy syllable not on
  `1/2` if avoidable), then a deterministic rotation so no two adjacent bars in
  a section share a cell.
- Section bias: intro/outro `plain` and `held`; verse `plain` and `dotted`;
  chorus adds `sync`.
- Write `rhythm_plan/1` with `meta`, `sections`, `lines` (slots, cells, `voc`
  template), and `totals`.
- Print one line per section and a totals line.

**Done when:** every bar in the plan sums to its meter; the plan covers every
skeleton bar that carries a line; two runs give identical JSON; the 0.3.3
skeleton produces distinct cells in every line.

### W2 — pitch-only authoring (P0)

`author_fill.py --rhythm rhythm_plan.json --pitch --lines lines.json`:

- degrees only: `"1 2 b3 4"`, groups allowed `"(b3/2)"`;
- beats come from the plan; a degree count that does not match the plan's slots
  fails with the line and the slot number;
- the output is the same `fill.json` v1 rows as today.

`compile_abc.py --check-rhythm rhythm_plan.json` compares the fill to the plan:
same beats per slot, same rests, same bar sums; error `rhythm_changed` names the
bar.

**Done when:** the 0.3.3 fill, rewritten pitch-only from its own degrees,
reproduces itself; a one-beat edit fails `--check-rhythm` at that bar.

### W3 — the diff (P0)

`scripts/rhythm_diff.py --plan rhythm_plan.json --fill fill.json --report
song.report.json --out rhythm_diff.md`:

- per line: planned cells, written cells, slots changed;
- totals: bars, distinct rhythms, long-note share, held notes at line ends;
- one verdict line: `plan used` or `plan changed at N bars`.

**Done when:** the 0.3.3 fill shows `plan changed` everywhere (it was written by
hand), and a fill produced by W2 shows `plan used`.

### W4 — the pack (P1)

- `provenance.json`: skill version, `VERSION`, run id, input fingerprint (sha256
  of `lyrics.txt` + `style.txt`), and the scripts that ran.
- `trace.jsonl`: one line per script call — argv, version, input fingerprints,
  exit code, seconds. Appended by a small helper in `abc_common.py`.
- `package_out.py`: add `work/` for every file the agent wrote that is not a
  slot; require a non-empty `provenance.json`.

**Done when:** the 0.3.3 package, rebuilt with these, contains `compose.py` and
names it in the trace.

### W5 — docs and tests

`SKILL.md` §5 (write degrees, not durations), `references/blueprint_schema.md`
(the pitch-only form), `references/metrics.md` (the diff), `CHANGELOG.md`.
Tests: `tests/test_rhythm_plan.py`, `tests/test_rhythm_diff.py`,
`tests/test_pitch_only.py`, plus one contract test that `SKILL.md` no longer
shows a hand-typed duration in the authoring example.

### W6 — release

`VERSION` 0.3.4, SKILL frontmatter, dist, extracted suite, owner run on the same
brief and lyrics as the 0.3.3 run. Tag `v0.3.4` after that run.

---

## 4. Housekeeping

Branch `release/0.3.4`, baseline tag `pre-0.3.4`, release tag `v0.3.4`. One
checkpoint per workstream: C1 W1, C2 W2+W3, C3 W4, C4 W6. One commit per item,
pushed. `PROGRESS.md` in the same commit, three lines: last item, next item,
suite. Resume: fetch, read the git log and `PROGRESS.md`, run the suite, continue
at `Next`. No force-push, squash or rebase. If a push fails: say so, keep
committing, `git bundle` after each step.

Stop only for an open decision, a conflict with §2, an unfixable push, or the
release tag.

---

## 5. Out of scope

- Any new taste gate. The numbers stay reports.
- Melisma in the plan. v1 is one pitch per slot; groups stay hand-written and
  are reported as `changed`.
- Re-tuning `est_bars`.
- Changing the fill schema or the compiled ABC.

---

## 6. Definition of done

- [ ] `rhythm_plan.json` sums to the meter on every bar, is deterministic, and
      covers every sung bar of the 0.3.3 skeleton.
- [ ] A pitch-only line compiles through `author_fill.py --rhythm`.
- [ ] `--check-rhythm` fails on any hand-edited duration, naming the bar.
- [ ] `rhythm_diff.py` separates "plan used" from "plan changed".
- [ ] The pack contains the agent's own scripts and a non-empty `provenance`;
      a reader can name the cause with no chat log.
- [ ] Suite green with `abc2midi`, run twice; extracted `dist/` green.
- [ ] Changed docs pass the rot / contradiction / confusion read.
