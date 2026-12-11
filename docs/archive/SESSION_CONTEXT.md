# Session context — v0.2.23 (corpus reuse) / package r2.5 (template)

## Content rot

This file is current-state, not a log. When a new understanding supersedes an
old one, replace or delete the old text; do not append a second version. If two
statements conflict, the older one goes. The changelog or decision log records
what changed; the body records what is true now.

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

`docs/ai_tools_principles.md` — the charter:

- tools count, calculate, check syntax and prevent hallucination; they do not
  impose taste or a formula for beauty;
- a hard gate is allowed only for a **closed, exhaustive** reference (notation,
  syntax, arithmetic), not for a taste band derived from a small sample;
- statistics from liked works are for the **human reviewer**, not passed to the
  agent as a target.

The four tests: costly error if absent? / is the reference exhaustive? / can an
expert break it and still be right? / is it a liked-work statistic handed to the
agent? A "yes" on the second and "no" on the third are required for a gate.

## Current state (0.2.23)

**Corpus reuse audit.** The owner's 670-song, 4–5/5-star Arabic pop corpus is
**source material**. Copying, adapting, remixing and reusing it are allowed and
encouraged. Provenance is a receipt, not a warning; there is no originality
gate. The skill makes the corpus visible: intake prints a `CORPUS` line and
optional `SEED` phrases from the shipped phrase bank (`--seeds 3` by default,
`--seeds 0` opts out); `scripts/corpus_use.py list|show|import|record` retrieves
and records material; `meta.provenance` carries what was used into the optional
`07_provenance.json`. The target form is behind `--reviewer` only. The source
matcher (`novelty_check.py`) is neutral and reviewer-only (`--sources`); the
composer card has no similarity warning.

**Native ABC (0.2.22).** `song.abc` uses paired `V:` groups, one music line per
voice, 1–4 bars per line, `M:` fields for meter changes, plain `|` and no `]`.
The compiler appends a final full-bar rest when needed and reports
`native.stop_bars`, `native.file_bars` and `native.file_seconds`.
`song.validation.abc` is auxiliary and keeps the lyric `w:` rows. The composer's
fill/Blueprint grammar is unchanged.

**P0 contract (0.2.21).** The composer chooses the tempo, meter, form, melody,
rhythm, rests and instrumental writing. Intake writes a neutral tempo
placeholder and reports the duration window and the non-vocal share; it does not
choose the tempo or cap the share. There are no default targets. A range is a
gate only when the owner sets `meta.vocal_range`. Hard gates are technical: bar
sums, syllables, grid, `bad_*` syntax, `voice`/`bar_count`, `abc2midi`,
`DURATION unrepresentable`.

History is in `CHANGELOG.md` and `PROGRESS.md`, not here.

**Not implemented yet.** `docs/DELIBERATION_paradigm_shift.md` proposes an
interpreter → brief → shape → score pipeline. 0.2.23 still runs the one-shot
`intake → fill → compile → inspect → package` loop; a debug session tests the
current skill, not the proposed pipeline.

## What the session checks

The claims above are **claims, not evidence**. `preflight.py` reports leftovers
(for example `target_loaded: true`, a stale `craft_thresholds.json`, or null
fields in `measure.py`) as `defects`; record them and continue — they are part
of what is being debugged.

## Session workflow

- Inputs: `inputs/brief.txt` (required; the raw lyrics + style, not the
  interpreter's brief), `inputs/reference.abc` (optional),
  `inputs/baseline/` (optional previous run).
- **Phase 0 — preflight.** Run `preflight.py`. `fatal` stops; `defects` are
  recorded and the session continues. Record the composer model from
  `.opencode/agents/composer.md`, not from a prompt.
- **Pick one mode** from `PLAN.md`:
  - `DIAGNOSE` (default): one clean composer run, no treatment. The composer
    gets the brief and the local skill only; the reference is for the
    facilitator's measurement, not the composer's context. This is a session
    design choice, not a copying ban.
  - `TEST`: one clean composer run with exactly one treatment (T1–T4), only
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
2. `docs/DELIBERATION_paradigm_shift.md` — current design thinking; not
   implemented in 0.2.23.
3. `docs/ai_tools_principles.md` — the charter.
4. `docs/charter_audit.md` — what was taste, what was technical, what P0 removed.
5. `docs/skill_md_rot_audit.md` — why `SKILL.md` is short now.
6. `docs/P0_CHECKPOINT.md` — rollback and provenance.
7. `sessions/from_the_end/P0_RESULT.md` — the prior free run, context only, not
   a target.
8. `docs/DEBUG_SESSION_TEMPLATE.md` — the template and protocol. Inside the
   template: `sessions/from_the_end/FACILITATOR_PROMPT.md`, `PROTOCOL.md`,
   `PLAN.md`, `LOG.md`, `DEBUG_REPORT.md`.

## What not to do

- No new threshold, band or gate.
- **Reuse is allowed.** Do not treat a copied or adapted reference phrase as a
  failure. Record it; provenance is a receipt. The test is whether the
  composer's choices serve the brief, not whether the notes are original.
- No skill edits by the composer; the facilitator may edit
  `references/vocal_craft.md` only for T2.
- No rescue, no polling, no composing, no manual `out.zip`. Polling races the
  composer (record `RACE`); fixing its `fill.json` invalidates the diagnosis.
- No `subagent` follow-ups for questions. They return immediately and queue;
  only the first answer arrives. Freeze with `freeze.py`, then use one `ask.py`
  command per question. Record `INTERROGATION-QUEUE` if you slip.
- No "the ear rejects/accepts" from the facilitator; the owner judges.
- No "the model is the ceiling" before a clean run, a frozen audit, a full
  interrogation, and an empty tool/doc/schema/feedback column.
- One composer run, many questions. If the next step cannot change the
  diagnosis, report **inconclusive** and stop.

## Protocol (r2.5)

- **Preflight:** `preflight.py` checks the clean run directory, the prompt
  contract and `abc2midi`; `fatal` stops, `defects` are recorded.
- **Freeze:** `freeze.py` refuses without a completed `out.zip` and the six
  artifacts; it writes `freeze.json`.
- **Interrogate:** `ask.py` refuses without a matching `freeze.json`; one
  blocking question per command.
- **Audit the process:** `snags_lint.py` writes `SNAGS_AUTO.md` from the
  facilitator session (`SPAWN-MULTIPLE`, `POLLING`, `STATUS-QUESTION`,
  `EARLY-QUESTION`, `FREEZE-EARLY`, `FREEZE-MISSING`, `QUESTION-COUNT`).
- **Template:** `docs/templates/abc-debug-template-0.2.23.zip`, package r2.5.
  Details: `docs/DEBUG_SESSION_TEMPLATE.md`.
