# abc-score-writer

Turn a lyrics-and-style paste into a complete two-voice Arabic song score in
ABC.

The model writes the music. Deterministic Python tools handle notation maths,
bar sums, syllable alignment, maqam spelling and abc2midi validation. The tools
measure; they do not compose. A report is a question, not an order.

Current release: 0.3.21.

## Quickstart

1. Unzip the current song template in `docs/templates/` and open the
   `song-workspace/` folder.
2. Paste the lyrics and the style. The session opens with `song` as the default
   agent.
3. Leave. The run does not ask questions.
4. Return and open `songs/<run>/out.zip` (and `judge.md` beside it when the
   independent judge wrote one). `status.json` and `RUN.md` say what happened.

The output is the ABC score. `abc2midi` and the owner's synth are the next step;
this release does not render audio.

`assets/example_prompt.txt` is a short-form example (125 letters). It sits below
the 400-800-letter calibration window, so `song_budget.py` prints an
extrapolated-ceiling note and a tight beats-per-syllable note. Those warnings
are expected, not errors.

## The run

```text
owner pastes lyrics + style
  -> song writes input.txt and status.json
  -> interpreter saves source lyrics, scans, runs the budget card and writes brief.json
  -> song runs check-brief --require-parameters --require-duration --require-style
  -> composer builds the short score and out.zip
  -> song validates and verifies
  -> judge reads the package read-only and writes judge.md beside out.zip
  -> song records the judge outcome, writes status.json done and RUN.md
  -> owner opens out.zip (and judge.md when present)
```

`song` is a primary agent. `interpreter`, `composer` and `judge` are subagents.
The parent passes paths, not file contents. The composer never reads
`input.txt`, `style.txt` or `judge.md`. A judge failure is recorded and never
blocks delivery.

In an unattended run the interpreter never asks. It chooses the most defensible
value, marks it `assumed`, and records the reason in `assumptions`.

## The default loop

```text
save words -> scan + budget -> arrange + cards -> sketch/edit melody.json -> fill + mirror + second voice + compile -> report + audit + mirror review -> package -> judge.md
```

1. **Words.** `save_lyrics.py` saves the owner's words verbatim, writes
   `source.json` with the sha256 and makes `lyrics_working.txt`. Edit only the
   working copy: tags, layout and punctuation are free, the word sequence is
   not.
2. **Scan and budget.** `intake_lyrics.py --scan` reports line ids, syllables,
   prosody weights, any metre/foot cuts or the free fallback, and rhythm
   settings A/B/C. `song_budget.py --max-seconds <owner max>` always writes
   `budget.json` and prints the tempo room table against that one hard ceiling;
   the lyric window is informational. A length conflict prints one `TRADE`
   card: widen the range, accept a longer ceiling, or accept explicitly shorter
   lines with their cost.
3. **Arrange.** `arrange.py options` writes the computed fit table
   (`arrangement_options.json`) and selects no default form or tempo. The model
   writes `arrangement.json` with its chosen sections, bars, cues and tempo
   (and an explicit shorter-line trade if needed). `arrange.py apply` validates
   that choice, re-tags only the working words, checks them, writes
   `form_plan.json`, `budget.json`, `intake.json` and `blueprint_skeleton.json`,
   and records the tempo and any shorter-line trade. `intake_lyrics.py
   --default-form` stays as the literal-tag fallback. Meter is required; 2/4 is
   a normal choice as well as 4/4. Run `craft_cards.py init --song-dir <song-dir>`, then
   `craft_cards.py show meter_tempo_choice small_chorus_lift breath_and_answer`
   and answer before writing. `arrangement_options.json` also offers
   `poem_breath` (one priced full-bar vocal rest per long verse/chorus).
   `arrange.py options --air-policy couplet` or `line` prices full-bar
   `answer_bars` after every couplet or every line with `ceiling_use_pct` on
   each tempo row; a sung section may carry
   `"answer_bars": {"line_id": 1, ...}` for full-bar answers after chosen
   lines. Those bars are empty in the skeleton and are filled by
   `on: "instrumental"` rules.
