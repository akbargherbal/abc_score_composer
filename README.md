# abc-score-writer

Turn a lyrics-and-style paste into a complete two-voice Arabic song score in
ABC.

The model writes the music. Deterministic Python tools handle notation maths,
bar sums, syllable alignment, maqam spelling and abc2midi validation. The tools
measure; they do not compose. A report is a question, not an order.

## Quickstart

1. Unzip `docs/templates/abc-song-template-0.3.9.zip` and open the
   `song-workspace/` folder.
2. Paste the lyrics and the style. The session opens with `song` as the default
   agent.
3. Leave. The run does not ask questions.
4. Return and open `songs/<run>/out.zip`. `status.json` and `RUN.md` say what
   happened.

The output is the ABC score. `abc2midi` and the owner's synth are the next step;
this release does not render audio.

## The run

```text
owner pastes lyrics + style
  -> song writes input.txt and status.json
  -> interpreter writes lyrics.txt, style.txt and brief.json
  -> song runs render-brief and check-brief --require-parameters --require-duration
  -> composer writes the shape, score, record, read-back and out.zip
  -> song verifies, writes status.json done and RUN.md
  -> owner opens out.zip
```

`song` is a primary agent. `interpreter` and `composer` are subagents. The
parent passes paths, not file contents. The composer never reads `input.txt` or
`style.txt`.

In an unattended run the interpreter never asks. It chooses the most defensible
value, marks it `assumed`, and records the reason in `assumptions`.

## The composer loop

```text
brief -> scan -> shape -> form plan -> words -> write -> inspect -> read-back + record -> package
```

1. **Brief.** The interpreter reads the paste and writes `brief.json`: key,
   maqam, meter, tempo, then the checkable lines (`B1`, `B2`, …).
2. **Scan.** The composer runs `paper.py scan-lyrics` so the words, not a
   guess, set each section's bar budget.
3. **Shape.** The composer builds `shape.json` before a note: sections, bars
   taken from the scan, kinds, voice split, relations, anchors and the material
   deliberately cut.
4. **Form plan.** `paper.py form-plan` re-scans, turns the shape into
   `form_plan.json`, and grows any section whose `vocal_bars` cannot hold its
   lines. The plan is mandatory; lyric headers never decide the form. Then
   `paper.py plan` writes `plan.json`, which the composer fills with section
   means, line ends, the hook and the climax before writing a note.
5. **Words.** `lyrics.txt` is the source. `lyrics_working.txt` is the composer's
   layout: tags, punctuation and line breaks are free, the word sequence is
   not. Copy the source to the working file once before the check.
6. **Write.** Intake builds the mechanical skeleton from the brief and the plan.
   The composer writes `fill.json`, works anchors first, then fills, then
   subtracts.
7. **Inspect.** Compile and run the technical card. Fix every hard gate. Change
   the smallest unit and recompile; never edit `song.abc`.
8. **Read-back and record.** Answer the five questions about the finished score
   and write the bars the owner can check.
9. **Package.** Run both checks and zip the folder.

## The song folder

One song is one folder with fixed names, so tools never guess a path:

```text
input.txt               the owner's paste, verbatim
style.txt               the style part, split out
status.json             the run state
RUN.md                  the human summary and output path
lyrics.txt              the words, as given
lyrics_working.txt      the composer's layout
brief.json              brief.md
shape.json              shape.md
form_plan.json
plan.json
lyrics_scan.json
intake.json
blueprint_skeleton.json
fill.json
song.abc
song.report.json
song.validation.abc
record.json             record.md
read_back.json          read_back.md
provenance.json         corpus material that was reused
```

JSON is for tools, Markdown is for the owner, and a pair shares a name. The
archive keeps the pipeline order: `package_out.py` prefixes each file `00`–`14`.

## Commands

```bash
# Owner pages
python3 scripts/paper.py init song
python3 scripts/paper.py add brief "the first line" --role spine
python3 scripts/paper.py add shape --section "Verse 1" --id verse_1 --bars 8 --kind verse
python3 scripts/paper.py scan-lyrics song
python3 scripts/paper.py form-plan song
python3 scripts/paper.py render song
python3 scripts/paper.py check song

# The brief gate and the run state
python3 scripts/paper.py check-brief song --require-parameters --require-duration
python3 scripts/paper.py render-brief song
python3 scripts/song_state.py start song
python3 scripts/song_state.py verify song
python3 scripts/song_state.py done song --out-zip song/out.zip

# Words
cp song/lyrics.txt song/lyrics_working.txt
python3 scripts/check_lyrics.py song
python3 scripts/intake_lyrics.py --scan song/lyrics_working.txt -o song/lyrics_scan.json

# Build
# add --allow-dense "reason" when the form plan used --keep-bars
python3 scripts/intake_lyrics.py --in song/lyrics_working.txt \
  -o song/intake.json --skeleton song/blueprint_skeleton.json \
  --form-plan song/form_plan.json --brief song/brief.json
python3 scripts/compile_abc.py --skeleton song/blueprint_skeleton.json \
  --fill song/fill.json -o song/song.abc --intake song/intake.json \
  --report song/song.report.json --validation-out song/song.validation.abc --strict
python3 scripts/validate_and_inspect.py song/song.abc \
  --report song/song.report.json --validation song/song.validation.abc

# Deliver
python3 scripts/package_out.py --song-dir song -o song/out.zip
```

