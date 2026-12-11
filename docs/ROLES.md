# Roles and the song folder

The work is split by what each role reads and writes. A role owns its page and
its commands. No role owns the whole song alone.

## The song folder

Every song is one folder with fixed names, so a tool can find its input without
a command-line path and the archive can be checked by name:

```text
lyrics.txt                 the words, as given
lyrics_working.txt         the words, with the layout the composer uses
brief.json                 the interpreter's page
brief.md                   the same page for the owner to read
shape.json                 the composer's page
shape.md                   the same page for the owner to read
form_plan.json             the shape, translated for the tools
lyrics_scan.json           the word scan
record.json                what changed and why
record.md                  the same page for the owner to read
read_back.json             five answers about the finished score
read_back.md               the same page for the owner to read
provenance.json            corpus material that was reused
```

The build files sit beside them: `intake.json`, `blueprint_skeleton.json`,
`fill.json`, `song.abc`, `song.report.json`, `song.validation.abc`. The
packager reads the same names and writes `out.zip`.

## Interpreter

Reads the owner's request and writes `brief.json`. It does not choose a form, a
melody or a bar.

**Input:** the request, any reference the owner names, and the source lyrics.
**Output:** `brief.json` (the `parameters` block and the `lines` block) and the
rendered `brief.md`.

The interpreter names the key, maqam, metre and tempo when the owner gives
them, and leaves a value out when the owner has not decided. It turns the
request into checkable lines (`B1`, `B2`, …), one idea per line. It records
style decisions in `style_decisions`: what was kept, what was dropped, and why.

It does not write `shape.json`, does not run intake, and does not touch
`song.abc`. It carries four failure modes in mind:

1. **A missing parameter is not a default.** Ask, or leave it open.
2. **A line is not a section.** The brief says what the words must carry; the
   shape decides where.
3. **A reference is not a command.** Name the source and let the composer
   decide how to use it.
4. **A promise is not a check.** A line becomes checkable only when the shape
   gives it a relation or an anchor.

## Composer

Reads the brief and writes the music.

**Input:** `brief.json`, `lyrics.txt`, `shape.json`, `form_plan.json`.
**Output:** `lyrics_working.txt`, `shape.json` (built from the brief),
`form_plan.json`, `fill.json`, `song.abc`, `song.report.json`,
`record.json`, `read_back.json`, and `provenance.json` when the corpus was
used.

The composer builds the shape before a note. It then lets `paper.py form-plan`
translate the shape, runs intake for the mechanical skeleton, and writes the
fill. It runs the word gate and the citation check before packaging.

It does not read the raw prompt again, does not read seeds or p50s by default,
and does not accept a band as a gate. `--reviewer` shows the owner's numbers;
the composer card stays technical.

## Folder contract

- One song, one folder.
- Fixed names; tools never guess a path.
- JSON is for tools, Markdown is for the owner, and a pair shares a prefix.
- The archive keeps the pipeline order (00–14).
- No generated output inside a source folder.

## Future roles

Two more roles fit additively. They read the same folder and add a page; they
do not change the two live contracts.

**Critic.** Reads `song.abc`, `song.report.json`, `shape.json` and
`record.json`. Writes a critique page with bar references. It does not edit the
score and does not decide the form.

**Manager.** Reads several song folders and one brief set. Fans work out to
interpreters and composers, then collects the archives. It writes only the
assignment and the summary; each song still has one interpreter and one
composer.

Both roles are additive: a missing critic or manager never blocks the loop.
