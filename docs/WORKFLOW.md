# How a song is made

A short view of one normal run: from the owner's words to the delivered zip.
Every song gets its own folder. Four helpers make the song, and each has one
job.

| Helper | Job | Writes music? |
|---|---|---|
| Song agent (manager) | Creates the folder, starts the others, checks the result, answers the owner | No |
| Interpreter | Reads the pasted words and style, measures the text, writes the brief | No |
| Composer | Plans the form, writes the melody and second voice, packs the song | Yes |
| Python tools | Count, expand, format, check and package | No |

The manager never edits the words. The composer never reads the raw paste; it
works from the brief and the saved words. The tools choose nothing musical.

## Stages

1. **Receive the words.** The manager saves the owner's paste exactly as sent,
   without retyping. The interpreter splits the style notes from the lyrics,
   scans the lines, counts syllables and letters, and estimates the room
   needed. It chooses a key, a maqam (a melodic mode), a meter and a tempo
   inside the owner's limits. Anything assumed is written down with a reason.

2. **Write the brief.** The interpreter lists the song's length, the lines,
   the one-sentence idea, every style word (kept, adapted, placed or dropped),
   and the musical targets. Then the manager checks the brief. If it is
   incomplete, the interpreter gets one retry.

3. **Plan the shape.** The composer picks sections (intro, verses, chorus,
   outro), bars per line and resting space. It must stay inside the owner's
   time and tempo range. Making a line shorter needs a recorded reason.
   Options come from a compact table; the table picks no default.
   `arrange.py sections` writes the chosen `arrangement.json`; the model edits
   only tempo or a trade reason. Short craft cards print once as writing
   advice, with no answer record.

4. **Write the melody.** The composer writes rhythm cells and pitches for each
   line. A syllable can carry one note or a small group of notes (a melisma).
   Words, stress and style guide the choice. The composer also writes the
   second voice: a short motif and an answer, with rules for where each plays.

5. **Build the score.** Tools expand those choices into two-voice sheet music
   in ABC text format. They check bar sums, syllable counts and pitch spelling.
   They add no notes of their own.

6. **Inspect and review.** One validation pass runs mechanical checks and
   writes the compact report. It also prints and records the folded audit
   rows for duration, maqam and final tonic, plus the mirror and review
   questions as plain advice. The composer fixes hard errors and reads the
   questions; no separate mirror pass, audit pass or revision file is
   required. Style, craft and advice rows are reports, not gates.

7. **Deliver.** The composer packages the files into `out.zip`: the words,
   brief, plan, melody data, score, reports and a hash for every file. Local
   history stays in the song folder and out of the zip by default. The manager
   checks the zip again, outside the composer. The run is marked done, and the
   owner gets one short reply with the absolute path to `out.zip`.

Only mechanical faults block delivery. The advice rows describe quality; they
never change or stop a finished song.

## File map: where the 54 installed skill files are used

The installed skill has 54 files: `SKILL.md`, 14 files in `assets/`, 12 in
`references/` and 27 in `scripts/`. Three agent cards (`agents/song.md`,
`interpreter.md`, `composer.md`) sit beside the skill and are not counted.
Everything else in the repo (tests, scaffolding, build scripts, datasets, docs)
stays out of the installed pack.

Stage numbers match the list above. "Full" means full review only.

### Root

| File | Stage | Job |
|---|---|---|
| `SKILL.md` | 3–6 | The default loop the composer follows. |

### Assets

| File | Stage | Job |
|---|---|---|
| `benchmark_profile.json` | 6 | Hard-row thresholds read by `validate_and_inspect.py` for duration, maqam and final tonic. Report only. |
| `corpus_fingerprints.bin` | 6 | Source-match fingerprints for `validate_and_inspect.py` and `novelty_check.py`. Report only. |
| `corpus_profile.json` | 1, 6 | Corpus baseline stats read by intake and the inspector. |
| `craft_cards.json` | 3, 4, 5 | Card text printed once before form, melody and second voice. Advisory; no answer record. |
| `craft_thresholds.json` | 6 | Advisory craft thresholds read by `validate_and_inspect.py` and `craft_checks.py`. |
| `example_blueprint.json`, `example_craft_blueprint_skeleton.json`, `example_craft_fill.json`, `example_song.abc` | reference | Examples named by `vocal_craft.md`. No runtime script loads them, and they are not templates. |
| `line_plan_profile.json` | 1, 4 | Ranges for `line_plan.py` advice. |
| `phrase_bank.json` | 1, 4, 7 | Optional phrase material for scan cards, `sketch_melody.py --seeds` and `corpus_use.py`. |
| `prosody_meters.json` | 1 | Small metre table read by `prosody.py`. |
| `rhythm_vocab.json` | 4 | Bar-rhythm menu read by `rhythm_menu.py`; built from `phrase_bank.json`. |
| `target_profile.json` | 1, 6 | Reference bands for intake and advisory craft checks. Not gates. |