`validate_and_inspect.py` prints a technical card by default: bar count, errors,
the section table and the shape evidence. `--reviewer` adds corpus bands, p50s
and the target comparison for the owner. Bands never gate a score.

## Hard gates

Only these block delivery:

- bar sums, syllable resolution (`syl_mismatch` / `no_syl`), grid and range;
- an optional chord, motif, repeat, group or tie that does not resolve;
- a missing or duplicate section, a broken meter, an empty score;
- both voices covering the same bars, and the compiler's two-voice layout;
- any abc2midi error or warning;
- a duration that cannot be written on the grid.

`references/gates.md` is the closed list. Everything else is a report.

## Corpus and reuse

The corpus is the owner's source material: copy, adapt, remix and reuse it. It
is chosen after the shape, never before it. Intake does not print seeds or
percentiles by default; they are reviewer material. Record what was reused in
`provenance.json`; it is a receipt, not a warning. See `references/corpus.md`.

## Install

```bash
./install.sh --project DIR     # create DIR if needed; skill, agents, AGENTS.md
./install.sh --global          # the current user's OpenCode folders
./install.sh --list            # the runtime files and agent files
```

`--project DIR` creates `DIR` when it does not exist. It writes
`DIR/.opencode/skills/abc-score-writer`, the three agents in
`DIR/.opencode/agents/`, and a short `DIR/AGENTS.md`. The `AGENTS.md` block says
this is a song workspace: use the skill, run its scripts, and do not write ABC
by hand. It sits between markers, so a reinstall updates only its own text.
`--scaffold dev` writes a skill-debug version instead: source checkout, test
command, “the installed copy is a build output”. `--scaffold none` writes no
`AGENTS.md`.

`--command` also writes `.opencode/commands/song.md`, so `/song ...` selects
the `song` agent. It is off by default and never overwrites an existing command
without `--force`.

`--global` installs the skill and agents only. It never writes `AGENTS.md`.
`--claude` is the Claude Code layout: it writes `.claude/skills/` and an
`AGENTS.md` with that path, and no OpenCode agents. Claude Code before v2.1.277
reads `CLAUDE.md` only; add a one-line `CLAUDE.md` containing `@AGENTS.md`
there. The claude.ai website uses the `dist/…-claude.skill` upload, not this
flag.

`--force` replaces an existing skill install; `--smoke` runs the deployed
end-to-end check and validates the agent files. The repository root is the
skill folder. Tests, docs and development scripts are not copied.

### Starting a song

In an OpenCode project, select the `song` agent (or use `/song` when the
project was installed with `--command`) and give it the lyrics and style:

```text
Write the ABC score for the lyrics+style in path/to/brief.txt
```

The run writes one folder under `songs/` and returns `songs/<run>/out.zip`.
On claude.ai, upload `dist/abc-score-writer-<version>-claude.skill`, enable it,
and pick it from the `/` menu. claude.ai has no project folder and does not
read `AGENTS.md`.

To set the default agent by hand, add this to `opencode.json`:

```json
{"default_agent": "song"}
```

Requires Python 3. `abc2midi` is optional but recommended, because it adds a
notation check to every run. If it is missing: `apt-get update &&
apt-get install abcmidi`, `brew install abcMIDI`, or set
`ABC2MIDI=/path/to/abc2midi`. The skill never installs packages; this is a
local-host choice.

## Dist

Three artifacts, three jobs:

- `dist/abc-score-writer-<version>.skill` — the **runtime bundle**: the installed
  skill and the three agents. No tests, no docs, no project config.
- `dist/abc-score-writer-<version>.zip` — the **source archive**: the full
  repository, including tests and docs.
- `dist/abc-score-writer-<version>-claude.skill` — the **claude.ai upload**: the
  top folder is `abc-score-writer`, one workflow, `$SKILL` paths, no subagents.

They are different files with different jobs. One runs in OpenCode; one is
uploaded to claude.ai; one is the record.

## Tests

```bash
python3 -m pytest -q
python3 tests/smoke_deployed.py <installed skill dir>
python3 tests/e2e_unattended.py --template docs/templates/abc-song-template-0.3.9.zip
```

The suite needs `abc2midi` for the validation tests; without it they skip. The
must-pass set is the 16 liked fixture scores in `tests/fixtures/good/`.

## Where to read next

- `docs/CONTEXT.md` — the one page a fresh session reads after `PROGRESS.md`.
- `docs/ROLES.md` — the song, interpreter and composer roles, the modes, the
  handoff and the unattended rule.
- `docs/DECISIONS.md` — the live decisions.
- `references/` — schemas, craft, metrics, maqam, corpus and the hard gates.
- `docs/PLAN_0.3.8.md` — the design record for this release.
