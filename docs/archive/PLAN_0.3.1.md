# Implementation Plan — 0.3.1: the unattended song session

**Date:** 2026-12-11
**Status:** proposed. No code changes until the owner approves the decisions in
§B.2.
**Base:** `release/0.3.0` at `69ecfac` (tag `v0.3.0` plus two doc commits)
**Source:** audit of `docs/archive/PLAN_0.3.0.md` §12, the full suite, the
dist pair, `install.sh`, the role files, the live docs and the nested
`scores.zip`.
**One sentence:** open a session in a song workspace, paste lyrics plus style,
leave; return to `out.zip` with the ABC score. Interpreter first, composer
second, no human between them.

---

# Part A — Audit of 0.3.0

## A.1 Method

What was run, on this machine, on 2026-12-11:

- `python3 -m pytest -q` with `abc2midi` 4.88 installed: **288 passed, 3
  skipped, 20 subtests passed** (60.7 s).
- The same suite from a fresh extraction of `dist/abc-score-writer-0.3.0.zip`:
  **288 passed, 3 skipped, 20 subtests passed**.
- `./install.sh --project /tmp/...`: **33 files**, all under
  `.opencode/skills/abc-score-writer`, no `.opencode/agents`.
- `./install.sh --project /tmp/... --force --smoke`: **SMOKE OK**.
- `paper.py init`, `render`, `check` on a brief-only folder.
- `intake_lyrics.py` without `--form-plan`.
- Fresh extraction of `dist/abc-score-writer-0.3.0.skill`.
- Nested extraction of `references/v0223_docs.zip` →
  `docs/scores.zip` → `scores/kurd_lyrics_style_antara.txt`.
- `sha256sum`, `unzip -l`, `git status`, `git log origin/release/0.3.0..HEAD`.
- A search for a real 0.3.0 song folder (`brief/1`, `read_back/1`,
  `out.zip`).
- A scan of live docs for pointers to missing files.

## A.2 Definition of done, item by item

`PLAN_0.3.0.md` §12 has fourteen checkboxes. They are reproduced here with the
evidence.

| # | Definition of done | Evidence | Verdict |
|---|---|---|---|
| 1 | `paper.py` builds and checks all four artifacts; broken citations fail | `tests/test_paper.py` passes; manual `init`/`render`/`check`; broken-citation case exits 1 | **pass** |
| 2 | `check_lyrics.py` passes a split verse and fails a moved word | `tests/test_lyrics_fidelity.py` passes | **pass** |
| 3 | Intake requires a form plan; no skeleton carries `ch`; default card has no seeds, p50s or target form | `tests/test_form_plan_required.py`; manual `[no_form_plan]`; `tests/test_defaults_golden.py`; `tests/test_integration.py` | **pass** |
| 4 | Inspector default card is technical; `--reviewer` adds statistics | `tests/test_target_compare.py`, `tests/test_targets.py`, `tests/test_metrics_doc.py` | **pass** |
| 5 | `package_out.py --song-dir` zips the 19 files in order and runs both gates | `tests/test_package_v3.py`; `SLOTS` in `scripts/package_out.py`; both gates in `build()` | **pass** |
| 6 | The live tree is 0.3.x only; no 0.2.x page outside `docs/archive/`; `test_live_docs.py` passes | `docs/` live set is `ai_tools_principles.md`, `CONTEXT.md`, `ROLES.md`; `test_live_docs` passes | **partial** — live docs are 0.3.x, but three live pages point at a plan file that is no longer live (A.4 F8) |
| 7 | `README.md` and `docs/CONTEXT.md` are written from scratch; `PROGRESS.md` is 0.3.x only; old log archived | Files exist and are rewritten; old log at `docs/archive/PROGRESS_0.2.x.md` | **partial** — `CONTEXT` still says the plan is live “until it is archived at release”; `PROGRESS` says the plan is archived and then says “See `docs/PLAN_0.3.0.md` §6” |
| 8 | `SKILL.md` is ≤ 1,180 words with the new loop and headings | `wc -w SKILL.md` = **986**; `tests/test_skill_md_contract.py` passes | **pass** |
| 9 | `docs/ROLES.md` and both agent files exist; the template zip is rebuilt | All exist; `tests/test_roles_contract.py` passes | **pass on existence, fail on usability** — the two agent files have no frontmatter, so OpenCode treats them as primary agents, not subagents (A.4 F1) |
| 10 | Full suite green (`275` grows; `3` skipped stays) | **288 passed, 3 skipped, 20 subtests**; extracted zip same | **pass** |
| 11 | One real song run end to end, pages read, record and read-back present | No 0.3.0 song folder, `out.zip` or `brief/1` run in the repo; the only `out.zip` are 0.2.x sessions | **not evidenced** |
| 12 | `dist/abc-score-writer-0.3.0.zip` and `.skill`, byte-identical; the extracted tree passes the suite | `sha256` differs; **235** files vs **37**; extracted zip suite green; `.skill` carries no tests | **fail** — the pair is not byte-identical, and the claim is in the changelog |
| 13 | Every step pushed; `PROGRESS.md` names the last step and the next; checkpoint tags exist | `HEAD == origin/release/0.3.0`; tags `pre-0.3.0`, `v0.3.0-rc1/2/3`, `v0.3.0` | **pass** |
| 14 | `VERSION` 0.3.0, CHANGELOG entry, tag `v0.3.0`, plan archived | `VERSION` = 0.3.0; tag exists; plan at `docs/archive/PLAN_0.3.0.md`; changelog entry | **pass** — but the changelog repeats the false byte-identical claim |