4. **Melody and rhythm.** `sketch_melody.py` prints an options card with the
   melody craft cards, breath opportunities, bar boxes and prosody weights (memory
   only, never a target) and writes no melody file. Optional raw material:
   `rhythm_menu.py --skeleton <song-dir>/blueprint_skeleton.json` and
   `sketch_melody.py --song-dir <song-dir> --seeds` (two labeled seeds; adapt
   or ignore). The model writes `melody.json` (`schema: "melody/2"`):
   one pitch per scanned syllable (optional melisma lists), named
   `rhythm_cells` with explicit note lengths and rests/breaths, and a cell name
   per line. Old `melody/1` `A`/`B`/`C` labels are refused; no breath or note
   length is inserted by the tool. Run `author_fill.py --check` before writing
   `fill.json`; it prints a report-only `[phrase review]` block (within-line
   repeat/step/leap shares, `step-walk` lines, and pitch similarity of
   returning lyric lines). Write a short hook first; when a line returns, keep
   its head recognizable and vary its tail, ornament or cadence.
5. **Fill, second voice, compile and report.** `author_fill.py` expands the
   named cells and checks counts and bar sums. Before `ins.json`, run
   `craft_cards.py show second_voice_character` and record its answer. The
   model writes `ins.json`
   (`schema: "ins/2"`: a `cells` map of at least two named cells, each one to
   eight bars, and section rules, including `vocal_gaps` answers inside real
   singing rests with optional `gap_min`/`gap_max` beats);
   `write_ins.py --dry-run` previews rule placement and the instrument
   repetition summary (active bars, distinct bar strings, most repeated share)
   without writing; then `write_ins.py` expands the second voice, checks maqam,
   bar sums or gap fit, the final outro rest and saves the previous fill in
   `16_work/history/`.
   There are no built-in patterns. `compile_abc.py --strict` writes `song.abc`
   and its validation copy; `validate_and_inspect.py` writes the compact
   `report.json` with mechanical status, totals, real words, craft rows,
   observation style rows, `style_audit` beside measured behavior, prosody,
   leap locations, `behavior` and observation rows (full-bar and in-bar answer
   ratios are separate), plus `bars` and `file_bars`. `audit_score.py` prints
   HARD rows and `OBSERVATIONS (not targets)` plain numbers (no pass
   certificate; no reference-band verdict). Craft cards, craft rows, targets,
   leaps, rests and observations are reports/advice, never gates.
6. **Review, then package.** Fix only hard mechanical errors. Read the compact
   report's `review` block and `review_questions` and the audit's
   `REVIEW (questions, not gates)` list: ceiling use, line-gap air, returning-line
   similarity, step-walk lines, instrument repetition, final-line peak and
   dropped style words. They are questions, not gates: reopen the station that
   owns a real musical problem, or say in an optional plain
   `16_work/revision.md` why you left it alone. Do not re-edit notes to raise a
   numeric row; the composer card shows counts without threshold numbers, and
   craft/style rows are mirrors for the owner and judge. It never blocks
   packaging. `package_out.py` runs the brief gate, wraps the default slots and
   one `report.json`. No owner pages or formal plan are generated by default.
7. **Judge after packaging.** On a single-agent or claude.ai host, follow
   `references/judge.md` and write `judge.md` beside `out.zip` with
   `**Review mode:** self-review (same agent)`; in the unattended flow the
   `song` agent spawns the read-only `judge` subagent, which writes
   `**Review mode:** independent` and records `--mode independent`. The page
   has separate Compliance, Craft / generic tells and Ear / render sections,
   cites bars/lines with `score fact` / `likely ear` / `needs ear` tags, offers
   at most three listening checks, and has no numeric score, grade, gate or
   target. `judge.md` stays outside the zip and never blocks delivery, `verify`
   or `done`. Passing mechanics is not acceptance.

