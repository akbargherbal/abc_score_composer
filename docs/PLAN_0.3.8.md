# Implementation Plan — 0.3.8: install scaffolds the project

**Date:** 2026-12-13
**Status:** built through W4; the owner's live run and the tag are pending.
**Base:** `release/0.3.8`, branched from the `v0.3.7` tag (`VERSION` 0.3.7).
**Source:** the owner's request of 2026-12-13, and the checked facts in §0.
**One sentence:** make `install.sh` create a missing project and write a short,
managed `AGENTS.md` that tells the agent to use the skill — with a `dev` mode
for a skill-debug workspace, no scaffold in the release bundles, and no change
to the claude.ai upload.

---

## 0. In plain words

Today the installer assumes the project already exists and assumes someone has
written `AGENTS.md` for it. On a fresh VM neither is true.

0.3.8 changes that:

- `--project DIR` creates `DIR` when it is missing.
- It writes a short `AGENTS.md` at the project root. The file says: this is a
  song workspace; use the `abc-score-writer` skill; do not hand-write ABC.
- A flag, `--scaffold dev`, writes a different `AGENTS.md` for a workspace whose
  job is to debug the skill. That file names the source checkout and the test
  command. `--scaffold none` writes nothing.
- The block is marked, so a reinstall updates its own text and leaves the rest
  of the file alone.
- An optional `--command` writes `.opencode/commands/song.md`, so `/song ...`
  selects the `song` agent. It is off by default.

### Is `AGENTS.md` the right file?

Yes, for a coding agent that reads project instructions. OpenCode reads
`AGENTS.md` from the workspace upward; Claude Code reads it from v2.1.277 when
the project has no `CLAUDE.md`; Codex, Cursor and the other agents on
`agents.md` read it too. It is the standard place for "how to work here".

But it is context, not a trigger. The model still chooses whether to load the
skill. For a mid-to-low-end model the reliable trigger is the harness: the
`song` agent selected, or a `/song` command that pins that agent. So this plan
puts the rules in `AGENTS.md` and offers the command as the deterministic
option. The file stays short and points at `SKILL.md`; it does not copy the
loop. A second copy of the steps would cost tokens and rot.

### Does Claude need it?

Two different Claude surfaces:

- **claude.ai (the `.skill` upload).** No. The upload is one skill folder, not
  a project. claude.ai does not read `AGENTS.md` or `CLAUDE.md`. It reads
  `SKILL.md` when the skill is picked from the `/` menu or when the skill's
  `description` matches the request. An `AGENTS.md` inside the zip would be
  dead weight unless `SKILL.md` pointed at it. This plan changes docs only
  here.
- **Claude Code (the `--claude` install).** Yes. `AGENTS.md` is read natively
  when the project has no `CLAUDE.md` or `CLAUDE.local.md`. The installer will
  write it. It will not write `CLAUDE.md`: a `CLAUDE.md` suppresses
  `AGENTS.md` by default. Older Claude Code versions get a one-line
  `@AGENTS.md` import, and the README says so.

The owner's `/song` habit in OpenCode and `/abc-score-writer` in Claude are
both fine. The owner uses the claude.ai website, not Claude Code. The
`--claude` install path is the Claude Code layout and is kept for
compatibility; the website path is the `.skill` upload, and it is unchanged.
The scaffold explains both.

---

## 1. The run this has to serve

A fresh VM, a fresh folder, a mid-range model:

```bash
git clone <repo> && cd abc_score_composer
bash install.sh --project ~/songs/baghdad
cd ~/songs/baghdad
opencode
```

The owner then writes the same prompt as today:

```text
/song Write the ABC score for the lyrics+style in @brief.txt
```

Success:

1. `~/songs/baghdad` exists after the install, with the skill and the three
   agents in it. No `mkdir` first.
2. `AGENTS.md` exists and says: this is a song workspace; use the skill; never
   hand-write ABC; deliver `out.zip`.
3. A model that starts in the general agent sees `AGENTS.md` and treats the
   request as a skill run, not as a request to compose ABC in chat.
4. With `--command`, `/song` selects the `song` agent, so the trigger does not
   depend on the model reading the prose first.
