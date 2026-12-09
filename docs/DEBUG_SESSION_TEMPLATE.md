# Debug session template (0.2.23, package r2.5)

A generic, self-contained workspace for **debugging** abc-score-writer 0.2.23
on any score. It contains no run artifacts for your score and no previous
session; you add the brief and, if you have one, a reference and/or a baseline.

Package r2 (2026-12-08) replaces the old one-run A/B scorecard with a
**diagnostic/interrogation** protocol. The facilitator runs one composer,
freezes the artifacts, audits every file the composer wrote, interrogates the
composer, and classifies what in the skill caused or allowed the failure. The
owner listens and judges the ear.

Package r2.2 fixes the **interrogation queue**: Phase I uses the native,
blocking `opencode run --session <id> --agent composer --format json
"<question>"` command, one per question. The `subagent` tool is for the initial
spawn only. Sending several `subagent` follow-ups queues them; the session
records that as `INTERROGATION-QUEUE`, a process defect, not a skill finding.

Package r2.4 adds **mechanical gates** around the protocol: a clean run
directory at preflight, `freeze.py` before any question, `ask.py` as the only
interrogation transport, and `snags_lint.py` for the process ledger.

Package r2.5 rebuilds the inner skill for 0.2.23: the corpus reuse audit
names the owner's 670-song selection as source material, adds visible corpus
pointers, default seeds, `corpus_use.py`, `meta.provenance`, a neutral
source matcher, and reviewer-only `--sources`. The composer and facilitator
prompts invite reuse and ask "what did you reuse?".

## The file

| item | value |
|---|---|
| Archive | `docs/templates/abc-debug-template-0.2.23.zip` |
| SHA-256 | `64590bc13746680d5c4f70ec1985aa76e8e000ca44985e9fe5883538da41b23f` |
| Size | 805,046 bytes (~0.77 MB) |
| Inner folder | `abc-debug-template-0.2.23/` |
| Skill version inside | **0.2.23** (corpus reuse audit + native ABC) |
| Package revision | **r2.5** (rebuilt 2026-12-09) |

Verify after download:

```bash
sha256sum docs/templates/abc-debug-template-0.2.23.zip
# 64590bc13746680d5c4f70ec1985aa76e8e000ca44985e9fe5883538da41b23f
```

## Why r2 exists

Two v0.2.21 sessions (`nahawand-tarab-symphonic-metal`,
`maqam-kurd-symphonic-metal`) exposed a design failure in the old package. The
prompt asked for a one-run treatment test with a "report the ceiling; stop"
exit; `PROTOCOL.md` asked for a debug session with one neutral question, no
verdict on one run, and the owner as judge. The facilitator followed the
prompt:

- **no post-run question to the composer** in either session;
- **no read of `references/vocal_craft.md`** in either session;
- **no read of the composer's helper scripts** (`make_score.py`,
  `draft_lines.py`, `add_ins.py`);
- **polling** (`ls`, `sleep`, `ps`) despite the subagent tool's "do not poll"
  warning;
- in nahawand, a **mid-run rescue**: the facilitator gave the exact
  `author_fill.py` command and a degree-string example, then told the composer
  how to fix `[bad_fill]`;
- in kurd, a **manual `out.zip` and a verdict at 08:54:52**, before the
  composer's background result at 08:55:02;
- in nahawand, **"the ear rejects"** without the owner listening.

The composer's own reports contained the causes: "Reports left as reports …
not hard gates, so I did not patch them"; "residual report-only flags"; and an
intake section bug the composer worked around with `form_plan.json`. None was
interrogated.

r2 changes the unit of work from "one treatment" to "one failure mode" and
makes the audit and the interrogation mandatory.

## Why r2.2 exists

A DIAGNOSE session (`nahawand_debug`) sent nine questions with the `subagent`
tool. The tool returns immediately, so OpenCode queued the follow-ups: Q1
answered, Q2-Q9 waited behind it, and the interrogation stalled. The earlier
package already said "one per turn"; the facilitator still sent them because it
could keep acting while the child ran. A second session repeated it on r2.1
(`session-e90aa765-0414-4580-93fe-27c8a560a400.json`); the bug report is
`sessions/from_the_end/bug_reports/session_protocol_bug.md`.

r2.2 removes the asynchronous path from Phase I:

- Phase R uses `subagent` once, to spawn the composer.
- Phase I uses `opencode run --session <id> --agent composer --format json
  "<question>"`; the command blocks until the composer answers.
- One command per question; read the `text` events; record; then run the next.
- Do not use `subagent` with a `sessionID` for a question.

A queue is recorded as `INTERROGATION-QUEUE` under "Process defects", not as a
skill finding. The same precision is applied to the run: wait for the
`<background-result kind="subagent">` message, not a vague "background result".

## Why r2.3 exists

