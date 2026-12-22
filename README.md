# abc-score-writer

Turn a lyrics-and-style paste into a complete two-voice Arabic song score in
ABC.

The model writes the music. Deterministic Python tools handle notation maths,
bar sums, syllable alignment, maqam spelling and abc2midi validation. The tools
measure; they do not compose. A report is a question, not an order.

Current release: 0.3.26.

## Quickstart

1. Unzip `docs/templates/abc-song-template-0.3.26.zip` and open the
   `song-workspace/` folder.
2. Paste the lyrics and the style. The session opens with `song` as the default
   agent.
3. Leave. The run does not ask questions.
4. Return and open `songs/<run>/out.zip`. `status.json` and `RUN.md` say what
   happened.

The score is strict YuE2 native ABC; the dialect and its rules are in
`references/score_standards.md`. The output is the ABC score. `abc2midi` and the owner's synth are the next step;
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
  -> song writes status.json done and RUN.md
  -> owner opens out.zip
```

`song` is a primary agent. `interpreter` and `composer` are subagents. The
parent passes paths, not file contents. The composer never reads `input.txt` or
`style.txt`.

In an unattended run the interpreter never asks. It chooses the most defensible
value, marks it `assumed`, and records the reason in `assumptions`.

## The default loop

```text
save words -> scan + budget + brief -> check-brief -> arrange options + sections
+ cards -> sketch + melody.json -> author_fill (validate + phrase/mirror review
+ write) -> second voice + write_ins -> compile -> validate -> package
```

1. **Words.** `save_lyrics.py` saves the owner's words verbatim, writes
   `source.json` with the sha256 and makes `lyrics_working.txt`. Edit only the
   working copy: tags, layout and punctuation are free, the word sequence is
   not.
2. **Scan and budget.** `intake_lyrics.py --scan` prints the line-id summary
   and flagged lines; the full prosody/meter/rhythm table prints with
   `--verbose` and stays in `lyrics_scan.json`. `song_budget.py --max-seconds
   <owner max>` always writes `budget.json` and prints the summary, warnings,
   recommended tempo and any `TRADE` card against that one hard ceiling; the
   full tempo room table prints with `--verbose`. The lyric window is
   informational. A length conflict prints one `TRADE` card: widen the range,
   accept a longer ceiling, or accept explicitly shorter lines with their cost.
   The interpreter owns this first table and writes `brief.json`; the composer
   does not rerun scan or budget. After `brief.json`, run `paper.py check-brief
   <song-dir> --require-parameters --require-duration --require-style`; it is
   required before arranging, and packaging reruns it.
3. **Arrange.** `arrange.py options` writes the compact fit table
   (`arrangement_options.json`, schema 2) and selects no default form or tempo;
   `--full` writes the complete old dump for debugging. Pass `--meter 2/4` or
   `4/4` if the brief has no meter. Fit rows count one reserved stop bar
   (`file_seconds`), the same clock as `apply` and compile. The model chooses
   one fit row, then `arrange.py sections --song-dir <song-dir> --form <form>
   --design <design>` writes `arrangement.json` with its sections, bars, cues,
   tempo, scan section ids (`chorus_2` for a second chorus) and a top-level
   shorter-line `trade` if needed; edit only tempo or a trade reason.
   `arrange.py apply` validates that choice, checks the file clock against the
   owner ceiling, re-tags only the working words, checks them, writes
   `form_plan.json`, updates `budget.json`, and writes `intake.json` and
   `blueprint_skeleton.json`; local history copies stay under
   `16_work/history/` and out of the zip by default. `intake_lyrics.py
   --default-form` stays as the literal-tag fallback. Meter is required; 2/4 is
   a normal choice as well as 4/4. Show the form cards once with
   `craft_cards.py show meter_tempo_choice small_chorus_lift breath_and_answer`
   (advisory; no answer record). `arrangement_options.json` also offers
   `poem_breath` (one priced full-bar vocal rest per long verse/chorus).
   `arrange.py options --air-policy couplet` or `line` prices full-bar
   `answer_bars` after every couplet or every line with `ceiling_use_pct` on
   each tempo row; a sung section may carry
   `"answer_bars": {"line_id": 1, ...}` for full-bar answers after chosen
   lines.
4. **Melody and rhythm.** `sketch_melody.py` prints a compact options card
   with breath opportunities, bar boxes and prosody weights (memory only,
   never a target) and writes no melody file; it prints no cards. Show the
   melody cards once with `craft_cards.py show bar_rhythm changed_return
   short_syllabic_values pitch_motion`. Optional raw material: `rhythm_menu.py
   --skeleton <song-dir>/blueprint_skeleton.json` and
   `sketch_melody.py --song-dir <song-dir> --seeds` (two labeled seeds; adapt
   or ignore). The model writes `melody.json` (`schema: "melody/2"`):
   one pitch per scanned syllable (quoted JSON strings such as `"1"`; optional
   melisma lists), named
   `rhythm_cells` with explicit note lengths and rests/breaths, and a cell name
   per line. A melisma needs at least one quarter-beat unit per pitch. Old
   `melody/1` `A`/`B`/`C` labels are refused; no breath or note length is
   inserted by the tool. Run `author_fill.py ... --out fill.json`; it validates
   counts, bar sums and cells before writing and prints report-only `[phrase
   review]` and `[mirror]` blocks before writing `fill.json`. `--check` is an
   optional draft preview. Write a short hook first; when a line returns, keep
   its head recognizable and vary its tail, ornament or cadence.
5. **Second voice, compile and report.** Before `ins.json`, show
   `craft_cards.py show second_voice_character` once. The model writes `ins.json`
   (`schema: "ins/2"`: a `cells` map of at least two named cells, each one to
   eight bars, and section rules, including `vocal_gaps` answers inside real
   singing rests with optional `gap_min`/`gap_max` beats);
   `write_ins.py` expands the second voice, checks maqam, bar sums or gap fit,
   the final outro rest and saves the previous fill locally in
   `16_work/history/`. `--dry-run` is an optional placement preview. There are
   no built-in patterns. `compile_abc.py --strict` writes `song.abc` and its
   validation copy; `validate_and_inspect.py` writes the compact `report.json`
   with mechanical status, totals, real words, craft rows, observation style
   rows, `style_audit` beside measured behavior, prosody, leap locations,
   `behavior` and observation rows (full-bar and in-bar answer ratios are
   separate), plus `bars` and `file_bars`. It also prints and records the
   folded `audit` HARD rows for duration, maqam membership and final tonic
   (same thresholds as the old audit, report-only) and `review_questions`.
6. **Inspect, then package.** Fix only hard mechanical errors. Read the compact
   report's `audit`, `review` and `review_questions` blocks: ceiling use,
   line-gap air, returning-line similarity, step-walk lines, instrument
   repetition, final-line peak and dropped style words. They are questions,
   not gates: after compile and validation pass, no report row reopens a step;
   a hard pass stops and packages. Revise `melody.json` before compile if the
   phrase/mirror report shows a real problem. Do not re-edit notes to raise a
   numeric row; craft/style rows are mirrors for the owner and report reader.
   No separate mirror pass, audit pass or revision file is required, and
   craft cards need no answer record.
   `package_out.py` runs the brief and lyric gates, wraps the default slots
   and one `report.json`, and leaves local history out of the zip unless
   `--include-history` is passed. No owner pages or formal plan are generated
   by default.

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
arrangement_options.json the compact fit table (work file; --full for old dump)
arrangement.json        chosen arrangement from arrange.py sections (work file)
lyrics_scan.json        words, syllables and prosody card
form_plan.json          the line bar counts
intake.json             lines, prosody and line plan
blueprint_skeleton.json the bars and @line references
melody.json             the model's pitches and named rhythm cells
ins.json                the model's second-voice cells and section map (work file)
fill.json               exact bar cells (both voices)
song.abc                the compiled score
song.validation.abc     the validation copy with w: words
report.json             the one compact delivery report (with audit rows)
song.report.json        compiler report (optional in delivery)
provenance.json         source material that was reused (required slot; content is a receipt)
16_work/history/        local recovery copies (not in out.zip by default)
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
# choose one fit row; sections writes song/arrangement.json (edit tempo or a trade reason):
python3 scripts/arrange.py sections --song-dir song --form FORM --design DESIGN
python3 scripts/craft_cards.py show meter_tempo_choice small_chorus_lift breath_and_answer
python3 scripts/arrange.py apply --song-dir song --engine .
python3 scripts/sketch_melody.py --song-dir song   # compact options card only
python3 scripts/craft_cards.py show bar_rhythm changed_return short_syllabic_values pitch_motion
# write song/melody.json (melody/2), then:
python3 scripts/author_fill.py --skeleton song/blueprint_skeleton.json \
  --melody song/melody.json --intake song/intake.json --out song/fill.json
# write song/ins.json (ins/2), then:
python3 scripts/craft_cards.py show second_voice_character
python3 scripts/write_ins.py --song-dir song
python3 scripts/compile_abc.py --skeleton song/blueprint_skeleton.json \
  --fill song/fill.json -o song/song.abc --intake song/intake.json \
  --report song/song.report.json --validation-out song/song.validation.abc --strict
python3 scripts/validate_and_inspect.py song/song.abc \
  --report song/song.report.json --validation song/song.validation.abc \
  --compact-out song/report.json --strict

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
the section table, folded audit HARD rows and the shape evidence. `--reviewer`
adds corpus bands, p50s and the target comparison for the owner. Bands never
gate a score.

## Hard gates

Mechanical gates block delivery. The single closed list is
`references/gates.md`; one home for the policy. Craft cards, craft rows, style
observations, behavior rows, reference bands, leap observations, folded audit
rows and review questions are advice/reports and never block a package. The
validation report is the single inspection pass; there is no separate audit
tool. Passing mechanics is not acceptance.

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
skill folder. The runtime pack has 54 skill files plus the three agent cards
(57 entries in the `.skill` bundle). Tests, docs, development scripts,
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
  skill and the three agents. No tests, no docs, no project config.
- `dist/abc-score-writer-<version>.zip` — the **source archive**: the full
  repository, including tests and docs.
- `dist/abc-score-writer-<version>-claude.skill` — the **claude.ai upload**: the
  top folder is `abc-score-writer`, one workflow, `$SKILL` paths, no subagents.

They are different files with different jobs. One runs in OpenCode; one is
uploaded to claude.ai; one is the record.

`dist/` keeps only five files: the last v0.2.x pair,
`abc-score-writer-0.2.23.skill` and `abc-score-writer-0.2.23.zip`, plus the
current 0.3.26 artifacts, `abc-score-writer-0.3.26.skill`,
`abc-score-writer-0.3.26.zip` and `abc-score-writer-0.3.26-claude.skill`.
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
- `docs/ROLES.md` — the song, interpreter and composer roles, the modes, the
  handoff and the unattended rule.
- `docs/DECISIONS.md` — the live decisions.
- `references/` — schemas, craft, metrics, maqam, corpus, the YuE2 native
  score standards and the hard gates.
- `datasets/` — the 177-row enriched ABC + lyrics dataset; see
  `datasets/README.md`.
- `docs/PLAN_0.3.26.md` — the design record for 0.3.26. Earlier plans
  (including `docs/archive/PLAN_0.3.25.md`), reviews, bug reports and evidence
  are under `docs/archive/`.
