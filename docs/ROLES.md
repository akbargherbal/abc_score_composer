# Roles, modes and the song folder

The work is split by what each role reads and writes. A role owns its page and
its commands. No role owns the whole song alone.

## Modes

- **`song`** is a **primary** agent. It owns the run, the folder and the
  handoff. It never composes.
- **`interpreter`** and **`composer`** are **subagents**. The `song` agent
  launches them with the `subagent` tool and receives their report.
- A subagent runs in a fresh child session. The parent passes paths, not file
  contents, so each child reads only its own material.

## The run

```text
owner pastes lyrics + style into a session whose default agent is song
  -> song writes songs/<slug>-<timestamp>/input.txt and status.json
  -> interpreter writes lyrics.txt, style.txt and brief.json
  -> song runs render-brief and check-brief --require-parameters --require-duration
  -> composer writes the shape, plan, score, record, read-back and out.zip
  -> song verifies, writes status.json done and RUN.md
  -> owner opens out.zip
```

No agent reads another agent's private material:

- `song` reads the owner's message and the validation output.
- `interpreter` reads `input.txt`; it writes the brief.
- `composer` reads `brief.json` and `lyrics.txt`; it never reads `input.txt` or
  `style.txt`.
- `song` never composes, `interpreter` never composes, `composer` never
  interprets.

## The song folder

Every song is one folder with fixed names, so a tool can find its input without
a command-line path and the archive can be checked by name:

```text
input.txt                  the owner's paste, verbatim          song writes
style.txt                  the style part, split out            interpreter writes
status.json                the run state                         song writes
RUN.md                     the human summary and output path     song writes
lyrics.txt                 the words, as given                   interpreter writes
lyrics_working.txt         the words, with the composer's layout composer writes
brief.json                 the interpreter's page                interpreter writes
brief.md                   the same page for the owner to read   song renders
shape.json                 the composer's page                   composer writes
shape.md                   the same page for the owner to read   composer renders
form_plan.json             the shape, translated for the tools   composer writes
plan.json                  the musical plan before the fill      composer writes
lyrics_scan.json           the word scan                         composer writes
record.json                what changed and why                  composer writes
record.md                  the same page for the owner to read   composer renders
read_back.json             five answers about the finished score composer writes
read_back.md               the same page for the owner to read   composer renders
provenance.json            corpus material that was reused       composer writes
```

The build files sit beside them: `budget.json`, `intake.json`,
`blueprint_skeleton.json`, `fill.json`, `song.abc`, `song.report.json`,
`song.validation.abc`, `craft.json`. The
packager reads the same names and writes `out.zip`.

In the unattended flow the interpreter writes `lyrics.txt` by splitting the
paste. A human may also supply `lyrics.txt` directly; the composer only needs
the file to exist.

## The song agent (primary)

Owns one run: the folder, the handoff and the return files. It runs only the
brief and delivery commands. It never composes or interprets. Card:
`agents/song.md`.

## Interpreter (subagent)

Reads the owner's paste and writes the brief. It names the key, maqam, meter,
tempo and the duration range, runs the length card to derive the ceiling, turns
the request into checkable lines, and records style decisions. It does not choose a form, a melody or a bar. Card:
`agents/interpreter.md`.

## Composer (subagent)

Reads the brief and writes the music: shape, form plan, fill, score, record,
read-back and `out.zip`. It never reads `input.txt` or `style.txt`. Card:
`agents/composer.md`.

## Handoff

| Handoff | From → to | Payload | The receiver must not read |
|---|---|---|---|
| Start | owner → `song` | the raw paste | — |
| Brief | `song` → `interpreter` | `song_dir`, `input.txt`, "owner is away" | — |
| Brief back | `interpreter` → `song` | `lyrics.txt`, `style.txt`, `brief.json` | — |
| Compose | `song` → `composer` | `song_dir`, "brief is final" | `input.txt`, `style.txt` |
| Deliver | `composer` → `song` | `out.zip`, `song.abc`, `record.json`, `read_back.json` | — |
| Return | `song` → owner | `status.json`, `RUN.md`, absolute `out.zip` | — |

## Unattended rule

The owner leaves. The run does not wait for an answer.

> Never ask. Choose the most defensible value, write it into the brief, mark it
> `assumed`, and give the reason. A chosen value with a reason is not a silent
> default.

A real contradiction is handled the same way: choose, record the price in
`style_decisions`, and continue. The owner reviews the brief afterward; a change
means a new run, not a stalled one.

## Return contract

`status.json` says `running`, `done` or `failed`, the stage, the absolute
`song_dir`, the absolute `out_zip` when finished, and one error line when
failed. `RUN.md` is the human summary: the output path, the four parameters,
the four pages, and what was assumed. The chat is not the return contract.

## Folder contract

- One song, one folder.
- Fixed names; tools never guess a path.
- JSON is for tools, Markdown is for the owner, and a pair shares a prefix.
- The archive keeps the pipeline order: slots 00–14, `15_trace.jsonl`,
  then `16_work/` for the agent files.
- No generated output inside a source folder. Songs live in `songs/` in a
  workspace, never inside the skill repository.

## Future roles

Two more roles fit additively. They read the same folder and add a page; they
do not change the live contracts.

**Critic.** Reads `song.abc`, `song.report.json`, `shape.json` and
`record.json`. Writes a critique page with bar references. It does not edit the
score and does not decide the form.

**Manager.** Reads several song folders and one brief set. Fans work out to
interpreters and composers, then collects the archives. It writes only the
assignment and the summary; each song still has one interpreter and one
composer.

Both roles are additive: a missing critic or manager never blocks the loop.
