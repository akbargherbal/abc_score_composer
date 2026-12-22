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
  -> interpreter saves source lyrics, scans, runs the budget card and writes brief.json
  -> song runs check-brief --require-parameters --require-duration --require-style
  -> composer builds the default score and out.zip
  -> song validates and verifies
  -> song writes status.json done and RUN.md
  -> owner opens out.zip
```

Full review adds the paper pages and `--full-review`; the default run has no
shape-first step.

No agent reads another agent's private material:

- `song` reads the owner's message and the validation output.
- `interpreter` reads `input.txt`; it writes the brief.
- `composer` reads `brief.json` and `lyrics.txt`; it never reads `input.txt` or
  `style.txt`.
- `song` never composes, `interpreter` never composes, `composer` never
  interprets.

## The song folder

Every song is one folder with fixed names, so a tool can find its input without
a command-line path and the archive can be checked by name. Default delivery
uses:

```text
input.txt                  the owner's paste, verbatim          song writes
style.txt                  the style part, split out            interpreter writes
status.json                the run state                         song writes
RUN.md                     the human summary and output path     song writes
lyrics.txt                 the owner's words, verbatim           save_lyrics.py
source.json                source sha256 and byte count          save_lyrics.py
lyrics_working.txt         the layout copy                       save_lyrics.py
brief.json                 the compact interpreter page          interpreter writes
budget.json                the room table                        interpreter / arrange
arrangement.json           chosen arrangement (sections route)  composer
lyrics_scan.json           words, syllables and prosody          scan
form_plan.json             line bar counts                       arrange apply / default-form
intake.json                lines, prosody and line plan          arrange apply / default-form
blueprint_skeleton.json    bars and @line references             arrange apply / default-form
melody.json                pitches and named rhythm cells        composer
ins.json                   second-voice motif and section map    composer
fill.json                  exact bar cells                       author_fill / write_ins
song.abc                   the compiled score                    compiler writes
song.validation.abc        validation copy with w: words         compiler writes
report.json                the one compact delivery report       inspector writes
provenance.json            source material that was reused       composer writes
```

History copies under `16_work/history/` stay local and are not packed in
`out.zip` by default. Full review adds `brief.md`, `shape.json`/`shape.md`,
`plan.json`, `record.json`/`record.md`, `read_back.json`/`read_back.md`,
`craft.json` and `song.report.json`. The packager reads the same names and
writes `out.zip`.

In the unattended flow the interpreter saves the source lyrics with
`save_lyrics.py`; nobody types or edits `lyrics.txt`.

## The song agent (primary)

Owns one run: the folder, the handoff and the return files. It runs only the
brief, delivery and verify/done commands. It never composes or interprets.
Card: `agents/song.md`.

## Interpreter (subagent)

Reads the owner's paste, saves the source lyrics, runs the scan and length card,
and writes the brief. It names the key, maqam, meter, tempo and the duration
range, turns the request into checkable lines, and records style decisions. It
does not choose a form, a melody or a bar. Card: `agents/interpreter.md`.

## Composer (subagent)

Reads the brief and writes the music: `arrangement.json` via
`arrange.py sections` from the options table (editing only tempo or a trade
reason), `melody.json` (`melody/2`) from `sketch_melody.py` and the cards,
`ins.json` (`ins/2`) for `write_ins.py`, `fill.json`, the score, `report.json`
and `out.zip`. In full review it also writes the shape, plan,
record and read-back. It never reads `input.txt` or `style.txt`. Card:
`agents/composer.md`.

## Handoff

| Handoff | From → to | Payload | The receiver must not |
|---|---|---|---|
| Start | owner → `song` | the raw paste | — |
| Brief | `song` → `interpreter` | `song_dir`, `input.txt`, "owner is away" | — |
| Brief back | `interpreter` → `song` | `lyrics.txt`, `source.json`, `style.txt`, `brief.json` | — |
| Compose | `song` → `composer` | `song_dir`, "brief is final" | `input.txt`, `style.txt` |
| Deliver | `composer` → `song` | `out.zip`, `song.abc`, `report.json` | — |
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
failed. `RUN.md` is the human summary: the output path, the four parameters, any
full-review pages, and what was assumed. The chat is not the return contract.

## Folder contract

- One song, one folder with the fixed names above.
- Never hand-edit `song.abc`; change the skeleton, fill or form plan and
  recompile.
- The default delivery zip carries the fixed slots and `16_work/` work files;
  local history is omitted unless requested. Full review adds the paper slots.
- `song_state.py verify` checks the delivery; `song_state.py done` writes the
  final state and `RUN.md`.