**Tally:** 9 pass, 2 partial, 1 fail, 1 not evidenced, and 1 pass that hides a
usability failure. The suite is genuinely green. The release is not what the
owner asked for, because the plan never asked for the runner.

## A.3 Workstream exit criteria that were missed

| Plan point | What it required | What is true |
|---|---|---|
| W6 role test | “the two agent files: order words present, forbidden words absent” | The test only reads `docs/templates/abc-debug-template-0.3.0.zip`; it never reads `dist/`, the install destination or frontmatter |
| W6 template | `.opencode/agents/composer.md` rewritten; `.opencode/agents/interpreter.md` new | Both exist, but both lost the `mode: subagent` header the 0.2.23 composer had |
| W6 pointer | `tests/test_skill_md_contract.py` adds `docs/ROLES.md` as a required pointer | The pointer exists in `SKILL.md`, but the installed skill has no `docs/ROLES.md`; the pointer is dead after `install.sh` |
| W8 final sweep | “every archived pointer resolves” | Three live pages point at `docs/PLAN_0.3.0.md`, which does not exist |
| W8 dist | zip and `.skill`, byte-identical | They are different artifacts (A.4 F9) |

## A.4 Findings

### F1 — The two roles are not subagents

`docs/templates/interpreter.md` and `docs/templates/composer.md` start with
`# Interpreter` and `# Composer`. There is no YAML frontmatter.

The 0.2.23 composer file did have it:

```yaml
---
description: Composes one abc-score-writer score ...
mode: subagent
model: deepseek/deepseek-flash#low
permissions:
  - action: subagent
    resource: "*"
    effect: deny
  ...
---
```

OpenCode defaults a custom agent with no `mode` to `primary`. A primary agent
is selected by hand. It cannot be launched with the `subagent` tool. So the
main session cannot run interpreter, wait, then run composer. The 0.3.0 W6
rewrite dropped the header, and the W6 test only checks prose.

**Impact:** the automatic handoff is impossible as shipped.

### F2 — There is no orchestrator and no entry point

`SKILL.md` §1 begins “Read `brief.json`.” It never says “if there is no brief,
interpret first.” `README.md` describes the loop starting at the brief.
`docs/ROLES.md` describes two roles but no one who starts them.

The 0.2.x debug protocol had a facilitator that spawned the composer with the
`subagent` tool. W0 archived `docs/DEBUG_SESSION_TEMPLATE.md`; W6 added the two
roles but no facilitator. The relay was archived, not replaced.

**Impact:** a fresh session given only lyrics+style has no instruction to make
the brief and no instruction to start the composer afterward.

### F3 — `install.sh` installs the skill only

`install.sh` has one destination:

```text
DIR/.opencode/skills/abc-score-writer
```

The allowlist has 33 files: `SKILL.md`, `references/`, `assets/`, `scripts/`.
It has no `agents/`. The install tree confirms it: no
`DIR/.opencode/agents`.

The two role files exist in `docs/templates/` and inside the dist zips, but
nothing copies them. The README’s Install section does not mention agents.

**Impact:** the user runs install, sees no interpreter or composer, and has no
way to start the flow.

### F4 — There is no brief-only check or render

`paper.py render` writes **four** pages: `brief.md`, `shape.md`, `record.md`,
`read_back.md`. The interpreter is told to “render the brief page,” but the
tool renders empty shape/record/read-back pages too.

`paper.py check` loads `form_plan.json` and all four artifacts. On a brief-only
folder it fails:

```text
[paper] missing briefonly/form_plan.json
```

There is no `paper.py check-brief` and no `paper.py render-brief`. The
orchestrator cannot gate the handoff before the composer runs.

**Impact:** the most important boundary in the pipeline is unvalidated.

### F5 — The brief schema is prose, not a contract

The interpreter role says:

```text
- `parameters`: key, maqam, metre and tempo.
```

The JSON key is `meter`, not `metre`. A brief written with `metre` renders
without a metre line and intake silently uses `4/4`. Demonstrated:

```text
# Brief
- **Key:** Dm
- **Maqam:** kurd
- **Tempo:** 80
```

