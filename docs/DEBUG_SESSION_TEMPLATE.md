# Debug session template (0.2.21)

A generic, self-contained workspace for debugging **abc-score-writer 0.2.21**
on **any score**. It contains no score and no previous run; you add the brief
and, if you have one, a reference and/or a baseline.

## The file

| item | value |
|---|---|
| Archive | `docs/templates/abc-debug-template-0.2.21.zip` |
| SHA-256 | `eac90ea339f252f2463585ed240acbd7abe2044a5d229b05b151a66c26f166c5` |
| Size | ~1.5 MB |
| Inner folder | `abc-debug-template-0.2.21/` |
| Skill version inside | **0.2.21** (P0 / charter) |

Verify after download:

```bash
sha256sum docs/templates/abc-debug-template-0.2.21.zip
# eac90ea339f252f2463585ed240acbd7abe2044a5d229b05b151a66c26f166c5
```

## Use on another machine

```bash
git clone https://github.com/akbargherbal/abc_score_composer.git
cd abc_score_composer
git checkout session/from-the-end

mkdir -p /path/to/Debugging
unzip docs/templates/abc-debug-template-0.2.21.zip -d /path/to/Debugging/
mv /path/to/Debugging/abc-debug-template-0.2.21 \
   /path/to/Debugging/v0301_my_score
```

Then:

1. Put the score in `sessions/from_the_end/inputs/`:
   - `brief.txt` (required): lyrics + style;
   - `reference.abc` (optional);
   - `baseline/` (optional: `01_intake.json` .. `06_song.validation.abc`).
2. Edit `sessions/from_the_end/FACILITATOR_PROMPT.md`: `{{SCORE}}` and
   `{{VARIABLE}}` (A/B/C/D/E).
3. Edit `sessions/from_the_end/PLAN.md`: `{{SCORE}}`.
4. Start a new OpenCode session in the folder and paste the prompt.

The default input paths are already wired; you do not edit the skill,
`measure.py` or `PROTOCOL.md`. The only approved skill edit is one worked
example in `references/vocal_craft.md` when the variable is **B**.

## What is inside

| path | content |
|---|---|
| `.opencode/skills/abc-score-writer/` | 0.2.21 skill (SKILL.md, scripts, references, assets) |
| `.opencode/agents/composer.md` | composer subagent; chooses tempo/form, fixes hard gates only |
| `sessions/from_the_end/inputs/` | empty except `README.md`; put the score here |
| `sessions/from_the_end/measure.py` | local inspector wrapper |
| `sessions/from_the_end/FACILITATOR_PROMPT.md` | generic prompt with `{{SCORE}}` / `{{VARIABLE}}` |
| `sessions/from_the_end/PLAN.md` | one-variable plan (A-E) |
| `sessions/from_the_end/PROTOCOL.md` | roles and stop rules |
| `sessions/from_the_end/LOG.md` | fill after each step |
| `docs/ai_tools_principles.md` | the charter |
| `.git` | initial commit; delete it if you do not want version control |

## Provenance

- Built from the P0 worktree `abc-score-writer-p0` at `2ab6a5e` (skill 0.2.21)
  and the clean `v0221_01` workspace, with all score-specific data removed.
- The template's inner git repo has initial commit `27a5ce9`
  ("template: abc-score-writer 0.2.21 generic debug session").
- This is a session artifact, not part of the installed skill. `install.sh`
  does not copy `docs/` or the template.

## Why the zip and not a branch

The template is a separate repo with its own initial commit (unrelated
history), so it is shipped as an archive. Unzip it under `Debugging/`, rename
it, and use it as a normal project folder.
