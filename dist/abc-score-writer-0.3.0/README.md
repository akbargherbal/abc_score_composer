# abc-score-writer

Turn a brief and a shape into a complete two-voice Arabic song score in ABC.

The model writes the music. Deterministic Python tools handle notation maths,
bar sums, syllable alignment, maqam spelling and abc2midi validation. The tools
measure; they do not compose. A report is a question, not an order.

## The loop

```text
brief -> shape -> form plan -> words -> write -> inspect -> read-back + record -> package
```

1. **Brief.** The interpreter reads the owner's request and writes `brief.json`:
   key, maqam, metre, tempo, then the checkable lines (`B1`, `B2`, …).
2. **Shape.** The composer builds `shape.json` before a note: sections, bars,
   kinds, voice split, relations, anchors and the material deliberately cut.
3. **Form plan.** `paper.py form-plan` turns the shape into `form_plan.json`.
   The plan is mandatory; lyric headers never decide the form.
4. **Words.** `lyrics.txt` is the source. `lyrics_working.txt` is the composer's
   layout: tags, punctuation and line breaks are free, the word sequence is not.
5. **Write.** Intake builds the mechanical skeleton from the brief and the plan.
   The composer writes `fill.json`, works anchors first, then fills, then
   subtracts.
6. **Inspect.** Compile and run the technical card. Fix every hard gate. Change
   the smallest unit and recompile; never edit `song.abc`.
7. **Read-back and record.** Answer the five questions about the finished score
   and write the bars the owner can check.
8. **Package.** Run both checks and zip the folder.

## The song folder

One song is one folder with fixed names, so tools never guess a path:

```text
lyrics.txt              the words, as given
lyrics_working.txt      the composer's layout
brief.json              brief.md
shape.json              shape.md
form_plan.json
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
python3 scripts/paper.py form-plan song
python3 scripts/paper.py render song
python3 scripts/paper.py check song

# Words
python3 scripts/check_lyrics.py song
python3 scripts/intake_lyrics.py --scan song/lyrics_working.txt -o song/lyrics_scan.json

# Build
python3 scripts/intake_lyrics.py --in song/lyrics_working.txt \
  -o song/intake.json --skeleton song/blueprint_skeleton.json \
  --form-plan song/form_plan.json --brief song/brief.json
python3 scripts/compile_abc.py --skeleton song/blueprint_skeleton.json \
  --fill song/fill.json -o song/song.abc --intake song/intake.json \
  --report song/song.report.json --validation-out song/song.validation.abc --strict
python3 scripts/validate_and_inspect.py song/song.abc \
  --report song/song.report.json --validation song/song.validation.abc

# Deliver
python3 scripts/package_out.py --song-dir song -o out.zip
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
./install.sh --project DIR     # DIR/.opencode/skills/abc-score-writer
./install.sh --global          # the current user's skill folder
./install.sh --list            # the runtime files that will be copied
```

`--claude` installs under `.claude/skills/`; `--force` replaces an existing
install; `--smoke` runs the deployed end-to-end check. The repository root is
the skill folder. Tests, docs and development scripts are not copied.

Requires Python 3 and `abc2midi`. If it is missing: `apt-get update &&
apt-get install abcmidi`, `brew install abcMIDI`, or set
`ABC2MIDI=/path/to/abc2midi`.

## Tests

```bash
python3 -m pytest -q
python3 tests/smoke_deployed.py <installed skill dir>
```

The suite needs `abc2midi` for the validation tests; without it they skip. The
must-pass set is the 16 liked fixture scores in `tests/fixtures/good/`.

## Where to read next

- `docs/CONTEXT.md` — the one page a fresh session reads after `PROGRESS.md`.
- `docs/ROLES.md` — the interpreter, the composer and the folder contract.
- `references/` — schemas, craft, metrics, maqam, corpus and the hard gates.
- `docs/PLAN_0.3.0.md` — the design record for this release.
