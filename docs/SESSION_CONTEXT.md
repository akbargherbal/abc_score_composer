# Session context — v0.2.21 (P0) / start here

## The idea

We are **debugging the skill**, not composing for its own sake. The
**facilitator** (the primary agent) manages a **composer subagent**: it gives
the brief, watches the run, measures with the skill's own tools, and reports
where the skill fails. The **owner** is the judge. The facilitator does not
compose and does not edit the skill (with one approved exception: variable B
may add a worked example to `vocal_craft.md`).

## The governing document

`docs/ai_tools_principles.md` — the charter. It says:

- tools count, calculate, check syntax and prevent hallucination; they do not
  impose taste or a formula for beauty;
- a hard gate is allowed only for a **closed, exhaustive** reference (notation,
  syntax, arithmetic), not for a taste band derived from a small sample;
- statistics from liked works are for the **human reviewer**, not passed to the
  agent as a target.

The four tests: costly error if absent? / is the reference exhaustive? / can an
expert break it and still be right? / is it a liked-work statistic handed to the
agent? A "yes" on the second and "no" on the third are required for a gate.

## Where 0.2.21 came from

- `docs/charter_audit.md` — the audit of v0.2.20: `SHARE_MAX = 0.20`,
  `TEMPO_DEFAULTS` / `TEMPO_FLOORS` and the down-only walk, the default targets,
  the duration window, and the target-profile statistics were taste
  constraints, not technical ones.
- `docs/skill_md_rot_audit.md` — `SKILL.md` was 1,271 words with duplicated
  rules and stale text; P0 rewrote it to 894 words, one home per rule, plus a
  contract test (`tests/test_skill_md_contract.py`).
- `docs/P0_CHECKPOINT.md` — the rollback point and exactly what P0 touched.
- `docs/P0_RESULT.md` — a **prior experiment on one score**, not your new
  score's target. The free composer chose 72 BPM / 144 bars / 240 s / 16.7%
  non-vocal, but was more monotonous than v0.2.20: a 200 s unbroken vocal, the
  instrument under every vocal bar, 11 distinct bar rhythms. The tool was not
  the bottleneck; the model's choices were.

## What 0.2.21 does

- The composer chooses the tempo, meter, form, melody, rhythm, rests and
  instrumental writing.
- Intake writes a neutral tempo placeholder and reports the duration window and
  the non-vocal share; it does not choose the tempo or cap the share.
- There are no default targets. A range is a gate only when the owner sets
  `meta.vocal_range`.
- Hard gates are technical: bar sums, syllables, grid, `bad_*` syntax,
  `voice`/`bar_count`, `abc2midi`, `DURATION unrepresentable`.

## Session workflow

- Inputs: `inputs/brief.txt` (required), `inputs/reference.abc` (optional),
  `inputs/baseline/` (optional previous run).
- Phase 0: confirm the copy is 0.2.21 — skeleton `targets={}`,
  `vocal_range=None`, and `tempo_placeholder=True` when the brief has no tempo;
  no 66/110 is forced.
- Pick **one** variable from `PLAN.md` (A-E); one composer run; measure with
  `measure.py`; no new gate; the ear decides.
- `FACILITATOR_PROMPT.md` is the prompt; `PROTOCOL.md` the rules; `LOG.md` the
  record; `PLAN.md` the variable.

## Reading order

1. **This file.**
2. `docs/ai_tools_principles.md` — the charter.
3. `docs/charter_audit.md` — what was taste, what was technical, what P0 removed.
4. `docs/skill_md_rot_audit.md` — why `SKILL.md` is short now.
5. `docs/P0_CHECKPOINT.md` — rollback and provenance.
6. `docs/P0_RESULT.md` — the prior free run (context only, not a target).
7. `sessions/from_the_end/FACILITATOR_PROMPT.md` — the prompt to run.
8. `sessions/from_the_end/PROTOCOL.md`, `PLAN.md`, `LOG.md` — the session.

## What not to do

- No new threshold, band or gate.
- No copy of the reference's notes; the test is a fresh setting.
- No composer edits to the skill; the facilitator may edit
  `references/vocal_craft.md` only for B.
- One variable, one run. If nothing moves, report the ceiling and stop.