5. `--scaffold dev` in a second folder produces a *debug* `AGENTS.md`: source
   checkout, test command, "the installed copy is a build output". It does not
   claim the project is only a song workspace.
6. `--scaffold none` and `--global` write no `AGENTS.md`.
7. The `.skill` and claude.ai bundles carry no scaffold. The template workspace
   carries the usage one.
8. The claude.ai upload behaves exactly as it did in 0.3.7, and the docs say
   why.

---

## 2. What changes

| Piece | From | To |
|---|---|---|
| `install.sh --project DIR` | requires `DIR` to exist | creates `DIR` (and parents) when missing; prints `Created <abs path>` |
| `install.sh` project mode | copies the skill and agents only | also writes a managed `AGENTS.md` block (default `usage`) |
| `install.sh` | no scaffold switch | `--scaffold usage / dev / none`, default `usage` |
| `install.sh` | no command scaffold | `--command` writes `.opencode/commands/song.md` (off by default) |
| `install.sh --global` | none | no scaffold, ever; an explicit scaffold/command flag exits 2 |
| `install.sh --project <source root>` | installs into the source root like any other project | refuses the install and says to pass a separate folder |
| `install.sh --claude` | skill only | skill + `AGENTS.md` with the `.claude` path; no OpenCode agents or command |
| `scaffolding/` | does not exist | `agents_usage.md`, `agents_dev.md`, `command_song.md` |
| `scripts/build_release.py` | `install()` always scaffolds | bundle builds pass `--scaffold none`; the template keeps `usage` |
| `scripts/build_claude_skill.py` | `install_to()` always scaffolds | passes `--scaffold none` |
| `README.md` Install | assumes an existing project; no scaffold | creation, modes, command, and the Claude distinction |
| `README.md` Dist | names 0.3.5 artifacts | version-neutral `<version>` names (fixed first, W0a) |
| `packaging/claude/README.md` | no note on project files | claude.ai has no project root and does not read `AGENTS.md` |
| tests | no scaffold coverage | new `tests/test_install_scaffold.py`; template, dist and artifact tests extended |
| `VERSION`, `CHANGELOG.md`, `dist/`, `docs/templates/` | 0.3.7 | 0.3.8 |

No skill code, music rule, gate, target or score shape changes.

---

## 3. Decisions

**D1. The folder is created, not guessed.** `--project DIR` creates `DIR` when
it is missing. There is no bare `./install.sh` default to the current
directory: project versus global must stay an explicit choice. Creating the
named folder is safe; guessing which folder is the project is not.

**D2. Scaffolding is project-only.** `--global` installs the skill and agents
and writes no `AGENTS.md` or command. A global `AGENTS.md` would tell every
project on the machine that it is a song workspace. If the user passes an
explicit `--scaffold usage`, `--scaffold dev` or `--command` with `--global`,
the installer exits 2 and says why.

**D3. `AGENTS.md` is a managed block, not a whole file.** The block starts and
ends with fixed markers. If the file exists, the installer replaces the text
between the markers and leaves every byte outside them alone. If the file does
not exist, it writes the block. If the file exists without a block, it appends
one. This is the only safe way to touch a file another tool may own.

**D4. Two natures and an off switch.** `--scaffold usage` (default) says the
project is a song workspace. `--scaffold dev` says it is a debug workspace:
the installed skill is a build output, the source checkout is named, the test
command is named, and the agent must not treat the workspace as the user's song
project. `--scaffold none` writes no `AGENTS.md` and does not remove a block
from an earlier install; the block is replaced only when scaffolding runs. The
flag is the requested switch.

**D5. The block is short and points at `SKILL.md`.** It does not copy the
composer loop. Always-loaded text is a recurring token cost, and a second copy
of the loop rots. `SKILL.md` is the one home for the steps.

**D6. The optional command is off by default.** `--command` writes
`.opencode/commands/song.md` with `agent: song` and a template that tells the
agent to use the skill. This is the deterministic trigger for a weak model. It
is opt-in because a project command shadows a global command with the same
name, and the owner may already have a global `/song`. The installer never
overwrites an existing command file unless `--force` is passed.

