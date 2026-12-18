# 0.3.13 W1 one-cell experiment

**Cell freed:** second voice (`ins/1`, expanded and checked by `write_ins.py`).

**Status:** deterministic checks pass; live three-model run pending.

## What was tested deterministically

- `write_ins.py` has no pattern library. It reads `ins.json` and checks motif,
  answer, section coverage, maqam degrees, bar sums and the final outro rest.
- Missing `ins.json`, missing section, unknown section/cell/mode, bad degree,
  bad bar sum, missing density and a non-rest final outro bar each exit
  non-zero with a named section/bar fix and leave `fill.json` unchanged.
- Two different motif/answer pairs on the same skeleton produce different
  second-voice bars; the fixture pipeline compiles, validates, audits 8/8 FEEL
  rows and packages with `16_work/ins.json`.
- The fixture's `ins.json` is only a test input; it is not installed as a
  default.

## Live three-model check (pending)

The same-poem three-model run (Claude / DeepSeek / Nvidia, same style and
harness as `docs/BUG_REPORTS/evidence/v0312_three_models/`) was not run in the
implementation environment: there is no multi-model run harness here and no
Claude credential. The owner runs the three models independently as the
acceptance check in `docs/archive/E2E_0.3.13.md`.

Diagnostic to record when run:

- all mechanical gates pass in all three packages;
- second-voice bars are no longer clones and scores differ clearly;
- model token use stays near the v0.3.12 runs.

No similarity or token threshold is added to the skill, audit or gates. If the
scores stay the same, stop and inspect where a script still overrides the
model. If tokens jump, shrink the object and rerun W1. The comparison stays a
release diagnostic only.