The metre is gone.

`style_decisions` has the same problem. The role says “what was kept, what was
dropped, and why” but not the keys. A list of strings crashes the renderer:

```text
AttributeError: 'str' object has no attribute 'get'
```

`lines` has no stated `role` values (`spine`, `exclusion`, `example`), no
contiguity rule for `B1..Bn`, and no rule for exactly one spine.

**Impact:** a plausible brief can lose a parameter, crash the renderer, or
produce citations the tools cannot resolve.

### F6 — The interpreter is built to ask, and the run has no answer

`docs/ROLES.md` line 48: “A missing parameter is not a default. Ask, or leave
it open.” The negotiation section stops for a “real contradiction.”

The owner wants to leave. If the interpreter asks, the run waits. If it leaves
the parameter open, the composer gets tool defaults: `Dm`, `4/4`, no maqam,
placeholder tempo. The composer role says the parameters block is the source;
it is not told it may fill gaps.

**Impact:** the run either stalls or silently composes in the wrong key, maqam
or meter.

### F7 — The installed skill points at a file it does not ship

`SKILL.md` line 176 points to `docs/ROLES.md`. The installed skill has no
`docs/` folder. The `.skill` bundle has no skill-local `docs/`. The template
zip has `docs/ROLES.md` at the project root, not inside the skill.

**Impact:** the one page that explains the two roles is missing exactly when
the agent is installed.

### F8 — Three live pages point at the archived plan

- `README.md:141`: `docs/PLAN_0.3.0.md`
- `docs/CONTEXT.md:94`: `docs/PLAN_0.3.0.md`
- `PROGRESS.md:21`: `docs/PLAN_0.3.0.md` §6

The file is at `docs/archive/PLAN_0.3.0.md`. The W8 final sweep said every
archived pointer resolves. It does not. `test_live_docs` checks retired
phrases, not dead links.

### F9 — The dist pair is not byte-identical

```text
1d4af5af...  abc-score-writer-0.3.0.zip    235 files, 4,389,110 bytes
2cf2bb25...  abc-score-writer-0.3.0.skill   37 files,   754,685 bytes
```

The `.zip` is a source/release archive; the `.skill` is the runtime bundle.
Both are useful. Calling them a byte-identical pair is false. The claim is in
`CHANGELOG.md` and in the plan’s DoD.

**Impact:** a release-integrity claim that a checksum disproves.

### F10 — The real end-to-end run has no evidence

The plan’s §7 stop point says: “After step 7, run one real song end to end with
the new role and read the pages again.” §12 repeats it.

The repo has no 0.3.0 song folder, no `brief/1` run, no `record.md` or
`read_back.md` from a real song. `sessions/from_the_end/` is 0.2.x. The only
`out.zip` are `round1/demo_a` and `round1/demo_b`.

The run may have happened outside the repo, but the release has no artifact to
show it. The DoD item is unproven.

The real input **is** in `references/v0223_docs.zip`, but one archive deeper
than the docs: `docs/scores.zip` contains
`scores/kurd_lyrics_style_antara.txt`. That file has the style block, the
separator and the Arabic lyrics. The earlier audit looked only at the top-level
`docs/` folder and missed it. The e2e is not blocked; it needs the second
extraction step.

### F11 — A bare lyrics+style paste has no guaranteed trigger

The skill description says “Use when the owner asks for a score, melody, song
or `.abc` file through the brief, shape and paper loop.” A paste of lyrics and
style is not a request for a score.

The two role agents have no `description`, so the model choosing a subagent
cannot see them. There is no `opencode.json` with `default_agent` in the
template. Nothing makes “paste and leave” the default behaviour.

**Impact:** the first message may be answered as chat, or the skill may not
load at all.

### F12 — There is no return contract

The composer writes `out.zip` into the song folder and prints the path to its
parent. The parent session may be closed. Nothing writes a durable
`status.json`, `DONE` or `FAILED` marker. The owner returning has to guess
whether the run finished, stalled or failed.

**Impact:** “leave and come back” has no reliable signal.

## A.5 Root cause

The 0.3.0 plan specified **role text** and **folder names**. It did not specify
the **runtime** that launches the roles, the **metadata** that makes them
subagents, or the **install path** that puts them in a project. Its W6 test
checked words, not behaviour. The 0.2.x facilitator was archived in W0 and not
replaced.

That is why the suite is green and the user’s flow still does not exist.

---

# Part B — 0.3.1 plan

## B.1 Scope

0.3.1 is one release with one purpose: **the unattended handoff**.

It adds:

1. a primary `song` agent that owns the run;
2. `interpreter` and `composer` as real subagents, with headers and
   permissions;