**D7. No `CLAUDE.md` is written.** Claude Code reads `AGENTS.md` when the
project has no `CLAUDE.md` or `CLAUDE.local.md` (v2.1.277+). Writing a
`CLAUDE.md` would suppress `AGENTS.md` by default. The README gives the
one-line `@AGENTS.md` import for older versions. A Claude Code patch release is
not a reason to maintain a second instruction file.

**D8. claude.ai is unchanged.** The upload has no project root. claude.ai does
not read `AGENTS.md`; it reads `SKILL.md` on invocation. The trigger is the
`description` and the `/` menu. This release adds a docs note and changes no
claude.ai artifact content. The old `-claude.skill` keeps working.

**D9. The bundles carry no scaffold.** `dist/abc-score-writer-<version>.skill`
and `dist/abc-score-writer-<version>-claude.skill` are built with
`--scaffold none`. The template workspace is built with `usage`. A scaffold
inside the skill bundle would sit at the skill's own root and tell the skill
folder that it is a song project; that is the wrong instruction for a bundle
that may be copied into any project.

**D10. The source checkout is not a song project.** If `--project` resolves
to the folder that holds `install.sh`, the installer refuses the install and
says to pass a separate project folder. The repository's own `AGENTS.md` is
for developing the skill; copying the skill over itself would also pollute the
checkout.

**D11. The command is OpenCode-only.** `--claude` writes `AGENTS.md` but no
`.opencode/commands/song.md`. Combining `--claude` with an explicit `--command`
exits 2. Claude Code already has `/abc-score-writer` from the skill folder.

**D12. This is an installer and docs release.** No music rule, craft gate,
target range, score shape or skill script changes. The suite must stay green
with and without `abc2midi`.

---

## 4. Workstreams

### W0 — baseline

- Branch `release/0.3.8` from `v0.3.7`; tag the base `pre-0.3.8`; push branch
  and tag.
- W0a, first: fix the README Dist rot. The section names 0.3.5 files; it
  becomes `<version>`. Commit it before any 0.3.8 code.
- W0b: bring the 0.3.7 E2E log onto the branch. The `v0.3.7` tag's
  `PROGRESS.md` points at `docs/archive/E2E_0.3.7.md`, which was committed
  after the tag on `main`. Without it the baseline suite fails
  `test_no_live_pointer_to_a_missing_file`.
- Run the suite twice. Record the result with `abc2midi` present and absent.
- The plan commit (`plan: 0.3.8`) holds this plan and the new `PROGRESS.md`
  page; archive the 0.3.7 page to `docs/archive/PROGRESS_0.3.7.md`.
- Any other tracked dirty file: stop and inspect. Do not fold it in and do not
  discard it.

**Done when:** branch and tag are pushed; the suite result is recorded both
ways; `PROGRESS.md` names the plan and the next item.

### W1a — create the project

`install.sh`.

- `--project DIR`: if `DIR` does not exist, `mkdir -p "$DIR"` and print
  `Created <abs path>`. If `DIR` exists as a file, exit 2 with
  `[project] not a directory: <path>`.
- Keep the existing `cd "$project" && pwd` resolution after creation.
- No behaviour change for an existing directory.
- Test: a nested path that does not exist is created; the skill and agents are
  there; stdout contains `Created`; an existing directory prints no `Created`;
  a file path exits 2.

**Done when:** the fresh-VM command in §1 works with no pre-made folder.

### W1b — the managed `AGENTS.md` block

`install.sh`, `scaffolding/agents_usage.md`, `scaffolding/agents_dev.md`,
`tests/test_install_scaffold.py`.

- Add `--scaffold usage|dev|none`, default `usage`. Project mode only.
- The block markers are fixed and versionless:
  `<!-- abc-score-writer:begin (managed by install.sh; edits inside are replaced) -->`
  and `<!-- abc-score-writer:end -->`.
- If `AGENTS.md` has the block, replace only the bytes between the markers.
  If it has no block, append the block after a blank line. If it does not
  exist, write it. Never reorder or rewrite text outside the block.
