# Template cleanup — abc-debug-template-0.2.21 (r2.3)

**Date:** 2026-12-08

| | original r2.2 | cleaned r2.3 |
|---|---|---|
| SHA-256 | `a64bb14071d7cbe934f84232ce669ffeb3773ea1053a48b5f3c0e929eb21271f` | `4eaf612cdb1f2c862fa49c8eb32515a4f837410f0aada8217898c4cf085423ae` |
| Size | 1,783,199 bytes | 782,358 bytes |
| Files | 344 (including `.git` objects) | 59 |

## What was rotten

- A 1.9 MB `.git` directory carrying the author's r2.1/r2.2 commit history.
- `docs/P0_CHECKPOINT.md` with `/home/akbar/...` paths, P0 worktree rollback
  commands, and a template hash (`a67f2b1f...`) that did not match the archive.
- `docs/P0_RESULT.md` with a prior run's score metrics and a "the model's
  choices are the ceiling" verdict.
- `docs/SESSION_CONTEXT.md` repeating those prior-run metrics.
- `README.md` claiming "no score and no previous run" while a previous run was
  included.
- `sessions/from_the_end/PLAN.md` still telling the facilitator to interrogate
  with one `subagent` call per turn — the old queue-bug transport — directly
  contradicting `PROTOCOL.md` and `FACILITATOR_PROMPT.md`.
- `craft_thresholds.json` marked `0.2.20` while the skill and preflight expect
  `0.2.21`, so every session started with a stale-asset defect.

## What changed

- Removed `.git/`, `docs/P0_CHECKPOINT.md`, and `docs/P0_RESULT.md`.
- Added `docs/PROVENANCE.md` with no local paths, no prior-run metrics, and no
  "ceiling" verdict.
- Updated `README.md`, `docs/SESSION_CONTEXT.md`, `sessions/from_the_end/PLAN.md`,
  `PROTOCOL.md`, `FACILITATOR_PROMPT.md`, `LOG.md`, `DEBUG_REPORT.md`, and
  `preflight.py` to package r2.3 and generic paths.
- Fixed `sessions/from_the_end/PLAN.md` to use one blocking
  `opencode run --session ... --agent composer ...` command per question.
- Set `craft_thresholds.json` to `0.2.21` and removed the stale `0.2.20`
  sentence.
- Kept `docs/charter_audit.md` and `docs/skill_md_rot_audit.md` as clearly
  labelled historical context.

## Validation of the installed archive

Preflight on the installed zip with a test brief:

- `ok: true`, `fatal: 0`, `defects: 1`, `notes: 1`;
- `skill_version = 0.2.21`;
- `craft_thresholds_version = 0.2.21`;
- `prompt_contract = True`;
- `opencode_cli` present.

The one defect is `TARGET-PROFILE-CODE`: `validate_and_inspect.py` still loads
`target_profile.json`. That is a skill-code finding the debug session is
designed to surface, not template scaffolding; it was not changed.

Static checks: no `.git`, no `__pycache__`, no `.pyc`, no absolute
`/home/akbar` or `/content/` paths, no `P0_CHECKPOINT`/`P0_RESULT` references,
no generated run artifacts, and no remaining "one `subagent` call per turn"
instruction.

## Final sanity pass (same day)

A semantic pass on the installed archive found and fixed three clarity issues:

- added a **Historical record — not instructions** banner to the two v0.2.20
  audits;
- clarified that the local skill copy is
  `.opencode/skills/abc-score-writer/` and the canonical source lives outside
  the workspace;
- replaced a legacy "P0 regression" comment in `measure.py`.

It also added a `PLAN.md` transport check to `preflight.py`: the old
one-`subagent`-per-turn instruction now fails with `PROMPT-CONTRACT`, so the
contradiction that caused the original bug cannot silently return. The
transport prompt/protocol text is unchanged; the Test B result still applies.

## E2E transport result

Model: `nvidia/nvidia/nemotron-3-ultra-550b-a55b` (owner-approved after the
free-model probe returned `provider.free-limit`).

- **Test A:** 4 native CLI commands, in order: `STUB-READY`, `ANSWER-1`,
  `ANSWER-2`, `ANSWER-3`; each returned before the next started.
- **Test B:** **26/26 independent checks pass** from the raw event stream:
  one `subagent` spawn without a `sessionID`; one background result before
  Phase F; exactly three blocking `opencode run --session` commands on the
  composer session; `ANSWER-1/2/3` in order; no `measure.py`; no queue; the
  run directory contains only `out.zip`.
- **Fixture note:** the literal §2.4 stub was not deterministic on the smaller
  model (it ignored "do not use tools" and composed). The test copy used a
  hardened stub with `action: "*" / effect: deny` and the exact generic
  Q1/Q2/Q3 strings. This is a test-fixture change, not a package or skill
  change.
- **Report note:** the facilitator's first report draft claimed the stub read
  `SKILL.md`; the child export shows no tool calls. The operator requested a
  factual correction; the corrected report matches the raw export.

## Evidence

`local_workspace/tool_e2e_r22_r5/sessions/from_the_end/` contains
`tool_e2e_evidence.json`, `tool_e2e_evidence_composer.json`,
`tool_e2e_raw_events.jsonl`, and `tool_e2e_final_audit.txt`.