3. a song workspace and a `status.json` return contract;
4. a brief-only check and render, plus an exact brief schema;
5. an unattended rule: choose, mark `assumed`, never ask;
6. an installer that puts the skill and the three agents in the project;
7. a template workspace with `default_agent: song`;
8. tests, including one real end-to-end run.

It does not add audio rendering, a critic, a manager, E6 selection or a web UI.
The output is `out.zip` with the ABC score, ready for the owner’s own
`abc2midi`/synth step.

## B.2 Decisions to lock before code

These are the choices the plan needs. The recommended answer is first.

| # | Decision | Recommendation | Why |
|---|---|---|---|
| D1 | Who owns the run: a primary `song` agent, a command, or the skill itself? | **Primary `song` agent**, set as `default_agent` in the template | A skill is model-selected; a default primary agent is deterministic. The user pastes and leaves |
| D2 | When a parameter is missing in an unattended run: ask, leave open, or choose? | **Choose and mark `assumed`**; record why | “Leave open” falls to `Dm`/`4/4`/no maqam, which is a silent default. A recorded assumption is visible and reviewable |
| D3 | Who splits the pasted lyrics from the style? | **The interpreter** | It is the reader. The composer must not see the raw style text |
| D4 | What is the return signal? | **`status.json` plus `RUN.md` in the song folder** | The chat may be closed. A file survives |
| D5 | Does 0.3.1 ship Claude agents? | **No; `--claude` stays skill-only with a printed warning** | The OpenCode frontmatter (`mode`, permissions) is not Claude’s format. Do it properly later |
| D6 | What is the dist contract? | **`.skill` = runtime bundle; `.zip` = source archive; never call them identical** | Two different jobs. Say so in the README and changelog |
| D7 | Where do songs live? | **`songs/<slug>-<timestamp>/` in a workspace, never inside the skill repo** | The 0.3.0 folder contract forbids generated output in a source folder |

## B.3 Topology

```text
owner
  │  pastes lyrics + style into a session whose default agent is `song`
  ▼
song  (primary; owns the run; no music)
  │  1. writes songs/<slug>/input.txt and status.json
  │  2. spawns interpreter; waits for the background result
  │  3. renders brief.md; validates brief.json and lyrics.txt
  │  4. spawns composer; waits for the background result
  │  5. verifies out.zip; writes status.json = done and RUN.md
  │
  ├──▶ interpreter  (subagent; reads input.txt; writes lyrics.txt,
  │                   style.txt, brief.json; no shell; no music)
  │
  └──▶ composer     (subagent; reads brief.json and lyrics.txt; writes the
                      shape, plan, fill, song.abc, record, read-back, out.zip;
                      no raw input)
```

Both children report back to `song`. The interpreter does not launch the
composer.

No agent reads another’s private material:

- `song` reads the owner’s message and the validation output.
- `interpreter` reads `input.txt`; writes the brief.
- `composer` reads `brief.json` and `lyrics.txt`; never `input.txt` or
  `style.txt`.
- `song` never composes; `interpreter` never composes; `composer` never
  interprets.

## B.4 Folder and handoff contract

One run, one folder. Add four names to the 0.3.0 folder:

```text
input.txt        the owner's paste, verbatim          song writes; interpreter reads
style.txt        the style part, split out            interpreter writes; audit only
status.json      the run state                        song writes; owner reads
RUN.md           the human summary and output path    song writes; owner reads
```

The rest stay as in `docs/ROLES.md`, with one change: in the unattended flow,
`lyrics.txt` is written by the interpreter (split from `input.txt`), not by the
owner.

| Handoff | From → to | Payload | The receiver must not read |
|---|---|---|---|
| Start | owner → `song` | the raw paste | — |
| Brief | `song` → `interpreter` | `song_dir`, `input.txt`, “owner is away” | — |
| Brief back | `interpreter` → `song` | `lyrics.txt`, `style.txt`, `brief.json` | — |
| Compose | `song` → `composer` | `song_dir`, “brief is final” | `input.txt`, `style.txt` |
| Deliver | `composer` → `song` | `out.zip`, `song.abc`, `record.json`, `read_back.json` | — |
| Return | `song` → owner | `status.json`, `RUN.md`, absolute `out.zip` | — |

The parent passes **paths**, not file contents. This keeps the child contexts
fresh and makes the handoff inspectable.

## B.5 The unattended policy

The rule that replaces “ask, or leave it open”:

> In an unattended run, never ask. Choose the most defensible value, write it
> into the brief, mark it `assumed`, and give the reason. A chosen value with a
> reason is not a silent default.

`brief.json` gains two fields:

```json
{
  "schema": "brief/1",
  "parameters": {"key": "Dm", "maqam": "kurd", "meter": "4/4", "tempo": 80},
  "assumed": ["maqam"],
  "assumptions": [
    {"field": "maqam", "value": "kurd", "why": "the style names Kurdish and the lyric is a kurd maqam piece"}
  ],
  "lines": [{"id": "B1", "role": "spine", "text": "..."}],
  "style_decisions": [{"kept": "...", "dropped": "...", "why": "..."}]
}
```

