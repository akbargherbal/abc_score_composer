# Debug session template (0.2.21, package r2)

A generic, self-contained workspace for **debugging** abc-score-writer 0.2.21
on any score. It contains no score and no previous run; you add the brief and,
if you have one, a reference and/or a baseline.

Package r2 (2026-12-08) replaces the old one-run A/B scorecard with a
**diagnostic/interrogation** protocol. The facilitator runs one composer,
freezes the artifacts, audits every file the composer wrote, interrogates the
composer, and classifies what in the skill caused or allowed the failure. The
owner listens and judges the ear.

## The file

| item | value |
|---|---|
| Archive | `docs/templates/abc-debug-template-0.2.21.zip` |
| SHA-256 | `f06787290802c01d737d04818286ca4fc9e02f1ef09c82b9107db189f61762a2` |
| Size | 1,694,467 bytes (~1.6 MB) |
| Inner folder | `abc-debug-template-0.2.21/` |
| Skill version inside | **0.2.21** (P0 / charter) |
| Package revision | **r2** (2026-12-08) |
| Inner git commit | `6c20c75` (r2; the protocol commit is `a1886bd`) |

Verify after download:

```bash
sha256sum docs/templates/abc-debug-template-0.2.21.zip
# f06787290802c01d737d04818286ca4fc9e02f1ef09c82b9107db189f61762a2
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
  non-empty `target_compare`, a stale `craft_thresholds.json`, null
  `duration_s`/`notes_per_syllable` when a report is supplied.
- `notes` — model route, a supplied tempo, a bare reference without a report.

The preflight does not fix anything. A defect is evidence.

## What is inside

| path | content |
|---|---|
| `.opencode/skills/abc-score-writer/` | 0.2.21 skill (SKILL.md, scripts, references, assets) |
| `.opencode/agents/composer.md` | composer subagent; chooses tempo/form, fixes hard gates only |
| `sessions/from_the_end/inputs/` | empty except `README.md`; put the score here |
| `sessions/from_the_end/preflight.py` | executable copy/defect check |
| `sessions/from_the_end/measure.py` | local inspector wrapper; emits duration, notes/syllable and target-profile status |
| `sessions/from_the_end/FACILITATOR_PROMPT.md` | generic prompt with `{{SCORE}}` / `{{MODE}}` / `{{TREATMENT}}` |
| `sessions/from_the_end/PLAN.md` | failure modes F1-F7, treatments T1-T4 |
| `sessions/from_the_end/PROTOCOL.md` | the authority: roles, phases, stop rules |
| `sessions/from_the_end/LOG.md` | chronological record, including the interrogation |
| `sessions/from_the_end/DEBUG_REPORT.md` | structured deliverable |
| `docs/ai_tools_principles.md` | the charter |
| `docs/SESSION_CONTEXT.md` | read first: the idea, the state, the reading order |
| `.git` | initial commit + r2 commit; delete it if you do not want version control |

## Provenance

- Built from the P0 worktree `abc-score-writer-p0` at `2ab6a5e` (skill 0.2.21)
  and the clean `v0221_01` workspace, with all score-specific data removed.
- The template's inner git repo has initial commit `27a5ce9` and r2 commit
  `6c20c75`.
- Package r2 was rebuilt on 2026-12-08 from the same skill tree; no file under
  `.opencode/skills/abc-score-writer/` was edited in r2. The preflight reports
  the existing `target_profile.json` / `craft_thresholds.json` leftovers as
  defects instead of hiding them.
- This is a session artifact, not part of the installed skill. `install.sh`
  does not copy `docs/` or the template.

## Why the zip and not a branch

The template is a separate repo with its own initial commit (unrelated
history), so it is shipped as an archive. Unzip it under `Debugging/`, rename
it, and use it as a normal project folder.
