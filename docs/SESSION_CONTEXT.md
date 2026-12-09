# Session context — v0.2.22 (native ABC) / package r2.4 (template)

## The idea

We are **debugging the skill**, not composing for its own sake and not grading
the composer. The **facilitator** (the primary agent) instruments one composer
run: it gives the brief, freezes the artifacts, reads every file the composer
wrote, interrogates the composer, and reports what in the skill — instructions,
workflow, schema, tools or feedback — caused or allowed the failure. The
**owner** is the judge. The facilitator does not compose, does not rescue a
stalled composer, and does not edit the skill (with one approved exception:
treatment T2 may add a worked example to `vocal_craft.md`).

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

## Where 0.2.22 came from

- The downstream arabmaqamrock parser rejected the v0221 score at
  `group 1, Ins: expected V: Ins`: the compiler wrote one `V:` per section and
  then several music lines, not paired 1–4-bar voice groups.
- The Ins voice ended on a note, not a full-bar rest, so the runtime had no
  clean stop signal; three of four takes ran to the cap.
- 0.2.22 changes the serializer: native paired groups, `M:` meter fields, the
  native duration set, and a default final full-bar rest. The composer's
  fill/Blueprint grammar is unchanged.
- The native layout is a closed-format hard gate; the stop bar is a default
  plus a soft report, and the inspector excludes it from musical metrics.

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
  instrument under every vocal bar, 11 distinct bar rhythms. That run did not
  establish a tool cause; it is one observation, not a verdict for your
  session.

## What 0.2.22 adds

- `song.abc` is the native paired-voice layout; `song.validation.abc` is
  auxiliary and keeps the lyric `w:` rows.
- The compiler appends a final full-bar rest when needed and reports
  `native.stop_bars`, `native.file_bars`, `native.file_seconds`.
- No new musical rule, threshold, band or target is imposed on the composer.

## What 0.2.21 claims

- The composer chooses the tempo, meter, form, melody, rhythm, rests and
  instrumental writing.
- Intake writes a neutral tempo placeholder and reports the duration window and
  the non-vocal share; it does not choose the tempo or cap the share.
- There are no default targets. A range is a gate only when the owner sets
  `meta.vocal_range`.
- Hard gates are technical: bar sums, syllables, grid, `bad_*` syntax,
  `voice`/`bar_count`, `abc2midi`, `DURATION unrepresentable`.

The session **checks** these claims; a claim is not evidence. `preflight.py`
reports leftovers (for example `target_loaded: true`, a stale
`craft_thresholds.json`, or null fields in `measure.py`) as `defects`; record
them and continue — they are part of what is being debugged.

## Session workflow

- Inputs: `inputs/brief.txt` (required), `inputs/reference.abc` (optional),
  `inputs/baseline/` (optional previous run).
- **Phase 0 — preflight.** Run `preflight.py`. `fatal` stops; `defects` are
  recorded and the session continues. Record the composer model from
  `.opencode/agents/composer.md`, not from a prompt.
- **Pick one mode** from `PLAN.md`:
  - `DIAGNOSE` (default): one clean composer run, no treatment. The composer
    gets the brief and the local skill only; the reference is for the
    facilitator's measurement, not the composer's context.
  - `TEST`: one clean composer run with exactly one treatment (T1-T4), only
    after a `DIAGNOSE` report names the cause the treatment targets.
  - `STOP`: no run; write the report from existing evidence.
- **Run clean.** One composer run. Spawn it, end the turn, wait for the
  `<background-result kind="subagent">` message. Do not poll, do not read the
  run directory, do not send the missing workflow. A stall is evidence.
- **Freeze, audit, interrogate.** Hash the files; read every file the composer
  wrote, including helper scripts. Ask at least eight questions with **one
  blocking `opencode run --session <id> --agent composer --format json
  "<question>"` command per question**. The command returns when the composer
  finishes; record the answer, then run the next. The `subagent` tool is for
  the initial spawn only. Using `subagent` follow-ups queues them; record
  `INTERROGATION-QUEUE` as a process defect.
- **Classify.** Contradiction ledger and root-cause table. `model-choice` only
  after tool/doc/schema/feedback causes are ruled out with evidence.