Rules:

- `parameters` has exactly the keys `key`, `maqam`, `meter`, `tempo`. No
  `metre`.
- Every value is present in an unattended run. `assumed` names the ones the
  interpreter chose; `assumptions` says why.
- `lines` is non-empty; ids are `B1..Bn` in order; roles are `spine`,
  `exclusion` or `example`; at least one spine.
- `style_decisions` is a list of objects with `kept`, `dropped`, `why`.
- The interpreter never runs a music tool. The `song` agent runs
  `paper.py render-brief` and `paper.py check-brief` after it returns.

A real contradiction is handled the same way: choose, record the price in
`style_decisions`, and continue. The owner reviews the brief afterward; a
change means a new run, not a stalled one.

## B.6 Workstreams

### W0 — Audit fixes (docs and truth)

**Files:** `README.md`, `docs/CONTEXT.md`, `PROGRESS.md`, `CHANGELOG.md`.

- Replace every `docs/PLAN_0.3.0.md` pointer with
  `docs/archive/PLAN_0.3.0.md`.
- Remove “until it is archived at release” from `CONTEXT`.
- Make `PROGRESS` consistent: archived plan in both places.
- Replace the “byte-identical” claim with the real contract: `.skill` is the
  runtime bundle, `.zip` is the source archive.
- Add a link check to `test_live_docs.py` for live relative paths.

**Done when:** no live page points at a missing file; the changelog and README
describe the two dist artifacts correctly; the link test passes.

### W1 — Agent contracts

**New canonical source:** `agents/song.md`, `agents/interpreter.md`,
`agents/composer.md`.

Why a top-level `agents/` folder: the repo’s `.opencode/` is gitignored, and
`docs/templates/` is a build input. One tracked source, copied to the install
and zipped into the template.

**`agents/interpreter.md`** frontmatter:

```yaml
---
description: Reads a lyrics-and-style paste and writes brief.json for the composer. Used by the song orchestrator. Does not compose.
mode: subagent
permissions:
  - action: subagent
    resource: "*"
    effect: deny
  - action: edit
    resource: "*"
    effect: allow
  - action: edit
    resource: ".opencode/**"
    effect: deny
  - action: edit
    resource: ".opencode/skills/**"
    effect: deny
  - action: shell
    resource: "*"
    effect: deny
  - action: skill
    resource: "*"
    effect: deny
---
```

The body: the four failure modes, the two lint tests, the negotiation table,
the exact schema, and the unattended rule. It reads
`<skill>/references/paper.md` §The brief for the schema. It writes
`lyrics.txt`, `style.txt`, `brief.json`. It does not render; the parent does.

**`agents/composer.md`** frontmatter:

```yaml
---
description: Writes the shape, score, record and read-back from a finished brief. Used by the song orchestrator. Never reads the raw owner message.
mode: subagent
permissions:
  - action: subagent
    resource: "*"
    effect: deny
  - action: edit
    resource: "*"
    effect: allow
  - action: edit
    resource: ".opencode/**"
    effect: deny
  - action: edit
    resource: "SKILL.md"
    effect: deny
  - action: edit
    resource: "scripts/**"
    effect: deny
  - action: edit
    resource: "references/**"
    effect: deny
  - action: edit
    resource: "assets/**"
    effect: deny
  - action: shell
    resource: "*"
    effect: deny
  - action: shell
    resource: "python3 **/scripts/*"
    effect: allow
  - action: skill
    resource: "abc-score-writer"
    effect: allow
---
```

The body: the seven-step order from 0.3.0, plus “read only the folder and the
skill; never `input.txt` or `style.txt`.”

**`agents/song.md`** frontmatter:

```yaml
---
description: Turns a pasted lyrics-and-style brief into a finished score by running the interpreter, then the composer. Default agent for a song session.
mode: primary
permissions:
  - action: subagent
    resource: "*"
    effect: deny
  - action: subagent
    resource: "interpreter"
    effect: allow
  - action: subagent
    resource: "composer"
    effect: allow
  - action: edit
    resource: "*"
    effect: allow
  - action: edit
    resource: ".opencode/**"
    effect: deny
  - action: shell
    resource: "*"
    effect: deny
  - action: shell
    resource: "python3 **/scripts/paper.py *"
    effect: allow
  - action: shell
    resource: "python3 **/scripts/validate_and_inspect.py *"
    effect: allow
  - action: shell
    resource: "unzip -l *"
    effect: allow
---
```

The body is the run protocol (W2 below).

**Done when:** each file parses as an OpenCode agent; `mode` is right; the
composer can run the scripts; the interpreter cannot; `song` can run only the
brief and validation commands.

### W2 — The run protocol and the return contract

**`song` protocol:**