### References

| File | Stage | Job |
|---|---|---|
| `arrangement.md` | 3–6 | Guide to form, melody options, second voice and validation. |
| `blueprint_schema.md` | 5 | Blueprint and fill grammar, with error codes. |
| `corpus.md` | reference | Explains the corpus source and asset limits. No tool reads it. |
| `gates.md` | 6, 7 | Single home of gate policy. |
| `inputs.md` | 3, 4, 5 | Accepted values for `melody.json`, `fill.json` and `plan.json`. |
| `maqam.md` | 4 | Maqam degree table for pitches. |
| `metrics.md` | 6 | Definitions of every report and validation number. |
| `package.md` | 7 | Zip slots, validation report, work files and history policy. |
| `paper.md` | 2, full | Brief schema; full-review paper rules. |
| `score_standards.md` | 5, 6 | The YuE2 native ABC dialect: header, body, chords, rests, ties, stop bar and validation. |
| `style_targets.md` | 2, 6 | Style word statuses and targets. The code table is `scripts/style_targets.py`. |
| `vocal_craft.md` | 4, 6 | Word-setting craft, phrase review and examples. |

### Scripts

| File | Stage | Job |
|---|---|---|
| `abc_common.py` | 5, 6 | Shared ABC parser, pitch spelling and key/meter helpers. |
| `arrange.py` | 3 | `options` prints the compact fit table, `sections` writes `arrangement.json`, and `apply` writes the form plan, updates the budget, and builds intake and skeleton. |
| `author_fill.py` | 4, 5 | Validates, prints phrase review and mirror data, and builds `fill.json` with counts and bar sums. |
| `check_lyrics.py` | 1, 7 | Checks saved words against the working layout. Packaging requires it. |
| `compile_abc.py` | 5 | Turns skeleton, fill and intake into `song.abc`, the full report and the validation copy. |
| `corpus_use.py` | 7 | Starts `provenance.json` and records reused phrase material. |
| `craft_cards.py` | 3, 4, 5 | Prints advisory craft cards (`show`/`list`); no record file. |
| `craft_checks.py` | 5, 6 | Shared advisory craft measures. No gate. |
| `intake_lyrics.py` | 1, 3 | Scans the words and style (`--verbose` full table); `--default-form` is the skeleton fallback. |
| `line_plan.py` | 1, 4 | Word-based line advice. Hint only. |
| `lyric_duration.py` | 1, 3, 5 | Shared lyric count, duration helpers and the arrange/compile stop-bar clock. |
| `mirror.py` | 4, 6 | Shared word-mirror module used by `author_fill.py`; optional CLI. Blocks nothing; no revision file required. |
| `novelty_check.py` | 6 | Source-match helper called by the inspector. |
| `package_out.py` | 7 | Checks required files and writes `out.zip` with slots and hashes; history is local unless requested. |
| `paper.py` | 2, 7, full | Brief gate, packaging gate and full-review paper commands. |
| `prosody.py` | 1, 4 | Offers metre and rhythm cards from syllable weights. |
| `prosody_weight.py` | 1, 4 | Heavy/light syllable hint used by the line plan and room table. |
| `rhythm_menu.py` | 4 | Optional bar-rhythm shapes from `rhythm_vocab.json`. |
| `save_lyrics.py` | 1 | Saves the paste verbatim, splits style and lyrics, writes `source.json` and the working copy. |
| `score_metrics.py` | 5, 6 | Shared measurement helpers for compile and inspection. |
| `sketch_melody.py` | 4 | Prints the compact melody options card. Writes no melody file and prints no cards. |
| `song_budget.py` | 1, 3 | Builds the room table (`--verbose` full table). Interpreter runs it; `arrange.py apply` reuses or updates it silently. |
| `song_state.py` | all | Manager's state, stages, attempts, verify and done. Writes `status.json` and `RUN.md`. |
| `step_card.py` | all | Prints one compact runtime contract card per stage; the runtime read surface. |
| `style_targets.py` | 2, 6 | One code table of style keys and targets. |
| `validate_and_inspect.py` | 6, 7 | Mechanical checks, folded audit rows, observations and compact `report.json`; manager reruns it before delivery. |
| `write_ins.py` | 5 | Expands the second voice into `fill.json` and checks maqam and bar sums; `--dry-run` is an optional preview. |

When two files disagree, these are the named homes: default loop in
`SKILL.md`; gates in `references/gates.md`; numbers in `references/metrics.md`;
style keys in `scripts/style_targets.py`; zip slots in `references/package.md`.
Examples and reference notes describe; they do not set rules. Update this map
when a file enters or leaves the installed pack.
