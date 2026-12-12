# Pre-P0 checkpoint

**Date:** 2026-12-07. **Purpose:** a clean line of return before any P0
(charter-fix) work.

## The stopping point

| item | value |
|---|---|
| Branch (session) | `session/from-the-end` |
| Checkpoint commit | `df37899` — "checkpoint pre-P0: charter audit, SKILL 0.2.21 draft, round-2 evidence" |
| Tag | `pre-p0-0.2.20` (points at `df37899`) |
| Skill version at the tag | **0.2.20** |
| P0 worktree | `/home/akbar/Jupyter_Notebooks/OpenCode/abc-score-writer-p0` |
| P0 branch | `p0/charter-fix` (created from `df37899`) |

At the tag, the skill tree is untouched: `SKILL.md`, `scripts/`, `references/`,
`assets/`, `VERSION`, `tests/`, `dist/` are all v0.2.20. The session documents
(`LOG.md`, `VERDICT.md`, `MAP.md`, `docs/charter_audit.md`,
`docs/skill_md_rot_audit.md`, `docs/archive/SKILL_v021_draft.md`,
`docs/suno_upload_playbook.md`) and the round-1 evidence are in the same
commit.

## What P0 may touch (in the worktree only)

- `SKILL.md` — full rewrite from `docs/archive/SKILL_v021_draft.md`.
- `scripts/intake_lyrics.py` — no 66/74 choice, no down-walk, no share cap.
- `scripts/validate_and_inspect.py` — duration/targets are reports.
- `scripts/abc_common.py` — no default `max_phrase_seconds` / `vocal_forward`.
- `scripts/compile_abc.py` — range gate only when the owner sets it.
- `tests/` — update the old 20%/66/window tests; add
  `test_skill_md_contract.py`.
- `VERSION` + `dist/` — only after the measurement and the owner's approval.

It does **not** touch `main`.

## Reusable template

`docs/templates/abc-debug-template-0.2.21.zip` — a generic 0.2.21 debug
session (no score data). The original P0 template had SHA-256
`eac90ea339f252f2463585ed240acbd7abe2044a5d229b05b151a66c26f166c5`; package
r2 (2026-12-08) rewrote the session protocol; package r2.3 cleaned the
template. The current archive has SHA-256
`4eaf612cdb1f2c862fa49c8eb32515a4f837410f0aada8217898c4cf085423ae`. See
`docs/DEBUG_SESSION_TEMPLATE.md`. It is built from the P0 worktree (0.2.21),
not from the 0.2.20 checkpoint.

## Rollback

```bash
# 1. Inspect what P0 changed
git -C /home/akbar/Jupyter_Notebooks/OpenCode/abc-score-writer-p0 status
git diff pre-p0-0.2.20..p0/charter-fix

# 2. Abandon P0 completely (destructive: ask first)
git worktree remove /home/akbar/Jupyter_Notebooks/OpenCode/abc-score-writer-p0 --force
git branch -D p0/charter-fix

# 3. Return the session repo to the checkpoint
git checkout pre-p0-0.2.20
# or, to keep the session branch:
git checkout session/from-the-end
```

If only one file regresses, `git -C ... checkout pre-p0-0.2.20 -- <file>` in the
worktree restores it without touching the rest of P0.

## Rule

P0 stays in the worktree until it has: the rewritten `SKILL.md`, the code
changes, the contract test, and one measurement on the same poem with the
composer free. Only then does the owner decide whether it lands. No commit to
`main` during the session.