- The usage block says, in plain English:
  - this project runs `abc-score-writer`; it is not the skill's source;
  - the skill folder is `@SKILL_DIR@` (substituted with the real relative
    path);
  - start a song with "Write the ABC score for the lyrics+style in <file>";
    in OpenCode use the `song` agent, in Claude Code use `/abc-score-writer`;
  - read `SKILL.md` and follow its loop; run the scripts; never hand-write ABC;
    never edit `song.abc`; report a tool error instead of working around it;
  - each song lives in `songs/<run>/` and the delivery is `out.zip`.
- The dev block says:
  - this is a debug workspace, not a normal song workspace;
  - the source checkout is `@SOURCE@`; the installed copy is a build output;
  - `python3 -m pytest -q` runs the source suite;
  - reinstall after changing the source; read `trace.jsonl`, `status.json` and
    the report files before changing code;
  - do not change a rule to make one fixture pass.
- Substitute `@SKILL_DIR@` and `@SOURCE@` safely. A project path with a space
  and a path with `&` must survive; test both.
- `--scaffold none` writes no file and does not delete a block from an earlier
  install. A missing template is a hard error.
- Tests: the markers appear once; the path is right for OpenCode and
  `--claude`; an existing file keeps its text; a second `--force` run leaves
  one block; an empty file works; `none` writes nothing and leaves an older
  block alone.

**Done when:** a fresh project has one short, correct `AGENTS.md`; a project
with its own instructions keeps them.

### W1c — the optional `/song` command

`install.sh`, `scaffolding/command_song.md`,
`tests/test_install_scaffold.py`.

- `--command` writes `.opencode/commands/song.md` in project mode. Its
  frontmatter sets `agent: song`; its body tells the agent to use the
  `abc-score-writer` skill, not to write ABC by hand, and to read the file
  first when the request points at one; it ends with `$ARGUMENTS`.
- Off by default. Without the flag, `--claude` and `--global` write no command;
  an explicit `--command` with either exits 2.
- If the file exists and `--force` is not passed, keep it and print
  `kept: <path>`. With `--force`, replace it.
- The command is not part of `--list`; `--list` stays the runtime file list.
- Tests: the file exists with `agent: song` when asked; it is absent without
  the flag; an existing command survives; `--claude --command` exits 2.

**Done when:** `/song ...` selects the `song` agent in a scaffolded project,
and a user who does not ask for it gets no new command.

### W1d — the scope guards

`install.sh`, `tests/test_install_scaffold.py`.

- Track whether `--scaffold` and `--command` were passed explicitly, so the
  default `usage` can be skipped quietly.
- `--global` with an explicit `--scaffold usage|dev` or `--command`: exit 2
  with a one-line reason.
- `--project` equal to `SCRIPT_DIR`: refuse the install with a one-line reason
  and tell the user to pass a separate project folder. The repository's own
  `AGENTS.md` and `.opencode/` stay untouched.
- `--claude` writes `AGENTS.md` (with the `.claude` skill path) and no
  OpenCode agents or command.
- `--scaffold none` with `--command` is legal: the command is independent.
- Tests for each line, plus: the repository's own `AGENTS.md` hash is the same
  before and after a `--project` install into another folder.

**Done when:** no install can silently write a global instruction file or edit
the repository's development rules.

### W2a — test the scaffold matrix

`tests/test_install_scaffold.py`, `tests/test_install.py`.

- Cover the install modes in a table-driven test: existing dir, new dir, nested
  new dir, file path, `usage`, `dev`, `none`, `--claude`, `--global`,
  `--command`, `--force`.
- Assert the block is idempotent under `--force` and that text before and after
  it is byte-identical.
- Assert a path with a space works end to end.
- Keep the existing `listed_sets()` helper working; `--list` is unchanged.

**Done when:** the matrix is green and the existing install tests still pass.

### W2b — the bundles carry no scaffold

`scripts/build_release.py`, `scripts/build_claude_skill.py`,
`tests/test_dist_truth.py`, `tests/test_artifact_truth.py`.

- Add a `scaffold` argument to `build_release.install()`; pass `"none"` for the
  `.skill` build and keep `"usage"` for the template workspace.