1. Read the owner’s message. If it is not lyrics plus style, answer as chat and
   do not start.
2. Make `songs/<slug>-<timestamp>/`. Write `input.txt` verbatim.
3. Write `status.json`:
   ```json
   {"schema":"run/1","state":"running","stage":"interpreter",
    "song_dir":"/abs/path","started_at":"...","updated_at":"...",
    "interpreter_session":null,"composer_session":null,
    "out_zip":null,"error":null,"attempts":{"interpreter":0,"composer":0}}
   ```
4. Spawn `interpreter` with the folder path and “the owner is away; do not
   ask.” End the turn and wait for the background result.
5. On return: run `paper.py render-brief` and `paper.py check-brief
   --require-parameters`. If it fails, retry once with the error; then write
   `state:"failed"`, `stage:"interpreter"` and stop.
6. Update `status.json` to `stage:"composer"`. Spawn `composer` with the folder
   path and “the brief is final.” End the turn and wait.
7. On return: verify `out.zip`, `song.abc`, `record.json`, `read_back.json`.
   If missing, retry once; then fail.
8. Write `status.json` `state:"done"`, `stage:"done"`, `out_zip` absolute,
   `updated_at`. Write `RUN.md`: the absolute `out.zip`, the key, maqam, meter
   and tempo, the four pages, and one line on what was assumed.
9. Do not poll. Do not answer a child’s question. Do not pass the raw style to
   the composer.

**`status.json` is the return contract.** The owner can open it, `RUN.md`, and
`out.zip` without the chat.

**Done when:** a stubbed run (fake interpreter/composer scripts) moves
`running → done` and writes `status.json`, `RUN.md` and a placeholder `out.zip`;
a failure writes `running → failed` with one error line.

### W3 — The brief contract

**`scripts/paper.py` gains:**

```text
paper.py check-brief <song-dir> [--require-parameters]
paper.py render-brief <song-dir>
paper.py set-param <song-dir> key=value ...   # optional convenience
```

`check-brief` rules:

- file exists and parses;
- `schema == "brief/1"`;
- `parameters` is an object; keys are a subset of `key`, `maqam`, `meter`,
  `tempo`; no `metre`;
- `key` is a string; `maqam` is a string; `meter` matches `N/D`; `tempo` is an
  int in 20..300;
- `--require-parameters` makes all four mandatory;
- `lines` is a non-empty list; ids are `B1..Bn` in order; roles are `spine`,
  `exclusion`, `example`; `text` is non-empty; at least one `spine`;
- `style_decisions` is a list of objects with non-empty `kept`, `dropped`,
  `why`;
- `assumed` is a list of parameter names; `assumptions` is a list of
  `{field, value, why}` and covers every assumed field.

`render-brief` writes **only** `brief.md`. It marks assumed parameters:

```text
- **Maqam:** kurd (assumed: the style names Kurdish)
```

`references/paper.md` is updated with the new commands and the `assumed`
fields. `test_paper.py` covers every reject case.

**Done when:** a brief written with `metre`, a string `style_decisions`, a
missing parameter, a bad tempo, a bad role, or a non-contiguous id fails with
one line; a valid unattended brief passes; `render-brief` writes one page.

### W4 — Installer, template, dist

**`install.sh`:**

- Keep the skill destination.
- Add an agents destination:
  - project: `DIR/.opencode/agents/`
  - global: `~/.config/opencode/agents/`
- Copy `agents/{song,interpreter,composer}.md` one file at a time. Never
  `rm -rf` the agents folder; other agents may live there. `--force` overwrites
  only the three named files.
- `--list` prints both sets.
- `--claude` installs the skill only and prints:
  `[claude] agent files are OpenCode-only in 0.3.1`.
- `--smoke` runs the deployed smoke check, then validates the three agent
  files (frontmatter, mode).
- Update `tests/test_install.py`: the deployed set equals the allowlist plus
  the three agents; `FORBIDDEN` still blocks dev docs; a pre-existing unrelated
  agent survives `--force`.

**Template workspace:** `docs/templates/abc-song-template-0.3.1.zip`

```text
song-workspace/
  opencode.json                 {"default_agent":"song"}
  .opencode/agents/song.md
  .opencode/agents/interpreter.md
  .opencode/agents/composer.md
  .opencode/skills/abc-score-writer/...
  songs/.gitkeep
  README.md                     "paste lyrics + style; leave; open out.zip"
```

**Dist:**

- `dist/abc-score-writer-0.3.1.skill` — runtime bundle: the skill and the
  three agents. No tests, no docs, no project config.
- `dist/abc-score-writer-0.3.1.zip` — source archive: the full repo.
- The README and changelog say which is which. No “byte-identical.”
- A test extracts the `.skill` into a temp project and asserts the three
  agents and the skill are present; a test extracts the `.zip` and runs the
  suite.

