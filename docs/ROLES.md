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
  -> song runs render-brief and check-brief --require-parameters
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
lyrics_scan.json           the word scan                         composer writes
record.json                what changed and why                  composer writes
record.md                  the same page for the owner to read   composer renders
read_back.json             five answers about the finished score composer writes
read_back.md               the same page for the owner to read   composer renders
provenance.json            corpus material that was reused       composer writes
```

The build files sit beside them: `intake.json`, `blueprint_skeleton.json`,
`fill.json`, `song.abc`, `song.report.json`, `song.validation.abc`. The
packager reads the same names and writes `out.zip`.

In the unattended flow the interpreter writes `lyrics.txt` by splitting the
paste. A human may also supply `lyrics.txt` directly; the composer only needs
the file to exist.

## The song agent (primary)

Owns one run. It reads the owner's message, makes the folder, writes
`input.txt`, and starts the two children in order.

**Input:** the owner's lyrics-and-style paste.
**Output:** `input.txt`, `status.json`, `RUN.md`, and the absolute path of
`out.zip`.

It runs only the brief and delivery commands: `paper.py render-brief`,
`paper.py check-brief`, `song_state.py`, and the inspector when it needs a
delivery card. It does not write the brief, the shape, the score, the record or
the read-back.

## Interpreter (subagent)

Reads the owner's paste and writes the brief. It does not choose a form, a
melody or a bar.

**Input:** `input.txt`.
**Output:** `lyrics.txt`, `style.txt` and `brief.json`.

The interpreter names the key, maqam, meter and tempo, turns the request into
checkable lines (`B1`, `B2`, …), and records style decisions in
`style_decisions`: what was kept, what was dropped, and why. It does not render;
the parent runs `render-brief` and `check-brief`.

It does not write `shape.json`, does not run intake, and does not touch
`song.abc`. It carries four failure modes in mind:

1. **A missing parameter is not a default.** In an unattended run, choose the
   most defensible value, mark it `assumed`, and give the reason.
2. **A line is not a section.** The brief says what the words must carry; the
   shape decides where.
3. **A reference is not a command.** Name the source and let the composer
   decide how to use it.
4. **A promise is not a check.** A line becomes checkable only when the shape
   gives it a relation or an anchor.

## Composer (subagent)

Reads the brief and writes the music.

**Input:** `brief.json` and `lyrics.txt`.
**Output:** `lyrics_working.txt`, `shape.json` (built from the brief),
`form_plan.json`, `fill.json`, `song.abc`, `song.report.json`,
`record.json`, `read_back.json`, `provenance.json` when the corpus was used,
and `out.zip`.

The composer scans the words, builds the shape from that scan, and lets
`paper.py form-plan` re-scan and fit the bar budget. It then runs intake for
the mechanical skeleton and writes the fill. It runs the word gate and the
citation check before packaging. It never reads `input.txt`, `style.txt`, the
raw prompt, seeds or p50s.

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
- The archive keeps the pipeline order (00–14).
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