- `build_claude_skill.install_to()` passes `--scaffold none`.
- The template keeps the usage block; its existing README is unchanged.
- Tests:
  - `dist/…-<version>.skill` has no `AGENTS.md` and no
    `.opencode/commands/`;
  - the claude upload has no `AGENTS.md`;
  - `docs/templates/abc-song-template-<version>.zip` has
    `song-workspace/AGENTS.md` with the usage markers and the `song` agent
    path;
  - the source archive includes `scaffolding/`.
- W2b tests build into a temporary folder. The final artifact rebuild is W4,
  after the docs stop moving.

**Done when:** no bundle teaches a skill folder that it is a song project, and
the template workspace still does.

### W3 — docs

`README.md`, `packaging/claude/README.md`, `docs/DECISIONS.md`.

- README Install: creation, `--scaffold usage|dev|none`, `--command`, the
  `--global` and `--claude` rules. Add the "Starting a song" example with
  `/song` for OpenCode.
- README: say plainly that `--claude` is the Claude Code layout. The owner
  uses the claude.ai website: upload `dist/…-claude.skill` and pick the skill
  from `/`. claude.ai has no project root and does not read `AGENTS.md`.
- README Dist: the version-neutral names from W0a stay.
- `packaging/claude/README.md`: a short section "claude.ai has no project
  file" with the same fact, and why the upload has no `AGENTS.md`.
- `docs/DECISIONS.md`: add the rows in §9.
- Read every changed page for rot, contradiction and confusion before the push.

**Done when:** a reader knows which file to expect in an OpenCode project, a
Claude Code project and a claude.ai upload, and no page promises a file the
other surface does not read.

### W4 — release

- `VERSION` to 0.3.8; `CHANGELOG.md` in the 0.3.7 voice.
- Build all four artifacts with `scripts/build_release.py`.
- Write `docs/archive/E2E_0.3.8.md`:
  - a fresh project that did not exist;
  - the rendered `AGENTS.md`;
  - a dev workspace and its file;
  - a global install and the proof that no `AGENTS.md` was written;
  - the `.skill`, claude and template file lists;
  - the owner's live run with a mid-to-low-end model: the prompt, whether the
    skill was used, whether any ABC was hand-written, and the `out.zip` path;
  - the claude.ai upload unchanged, with the `/` menu step.
- Run the suite twice, both ways with `abc2midi`.
- Read every changed doc for rot, contradiction and confusion. Fix in the same
  commit.
- Update `PROGRESS.md`: last item, next item, suite result, the owner run.
- Tag `v0.3.8` only after the owner's live run.

**Done when:** artifacts build, the E2E log is true, the suite is green on both
hosts, and the tag is the owner's call.

---

## 5. Housekeeping: branch, checkpoints, pushes, resume

This release touches one shell script, two build scripts, tests and docs. The
VM can drop. A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** `git switch -c release/0.3.8` from `v0.3.7`;
tag the base `pre-0.3.8`; push the branch and tag. The plan commit
(`plan: 0.3.8`) is the first commit and holds this plan, the new
`PROGRESS.md` page and the archived 0.3.7 page. If any other tracked file is
dirty, stop and inspect it. Do not fold it in and do not discard it.

**2. One commit per workstream item.** Message:
`W1b: the managed AGENTS.md block [suite: green]`. Never one big commit at the
end.

**3. Push after every commit.** `git push -u origin release/0.3.8`. A step that
is not pushed is not done.

**4. No new red at a checkpoint.** Intermediate commits may be red only when
the message names the expected failures and why. The last commit of each
workstream runs green, twice.

**5. `PROGRESS.md` in the same commit.** Three lines: last finished item, next
item, suite result and any open question. Keep `Branch`, `Plan`,
`Last updated`, `Tests` and `Next` accurate.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.
Do not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of the
shared branch. A wrong commit is fixed by a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after
every step run
`git bundle create /tmp/opencode/abc-score-writer-0.3.8-<item>.bundle --all`
and say where it is.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The exceptions that belong are
the release binaries in `dist/` and the templates in `docs/templates/`.

**Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0: branch, `pre-0.3.8`, suite both ways | `pre-0.3.8` |
| C1 installer | W1a, W1b, W1c, W1d | `v0.3.8-rc1` |
| C2 tests and bundles | W2a, W2b | `v0.3.8-rc2` |
| C3 docs | W3 | `v0.3.8-rc3` |
| C4 release | W4 build, E2E, artifacts | `v0.3.8` after the owner run |

**10. No signature between steps.** The plan is approved once §3 is approved.
Run W0 to W4 without asking between workstreams or commits. Stop only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §3;
3. a push you cannot fix;
4. the release tag.

A question answerable from the plan or the code is answered there, written into
`PROGRESS.md`, and the work continues.

**Stop rule for a session.** If the context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

---

## 6. Execution order

| Step | Work | Done when |
|---|---|---|
| 0 | W0: base, branch, `pre-0.3.8`, suite both ways | W0 exit criteria |
| 1 | W1a: create the project | a missing folder works |
| 2 | W1b: the managed `AGENTS.md` block | usage and dev files are right, idempotent |
| 3 | W1c: the optional `/song` command | `/song` pins the agent |
| 4 | W1d: the scope guards | global and source root are safe |
| 5 | W2a: the scaffold matrix | tests are green |
| 6 | W2b: bundles carry no scaffold | artifacts and template are right |
| 7 | W3: docs | README and claude notes are true |
| 8 | W4: release | artifacts, E2E, tag |

Steps 1 and 2 touch the same file; run them in order. W2b needs W1b.
W3 is independent of W2b and can run after W1d.

---

## 7. Out of scope

- **Writing `opencode.json` or setting `default_agent`.** It can overwrite a
  user's config. The template workspace already sets it; a user project can
  select the agent once.
- **A global `AGENTS.md`.** A global instruction file would apply to every
  project on the machine.
- **A `CLAUDE.md` writer.** Claude Code reads `AGENTS.md`; the docs give the
  `@AGENTS.md` import for older versions.
- **A `.claude/commands/` command.** Claude Code already gets
  `/abc-score-writer` from the skill folder.
- **A claude.ai artifact change.** claude.ai has no project root. The upload is
  unchanged.
- **Creating `songs/`, a git repository or a `.gitignore`.** The skill creates
  the run folder it needs; the rest is the owner's choice.
- **A JSON merge for `opencode.json`.** The installer does not edit config
  files in this release.
- **Any change to the skill's music rules, gates, targets or score shape.**
- **Windows support.** `install.sh` stays a bash script.

---

## 8. Definition of done

1. `./install.sh --project new/dir` creates the folder and installs the skill
   and agents; `--project` on a file exits 2.
2. A fresh project has one short `AGENTS.md` usage block with the real skill
   path, the `song` agent, and the no-hand-written-ABC rule.
3. An existing `AGENTS.md` keeps its text; a second `--force` run leaves one
   block.
4. `--scaffold dev` names the source checkout and the test command and does not
   claim the project is only a song workspace.
5. `--scaffold none` writes no `AGENTS.md`; `--global` writes none; an explicit
   scaffold flag with `--global` exits 2; `--project` on the source checkout
   is refused.
6. `--command` writes `.opencode/commands/song.md` with `agent: song`; it is
   absent by default and absent under `--claude`.
7. The `.skill` and claude uploads contain no `AGENTS.md`; the template
   workspace contains the usage block; the source archive contains
   `scaffolding/`.
8. README and `packaging/claude/README.md` say how to trigger the skill in
   OpenCode, Claude Code and claude.ai; the Dist names are version-neutral.
9. The suite is green twice, with and without `abc2midi`; all four artifacts
   build; the E2E log is true; the owner's live run passes.
10. `VERSION` 0.3.8, the changelog entry, the decision rows and the tag
    `v0.3.8` (after the owner run) are done.