**Done when:** `./install.sh --project DIR` creates
`DIR/.opencode/skills/abc-score-writer` and
`DIR/.opencode/agents/{song,interpreter,composer}.md`; `--force` keeps an
unrelated agent; the template opens with `song` as default; the `.skill`
extracts to a working runtime.

### W5 — Tests

| Test | What it proves |
|---|---|
| `test_agents.py` | frontmatter parses; `song` is primary, the other two are subagents; descriptions exist; permissions are sane; the interpreter has no shell; the composer can run scripts |
| `test_install_agents.py` | project/global install; `--list`; `--force` safety; Claude warning |
| `test_template_workspace.py` | `opencode.json` has `default_agent: song`; the three agents and the skill are present; the agent bytes match `agents/` |
| `test_brief_contract.py` | every `check-brief` reject case; valid unattended brief; `render-brief` writes one page; `metre` is rejected |
| `test_run_contract.py` | a stub run writes `status.json` through `running → done` and `running → failed`; `RUN.md` names the absolute `out.zip` |
| `test_orchestrator_prompt.py` | the `song` body says interpreter first, composer second, wait for the result, no polling, no questions, no raw style to the composer |
| `test_dist_truth.py` | `.skill` and `.zip` are different by design; the changelog does not claim identical |
| `test_live_docs.py` (extended) | no live pointer to a missing file |
| `test_skill_links.py` | every file pointer in `SKILL.md` exists inside the installed skill; there is no `docs/` pointer |
| `tests/e2e_unattended.py` (manual) | one real run with the Antara input: paste, leave, `status.json` done, `out.zip` with slots 00–14 |

**Done when:** the unit/contract suite is green without a model; the e2e script
is documented and passes once with the real input.

### W6 — Docs, pointers and decisions

- `README.md`: a Quickstart at the top: “Open the song workspace. Paste lyrics
  and style. Leave. Open `songs/<run>/out.zip`.” Then the loop.
- `docs/CONTEXT.md`: add the `song` role and the handoff diagram; remove the
  dead plan pointer.
- `docs/ROLES.md`: add the `song` role, the subagent modes, the handoff table,
  and the unattended rule. `lyrics.txt` is written by the interpreter in the
  unattended flow.
- `SKILL.md`: delete the `docs/ROLES.md` pointer. The shipped skill has no
  `docs/` folder, so that pointer is dead after `install.sh`. Keep
  `references/paper.md` as the only schema pointer. `docs/ROLES.md` stays a
  repo page, not a shipped file.
- `tests/test_skill_md_contract.py`: replace the required `docs/ROLES.md`
  pointer with a check that every pointer resolves inside the skill.
- `docs/ai_tools_principles.md`: no change unless the new `check-brief` is
  treated as a gate. It is a syntax gate, which fits the charter.
- Add the decision rows in §B.11 to a new live `docs/DECISIONS.md`; link it
  from `docs/CONTEXT.md`. Do not append to the archived 0.2.x decision log in
  `docs/archive/DELIBERATION_paradigm_shift.md`.
- `PROGRESS.md`: 0.3.1 checklist.

### W7 — Release and the real run

- `VERSION` 0.3.1; `SKILL.md` frontmatter 0.3.1; changelog entry.
- Build the template, `.skill`, `.zip`.
- Run the full suite twice (with and without pytest cache).
- Run `tests/e2e_unattended.py` with the real Antara input.
- Read `brief.md`, `shape.md`, `record.md`, `read_back.md` from the run.
- Tag `v0.3.1`.

## B.7 Acceptance: the Antara run

**Input.** `kurd_lyrics_style_antara.txt` is tracked inside
`references/v0223_docs.zip` → `docs/scores.zip` → `scores/`. It holds a
`Style:` block, a `---` separator and the Arabic lyrics with section tags.

The e2e extracts both archives to a temp folder and passes that path to the
workspace as `input.txt`. Do not add a second copy to `tests/fixtures/`; a
duplicate will drift from the source.

**Setup.**

```bash
unzip abc-song-template-0.3.1.zip
cd song-workspace
opencode
```

The session opens with `song` as the default agent. The owner pastes the file
and leaves.

**Expected, without further input:**

```text
songs/antara-2026-.../
  input.txt
  status.json                 state=done, stage=done
  RUN.md
  lyrics.txt
  style.txt
  brief.json                  schema=brief/1, four parameters, assumed list
  brief.md
  shape.json  shape.md
  form_plan.json
  lyrics_working.txt
  lyrics_scan.json
  intake.json
  blueprint_skeleton.json
  fill.json
  song.abc
  song.report.json
  song.validation.abc
  record.json  record.md
  read_back.json  read_back.md
  provenance.json
  out.zip                     19 slots, 00-14
```

**Checks:**

