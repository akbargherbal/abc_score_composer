# Roles, modes and the song folder

The work is split by what each role reads and writes. A role owns its page and
its commands. No role owns the whole song alone.

## Modes

- **`song`** is a **primary** agent. It owns the run, the folder and the
  handoff. It never composes.
- **`interpreter`**, **`composer`** and **`judge`** are **subagents**. The
  `song` agent launches them with the `subagent` tool and receives their
  report.
- A subagent runs in a fresh child session. The parent passes paths, not file
  contents, so each child reads only its own material.

## The run

```text
owner pastes lyrics + style into a session whose default agent is song
  -> song writes songs/<slug>-<timestamp>/input.txt and status.json
  -> interpreter saves source lyrics, scans, runs the budget card and writes brief.json
  -> song runs check-brief --require-parameters --require-duration --require-style
  -> composer builds the default score and out.zip
  -> song validates and verifies; judge writes judge.md beside out.zip
  -> song records the judge outcome, writes status.json done and RUN.md
  -> owner opens out.zip (and judge.md when present)
```

Full review adds the paper pages and `--full-review`; the default run has no
shape-first step.

No agent reads another agent's private material:

- `song` reads the owner's message and the validation output.
- `interpreter` reads `input.txt`; it writes the brief.
- `composer` reads `brief.json` and `lyrics.txt`; it never reads `input.txt`,
  `style.txt` or `judge.md`.
- `judge` reads the finished package read-only and writes only `judge.md`
  beside `out.zip`; it never edits the score, package or tools.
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
arrangement.json           the model's chosen arrangement         composer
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
judge.md                   one-page read-only owner review       judge writes (beside out.zip, never in zip)
```

Full review adds `brief.md`, `shape.json`/`shape.md`, `plan.json`,
`record.json`/`record.md`, `read_back.json`/`read_back.md`, `craft.json` and
`song.report.json`. The packager reads the same names and writes `out.zip`.

In the unattended flow the interpreter saves the source lyrics with
`save_lyrics.py`; nobody types or edits `lyrics.txt`.

## The song agent (primary)

Owns one run: the folder, the handoff and the return files. It runs only the
brief, delivery and judge-record commands. It never composes or interprets.
Card: `agents/song.md`.

## Interpreter (subagent)

Reads the owner's paste, saves the source lyrics, runs the scan and length card,
and writes the brief. It names the key, maqam, meter, tempo and the duration
range, turns the request into checkable lines, and records style decisions. It
does not choose a form, a melody or a bar. Card: `agents/interpreter.md`.

## Composer (subagent)

Reads the brief and writes the music: `arrangement.json` from
`arrange.py options`, `melody.json` (`melody/2`) from the `sketch_melody.py`
options card, `ins.json` (`ins/2`) for `write_ins.py`, `fill.json`, the score,
`report.json`, the `audit_score.py` report and `out.zip`, plus card answers or
departure reasons in `16_work/craft_decisions.json`. In full review it also
writes the shape, plan, record and read-back. It never reads `input.txt`,
`style.txt` or `judge.md`. Card: `agents/composer.md`.

## Judge (subagent)

Reads the finished package read-only after packaging: `out.zip` or the song
folder, `report.json`, `16_work/craft_decisions.json` and the brief/choices as
needed. Writes one short Markdown page, `judge.md`, beside `out.zip` and outside
the sealed zip, with separate **Compliance**, **Craft / generic tells** and
**Ear / render** sections, bar/line references and `score fact` / `likely ear` /
`needs ear` tags, at most three listening checks, and states its `**Review mode:** independent`
when the separate subagent writes it (single-agent hosts write
`self-review (same agent)`). It offers no overall score, grade, gate or target
and no composer note. Card: `agents/judge.md`;
rules: `references/judge.md`. A missing or failed judge page never blocks
delivery or `done`.

## The default form step

`arrange.py options` computes the table; the composer writes
`arrangement.json`; `arrange.py apply` validates it, re-tags
`lyrics_working.txt`, writes the form plan, budget, intake and skeleton. `intake_lyrics.py --default-form`, `melody.json`,
`fill.json`, the score, `report.json` and `out.zip` follow. See
`references/arrangement.md`.

## Handoff

| Handoff | From → to | Payload | The receiver must not |
|---|---|---|---|
| Start | owner → `song` | the raw paste | — |
| Brief | `song` → `interpreter` | `song_dir`, `input.txt`, "owner is away" | — |
| Brief back | `interpreter` → `song` | `lyrics.txt`, `source.json`, `style.txt`, `brief.json` | — |
| Compose | `song` → `composer` | `song_dir`, "brief is final" | `input.txt`, `style.txt` |
| Deliver | `composer` → `song` | `out.zip`, `song.abc`, `report.json` | — |
| Judge | `song` → `judge` | `song_dir` (read-only) | edit score or package |
| Judge back | `judge` → `song` | `judge.md` beside `out.zip` | — |
| Return | `song` → owner | `status.json`, `RUN.md`, absolute `out.zip`, `judge.md` when present | — |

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
`song_dir`, the absolute `out_zip` when finished, the judge outcome/path when
recorded, and one error line when failed. `RUN.md` is the human summary: the
output path, judge line, the four parameters, any full-review pages, and what
was assumed. The chat is not the return contract.

## Folder contract

- One song, one folder.
- Fixed names; tools never guess a path.
- JSON is for tools; the owner-facing Markdown pages appear in full review,
  and `judge.md` is the one-page owner review beside `out.zip`.
- The archive keeps the pipeline order: default slots plus `15_trace.jsonl`
  and `16_work/`; `judge.md` stays outside the zip. The slot lists are in
  `references/package.md`.
- No generated output inside a source folder. Songs live in `songs/` in a
  workspace, never inside the skill repository.

## Future roles

One more role fits additively. It reads the same folder and adds a page; it
does not change the live contracts.

**Critic (now the judge).** The read-only `judge` subagent is the first
version of this role: it reads the finished package and writes `judge.md` with
bar references for the owner. It does not edit the score, decide the form, or
feed the composer. A future multi-song critic could add full-review readings.

**Manager.** Reads several song folders and one brief set. Fans work out to
interpreters and composers, then collects the archives. It writes only the
assignment and the summary; each song still has one interpreter and one
composer.

The manager is additive: a missing manager never blocks the loop, and the
judge never gates delivery.