Set `"mode": "full_review"` in `brief.json` or pass `--full-review` to
`package_out.py` for the optional review: `brief.md`, `shape.json`/`shape.md`,
`plan.json`, `record.json`/`record.md`, `read_back.json`/`read_back.md`,
`craft.json` and `song.report.json`, checked by `paper.py check`. Slot lists
are in `references/package.md`.

## The song folder

One song is one folder with fixed names, so tools never guess a path. Default
delivery uses:

```text
input.txt               the owner's paste, verbatim
style.txt               the style part, split out
status.json             the run state
RUN.md                  the human summary and output path
lyrics.txt              the owner's words, verbatim
source.json             source sha256 and byte count
lyrics_working.txt      the layout copy
brief.json              compact parameters, duration and style ledger
budget.json             the room table
arrangement_options.json the computed fit table (work file)
arrangement.json        the model's chosen arrangement (work file)
lyrics_scan.json        words, syllables and prosody card
form_plan.json          the line bar counts
intake.json             lines, prosody and line plan
blueprint_skeleton.json the bars and @line references
melody.json             the model's pitches and named rhythm cells
ins.json                the model's second-voice cells and section map (work file)
fill.json               exact bar cells (both voices)
song.abc                the compiled score
song.validation.abc     the validation copy with w: words
report.json             the one compact delivery report
song.report.json        compiler report (optional in delivery)
provenance.json         source material that was reused (required slot; content is a receipt)
16_work/craft_decisions.json  card answers and departure reasons (work file)
judge.md                one-page read-only owner review (beside out.zip, never in zip)
```

Full review adds `brief.md`, `shape.json`/`shape.md`, `plan.json`,
`record.json`/`record.md`, `read_back.json`/`read_back.md` and `craft.json`.
`package_out.py` prefixes every archive member with its slot number; the lists
are in `references/package.md`.

## Commands

```bash
# Words, scan and room table
python3 scripts/save_lyrics.py song --from song/input.txt
python3 scripts/intake_lyrics.py --scan song/lyrics_working.txt -o song/lyrics_scan.json
python3 scripts/song_budget.py --lyrics song/lyrics.txt --scan song/lyrics_scan.json \
  --tempo 104 --meter 2/4 --max-seconds 300 --tempo-min 90 --tempo-max 115 \
  --out song/budget.json
python3 scripts/paper.py check-brief song --require-parameters --require-duration --require-style
python3 scripts/song_state.py start song

# Default build
python3 scripts/arrange.py options --song-dir song \
  --tempo-min 90 --tempo-max 110 --max-seconds 299
# write song/arrangement.json from the options table, then:
python3 scripts/craft_cards.py init --song-dir song
python3 scripts/arrange.py apply --song-dir song --engine .
python3 scripts/sketch_melody.py --song-dir song   # options card only
# write song/melody.json (melody/2), then:
python3 scripts/author_fill.py --skeleton song/blueprint_skeleton.json \
  --melody song/melody.json --intake song/intake.json --check
python3 scripts/author_fill.py --skeleton song/blueprint_skeleton.json \
  --melody song/melody.json --intake song/intake.json --out song/fill.json
# write song/ins.json (ins/2), then:
python3 scripts/write_ins.py --song-dir song --dry-run
python3 scripts/write_ins.py --song-dir song
python3 scripts/compile_abc.py --skeleton song/blueprint_skeleton.json \
  --fill song/fill.json -o song/song.abc --intake song/intake.json \
  --report song/song.report.json --validation-out song/song.validation.abc --strict
python3 scripts/validate_and_inspect.py song/song.abc \
  --report song/song.report.json --validation song/song.validation.abc \
  --compact-out song/report.json --strict
python3 scripts/audit_score.py song/song.abc --max-seconds 299 \
  --maqam kurd --brief song/brief.json

# Literal lyric-tag form (fallback)
python3 scripts/intake_lyrics.py --in song/lyrics_working.txt \
  -o song/intake.json --skeleton song/blueprint_skeleton.json \
  --default-form --brief song/brief.json

# Deliver and verify
python3 scripts/package_out.py --song-dir song -o song/out.zip
python3 scripts/song_state.py verify song
python3 scripts/song_state.py done song --out-zip song/out.zip
```