---

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Why | Status |
|---|---|---|---|
| 2026-12-13 | **`install.sh --project DIR` creates `DIR` when it is missing**; there is no bare default to the current directory | A fresh VM should not need `mkdir`; project versus global stays explicit | proposed |
| 2026-12-13 | **Project scaffolding is a managed `AGENTS.md` block**, never a whole-file write | A project may already have instructions; markers let a reinstall update only its own text | proposed |
| 2026-12-13 | **`--scaffold` has two natures and an off switch** (`usage`, `dev`, `none`) | A song workspace and a skill-debug workspace need different instructions | proposed |
| 2026-12-13 | **The scaffold is project-only**; `--global` never writes `AGENTS.md` or a command | A global file would tell every project it is a song workspace | proposed |
| 2026-12-13 | **`--command` is opt-in and writes `.opencode/commands/song.md`** | A command pins the `song` agent for a weak model; it is off by default so it cannot shadow a user's global `/song` | proposed |
| 2026-12-13 | **`AGENTS.md` points at `SKILL.md` and does not copy the loop** | Always-loaded text costs tokens and a second copy rots | proposed |
| 2026-12-13 | **No `CLAUDE.md` is written**; Claude Code reads `AGENTS.md` when no `CLAUDE.md` exists | A `CLAUDE.md` suppresses `AGENTS.md` by default; one instruction file is enough | proposed |
| 2026-12-13 | **claude.ai does not read `AGENTS.md`**; the upload stays unchanged | The upload is one skill folder, not a project; the trigger is the `SKILL.md` description and the `/` menu | proposed |
| 2026-12-13 | **The `.skill` and claude bundles carry no scaffold**; the template workspace keeps the usage block | A scaffold inside the bundle would sit at the skill's own root and give the wrong instruction | proposed |
| 2026-12-13 | **`--project` on the source checkout is refused** | The repo's `AGENTS.md` is for developing the skill; copying the skill over itself would pollute the checkout | proposed |

---

## Appendix A — draft blocks

The starting text, not a final word-for-word spec. Tests assert the key
sentences, not every line. `@SKILL_DIR@` and `@SOURCE@` are substituted by
`install.sh`; the markers are fixed.

### `scaffolding/agents_usage.md`

```md
<!-- abc-score-writer:begin (managed by install.sh; edits inside are replaced) -->
# This is a song workspace

This project runs the `abc-score-writer` skill. It is not the skill's source
repository.

- Skill: `@SKILL_DIR@/SKILL.md`
- Output: `songs/<run>/out.zip`

## Start a song

Give the agent the lyrics and the style, then ask for the score:

    Write the ABC score for the lyrics+style in <file>

In OpenCode, use the `song` agent. In Claude Code, use `/abc-score-writer`.

## Use the skill, do not improvise

- Read the skill's `SKILL.md` and follow its loop.
- Run the skill's scripts. Do not write ABC notes by hand.
- Never edit `song.abc`. Change the smallest input and recompile.
- If a tool fails, report the error. Do not work around it with hand-written
  music.
- Put each song in its own folder under `songs/`.

## What this project is not

- Not the skill's source. A reinstall replaces the skill folder.
- Not a general music project. Questions outside a score are chat.
<!-- abc-score-writer:end -->
```

### `scaffolding/agents_dev.md`

```md
<!-- abc-score-writer:begin (managed by install.sh; edits inside are replaced) -->
# This is a debug workspace for the skill

This project exists to test the `abc-score-writer` skill. It is not a normal
song workspace, and it is not the skill's source checkout.

- Source checkout: `@SOURCE@`
- Installed copy: `@SKILL_DIR@`
- Source suite: `cd "@SOURCE@" && python3 -m pytest -q`

## Rules

- The installed copy is a build output. A reinstall replaces it. Fix the
  source, then reinstall before testing again.
- Reproduce with a real run. Read the song folder's `trace.jsonl`,
  `status.json` and report files before changing code.
- Do not change a rule to make one fixture pass. Fix the page or the tool, then
  add a test.
- This workspace's `AGENTS.md` is not the template for a user install.
<!-- abc-score-writer:end -->
```

### `scaffolding/command_song.md`

```md
---
description: Write an ABC score from a lyrics-and-style file
agent: song
---

Use the `abc-score-writer` skill for this request. Do not write ABC by hand.
If the request points at a file, read that file first; its text is the paste.

$ARGUMENTS
```