- **Report.** `DEBUG_REPORT.md`: observed / explained / unresolved. No ear
  verdict. The owner listens.

## Reading order

1. **This file.**
2. `docs/ai_tools_principles.md` — the charter.
3. `docs/charter_audit.md` — what was taste, what was technical, what P0 removed.
4. `docs/skill_md_rot_audit.md` — why `SKILL.md` is short now.
5. `docs/P0_CHECKPOINT.md` — rollback and provenance.
6. `docs/P0_RESULT.md` — the prior free run (context only, not a target).
7. `sessions/from_the_end/FACILITATOR_PROMPT.md` — the prompt to run.
8. `sessions/from_the_end/PROTOCOL.md` — the authority.
9. `sessions/from_the_end/PLAN.md`, `LOG.md`, `DEBUG_REPORT.md` — the session.

## What not to do

- No new threshold, band or gate.
- No copy of the reference's notes; the test is a fresh setting.
- No skill edits by the composer; the facilitator may edit
  `references/vocal_craft.md` only for T2.
- No rescue, no polling, no composing, no manual `out.zip`. Polling races the
  composer (record `RACE`); fixing its `fill.json` invalidates the diagnosis.
- No `subagent` follow-ups for questions. They return immediately and queue;
  only the first answer arrives. r2.4: freeze with `freeze.py`, then use one
  `ask.py` command per question. Record `INTERROGATION-QUEUE` if you slip.
- No "the ear rejects/accepts" from the facilitator; the owner judges.
- No "the model is the ceiling" before a clean run, a frozen audit, a full
  interrogation, and an empty tool/doc/schema/feedback column.
- One composer run, many questions. If the next step cannot change the
  diagnosis, report **inconclusive** and stop.

## Packages r2-r2.4 (2026-12-08)

The earlier package was a one-run A/B test: it asked whether one treatment
moved two of fourteen metrics toward the reference, and allowed "the model is
the ceiling" after one run. In two logs that produced an evaluator, not a
debugger: no post-run questions, no audit of the composer's helper scripts, a
mid-run rescue in one session, and a verdict written before the composer
returned in the other. Package r2 replaces the scorecard with a diagnostic
protocol: one clean run, a freeze, an artifact audit, an interrogation, a
contradiction ledger, and a root-cause table.

Package r2.2 fixes the interrogation queue. A DIAGNOSE session sent nine
questions with the `subagent` tool; it returns immediately, so OpenCode queued
the follow-ups and only Q1 answered. Phase I now uses the native blocking CLI:
one `opencode run --session <id> --agent composer --format json "<question>"`
per question. The command does not return until the composer answers, so the
next question cannot queue behind it. The `subagent` tool is for the initial
spawn only. A queue is recorded as `INTERROGATION-QUEUE`, a process defect, not
a skill finding. `preflight.py` also checks the prompt contract (the native
transport above) and that the `opencode` CLI is on PATH; if a future package
edit removes them, preflight fails with `PROMPT-CONTRACT` or
`OPENCODE-CLI-MISSING` instead of starting an unsafe session.

Package r2.3 cleans the shipped template: it removes author-local paths,
prior-run metrics, and repository history; fixes the `craft_thresholds` version;
and aligns `PLAN.md` with the native transport.

Package r2.4 makes the protocol mechanical. `preflight.py` fails on a non-empty
run directory and records `abc2midi`; `freeze.py` refuses without a completed
`out.zip` and the six artifacts; `ask.py` refuses without a matching
`freeze.json`; `snags_lint.py` audits the facilitator session for
`SPAWN-MULTIPLE`, `POLLING`, `STATUS-QUESTION`, `EARLY-QUESTION`,
`FREEZE-EARLY`, `FREEZE-MISSING` and `QUESTION-COUNT`. The trigger was the r2.3
nahawand facilitator: four spawn calls, polling, a status question, and Q1
before the composer finished. The kurd session waited and had no session snags.

The source session notes above
retain the r2.2 history.

The evidence and the rationale are in the main repo's
`docs/DEBUG_SESSION_TEMPLATE.md`; the bug report is in the main repo at
`sessions/from_the_end/bug_reports/session_protocol_bug.md`.