- `status.json` moved `running → done` without a question.
- `brief.json` has key, maqam, meter, tempo; any chosen value is in `assumed`
  with a reason.
- `paper.py check` passes.
- `package_out.py` wrote the zip, which means both hard gates passed.
- `out.zip` contains `09_song.abc`; the owner can run `abc2midi` on it.
- The run wrote no file outside `songs/antara-.../`.

**Failure paths:**

- Interpreter returns an invalid brief: one retry, then `state=failed`,
  `stage=interpreter`, one error line in `status.json`.
- Composer hits a hard gate: one retry, then `state=failed`,
  `stage=composer`, the gate’s one line.
- A child asks a question: it goes idle; the parent does not answer; the
  parent treats the missing artifact as failure after the wait. The status
  says `failed`, not `running` forever.
- The owner returns early: `status.json` says `running` with the stage; the
  folder is inspectable; nothing is half-written outside the run folder.

## B.8 Out of scope

- **Audio/MP3.** The skill delivers ABC. `abc2midi` plus the owner’s synth is
  the next step. A `make-midi` helper can be 0.3.2.
- **Critic and manager.** Additive later.
- **E6 selection.** Not this release.
- **Claude agent variants.** OpenCode first; `--claude` skill-only with a
  warning.
- **A web UI.** No.

## B.9 Risks

| Risk | Guard |
|---|---|
| A child model asks a question anyway | The role says never ask; the parent does not answer; missing artifact = failed; test the prompt text |
| The parent polls or spawns twice | The `song` prompt says spawn once, end the turn, wait; `test_orchestrator_prompt.py` checks the words; the e2e log is reviewed |
| Subagent step cap truncates a song | Set `steps` on the composer high enough (e.g. 300) and on the interpreter low (e.g. 20); a truncated child leaves missing files and the parent fails cleanly |
| The installer wipes a user’s agents | Copy three named files; never `rm -rf` the agents folder; test an unrelated agent survives `--force` |
| `default_agent` is invasive | The template sets it; `install.sh` does not edit `opencode.json`; the README gives the one-line manual config |
| The real input is nested two archives deep | The e2e extracts `references/v0223_docs.zip`, then `docs/scores.zip`, then fails loudly if the lyric file is absent |
| The brief schema drifts again | One schema in `references/paper.md`; `check-brief` is the gate; the interpreter reads the reference, not a copy |
| The composer still sees the raw style | The parent passes only the folder; the composer prompt forbids `input.txt`/`style.txt`; the e2e reads the brief, not the style |

## B.10 Definition of done

- [ ] `song`, `interpreter`, `composer` exist as OpenCode agents; the first is
      primary, the other two are subagents.
- [ ] `./install.sh --project DIR` installs the skill and the three agents;
      `--force` does not remove unrelated agents.
- [ ] The template workspace opens with `song` as the default agent.
- [ ] `paper.py check-brief` and `render-brief` work; `metre` is rejected;
      string `style_decisions` is rejected; a valid unattended brief passes.
- [ ] The unattended rule is in the interpreter prompt and the brief records
      `assumed` values with reasons.
- [ ] A stub run writes `status.json` through `running → done` and
      `running → failed`; `RUN.md` names the absolute `out.zip`.
- [ ] One real Antara run: paste, leave, return to `out.zip`; no question; the
      four pages are present; `09_song.abc` is in the zip.
- [ ] The three live pointers to `docs/PLAN_0.3.0.md` are fixed; `SKILL.md`
      points only at files inside the installed skill.
- [ ] The changelog and README describe `.skill` vs `.zip` correctly; no
      byte-identical claim.
- [ ] Full suite green; the extracted `.zip` suite green; the `.skill`
      extracts to the runtime.
- [ ] `VERSION` 0.3.1; tag `v0.3.1`; plan archived.

## B.11 Decision rows to add

| Date | Decision | Status |
|---|---|---|
| 2026-12-11 | **The run has a primary `song` agent**; it owns the folder and the handoff, and never composes | proposed |
| 2026-12-11 | **Interpreter and composer are subagents** with `mode: subagent`, descriptions and permissions | proposed |
| 2026-12-11 | **In an unattended run the interpreter chooses and records assumptions**; it never asks and never leaves a parameter to a silent default | proposed |
| 2026-12-11 | **The interpreter splits the paste into `lyrics.txt` and `style.txt`**; the composer reads neither raw file | proposed |
| 2026-12-11 | **`status.json` and `RUN.md` are the return contract**; the chat is not | proposed |
| 2026-12-11 | **0.3.1 installs OpenCode agents; `--claude` remains skill-only** | proposed |
| 2026-12-11 | **`.skill` is the runtime bundle; `.zip` is the source archive**; they are not byte-identical | proposed |
| 2026-12-11 | **A real Antara run is the release test**; the input is extracted from `references/v0223_docs.zip` → `docs/scores.zip` | proposed |