Full review adds the paper commands (`paper.py form-plan`, `paper.py plan`,
`paper.py render`, `paper.py check`) and packages with `--full-review`; see
`references/paper.md` and `references/package.md`.

`validate_and_inspect.py` prints a technical card by default: bar count, errors,
the section table and the shape evidence. `--reviewer` adds corpus bands, p50s
and the target comparison for the owner. Bands never gate a score.

## Hard gates

Mechanical gates block delivery. The single closed list is
`references/gates.md`; one home for the policy. Craft cards (an answer or
written reason in `16_work/craft_decisions.json`), craft rows, style
observations, behavior rows, reference bands, leap observations, the optional
review note and the judge page are advice/reports and never block a package.
`audit_score.py` prints HARD rows for duration, maqam fit and tonic and exits 1
when one fails; it is a report tool, not a package gate. Passing mechanics is
not acceptance.

## Corpus and reuse

The corpus is the owner's source material: copy, adapt, remix and reuse it.
Intake does not print seeds or percentiles by default; they are reviewer
material. Record what was reused in `provenance.json`; it is a receipt, not a
warning. See `references/corpus.md`.

## Dataset

`datasets/177_abc_lyrics_dataset_enriched.pkl` is a 177-row pandas DataFrame
(24 columns) holding ABC scores, words, section maps, style prompts, analysis
fields and word/line alignments. `datasets/README.md` lists the columns and how
to load it. It is reference/source material for example study; no runtime
script reads it, and its aggregates are not an agent target or gate.

## Install

```bash
./install.sh --project DIR     # create DIR if needed; skill, agents, AGENTS.md
./install.sh --global          # the current user's OpenCode folders
./install.sh --list            # the runtime files and agent files
```

`--project DIR` creates `DIR` when it does not exist. It writes
`DIR/.opencode/skills/abc-score-writer`, the four agents in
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
skill folder. The runtime pack has 54 skill files plus the four agent cards
(58 entries in the `.skill` bundle). Tests, docs, development scripts,
test-only example fixtures and provenance files stay in the checkout and are
not copied.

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
  skill and the four agents. No tests, no docs, no project config.
- `dist/abc-score-writer-<version>.zip` — the **source archive**: the full
  repository, including tests and docs.
- `dist/abc-score-writer-<version>-claude.skill` — the **claude.ai upload**: the
  top folder is `abc-score-writer`, one workflow, `$SKILL` paths, the judge
  reference, no subagents.

They are different files with different jobs. One runs in OpenCode; one is
uploaded to claude.ai; one is the record.

After 0.3.21, `dist/` keeps only five files: the last v0.2.x pair,
`abc-score-writer-0.2.23.skill` and `abc-score-writer-0.2.23.zip`, plus the
current 0.3.21 artifacts, `abc-score-writer-0.3.21.skill`,
`abc-score-writer-0.3.21.zip` and `abc-score-writer-0.3.21-claude.skill`.
Older 0.3.x artifacts leave the working tree; git history keeps them.
`docs/templates/` likewise keeps only the current template.

## Tests

```bash
python3 -m pytest -q
python3 tests/smoke_deployed.py <installed skill dir>
python3 tests/e2e_unattended.py
```

The suite needs `abc2midi` for the validation tests; without it they skip. The
must-pass set is the 16 liked fixture scores in `tests/fixtures/good/`.

## Where to read next

- `docs/CONTEXT.md` — the one page a fresh session reads after `PROGRESS.md`.
- `docs/ROLES.md` — the song, interpreter, composer and judge roles, the modes,
  the handoff and the unattended rule.
- `docs/DECISIONS.md` — the live decisions.
- `references/` — schemas, craft, metrics, maqam, corpus and the hard gates.
- `datasets/` — the 177-row enriched ABC + lyrics dataset; see
  `datasets/README.md`.
- `docs/PLAN_0.3.21.md` — the design record for 0.3.21. Earlier plans, reviews,
  bug reports and evidence are under `docs/archive/`.
