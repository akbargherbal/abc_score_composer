# The claude.ai upload

`scripts/build_claude_skill.py` builds
`dist/abc-score-writer-<version>-claude.skill` from this checkout. It is the
same runtime allowlist as the OpenCode `.skill`, with three reviewed changes:

1. `SKILL.md` is the repository `SKILL.md` with the OpenCode environment block
   replaced by `packaging/claude/environment.md`.
2. `<skill>` is written `$SKILL`, and the OpenCode agents are not included.
3. `references/brief_guide.md` does not exist. The brief schema lives in
   `references/paper.md` §The brief.

The top folder is `abc-score-writer`, so claude.ai accepts the upload. The
frontmatter keeps `name`, `description` and `metadata`, and carries no
`version` key.

## claude.ai has no project file

The upload is one skill folder, not a project. claude.ai does not read
`AGENTS.md` or `CLAUDE.md`; it reads `SKILL.md` when the skill is picked from
the `/` menu or when the description matches the request. Do not add an
`AGENTS.md` to this upload: it would be dead weight unless `SKILL.md` pointed
at it. The trigger is the `description` in `SKILL.md`.

Build and check:

```bash
python3 scripts/build_claude_skill.py
python3 scripts/build_claude_skill.py --check
```

`--check` builds into a temporary folder and compares every file's sha256 with
the checked-in artifact. Exit 1 means the artifact is stale or was built from a
different tree.

The OpenCode `.skill`, the source `.zip`, the workspace template and this
upload are built by `scripts/build_release.py`. Do not build one by hand.