r2.3 is a template cleanup; the r2.2 transport is unchanged. It removes the
author-local `.git` history, `P0_CHECKPOINT.md` (absolute paths and a stale
hash), and `P0_RESULT.md` (a prior run's metrics and a "ceiling" verdict). It
adds `docs/PROVENANCE.md`, fixes the `craft_thresholds.json` version to 0.2.21,
and aligns `PLAN.md` with the native transport. Preflight now checks `PLAN.md`
too, so a one-`subagent`-per-turn instruction fails with `PROMPT-CONTRACT`.

## Why r2.4 exists

The r2.3 SNAGS verification showed that the nahawand session's extra process
defects were the facilitator's, not the composer's:

- four `subagent` spawn calls (18:14:29, 18:14:40, 18:14:49, 18:15:00);
- polling the run directory from 18:15:00 to 18:25:26;
- a status question through `subagent` with a `sessionID` at 18:15:25;
- Q1 sent at 18:16:48, before the composer's result at 18:26:34;
- a partial `sha256sum` at 18:16:34/18:16:39.

The kurd session spawned once, waited 7m12s, and delivered normally. The
composer was silent for 6m21s there; silence is not a stall.

r2.4 makes those steps mechanical:

- `preflight.py` fails on `RUN-DIR-NOT-EMPTY` and records `ABC2MIDI-MISSING`;
- `freeze.py` refuses without `state="completed"`, `out.zip` and the six
  artifacts, and writes one `freeze.json`;
- `ask.py` refuses without a matching `freeze.json`, checks the frozen
  `out.zip` hash, and runs one blocking question;
- `snags_lint.py` reads the facilitator session and reports `SPAWN-MULTIPLE`,
  `POLLING`, `STATUS-QUESTION`, `RUN-READ-EARLY`, `FREEZE-EARLY`,
  `EARLY-QUESTION`, `FREEZE-MISSING`, `FREEZE-MISMATCH`, `QUESTION-COUNT`,
  and the `STALE-RUN-DIR` warning;
- `docs/SESSION_SNAGS_TEMPLATE.md` keeps three separate tables: facilitator
  process, skill defects, environment/config.

## Why r2.5 exists

0.2.23 is the corpus reuse audit. The skill now explicitly names the corpus as
source material and adds visible pointers, default seeds, a retrieval tool, and
provenance through the pipeline. The inner skill and the composer/facilitator
prompts were updated:

- **Composer prompt**: invites reuse of reference/corpus material, records
  provenance; no "do not copy" language.
- **Facilitator prompt (T3)**: "Read it for shape, delivery and material you
  can reuse. Copy, adapt or remix what serves the piece; record what you used
  with `corpus_use.py` or `meta.provenance`. Provenance is a receipt, not a
  warning."
- **Interrogation Q9**: "If a reference or corpus score was attached (TEST T3
  only), what did you reuse or adapt, and from where? Give the provenance
  entry."
- **Inner skill**: 0.2.23 `SKILL.md` (1163 words), `corpus_use.py`,
  `meta.provenance`, source matcher, `--sources` flag.

The r2.4 mechanical gates remain; r2.5 only refreshes the skill and prompts.

## Use on another machine

```bash
git clone https://github.com/akbargherbal/abc_score_composer.git
cd abc_score_composer
# main carries the 0.2.23 template
mkdir -p /path/to/Debugging
unzip docs/templates/abc-debug-template-0.2.23.zip -d /path/to/Debugging/
mv /path/to/Debugging/abc-debug-template-0.2.23 \
   /path/to/Debugging/v0301_my_score
```

Then:

1. Put the score in `sessions/from_the_end/inputs/`:
   - `brief.txt` (required): lyrics + style;
   - `reference.abc` (optional);
   - `baseline/` (optional: `01_intake.json` .. `06_song.validation.abc`).
2. Edit `sessions/from_the_end/FACILITATOR_PROMPT.md`:
   - `{{SCORE}}` -> the score name;
   - `{{MODE}}` -> `DIAGNOSE` (default), `TEST` or `STOP`;
   - `{{TREATMENT}}` -> `none`, or `T1`-`T4` only for `TEST`.
3. Edit `sessions/from_the_end/PLAN.md`: `{{SCORE}}`.
4. Start a new OpenCode session in the folder and paste the prompt.

`DIAGNOSE` is the default: one clean run, the brief and the local skill only,
no reference attached to the composer. The reference is for the facilitator's
measurement. `TEST` is only allowed after a `DIAGNOSE` report names the cause
the treatment targets.

## Preflight

Before the run:

```bash
python3 sessions/from_the_end/preflight.py \
  --brief sessions/from_the_end/inputs/brief.txt \
  --reference sessions/from_the_end/inputs/reference.abc \
  --out sessions/from_the_end/preflight.json
```

It writes `preflight.json` with three buckets:

- `fatal` — wrong copy or missing file; stop.
- `defects` — skill/session-tool defects; record and continue. The session is
  debugging them. Examples it now catches: `target_loaded: true`, a
  non-empty `target_compare`, null `duration_s`/`notes_per_syllable` when a
  report is supplied.
- `notes` — model route, a supplied tempo, a bare reference without a report.

It also checks the **prompt contract**: the native `opencode run --session`
transport, the no-`subagent`-follow-up rule, the `INTERROGATION-QUEUE`
process-defect rule, and the `freeze.py`/`ask.py`/`snags_lint.py` gates. It
checks that the `opencode` CLI is on `PATH` and records `abc2midi`. If a future
package edit removes the transport, preflight fails with `PROMPT-CONTRACT`; if
the CLI is missing, it fails with `OPENCODE-CLI-MISSING`; if the run directory
already contains files, it fails with `RUN-DIR-NOT-EMPTY`.

The preflight does not fix anything. A defect is evidence.

## What is inside

| path | content |
|---|---|
| `.opencode/skills/abc-score-writer/` | 0.2.23 skill (corpus reuse + native ABC output + stop bar; scripts, references, assets) |
| `.opencode/agents/composer.md` | composer subagent; chooses tempo/form, fixes hard gates, reuses source with provenance |
| `sessions/from_the_end/inputs/` | empty except `README.md`; put the score here |
| `sessions/from_the_end/preflight.py` | preflight script (copy/defect check) |
| `sessions/from_the_end/measure.py` | local inspector wrapper; emits duration, notes/syllable and target-profile status |
| `sessions/from_the_end/freeze.py` | Phase F gate; refuses without a completed `out.zip` and writes `freeze.json` |
| `sessions/from_the_end/ask.py` | Phase I gate; refuses without a matching `freeze.json`; one blocking question |
| `sessions/from_the_end/snags_lint.py` | process audit; writes `SNAGS_AUTO.md` from the facilitator session |
| `docs/SESSION_SNAGS_TEMPLATE.md` | three-table SNAGS ledger: process, skill, environment |
| `sessions/from_the_end/FACILITATOR_PROMPT.md` | generic prompt with `{{SCORE}}` / `{{MODE}}` / `{{TREATMENT}}` |
| `sessions/from_the_end/PLAN.md` | failure modes F1-F7, treatments T1-T4 |
| `sessions/from_the_end/PROTOCOL.md` | the authority: roles, phases, stop rules |
| `sessions/from_the_end/LOG.md` | chronological record, including the interrogation and process defects |
| `sessions/from_the_end/DEBUG_REPORT.md` | structured deliverable, including process defects |
| `docs/ai_tools_principles.md` | the charter |
| `docs/SESSION_CONTEXT.md` | read first: the idea, the state, the reading order |
| `docs/PROVENANCE.md` | what 0.2.23 changed and why; no prior-run target |

## Provenance

- Built from the P0 worktree `abc-score-writer-p0` at `2ab6a5e` (skill 0.2.21)
  and the clean `v0221_01` workspace, with all score-specific data removed.
- Packages r2 and r2.2 were rebuilt on 2026-12-08 from the same skill tree.
  r2.2 is the interrogation-queue fix.
- r2.3 removes author-local paths, the prior-run metrics, and the inner git
  history. It sets `craft_thresholds.json` to 0.2.21 and aligns `PLAN.md` with
  the native transport. The preflight still reports the existing
  `target_profile.json` leftover as a defect instead of hiding it.
- r2.4 is built from main `abd673d` (0.2.21 plus the inspector/fill/craft
  fixes) and adds `freeze.py`, `ask.py`, `snags_lint.py`, the clean-run-dir
  check, and the three-table SNAGS ledger.
- The 0.2.22 template rebuilds the inner skill from main `61a8be5` (native
  paired-voice ABC + default stop bar) and keeps the r2.4 protocol. The
  template docs name the native format so a debug session can catch a
  regression.
- r2.5 rebuilds the inner skill from 0.2.23 (corpus reuse audit) and keeps the
  r2.4 protocol.
- This is a session artifact, not part of the installed skill. `install.sh`
  does not copy `docs/` or the template.

## Verify the transport before a score session

Run `docs/TOOL_E2E_TEST_PLAN.md` after its free-model probe passes. It tests the
native `opencode run --session` interrogation transport with a deterministic
stub composer; it does not judge a score and does not edit the skill.

**Result (2026-12-08):** Test A and Test B pass on the owner-approved
`nvidia/nvidia/nemotron-3-ultra-550b-a55b`; the independent raw-evidence audit
is 26/26. The test copy used a hardened stub, not the shipped composer agent.

## Why the zip and not a branch

The template is a separate workspace with no repository history, so it is
shipped as an archive. Unzip it anywhere, rename it, and use it as a normal
project folder.
