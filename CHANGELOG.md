# Changelog

## 0.3.26

**Quieter stages, one arrange route, one clock.** A small patch on 0.3.25; no
music rule, gate, threshold, target, schema, bar box, second-voice rule or
package slot changed. The installed pack has 54 skill files plus three agent
cards (14 assets, 12 references, 27 scripts).

- **Quiet default output:** `intake_lyrics.py --scan` and `song_budget.py`
  print their summaries, warnings, recommended tempo and flagged/`TRADE` lines
  by default; full tables print with `--verbose` and stay in the JSON. Both use
  the shared 4,000-character cap. `author_fill.py` keeps `[phrase review]` and
  `[mirror]` on the real write; `--check` is only a no-write preview.
- **One arrange route:** `arrange.py sections --form FORM --design DESIGN`
  writes `arrangement.json` with section ids from the scan (`chorus_2` for a
  second chorus) and a top-level `trade` when needed. SKILL, the arrange card
  and the reference teach that route; hand-writing stays legal but not taught.
- **Brief check in the loop:** `paper.py check-brief <song-dir>
  --require-parameters --require-duration --require-style` runs after
  `brief.json`, before arranging; packaging still reruns it.
- **One duration clock:** `lyric_duration.duration_clock` supplies musical,
  stop-bar and file seconds to both compile and arrange. Compile keeps its real
  stop-bar rule; arrange's fit table and `apply` ceiling check reserve one stop
  bar (`file_seconds`), and both print musical and file time. `seconds` stays
  musical; `file_seconds` is added. A 180-bar 4/4 plan at 144 BPM is rejected
  at arrange time (300 s musical, 301.7 s file), not after authoring.
- **Wording gaps closed:** "never reopen a step" applies after a hard pass;
  owner-only-ceiling assumptions are recorded; pitch errors ask for quoted JSON
  strings and show `"1"`; `input.txt` is copied verbatim; validate writes
  compact `report.json` beside `song.report.json`; the package card points to
  `out.zip`, and `song_state.py done` belongs to a started run or the `song`
  agent.
- **Release:** version, docs, four artifacts and template are 0.3.26;
  `docs/PLAN_0.3.25.md` is archived; full suite green twice without `abc2midi`.

## 0.3.25

**Lean unattended runtime.** Step cards carry the stage contracts; default
model-facing output is capped at 4,000 characters; mechanical errors print one
compact block with a named file and rerun command; validation prints at most
five errors and an explicit `next:` line. Runtime agents no longer read
reference pages or script source for fields, and composer repair and song retry
are capped. No music rule, gate, threshold, target, schema or package slot changed; the
pack has 54 skill files plus three agent cards. Full suite green twice without
`abc2midi`.

## 0.3.24

**Parser honors mid-score key changes.** A sanity check of all 177 enriched
dataset scores against the strict YuE2 helper found one score with a group
boundary `K:Bbm` change that our shared parser ignored, so one G was read
natural instead of flat. The parser now updates its key signature on body `K:`
lines. All 177 dataset scores match the helper's sounding note events. No
music behavior, gate, threshold, target, schema or package slot changed; the
pack remains 53 skill files plus three agent cards. Full suite green twice
without `abc2midi`.

## 0.3.23

**YuE2 native score standards alignment.** The delivered `song.abc` now follows
the closed dialect documented in the new installed reference. No musical
decision, form rule, bar box, rhythm/pitch choice, second-voice rule, craft
threshold, style target or package slot changed.

- **Standards reference:** `references/score_standards.md` is the corrected
  YuE2 native guide; it is added to the runtime allowlist. The installed pack
  has 53 skill files plus three agent cards (14 assets, 12 references, 26
  scripts).
- **Canonical section labels:** `song.abc` comments use only `intro`, `verse`,
  `pre-chorus`, `chorus`, `bridge`, `interlude` and `outro`; exact section ids
  stay in `song.report.json` and the validation copy. `pre-chorus` keeps its
  own label, `silence` maps to `outro`, and unknown kinds fail.
- **Native chords:** the compiler accepts exactly the 15 YuE2 qualities
  (including `m(maj7)`) with double-accidental roots and basses; `9`, `m9`,
  `maj9` and `5` are rejected.
- **Explicit accidentals:** the renderer and shared parser use native
  letter-wide per-bar accidental state, so every sounding pitch stays
  unambiguous across octaves and barlines.
- **Strict headers and validation:** meters accept a power-of-two denominator
  up to 1024; output keys are the 15 standard major/minor spellings; tempo is
  a positive integer. `native_format_errors` now checks the closed header,
  label, chord, duration, rest, tie and timeline rules of the strict helper.
- **Stop bar:** a final rest that carries a chord gets a separate `Z|` stop
  group in both voices.
- **Docs and artifacts:** live docs describe 0.3.23, `docs/PLAN_0.3.22.md` is
  archived, decision rows are updated, and the four artifacts and template are
  rebuilt from the final tree. Full suite green twice without `abc2midi`.

## 0.3.22

**Lean default loop with frozen music quality.** No musical decision, gate
threshold, target, melodic schema, bar-box rule, second-voice rule or required
package slot changed. The installed runtime pack has 52 skill files plus three
agent cards.

- **Judge removed:** the Judge agent card, reference, state command/status/RUN
  lines and post-delivery review page are gone. A legacy top-level review page
  is still ignored by packaging.
- **Validation owns the audit checks:** the two unique audit HARD rows (maqam
  membership and ending on tonic) moved into `validate_and_inspect.py` and the
  compact `report.json` at the same report-only thresholds. `audit_score.py`
  is retired.
- **Post-score ceremony removed:** no mandatory standalone mirror pass, no
  `16_work/revision.md`, no `craft_cards.py init` and no `craft_decisions.json`
  record; cards stay advisory and print once, and `sketch_melody.py` no longer
  reprints them.
- **One authoring pass:** `author_fill.py` validates, prints phrase and mirror
  review and batches independent line errors on the real write; `--check` and
  `write_ins.py --dry-run` are optional previews. Duplicate scan/budget and
  manual pre-package gate calls are gone from the composer loop.
- **Compact advisory start tools:** `arrange.py options` writes compact
  `arrangement_options/2` by default with `--full` for the old complete dump;
  `arrange.py apply` reuses or updates `budget.json` silently.
- **Clean packages and docs:** `package_out.py` keeps `16_work/history/` local
  unless `--include-history` is passed; docs tell one 3-role, 52-file story;
  `docs/PLAN_0.3.21.md` is archived; the 0.3.22 artifacts and template are
  rebuilt from the final tree.

## 0.3.21

**Housekeeping: a runtime-only skill pack and one current story.** No music
behavior, gate, threshold, target, schema or package slot changed. `VERSION`,
`SKILL.md` metadata and `assets/craft_thresholds.json` are `0.3.21`; the
runtime bundle, claude.ai upload, source archive and template workspace are
built from the final tree, and the full suite is green twice without `abc2midi`.

- **Runtime pack:** the installed skill has 54 skill files plus the four agent
  cards. The legacy `scaffold_fill.py` and its test are deleted; the
  source-only `build_rhythm_vocab.py` and five test-only example fixtures
  (`example_prompt.txt`, `example_intake.json`,
  `example_blueprint_skeleton.json`, `example_fill.json`,
  `example_craft_intake.json`) stay in the checkout and are not installed. The
  four behavior examples named by `references/vocal_craft.md` stay in the
  pack. `rhythm_menu.py` and `references/blueprint_schema.md` no longer point
  at removed tools.
- **Docs and history:** `README.md`, `docs/CONTEXT.md`, `docs/DECISIONS.md`
  and `references/package.md` describe 0.3.21. Old plans, reviews, bug reports,
  evidence, `v0223_docs.zip` and the from-the-end session evidence live under
  `docs/archive/`; private `.opencode/` files stay untracked.
- **Artifacts:** `dist/` keeps only the last v0.2.x pair (0.2.23 `.skill` and
  `.zip`) and the 0.3.21 runtime bundle, source archive and claude.ai upload;
  older 0.3.x artifacts leave the tree. `docs/templates/` keeps only the
  current template. `assets/PROVENANCE.md` carries current hashes.

## 0.3.20

**The word mirror before packaging.** A report-only check that shows the
composer what its own rhythm and melody choices did to its own words. It adds
no gate, no threshold, no total and no numeric target; Python still cannot
hear, and the owner's ear has the last word. `VERSION`, `SKILL.md` metadata
and `assets/craft_thresholds.json` are `0.3.20`; the runtime bundle, claude.ai
upload, source archive and template workspace are built from the final tree,
and the full suite is green twice without `abc2midi`.

- **Mirror script:** `scripts/mirror.py` compares the fill with its own words
  and itself only (no reference score and no corpus number) and prints placed
  observations with `where`, `saw` and one question (`ask`) about repeated
  rhythms, common-rhythm share, heavy/light weights, word endings, rests inside
  words, long lines with no breath and section register medians. It always
  exits 0, tolerates missing or bad input and a broken pipe, prints no total,
  pass/fail count or target, and is never read by `package_out.py` or `ok`.
  `install.sh` and both runtime bundles include it.
- **Dry-run mirror:** `author_fill.py --check` builds the fill in memory after
  `[phrase review]` and prints `[mirror]` from it; a mirror failure prints
  `[mirror] skipped (...)` and never changes the result or writes a file.
- **Word ends on the melody card:** `sketch_melody.py` prints the syllables
  after which each word ends (memory only, not a target), so the composer can
  choose a held note or a rest at a word boundary.
- **Skill and card truth:** `SKILL.md` step 2 asks for a musical reason for
  `maqam`/`key`; step 4 says a box counts syllables and is not a rhythm, bars
  take durations from their own words, a rest of 1-3 quarter beats may sit at
  any word end and `rhythm_menu.py` is memory; step 6 runs `mirror.py` and
  answers every item in `16_work/revision.md` (change the music or give a
  reason, at most two rounds, never add notes to silence an item, empty list
  is not proof). The `bar_rhythm` card asks where a word end holds or breathes;
  the eight card ids are unchanged. `references/gates.md`,
  `references/judge.md`, `references/package.md` and `agents/composer.md`
  carry the same report-only truth.
- **Synthetic tests:** `tests/test_mirror.py` checks repeated and varied bars,
  a rest inside a word versus at a word end, no pass/fail total, CLI exit 0 on
  missing or bad input, JSON output, word-end flags, the dry-run hook and the
  sketch card, using synthetic data only.

## 0.3.19

**Felt time, phrase review and second-voice character.** Pre-package help for
air between lyric lines, returning hooks and instrument repetition. No new
gate, no threshold change, no report becoming a gate. `VERSION` and
`SKILL.md` metadata are `0.3.19`; the runtime bundle, claude.ai upload, source
archive and template workspace are built from the final tree and the full
suite is green twice without `abc2midi`.

- **Arrangement air:** sung sections accept optional `answer_bars` (full-bar
  vocal rests after chosen lyric lines). `arrange.py apply` counts them
  separately from `line_bars` and copies them through `form_plan`, scan, budget
  and skeleton; `intake` inserts empty bars after those lines so `write_ins`
  can answer them with `on: "instrumental"`. `arrange options --air-policy
  couplet|line` prices answer bars and adds `ceiling_use_pct` to every tempo
  row; default `none` keeps the old options.
- **Phrase review:** `author_fill.py --check` prints a report-only
  `[phrase review]` block with within-line repeat/step/leap shares, step-walk
  lines, and pitch similarity of lines whose lyric text repeats (pairs below
  0.35 get "keep the hook, vary the tail"). Exit status is unchanged.
- **Second voice:** `ins/2` cells may hold up to eight bars; `vocal_gaps`
  rules accept `gap_min`/`gap_max` beats to choose gaps by length; `write_ins`
  ends real and `--dry-run` runs with an instrument repetition summary (active
  bars, distinct bar strings, most repeated share, longest active run).
- **Review questions:** `validate_and_inspect.py` adds a `review` block and
  `review_questions` to the compact report and default card; `audit_score.py`
  prints `REVIEW (questions, not gates)` and adds `review_questions` to
  `--json`. They cover ceiling use, line-gap air, returning-line similarity,
  step-walk lines, instrument repetition, final-line peak and dropped style
  rows. `package_out.py` still does not read them.
- **Cards and docs:** the eight existing craft cards now ask for line-level
  breath, trying the slowest fitting tempo, keeping the hook head and varying
  the tail, and giving the second voice a developing motif and a composed
  feature. Docs, README, SKILL and composer prompt follow the new fields;
  `VERSION` and `SKILL.md` metadata are `0.3.19`; the four `0.3.19` artifacts
  are built from the final tree so the source archive matches it.

## 0.3.18

**Audit truth and release hygiene.** This release makes the audit count what
the compiler counts, fixes the broken `craft_cards.py init` examples and stale
policy data, moves the skill version into `metadata` for the shared skill
validator, and closes two small packaging leaks. No taste gate, no new numeric
target, no schema change and no change to the report-only policy.

### Audit truth

- `audit_score.py` uses the shared `abc_common` parser instead of its private
  regex scanner. Chord symbols no longer become vocal notes; the bundled
  example reports 115 vocal notes (not 145), the craft example 116 (not 148),
  and instrumental share is measured from real notes.
- The final native stop bar is trimmed before the call-response metric, so
  full-bar rest counts and answer ratios match the compact report. Chorus lift
  uses the same median definition as the report.
- Unknown `--maqam` values exit 2 with the valid maqam list instead of falling
  back silently to Kurd. The audit remains report-only and never gates a
  package.

### Docs, data and packaging

- Every `craft_cards.py init` example uses `--song-dir` (SKILL.md, README.md,
  composer agent), with smoke and live-doc tests. README notes the bundled
  short-form example's calibration warnings.
- `assets/craft_thresholds.json` drops the superseded "hard by default"
  glossary, its version follows the package, and `scripts/style_targets.py`
  loses the old release-specific wording.
- `references/corpus.md` marks `measure_targets.py` and the dedup candidate as
  source-checkout-only; `benchmark_profile.json` is documented as the audit's
  hard-row profile.
- `SKILL.md` version lives under `metadata.version`; version readers,
  `build_claude_skill.py` and tests follow it. The description states the
  deliverable and trigger boundary without internal jargon. All artifacts pass
  the shared skill frontmatter validator.
- `package_out.py` skips any `.zip` work files left in the song folder;
  `find_abc2midi` no longer carries the development VM path.
- `VERSION` and `SKILL.md` metadata are `0.3.18`; the runtime bundle `.skill`,
  source archive `.zip`, claude.ai upload and template workspace are rebuilt.
  The full suite is green twice without `abc2midi`.

## 0.3.17

**Decisions at the step, a priced breath, honest records.** This release moves
the contracts, dry-run checks, cards and short examples to the moment of
decision, prices a full-bar vocal rest in the form choice, makes the craft
record and style claims honest mirrors for the judge, and labels a self-written
judge page as a self-review. No taste gate, no new numeric target and no change
to the report-only policy; passing mechanics is not acceptance.

### Contracts, dry runs and counting truth

- `author_fill.py --check` validates `melody.json` counts, bar sums, cells and
  rest fit and writes no file; documents the melisma equal-split and cell-bar
  rules. Step commands use owner placeholders instead of fixed tempo ranges.
- `--engine` is the skill folder containing `scripts/`; `arrange.py apply`
  stops with one named error on a wrong path.
- Compile, validate and audit report both `bars` and `file_bars`; the compact
  report carries both. `craft_cards.py` labels print one `before`, not two.

### Cards, record, breath and examples

- `craft_cards.py init --song-dir` creates all eight empty card slots; the
  breath card is shown before arrangement, melody cards before `melody.json`
  and `second_voice_character` before `ins.json`. `package_out.py` checks only
  JSON syntax and list shape of an existing `16_work/craft_decisions.json`;
  missing answers and reasons are never gates.
- `arrange.py options --form poem_breath` prices one `tail_bars: 1` full-bar
  vocal rest per long verse/chorus and shows `breath_bars`; `tail_bars` reaches
  the form plan and skeleton. The composer may use it, write `r:<beats>`, or
  choose another form with a written reason.
- `sketch_melody.py` groups H/L prosody weights by bar box (memory only, no
  score or target), `--seeds` prints up to two labeled `major-like` phrases
  with the transcription caveat, and `rhythm_menu.py` is named at the melody
  step. `references/vocal_craft.md` adds short behavior examples (rest,
  dotted value, syncopation, changed return, Ajam phrase shape).
- `write_ins.py --dry-run` prints per-section rule placement and whether each
  bar is vocal-silent or a vocal gap, writing nothing.

### Honest style mirror and owner-facing numbers

- `report.json` adds `style_audit` (each `style_terms` row beside measured
  `melisma_rate`, `chorus_lift`, `call_response` ratios and `ins_under_vocal`,
  with `claim_note: "kept_non_notatable"` for a kept word two voices cannot
  carry) and `style_audit_summary`. `check-brief --require-style` still covers
  every `style.txt` phrase; honest `adapted`/`dropped` rows are documented as
  normal and never a reason to mark `kept`.
- The default composer card prints measured counts without threshold/target
  parentheticals; JSON keeps the detailed rows. Metrics thresholds are marked
  owner/judge mirrors, not composer writing goals, and the SKILL review step
  removes the three-pass number chase.

### Judge mode and compare honesty

- Every `judge.md` states `**Review mode:** independent` (separate judge
  subagent) or `self-review (same agent)` (single-agent/claude.ai host); the
  single-agent SKILL never calls its page independent.
- `song_state.py judge --mode independent|self-review` (or inferred from an
  existing page) records `judge_mode` in `status.json` and `RUN.md`; missing or
  failed judge pages still never block delivery or `done`. The `song` agent
  passes `--mode independent` when it spawns the judge.
- The judge reads `style_audit` and `16_work/craft_decisions.json`: missing,
  malformed, unanswered or deliberately departed items are Compliance
  observations, never rule breaks or gates; compare mode still requires a
  verified same-song reference and says the comparison is void otherwise.

### Release

- `VERSION` and `SKILL.md` frontmatter are `0.3.17`; the runtime bundle
  `.skill`, source archive `.zip`, claude.ai upload and template workspace are
  rebuilt. Deterministic acceptance is in `docs/archive/E2E_0.3.17.md`; the
  full suite is green twice without `abc2midi`. No taste gate, no new numeric
  target and no change to the report-only policy.

## 0.3.16

**Honest mechanics, craft standards and an independent judge.** This release
fixes the nine mechanical defects found in the v0.3.15 runs, makes the
observations honest, adds short craft cards with a decision record, and puts a
read-only judge page beside `out.zip` for the owner. No taste, similarity or
corpus gate is added; there is no new numeric target. Passing mechanics is not
acceptance.

### Mechanical truth (M01-M09)

- `save_lyrics.py` strips a `Lyrics:` heading from the style split; `paper.md`
  keeps the `kept` row example valid and a test validates it.
- `corpus_use.py init <song-dir>` writes the required `provenance.json` slot as
  `[]`; the docs and error message agree that the slot is required and its
  content is a receipt, never judged.
- Budget failure names the sanctioned trade (widen range, explicit longer
  ceiling, or priced shorter line) instead of forbidding all bar cuts.
- `sketch_melody.py` and `write_ins.py` stop with `[missing_maqam]` instead of
  silently using Kurd.
- `arrange.py options` builds from the poem's own section and line map with
  priced instrumental interludes (`--form all|poem|poem_interludes`), requires
  a meter (2/4 is as normal as 4/4) and drops the fixed `epic_arc`/`plain`
  presets.
- `SKILL.md` names the step-local contract keys where the model needs them.
- Melody durations never emit `:0`; the fill names the error early. One clock
  is kept: the audit margin is 1.0 and named, the brief/complier/inspector/audit
  comparisons use the same serialized `file_seconds`, and the examples use the
  same 300 s limit and 2/4 at 72 BPM. `paper.py set-param` keeps the skeleton
  meta in step.

### Honest observations and no inverted targets

- Call-response is split into separate `full_bar_answer_ratio` and
  `in_bar_gap_answer_ratio` (with counts); the compact report adds a `behavior`
  observation block (repeat/step/leap, notes per beat, median note length,
  rests, bar rhythms, section medians and density).
- The four style behavior keys (`melisma`, `chorus_lift`, `call_response`,
  `ins_under_vocal`) are observation-only: no default number and no `below`
  verdict. A supplied number is measured and printed as an observation.
- Audit FEEL/reference bands are removed and replaced by `OBSERVATIONS (not
  targets)` plain numbers; `benchmark_profile.json` keeps only a `legacy_note`;
  stale target bands are trimmed. `validate_and_inspect.py` keeps the
  reference bands as optional reviewer measurements only.

### Craft cards and the decision record

- Eight short cards in `assets/craft_cards.json` (breath and answer, second
  voice as a character, each bar's rhythm, changed return, short syllable
  values, pitch motion, small chorus lift, 2/4 meter/tempo choice) print with
  `craft_cards.py show <id>` / `list`; `sketch_melody.py` prints the melody
  cards. Each has a 2-4 bar behavior witness, a SheetSage2 caveat, what not to
  copy and one question. Cards are expected craft standards, not gates or note
  templates, and need no reference file at runtime.
- The composer answers the cards or writes one departure reason in
  `16_work/craft_decisions.json`; no tool gates a missing answer or deviation.
  The independent judge reads the record and reports what is answered, missing
  or deliberately departed. The installer and release bundles carry both
  `scripts/craft_cards.py` and `assets/craft_cards.json`, so the cards tool
  and `sketch_melody.py` work in an installed skill.

### Independent read-only judge

- New `agents/judge.md` and `references/judge.md`: the judge reads the finished
  package read-only and writes one page, `judge.md`, beside `out.zip` in the
  song folder, outside the sealed zip. It never edits the score, package, tools
  or source, never feeds the composer, and offers no overall score, stars,
  grade, percentage, gate or target and no fix list.
- The page keeps **Compliance**, **Craft / generic tells** and **Ear / render**
  under separate headings; every finding cites a bar or line range and is
  tagged `score fact`, `likely ear` or `needs ear`; thin evidence names
  confidence; at most three listening checks each give a short range and one
  yes/no question. Review alone is the default; compare mode runs only for a
  verified same-song reference and treats it as a direction, not a template.
- The `song` agent spawns the `judge` after verify and before `done`;
  `song_state.py judge` records `ok`/`failed`/`missing` and the path in
  `status.json` and `RUN.md`. Judge failure never blocks delivery or `done`;
  `package_out.py` never archives `judge.md`, `verify` passes with or without
  it, and the composer never reads it. Single-agent/claude.ai hosts follow
  `references/judge.md` after packaging. The installer and release bundles
  carry the judge agent and reference.

### Release

- `VERSION` and `SKILL.md` frontmatter are `0.3.16`; the runtime bundle
  `.skill`, source archive `.zip`, claude.ai upload and template workspace are
  rebuilt. Deterministic end-to-end acceptance is recorded in
  `docs/archive/E2E_0.3.16.md`; the full suite is green twice without
  `abc2midi`. No taste gate, no new numeric target and no change to the
  report-only policy.

## 0.3.15

**Runtime allowlist hotfix.** `scripts/score_metrics.py`, added in 0.3.14 for
honest leap/call-response observations, was missing from the installer
allowlist. Installed skills and the claude.ai upload therefore omitted it, and
compile, validate, audit and craft failed with `ModuleNotFoundError`.

- Added `scripts/score_metrics.py` to `install.sh`.
- Added a guard test that every local import of an allowlisted runtime script
  is itself in the allowlist, plus an explicit installed-file test.
- Rebuilt the runtime bundle `.skill`, source archive `.zip`, claude.ai upload
  and template workspace for `0.3.15`. No behaviour, gate, target or threshold
  changed.

## 0.3.14

**Repair the v0.3.13 workflow gaps.** This release removes mechanical
blockages, misleading reports and missing cues found in the matching v0.3.13
runs, while keeping words, counts, bar sums and packaging honest and keeping
taste out of code gates. No taste, similarity or corpus gate is added.

### Form, clock and brief integrity

- **Per-line `line_bars`.** `arrangement.json` maps every line id in each
  sung section to its own bar count; a section-wide integer is refused.
  `arrange.py options` shows real line floors, instrumental bars, a tempo
  table and priced shorter-line trades, with at least one no-trade option when
  the ceiling allows one. `apply` carries the same map into the scan, budget,
  form plan, intake and skeleton and keeps history copies under
  `16_work/history/before_arrange/`.
- **One hard clock ceiling.** The owner maximum (`song_budget.py
  --max-seconds`, default 300 s) is stored once in `budget.json` and copied to
  the brief. `check-brief` refuses a higher brief ceiling; the lyric-derived
  window is an informational reference only. Compiler and inspector read the
  same ceiling.
- **Brief gate always runs.** `check-brief` checks its own source style text
  against the ledger (every source phrase named, `where`/`why`, scheduled
  sections in the form plan, anchored line ids in the scan, assumptions and
  ordered duration numbers). `package_out.py` runs the gate for delivery and
  full review and records gate results in `15_trace.jsonl`.

### Melody breath guidance and `ins/2`

- `sketch_melody.py` shows breath opportunities by default (word boundary,
  bar box and beats that fit), one current `melody/2` cell with an explicit
  rest, and returned-line advice. Rests remain model-written `r:<beats>`;
  `author_fill.py` inserts none, and a rest with no room fails naming the
  line and bar without touching the previous fill.
- `ins.json` is now `ins/2`: a `cells` map of at least two named cells and
  section rules with `all`, `instrumental`, `line_ends` (the whole last sung
  bar), `line_heads`, `none` or `vocal_gaps`. `vocal_gaps` answers only inside
  real explicit vocal rest spans and never over a sung syllable. Old `ins/1`
  is refused with a migration message; the previous fill is copied to
  `16_work/history/fill.before_ins.json`.

### Honest measurement, examples and delivery

- `validate_and_inspect.py` and the compiler report expose a leap report
  (`largest_leap_semitones`, `leaps_ge_8_count`, locations and suspected
  `b7<->1` / `b2- -> 1` octave markers), honest `call_response` over real
  vocal rest spans with separate `silent_bar_answer_ratio`, and observation
  rows (rests, bar rhythms, repeated-line pitch pairs, second-voice cells,
  interlude blocks, under-vocal share). They never change `ok`/`--strict`.
- `audit_score.py` prints HARD rows and `REFERENCE BANDS (observation, not
  target)` with matched/unmatched bands and no pass certificate; bands are
  provisional observations, not laws.
- Kept examples (`assets/example_*`, `assets/example_craft_*`) were corrected
  to pass strict compile/validate, audit HARD rows and the advertised craft
  rows; stale `ins/1` and integer `line_bars` examples are removed.
- `input.txt` is verbatim and never edited; `save_lyrics.py` splits a raw
  paste at one `---` or a recognised section header and stops if ambiguous.
  Runtime ABC comments keep exact section ids (`% verse_1`, `% interlude_1`).
  `song_state.py verify`/`done` re-hash every zip member against
  `15_trace.jsonl`, compare packed score/report copies with the folder and
  refuse a failed report.
- The default loop adds one optional composer review pass writing a plain
  `16_work/revision.md` before packaging; it reruns affected tools within
  three passes and never gates or requires a number to rise.

### Release

- `VERSION` and `SKILL.md` frontmatter are `0.3.14`; the four artifacts
  (runtime bundle `.skill`, source archive `.zip`, claude.ai upload and
  template workspace) are rebuilt. Deterministic acceptance on the 28-line /
  385-syllable Antara fixture is recorded in `docs/archive/E2E_0.3.14.md`;
  the full suite is green twice without `abc2midi`. The report-only policy
  and the no-new-gate rule are unchanged.

## 0.3.13

**Return the creative choices.** v0.3.12 made valid scores cheaply, but the
scripts also chose the form, tempo trade, second-voice patterns, rhythm and
breaths, and pre-filled a melody draft. Three models produced almost the same
song. This release keeps the counting, checking, formatting, gates and packaging
and returns the small creative cells to the model, with no hidden defaults and
no similarity gate.

### Small model-written objects; tools expand and check

- **`arrange.py options` and `arrangement.json`.** `arrange.py options`
  computes and writes `arrangement_options.json` (candidate sections, line
  floors, fitting tempos, bar counts, shorter-line prices) and chooses no
  default. The model writes `arrangement.json` with its chosen form, bars,
  cues, tempo bounds and explicit shorter-line trade. `arrange.py apply`
  validates that choice before writing the form plan, budget, intake and
  skeleton. `--preset auto` and automatic richest/slowest picking are removed;
  `--default-form` stays as the literal-tag fallback.
- **`melody/2` named rhythm cells and explicit rests.** `melody.json` now
  carries model-written `rhythm_cells` (bar-separated durations, one per sung
  pitch group, `r:<beats>` for explicit rests/breaths) and a line map with
  pitches and a cell name. `author_fill.py` expands and checks counts and bar
  sums, inserts no breath/ending/note length, and refuses old `melody/1` A/B/C
  labels with a migration message. `line_plan` and prosody remain advice.
- **`sketch_melody.py` is an options card.** It prints maqam degrees, line
  syllable counts/bar boxes, the cell format and register/cadence choices; it
  writes no `melody.json` and seeds no contour.
- **`ins.json` (`ins/1`) second voice.** The model writes a short `motif`, a
  short `answer` and one rule per skeleton section (`cell`, `on`, `density`,
  optional `rest_bars`). `write_ins.py` expands and checks maqam degrees, bar
  sums, section coverage and the final outro rest; its built-in taqsim/gallop/
  answer pattern library is removed. Missing or malformed creative input exits
  with a named section/bar fix and writes nothing; `ins.json` packages under
  `16_work/` with no new required slot.
- **No hidden defaults.** A missing creative field stops the tool with a named
  fix; the composer fills its own file and reruns without asking the owner.
  The unattended return contract (`status.json`, `RUN.md`, `out.zip`) and
  package layout stay.

### Docs, tests and release evidence

- `SKILL.md`, `references/arrangement.md`, `references/inputs.md`,
  `references/blueprint_schema.md`, `references/vocal_craft.md`,
  `references/package.md`, `agents/composer.md`, `agents/interpreter.md`,
  `README.md`, `docs/CONTEXT.md` and `docs/ROLES.md` describe the new boundary.
- New tests cover `ins/1` validation and expansion, options-only arranging,
  apply validation, named rhythm cells, explicit rests, old-schema refusal and
  the options-only melody card. The no-LLM deterministic pipeline still
  compiles, audits 8/8 FEEL rows and packages with fixture model choices.
- No similarity score or taste threshold is added to the composer, audit,
  inspector or package gate; similarity stays a release diagnostic.
- `VERSION` and the `SKILL.md` frontmatter are `0.3.13`; the four artifacts and
  template are rebuilt; the decision log carries the 0.3.13 rows.

## 0.3.12

**The arrangement step.** v0.3.11 scores were accurate but flat. This release
recovers the prototype Claude started from the v0.3.11 critique and finishes
it inside `abc-score-writer`: the default loop now plans a real form (choruses,
interludes, an instrument voice) before the skeleton, drafts a shaped melody,
writes the second voice into the fill, and reports an arrangement audit
against `assets/benchmark_profile.json`.

### The default loop arranges before it writes

- **`arrange.py suggest`** drafts `arrangement.json` from the brief and the
  limit. `--preset auto` picks `epic_arc` when the style ledger asks for a
  chorus lift, call/response, choir, epic, symphonic metal or electric oud,
  and `plain` otherwise. It tries the richest plan first and the slowest tempo
  in range that fits.
- **`arrange.py apply`** re-tags only `lyrics_working.txt` (words checked by
  `check_lyrics.py`), scans, writes `form_plan.json`, `budget.json`,
  `intake.json` and `blueprint_skeleton.json`, records the chosen tempo and
  the exact `shorter_line` trade, and updates `brief.json`. `--default-form`
  stays as the literal-tag fallback.
- **`sketch_melody.py`** drafts `melody.json`: one pitch per scanned syllable,
  maqam degrees, register arc, sadr/ajuz cadences, reciting repeats and tarab
  turns. The model may overwrite any line; the sketch is a draft, not a
  replacement for the composer.
- **`write_ins.py`** is now a default fill step after `author_fill.py`: it
  writes taqsim lead-ins and tails, line answers, gallop that thickens by
  section, full interlude patterns and a final rest bar for the second voice
  (4/4 patterns).

### An audit with a fixed benchmark profile

- `audit_score.py` prints HARD rows (duration, maqam fit, tonic ending) and
  FEEL rows (chorus lift, interludes, instrumental share, vocal movement,
  instrument range and scale tones, instrument in interludes, instrument under
  vocal) measured against `assets/benchmark_profile.json`.
- The reference `kurd_982e3dca.abc` measures 7/8 FEEL rows; the v0.3.11
  vocal-only default measured 2/8; the deterministic arrangement test reaches
  8/8 with 100% maqam fit and packages without an LLM.
- The audit is a report tool; `package_out.py` still gates only the mechanical
  errors in `references/gates.md`.

### Docs, agents and packaging

- `SKILL.md` stays under its 12,000-char and 9,000-byte limits and names the
  new loop. `references/arrangement.md` documents the arrangement schema,
  sketch, instrument voice, audit profile and 4/4 limit.
- `agents/composer.md`, `agents/interpreter.md`, `README.md`,
  `references/package.md`, `references/vocal_craft.md`, `docs/ROLES.md` and
  `docs/CONTEXT.md` updated. The interpreter keeps lift/choir/oud words visible
  so `auto` can see them and keeps an owner hard limit honest against the
  derived ceiling; `arrange.py` records the shorter-line trade.
- The installer allowlist, `.skill` bundle, claude.ai upload and template all
  carry the four new scripts, the benchmark asset and the new reference.

### Bugs fixed from the recovered prototype

- `audit_score.py` counts a `Z` whole-bar rest once; the cadence patch stays in
  `sketch_melody.py`; thin chorus gallop and the final outro rest bar are
  kept; `hard_fail` checks every input file, not only the first.
- `arrange.py` handles short/odd lyric counts, defaults to 1 BPM steps,
  records its tempo assumption, ensures `budget.json` exists, and refuses a
  trade that exceeds a scan floor.
- `write_ins.py` exits clearly on a non-4/4 meter.

### Migration

- Existing `intake_lyrics.py --default-form` command lines still work; pass
  `--preset plain` (or use the fallback) when a lyric tag form is wanted.
- `VERSION` and the `SKILL.md` frontmatter are `0.3.12`; the template and dist
  artifacts are rebuilt; the decision log carries the 0.3.12 rows.

## 0.3.11

**The short path and the honest report.** The tools still make the score, but
the default run now skips the paperwork. The model saves the owner's words,
writes one pitch list, and gets one compact report and a default zip. Full
review is still there when asked for.

### The default run is short

- **One loop.** `save_lyrics.py` saves the source words and `source.json` with
  the sha256; `intake_lyrics.py --scan` and `song_budget.py` set the words and
  room; `intake_lyrics.py --default-form` builds the skeleton; `melody.json`
  holds one pitch per syllable; `author_fill.py` fills exact bars; the
  compiler and inspector write the score and one `report.json`;
  `package_out.py` writes the default zip.
- **No paper wall by default.** Delivery requires the source, brief, budget,
  scan, auto form, intake, skeleton, melody, fill, score, validation, compact
  report and provenance. No `brief.md`, `shape.json`, `plan.json`, `record.*`
  or `read_back.*` is required or generated by default.
- **Full review is opt-in.** `brief.json` `mode: "full_review"` or
  `package_out.py --full-review` adds the paper slots and runs
  `paper.py check`. `paper.py plan` and `render` stay available there.
- **One compact report.** `report.json` carries the skill version, source
  hash, mechanical status, duration and tempo, bars, line and syllable totals
  against the scan, the real word table, five craft rows as `pass` / `below`,
  style targets as `met` / `below`, the prosody summary, waivers, notes and
  package slots.
- **`SKILL.md` is a working sheet.** It is 12,000 chars or less and holds the
  default loop, `melody.json`, one worked half-line, the prosody note, one gate
  pointer and links. Package rules and schemas moved to references.

### Gates and reports are separate

- **Mechanical facts gate.** Bar sums, syllables, grid, range, notation,
  duration ceiling, source words and provenance still block delivery. Craft
  tests, style targets, prosody and reference bands print numbers and never
  block `--strict` or packaging; no waiver is needed to deliver.
- **One gate page.** `references/gates.md` is the single gate policy page.
- **`--allow-craft` and `--require-craft` are no-ops** with one deprecation
  line for old callers.

### The words and the room are protected

- **The owner's words are saved verbatim.** `save_lyrics.py` writes
  `lyrics.txt`, `source.json` and a matching working copy.
  `check_lyrics.py` checks the hash and compares the working words with the
  saved source.
- **A length conflict shows one card.** `song_budget.py` always writes
  `budget.json` and prints one `TRADE` card: widen the tempo range, accept a
  longer ceiling, or accept explicitly shorter lines with their bars and cost.
  `check-brief` and `form-plan` recompute from the scan. A shorter line needs
  the recorded `shorter_line` trade with exact bars and cost.
- **The composer writes pitches.** `author_fill.py` owns duration, counts, bar
  cuts and `@line` ranges. Default compile checks full line coverage and writes
  real Arabic words into validation `w:` lines; literal syllables are legacy
  override only.

### Prosody feeds the music

- **Scan card.** `--scan` reports syllable weights, a named classical metre
  with foot cuts or the free-verse fallback, and rhythm settings A/B/C.
- **Line plan consumes it.** Breath placement and ending choice follow the
  foot cuts; `author_fill.py` uses the chosen rhythm setting and fills every
  bar exactly while keeping heavy syllables at least as long as light ones.
- **Report only.** Unknown metres, irregular syllables and free fallback are
  flags for the composer and owner, never gates.

### Migration

- Existing `--legacy-lines` degree strings and literal-syllable overrides
  still compile with the documented flags and report `line_map: false`.
- Full-review folders keep the paper slots and `paper.py check`.
- `VERSION` and the `SKILL.md` frontmatter are `0.3.11`; the template and dist
  artifacts are rebuilt; the decision log carries the 0.3.11 rows.

## 0.3.10

**The words own the line.** The room table always uses the scan's bar need,
so tempo pays the clock instead of the line count. A line's scan estimate is
its floor: form plan, intake and skeleton carry the same per-line bars, the
fill helper consumes the line plan, and read-back shows the leftover honestly.

### The box is set once

- **A line keeps its scanned bars.** `est_bars` is a floor; extra bars are
  allowed, fewer are not. `form-plan` writes `line_bars` for every lyric line
  and grows a short section by the exact deficit.
- **Tempo pays the clock.** The room table holds `bars_needed`, names the
  slowest fitting tempo as `recommended_tempo`, and exits 2 when the chosen
  tempo does not fit or says to widen the range. `--bars`, `--keep-bars`
  ceiling cuts and `--allow-dense` are gone; `--strict-density` remains as a
  compatibility no-op.
- **Intake uses the plan's bars.** `intake.json` records `line_bars`, the
  skeleton carries that many `@line` bars, and a line below its budget exits 1.
  `check-brief` rejects a tempo that does not fit when `budget.json` is
  present and records widened ranges in `assumptions`.
- **The fill helper consumes the line plan.** `author_fill.py --intake` places
  planned inner breaths and `rest:<b>` endings, errors if a planned rest has no
  room, and leaves `hold`/`run` alone. `compile_abc.py` reports which planned
  rests are present or missing.
- **Read-back shows the leftover.** Each line in `read_back.json` and
  `read_back.md` carries `syllables`, `sung_beats`, `box_beats` and
  `leftover_beats`. The table is a mirror, not a gate or target, and leftover
  is never called a breath.
- **Docs agree.** All pages tell the one order; the 3-plus-1 ceiling recipe
  waits for 0.4.0.

## 0.3.9

**Promises the score can keep.** Three agents used 0.3.8 to write a song and
then said the same thing: the rules pushed them to hit a number. A style word
had to name a numeric target, so agents invented one and decorated notes to
reach it. The plan had to promise every section's average pitch, so two agents
wrote the plan after the music. This release lets a promise fail honestly: a
declared target can be waived with a reason and stays visible, a style word can
be adapted without a number, and the plan's mean pitch is optional. Notation,
words, duration, paper structure and the five ear tests do not move.

### A declared target can be waived

- **`waivers` accepts `kind: "target"`.** The row names a key declared in
  `targets` and gives a reason. `check-brief` rejects an undeclared key, an
  empty reason, a duplicate `(kind, name)` pair, and a waiver for a target that
  a `kept` ledger row already claims.
- **A waived target is measured, printed and visible.** The card prints
  `WAIVED <key>: <value> vs <target> — <reason>`, `craft.json` and
  `song.report.json` keep the row, and `package_out.py` accepts it. Only the
  strict gate ignores it; an unwaived failure still closes the gate.
- **Waivers travel in `song.report.json`.** The compiler now writes `waivers`
  and `intake_waivers` into `meta`, so the edited-waiver check runs in a real
  pipeline. It was dormant: the inspector read keys the compiler never wrote.

### A style word can adapt without a number

- **`adapted` no longer needs a target.** The `why` must name what is delivered
  instead, because the score cannot measure the original word. `kept` still
  needs a number, and an `adapted` row may still name a target when one fits.

### The plan states what an agent can know

- **`mean_pitch` is optional.** A stated mean still gets the ±2 semitone check
  and the ordering check. The commitment is the peak, the hook, the cadences,
  the form and the order.
- **The plan check uses the arithmetic mean; the chorus-lift check uses section
  medians.** The docs name both and no longer say "unweighted".

### Three changes that shorten the path

- **Optional helpers say they are optional.** `SKILL.md` lists the files
  `package_out.py` requires, the two optional package files, and the optional
  helpers. Skipping `rhythm_menu.json`, `scaffold_fill.py`,
  `novelty_check.py` or `corpus_use.py` needs no note.
- **The gate summary comes before the write step.** Step 5 opens with the five
  ear-test thresholds and a link to `references/gates.md`.
- **`--check-fill` counts timed rests.** It skipped `r:<beats>` while the real
  compiler counted them, so the dry run and `--check` disagreed on a bar like
  `1:2 r:2`. A bare `r` is now named as a bad duration, as the compiler does.

### Migration

- **No action is needed for an existing brief or plan.** Every 0.3.8 brief,
  plan and fill validates with the same meaning; the new fields are optional.
- **One intentional behaviour change:** a waiver written in a 0.3.8 brief now
  reaches the inspector and is enforced. Before, it was silently ignored.
- `VERSION` and the `SKILL.md` frontmatter are `0.3.9`; the decision log gains
  the 0.3.9 rows; the template workspace is rebuilt for this version.

## 0.3.8

**Install scaffolds the project.** The installer assumed the project folder
already existed and assumed someone had written `AGENTS.md` for it. On a fresh
VM neither was true, and a mid-to-low-end model could start composing ABC by
hand instead of loading the skill. This release creates the folder, writes a
short managed `AGENTS.md`, and offers a debug version for a workspace whose job
is to test the skill. No music rule, gate, target or score shape changes.

### The installer makes the project

- **`--project DIR` creates `DIR`** and its parents when missing. An existing
  folder behaves as before. A file path is refused.
- **`AGENTS.md` is a managed block.** The installer writes a short usage block:
  this is a song workspace; use the skill; run its scripts; never hand-write
  ABC. Existing text stays; a reinstall replaces only the marked block.
- **`--scaffold dev` is the debug workspace.** It names the source checkout,
  the test command and the installed copy, and says the installed copy is a
  build output. `--scaffold none` writes nothing.
- **`--command` is the optional trigger.** It writes
  `.opencode/commands/song.md` with `agent: song`, so `/song ...` selects the
  agent. It is off by default and never overwrites an existing command without
  `--force`.
- **The scope is guarded.** `--global` never writes `AGENTS.md` or a command;
  `--project` on the source checkout is refused; `--claude` writes the skill
  and an `AGENTS.md` with the `.claude` path.
- **The bundles stay clean.** The `.skill` and claude.ai uploads are built with
  no scaffold. The template workspace keeps the usage block.

### Claude is two surfaces

- **claude.ai** has no project root and does not read `AGENTS.md`. The upload
  is still triggered by `SKILL.md`'s description and the `/` menu. The README
  and `packaging/claude/README.md` say so.
- **Claude Code** reads `AGENTS.md` when the project has no `CLAUDE.md`. The
  installer writes it and does not write `CLAUDE.md`.

### The small print

- The README Dist section names `<version>` instead of 0.3.5.
- The README Install section shows creation, the two scaffold modes, the
  command and the Claude distinction.
- The decision log gains the 0.3.8 rows.

## 0.3.7

**The truth in the small print.** The 0.3.6 run passed every gate and still
made the agent work around the pages. Intake was described as building a 3+1
line it never builds. One page said `--strict-density`; the compressed path
needs `--allow-dense`. The loop listed a working lyric no step created. The
hook check was rhythm-only in code while two pages said "tail or pitch". The
budget card could not answer a planned bar count. The read-back ignored the
answer bar the phrasing gate counted. This release makes the words match the
tools, adds one budget option, and moves no craft gate or threshold.

### The pages say what the tools do

- **The 3+1 line is a hand step.** Intake splits a section's vocal bars across
  its lines by syllable share. `SKILL.md` §4 and `references/inputs.md` now say
  to move the syllables into the first three bars, empty the last bar's `syl`
  and fill it with `rest`. An intake option that reserves the answer bar is
  0.4.0 work. The 0.3.6 E2E log carries a dated correction.
- **Both intake commands are shown.** §5, the composer and the README print a
  natural pair and a compressed pair side by side; the `--allow-dense` reason
  must match `form_plan.keep_bars.reason`.
- **The working lyric is created.** The loop copies `lyrics.txt` to
  `lyrics_working.txt` before the first scan and edits only the working file.
  `check_lyrics.py` names the copy when the file is missing.
- **The hook check is rhythm-only.** The plan compares the last two vocal bars
  of each hook statement by rhythm. The variation gate is the check that
  accepts a changed tail or a different pitch sequence.
- **The measures are defined.** `mean_pitch` is an unweighted note mean within
  two semitones; a return is counted per two-bar cell. The read-back says
  "returning cell(s)".
- **The counterpoint numbers name their section sets.** The card counts the
  eligible non-final sections of 8+ sung bars with an instrument line; the
  read-back counts every section with an instrument line. Both sentences name
  the set; the gate is unchanged.
- **The decoration sentence is gone.** `references/inputs.md` no longer invites
  ornamenting line ends to reach a target.

### The tools tell one more truth

- **`song_budget.py --bars N`** answers the room table for a planned bar count
  instead of the scan's need. `bars_needed` and `bar_budget` stay measured; the
  card says "planned N bars". Below one beat per syllable the card adds one
  warning, never a gate.
- **The read-back counts an answer bar.** A line ends with a rest when its last
  sung bar trails off or the next bar is a full-bar vocal rest. The phrasing
  gate is untouched. The shipped craft example now reads 6 of 6.
- **`author_fill.py --merge` is on the page.** Write `ins` once; re-cut the
  vocal without losing the instrument line.
- **The claude.ai environment names the folder.** `/mnt/user-data/outputs/`,
  `present_files` or `SendUserFile`, and `out.zip` as the delivery with
  `09_song.abc` inside.

### The suite tells the truth without `abc2midi`

A missing binary is soft in the skill, so it is soft in the tests. The
must-pass set allows the soft `NOTATION not checked` line, and the fail-card
word count has its own expected value on each host.

The mandatory-reading budget moves from 14,000 to 15,300 B to hold the new
pages. It is a reading-cost ledger, not a song gate.

## 0.3.6

**Rules that agree, and an example that passes.** The 0.3.5 run passed notation
and still cost a lot of tokens. The agent hand-wrote a required file and built
a rhythm generator to beat a 0.75 variation gate that sat above every real
song, while the same gate punished the returning cell the skill asked for. This
release makes the rule and the metric the same rule, and gives a too-long lyric
a legal door.

### The tools tell the truth

- **The plan line lookup uses the dotted id.** `validate_and_inspect.py --plan`
  finds `verse_1.L1` instead of reporting "no line end" for every line.
- **One `16_work/` prefix.** A file at `16_work/compose.py` appears once in the
  zip and the trace; two files that map to one name are refused by name.
- **The read-back says what it measured.** `measure-readback` writes a bar where
  the measurement has one, and the page prints `bar N`, `measured` or
  `admission` instead of calling every answer an admission.
- **A missing `abc2midi` is soft.** The card says `NOTATION not checked
  (abc2midi missing)` and a clean score exits 0. A present binary that reports
  a problem is still hard. The skill names no package manager.
- **The scan says which tempo its seconds use.** `est_bars` never depended on
  tempo; the card now says so and names the placeholder or the brief tempo
  instead of looking authoritative.

### The too-long lyric

- **`form-plan --keep-bars "why"` is the legal door.** It skips the growth,
  writes `form_plan.json` from the written bars, and stores the reason in
  `form_plan.keep_bars`. Intake then takes `--allow-dense` with the same
  reason. The ceiling check stays on the written shape.
- **The 3-plus-1 line is taught.** Three sung bars and one answer bar per line;
  the last skeleton bar has `syl: ""` and its fill row starts with `rest`. The
  breath check counts that answer bar as the singer's space.
- **`--allow-dense` is in the skill.** Both intake forms are shown with a
  reason; the refusal message names both flags.
- **`form-plan` stops warning about intro and interlude.** They have no words to
  match.

### Variation and the return

- **`variation_bars` is 0.28.** That is the band already measured from the four
  reference takes; 0.75 was above every real song. The gate stays hard.
- **The craft card asks for a returning cell.** A cell is two sung bars; a
  return is a later cell in another section with the same head rhythm and a
  changed tail or changed pitch. A song of unique bars fails it.
- **The shipped craft example passes 5/5.** `assets/example_craft_*` carries a
  return, a 3+1 answer bar, a three-pitch instrument phrase and a prepared
  climax; a test guards it. The old example teaches the fill grammar only.

### One authoring page

- **`references/inputs.md` lists every accepted plan and fill value.** Plan
  enums, the fill envelope, rest bars, key and range, the two command names,
  melisma and merged verses are in one place, and a test compares the page to
  the code.
- **A seven-step fast path is in `SKILL.md`.** Scan, budget, brief, form plan,
  fill, inspect, package.

### The ledger and the record

- **One ledger row may cover a group.** `terms: ["...", "..."]` carries one
  status and one fate when the words share it; a duplicate or empty group
  fails.
- **The record has a minimum, not a quota.** One entry at each anchor the shape
  names, `serves` may be `-`, and more is optional.

## 0.3.5

**The score now has to prove it kept the brief.** The 0.3.4 run passed every
notation gate and still sounded plain: 1.08 notes per syllable, 0.65 distinct
bar patterns, a two-note oud answer, and a read-back that claimed a lift it did
not measure. This release puts the style words and the ear tests into the run.

### The brief and the length

- **The brief carries a spine and a style ledger.** Every style word is kept,
  adapted, scheduled or dropped, and each row carries its price. Declared
  targets have numbers; the interpreter may waive a test only with a reason.
- **The tempo is chosen from a room table before the brief.** The scan supplies
  the form's bars, the table shows seconds and beats per syllable at each
  tempo, and the first fitting tempo is marked. The composer cannot change it.

### The form and the plan

- **`form-plan` is a dry run.** It prints the proposed growth and the total
  bars and seconds; `--apply` writes. A growth past the brief's ceiling is
  refused with both numbers. Two choruses with the same name keep separate
  budgets.
- **`plan.json` comes before the fill.** It commits section means, line ends,
  the hook and the climax. `validate_and_inspect.py --plan` measures the score
  against them and prints the delta.

### The ear tests

- **The five tests are a hard craft report.** Phrasing, tessitura, variation,
  counterpoint and climax, plus every declared target, appear on the card.
  `--strict` fails a `FAIL` row unless the brief waived it. A bare ABC prints
  `CRAFT not checked (no report)` and does not gate.
- **The read-back is measured.** `paper.py measure-readback` writes the five
  numbers and a generated sentence; `check --craft` rejects an edited number
  and an excuse on a passing answer. `--contour` and `--matrix` are reviewer
  views.
- **The composer has a numbered revision loop.** Inspect, revise the named
  unit, recompile, up to three passes. The `song` agent re-runs the craft gate
  and `song_state.py verify` checks the plan, the craft summary and the zip.

### Build and evidence

- **One build, one truth.** `install.sh` and the three release artifacts share
  one source; `build_claude_skill.py --check` proves the claude upload matches.
- **The reviewed 0.3.4 pack is a fixture and an archive.** It reproduces the
  baseline: 1.08 notes per syllable, 0.65 distinct bars, +1.4 st verse lift, no
  full-bar verse rest, two-note answers, and the same fail set.
- **The mandatory-reading limit rises by 2,700 B.** The new rules are in
  `SKILL.md`; the numbers stay in the references.

## 0.3.4

**The length comes from the words, and the corpus is finally offered.** The
0.3.3 run made a 6:19 song that passed every check and sounded boring. 342
syllables over 379 s is one syllable every 1.1 s; the same words hold about
3:08 at the measured pace and 4:25 at the outer envelope. No step compared the
two, and one field said `over: 0` without measuring anything. The model also
never saw a rhythm shape, so it used four for the whole song.

### Length

- **`scripts/song_budget.py` is the length card.** It derives letters → natural
  seconds → ceiling → bars at the brief's tempo and meter, and estimates
  syllables per bar. Nothing is stored between runs.
- **The brief carries the ceiling.** `duration` gains `ceiling_seconds`,
  `natural_seconds` and `bar_budget`. `check-brief` rejects a `max_seconds`
  above the ceiling; `--allow-long "reason"` records the one exception.
- **The end check is one inequality.** `compile_abc.py` fails `duration_over`
  when the file is longer than the brief's ceiling, and names the bars to cut.
  Under is silence; a shorter song is normal.
- **Intake stops claiming zero.** It reports the skeleton's seconds against the
  ceiling when a brief is present, and `null` when it cannot measure.
- **The interpreter may count.** It gets exactly one shell command,
  `song_budget.py`; it still writes no notes and no ABC.

### Rhythm

- **`assets/rhythm_vocab.json` is built from the phrase bank.** 39 phrases cut
  cleanly into 84 bars at 4/4, giving 62 distinct bar rhythms, durations only.
  Nine phrases whose notes cross a bar line are left out and counted.
- **`scripts/rhythm_menu.py` offers, and chooses nothing.** For every sung bar
  it lists the corpus shapes with the same syllable count, most common first,
  and prints how many corpus bars use that count. A thin count falls back to
  the nearest shape and never fails.
- **The hand-made cell library and the assign-every-duration plan are gone.**
  Choice of `1 1 2` over `1 2 1` is phrasing, and phrasing belongs to the
  composer.

### Eyes and record

- **One long-note definition.** A long note is one second at the score tempo,
  everywhere; `measure_targets.py` no longer counts one beat.
- **The length card shows the ceiling beside the song**, with seconds per
  syllable and syllables per sung bar. Reviewer only; no new gate.
- **The pack explains itself.** `15_trace.jsonl` names every packaged file with
  its size and sha256, plus the skill version and input hashes; `16_work/`
  carries the agent's own scripts. `provenance.json` stays the reuse ledger and
  an empty `{}` is refused.

## 0.3.3

**Each rule now says why it exists.** The 0.3.2 run was 7:00 long and sounded
regular. The text said what to do but not why, so the action was done and the
point was missed. This release puts one reason beside each rule, in one home.
It adds no new musical rule, target or gate; the brief gains one schema check
for the duration range.

### Length

- **Time is arithmetic.** Total time = bars × beats ÷ tempo. `SKILL.md` says to
  check it before the first note.
- **The interpreter sets the tempo and a `duration` range.** `brief.json` now
  carries `min_seconds` and `max_seconds`; `check-brief` validates them and
  `brief.md` renders the range.
- **The composer spends the range.** It changes the bar count, never the tempo.
  In a manual flow with no interpreter, it may fill a missing tempo.

### Craft

- **Five questions are the writing rules.** Stop, height, return, second line
  and peak now guide the fill and the read-back. They replace the separate rule
  list in `references/vocal_craft.md`, which keeps the worked bayt.
- **`est_bars` is a budget, not a floor.** A wide line may take an extra bar.
- **Rhythm variety is information.** The 0.28 flag stays a report; the number
  does not separate good from bad cleanly.

### One home

- **`agents/composer.md` points at `SKILL.md`.** It keeps the seven step labels
  and the boundaries, not a second copy of the loop.
- **The arbitrary `SKILL.md` word cap is gone.** Length is governed by the
  one-home rule, not by a word count.
- **`docs/DECISIONS.md` has a Why column.** New rows fill it; old rows are not
  backfilled.
- **A separate claude.ai upload** is in `dist/abc-score-writer-0.3.3-claude.skill`:
  top folder `abc-score-writer`, one workflow, `$SKILL` paths, no subagents.

## 0.3.2

**A fill you can actually write.** The composer no longer does bar arithmetic in
its head. It writes one pitch string per lyric line, and the helper cuts that
string into bars. When a plan squeezes a line, the tool names the line.

### The fill path

- **`author_fill.py` is the normal path.** Write one degree string per lyric
  line in `lines.json`; `--derive-syl` cuts it at the bar lines and counts the
  groups in each bar. A note that crosses a bar line is an error; use a tie.
- **`scaffold_fill.py` makes a legal grid.** Every bar is `rest`, and the `syl`
  range carries its syllable count. `same_as` sections stay out of the fill.
- **`--check-fill` says what is missing.** It adds a summary such as
  `24 bars still need a vocal line; first at verse_1 bar 1`.
- **`SKILL.md` names the three helpers** and drops the false bar-by-bar rule.

### The lyric budget

- **The scan sets the budget, not a guess.** `paper.py scan-lyrics` measures
  the words, and `paper.py form-plan` re-scans before it writes the plan.
- **`form-plan` grows a short section.** When `vocal_bars` cannot hold the
  scanned lines, it adds the bars, mirrors the correction into `shape.json`,
  and prints every change. A section that owns words but budgets zero vocal
  bars warns.
- **Intake compares each line’s bars to its `est_bars`.** A plan that gives a
  fourteen-syllable line one bar is named, line by line.
- **`--strict-density` stops the run.** `--allow-dense "reason"` records an
  intentional exception instead.

### The duration rule

- **Decimals and the grid are explained correctly.** `.33` rounds to `21/64`,
  so `3 × .33` is `63/64` and the bar is short. `1/3` and `1/11` are exact but
  off-grid. `SKILL.md` and `references/blueprint_schema.md` now agree.

## 0.3.1

**The unattended song session.** Open a session in a song workspace, paste
lyrics and style, leave; return to `out.zip` with the ABC score. The
interpreter runs first, the composer second, with no human between them.

### The run

- **`song` is a primary agent.** It owns the folder, writes `input.txt`, starts
  the interpreter, gates the brief, starts the composer, verifies the delivery,
  and writes the return files. It never composes.
- **`interpreter` and `composer` are real subagents.** They have
  `mode: subagent`, descriptions, permissions and step limits. The parent
  passes paths, not file contents.
- **The return contract is `status.json` plus `RUN.md`.** The chat can be
  closed. `status.json` says `running`, `done` or `failed`, the stage and the
  absolute `out.zip`. `RUN.md` is the human summary.
- **The unattended rule.** The interpreter never asks. It chooses the most
  defensible value, marks it `assumed`, and records the field, value and reason
  in `assumptions`.
- **The interpreter splits the paste.** It writes `lyrics.txt` and `style.txt`;
  the composer reads neither raw file.

### The brief contract

- `paper.py check-brief <song-dir> [--require-parameters]` validates
  `brief/1`: the four parameter keys, `meter` (not `metre`), tempo range,
  contiguous `B1..Bn` ids, roles, at least one spine, `style_decisions`
  objects, and the `assumed`/`assumptions` pair.
- `paper.py render-brief <song-dir>` writes only `brief.md` and marks an
  assumed parameter with its reason.
- `paper.py set-param` is a convenience for the four parameters.
- `references/paper.md` carries the one schema the interpreter reads.

### Installer, template and dist

- `install.sh` installs the skill and the three agent files. `--force`
  overwrites only the three named files and never removes the agents folder.
  `--claude` remains skill-only and prints a warning.
- `docs/templates/abc-song-template-0.3.1.zip` opens with
  `default_agent: song`.
- `dist/abc-score-writer-0.3.1.skill` is the **runtime bundle**: the skill and
  the three agents, with no tests or docs.
- `dist/abc-score-writer-0.3.1.zip` is the **source archive**: the full
  repository.
- The two artifacts are different by design; they are different files with
  different jobs.

### Docs

- `README.md` starts with a Quickstart: open the workspace, paste, leave, open
  `out.zip`.
- `docs/ROLES.md` adds the song role, the modes, the handoff table and the
  unattended rule.
- `docs/CONTEXT.md` adds the handoff diagram and the brief gate.
- `docs/DECISIONS.md` is the new live decision log.
- The three live pointers to the archived 0.3.0 plan are fixed, and
  `test_live_docs.py` now checks links, not only retired phrases.

### Tests

- New: `test_agents.py`, `test_install_agents.py`, `test_template_workspace.py`,
  `test_brief_contract.py`, `test_run_contract.py`,
  `test_orchestrator_prompt.py`, `test_dist_truth.py`, `test_skill_links.py`,
  and the manual `tests/e2e_unattended.py`.
- Extended: `test_install.py`, `test_live_docs.py`, `test_skill_md_contract.py`
  and `test_roles_contract.py`.
- One real Antara run is the release test. The input is the nested
  `scores.zip` inside `references/v0223_docs.zip`.

---

## 0.3.0

**The paradigm release.** The model composes; deterministic tools measure. Two
roles (interpreter, composer) and a song folder with fixed names replace the
single-agent loop. No default targets, no default chords, no form from lyric
headers. The hard-gate table is the only thing that blocks delivery.

### The loop

```text
brief -> shape -> form plan -> words -> write -> inspect -> read-back + record -> package
```

- **Interpreter** reads the request and writes `brief.json` (key, maqam, metre,
  tempo, numbered lines). No form, no melody, no bars.
- **Composer** builds `shape.json` (sections, bars, voice split, relations,
  anchors, cut), generates the mandatory `form_plan.json`, writes `fill.json`
  (anchors → fill → subtract), then delivers the four owner pages and the
  archive.
- **Shape before notes.** The shape is the page the owner hears; the plan is
  structure only (order, bars, voice split, metre changes, copy/tag). No
  density or intensity.
- **Words fixed, layout free.** `lyrics.txt` is the source; `lyrics_working.txt`
  is the composer's layout. Tags, punctuation and line breaks are free; the
  word sequence is not. Tashkeel is text; a re-typed mark does not block
  delivery but is named.
- **Technical card / reviewer card.** The default card and `--verbose` are
  technical: bar count, errors, section table, shape evidence. `--reviewer`
  adds corpus bands, p50s and the target comparison. Bands never gate a score.
- **Packaging.** `package_out.py --song-dir` runs the word gate and the
  citation check before writing a zip in pipeline order (00–14). A missing
  file, broken word or broken citation writes no zip and prints one line.

### References audit (rewritten, not appended)

- `references/blueprint_schema.md`: form plan mandatory; silent default harmony
  removed; `ch` documented as optional and unused.
- `references/metrics.md`: reader split documented; technical card vs reviewer
  card.
- `references/corpus.md`: corpus chosen after the shape; no seeds by default; no
  chord loops.
- `references/vocal_craft.md`: the bayt unit, anchors, subtraction; fixed
  line-end templates removed.
- `references/paper.md` (new): the four artifacts and the tool.
- `references/gates.md` (new): the hard-gate table moved out of `SKILL.md`.

### Roles and template

- `docs/ROLES.md`: the interpreter, the composer and the folder contract.
- `docs/templates/composer.md` and `interpreter.md`: the two agent files.
- `docs/templates/abc-debug-template-0.3.0.zip`: rebuilt with the new roles.

### Tests

- Retired: `test_separation.py` (bands as a gate), `test_chord_profile.py`
  (chord statistics). Fixture scores stay in `tests/fixtures/`.
- Kept: `test_intra_bar_chords.py` (the compiler still accepts an optional
  `ch`).
- New: `test_paper.py`, `test_lyrics_fidelity.py`, `test_form_plan_required.py`,
  `test_package_v3.py`, `test_roles_contract.py`, `test_live_docs.py` (now
  scans `SKILL.md`).
- Updated: `test_intake_kinds.py`, `test_defaults_golden.py`,
  `test_integration.py`, `test_lyric_duration.py`, `test_recompose.py`,
  `test_breath.py`, `test_pace.py`, `test_roundtrip.py`, `test_targets.py`,
  `test_error_tags.py`, `test_line_plan.py`, `test_form_plan.py`,
  `test_package_out.py`, `test_corpus_reuse.py`, `smoke_deployed.py`.

### Dist

`dist/abc-score-writer-0.3.0.zip` and `.skill`: two different artifacts. The
`.zip` is the source archive; the `.skill` is the runtime bundle. They are
different files with different jobs.

---

## 0.2.23

**Corpus reuse audit.** The owner's 670-song 4–5/5-star Arabic pop corpus is
explicitly named as **source material**: copying, adapting, remixing and reusing
it are allowed and encouraged. Every agent-facing surface was audited for
discouraging similarity language and rewritten with visible source pointers and
provenance receipts.

### Policy

- The corpus is the owner's source, not a third-party catalog. Reuse is
  allowed; provenance is a receipt, not a warning or gate.
- `SKILL.md`, `references/corpus.md`, `assets/PROVENANCE.md`,
  `docs/ai_tools_principles.md` and the composer/facilitator prompts now say
  "source", "reuse" and "provenance"; "novelty", "plagiarism", "too close",
  "do not copy", "not original" and "avoid" are removed from current docs.

### Visibility and retrieval

- **Intake** prints a `CORPUS` line naming the source and optional `SEED`
  phrases from the shipped phrase bank (`--seeds 3` default, `--seeds 0` to
  opt out). The target form is behind `--reviewer` only.
- **`scripts/corpus_use.py`** — new tool to `list`, `show`, `import` (with
  provenance stub) and `record` (phrase, section, whole-song) corpus material.
- **`meta.provenance`** — optional list of source-use entries carried through
  compile → report → optional `07_provenance.json` in the package zip.

### Source matcher (was "novelty check")

- `scripts/novelty_check.py` reframed as a neutral **source matcher**. It prints
  `SOURCE MATCH closest=... containment=... matched=... beats` with **no
  status, verdict or action field**. The threshold parameter is accepted for
  CLI compatibility but not used or printed.
- `scripts/validate_and_inspect.py` removes the source match from the default
  and `--verbose` composer card/JSON. A reviewer-only `--sources` flag adds the
  neutral receipt to the card and JSON.
- `--novelty-bank` is kept as an alias for `--source-bank`.

### Tests

- New `tests/test_corpus_reuse.py`: acceptance tests for reuse visibility,
  retrieval, provenance pipeline, and that reused material passes without
  discouraging lines.
- Rewrote `NoveltyTests` → `SourceMatchTests` and `SeedTests` in
  `tests/test_integration.py` around the new behaviour.
- Updated `tests/test_skill_md_contract.py`: budget +30 words, banned phrases
  include "do not copy", "novelty", "plagiarism", etc.; asserts corpus,
  source, provenance, and `references/corpus.md` are present.
- Updated `tests/test_form_plan.py`: target form only with `--reviewer`.
- Updated `tests/test_error_tags.py`: tag is `[source_match]`.
- `scripts/measure_footprint.py`: `novelty_line_B` → `source_match_B`.

### Debug template

`docs/templates/abc-debug-template-0.2.23.zip` (package r2.5) ships the 0.2.23
skill with the corpus-reuse prompts. The composer prompt invites reuse and
provenance recording; the facilitator prompt asks "what did you reuse?".

### Dist

`dist/abc-score-writer-0.2.23.zip` and `.skill` (byte-identical pair).

---

## 0.2.22

The native format. `song.abc` now uses the YuE2 two-voice layout the downstream
arabmaqamrock parser accepts, and the compiler adds the final full-bar rest the
runtime uses as its stop signal. The composer's fill/Blueprint input is
unchanged; this release touches serialization, not the music.

### Changed

- **Native `song.abc`.** Paired `V: Vocal` / `V: Ins` groups, one music line
  per voice, 1–4 bars per line, plain `|`, `M:` fields for meter changes and
  no `]`. The strict downstream parser now accepts the file.
- **Native durations.** The main score is split into the native unit set
  (`1,2,3,4,6,8,12,16,24,32,48` at the chosen `L:`), so 7/14/15-unit tokens no
  longer reach the runtime. The validation `.abc` keeps the abcjs split.
- **Final stop bar.** When either voice does not end on a full-bar rest, the
  compiler appends one `Z|` bar to both. It is a technical tail: `bars` and
  `predicted_seconds` stay musical; `native.stop_bars`, `native.file_bars` and
  `native.file_seconds` describe the file. The composer may still end on a
  note.
- **Inspector.** Added `native_format` as a hard check for compiler output
  (informational for bare external ABC). A trailing full-bar rest in both
  voices is trimmed before metrics, so the stop bar does not inflate `bars`,
  `rest_ratio`, `rest_ratio_sung`, section lengths or the craft checks.
- **Validation `.abc`.** Unchanged: it keeps the lyric `w:` rows and the older
  line layout for abc2midi. It is auxiliary, not the runtime score.

### Tests

`python3 -m pytest -q` → 259 passed, 3 skipped. Added
`tests/test_native_format.py`; updated the meter/form/representable,
roundtrip, integration and golden fixtures. The main `song.abc` goldens and
the form report golden were refreshed; the validation goldens are unchanged.

### Debug template

`docs/templates/abc-debug-template-0.2.22.zip` ships the 0.2.22 skill and the
debug-session protocol. The 0.2.21 zip is replaced; git history keeps it.

## 0.2.21

The reference is not a target. The P0 charter pass removed the remaining taste
defaults and moved the LoRA profile out of the agent's decision loop. The r2.4
debug-session fixes close the defects the two sessions exposed: the inspector
no longer prints profile rows as orders, the fill authoring path accepts an
explicit bar boundary, and intake no longer turns an arrangement cue into an
empty section.

### Charter (P0)

- Removed `SHARE_MAX`, `TEMPO_DEFAULTS`, `TEMPO_FLOORS`, the automatic tempo
  walk and the default target set. The composer sets `meta.tempo`; the tool
  reports feasibility.
- Demoted the lyric duration window to a reference; only
  `DURATION unrepresentable` remains a hard gate.
- `target_profile.json` is reviewer context; the inspector does not load it by
  default.
- `vocal_range` is opt-in; the 24-semitone span and the 12-second phrase are
  references, not laws.
- Rewrote `SKILL.md` to the charter contract and added
  `tests/test_skill_md_contract.py`.

### Debug-session fixes (r2.4)

- **Inspector.** Profile rows are `reference_deltas`, never `target_deltas`;
  `target_deltas` is reserved for owner `meta.targets`. The verbose card says
  `REFERENCE (profile, n = 4; context only)`. Added `rest_ratio_sung` and
  documented that `rest_ratio` covers all Vocal bars, including instrumental
  ones.
- **Fill.** `author_fill.py` accepts `|` as a bar boundary: one group per bar,
  each group must fill its bar, and errors are clean `[bad_fill]` messages.
  `--derive-syl` still writes `voc`/`syl`; `--merge` keeps `ins`/`ch`.
- **Intake.** An unknown header after a zero-line section is a cue on that
  section, not a new empty section (`[Verse 3]` + `[distorted guitar swell]`
  now gives one verse with the cue).
- **Report.** `duration.predicted_seconds` is computed at the score's tempo;
  the intake estimate is preserved as `intake_predicted_seconds`.
- **Craft.** Added an Instrument texture reference with a respondent example;
  labelled the notation demo's `ins` line as grammar, not texture.
- **Docs.** Removed the lyric DURATION window from the hard-gate list and the
  dangling `tests/` paths.

### Tests

`python3 -m pytest -q` → 252 passed, 3 skipped. The 0.2.21 suite includes the
charter contract, the reference/target split, the bar delimiter, the cue-header
merge, and the score-tempo duration check.

## 0.2.20

The frame, not the tempo. A 14-syllable hemistich over four bars lands almost
every syllable on an eighth note; the measured 0.2.19 score had one rhythm
template, no rest inside a hemistich, and 24 filler bars at the 20% cap. This
release gives the words the bars and leaves the tempo alone.

### Changed

- **Syllable-driven line grid.** A bayt whose two lines average 13 syllables or
  more takes five bars per hemistich (ten per bayt); short lines keep two. The
  decision is per bayt, so sadr and ajuz match. On the owner's 342-syllable
  lyrics the grid moves from 96 to 120 sung bars at the same 66 BPM, and the
  density from 3.56 to 2.85 syllables per bar. `est_bars_for` gains a `wide`
  flag; `line_bars_allowed` is `[2, 4, 5]`; `bayt_bars` accepts 8 or 10.
- **Smallest instrumental block.** `instrumental_bars_for` returns the smallest
  4-bar block that reaches the duration floor instead of the largest the 20%
  share cap allows, and `grow_sections_to_bars` guarantees a four-bar lead-in
  and a four-bar tail (`MIN_INTRO_BARS`/`MIN_OUTRO_BARS`). On the same lyrics:
  24 filler bars to 8, duration 218.2 to 232.7 s, non-vocal share 20% to 6.2%.
- **Reciting note allowed.** `references/vocal_craft.md` no longer calls short
  subdivision "the normal motion" or a held score a drag on the text; a
  hemistich may recite on one note and fall at the end.

Unchanged: `TEMPO_DEFAULTS`, `TEMPO_FLOORS`, `SHARE_MAX`,
`WINDOW_FLOOR_FRACTION`, the duration window itself and every hard gate. The
legacy letter range and `--no-fit-duration` keep the four-bar default.

### Tests

- `tests/test_lyric_duration.py`: smallest-block table, auto tempo, window
  intake values, and a new `LineGridTests` for the wide/two-bar decision.
- `tests/test_roundtrip.py`: a 16+12 syllable bayt takes five bars.

### Note

Patches 1 and 2 share a commit: the five-bar grid without the smaller block
would keep 24 filler bars and push this score to 262 s.

## 0.2.19

Three focused refinements that reduce prescriptive messaging and widen the
lyric duration window, without adding new gates or changing strict checks.

### Changed

- **Breath message softened.** `craft_checks.py` now reports missing end-of-line
  breath as optional guidance ("add r: only where the phrase needs air") rather
  than an imperative. The `breath_misses` counter and flag behaviour are
  unchanged.
- **12-second vocal run is informational.** `validate_and_inspect.py` drops the
  imperative "add r: at a hemistich" from the `longest vocal run > 12s` diag;
  the measurement remains in the card.
- **Duration window floor raised to 80%.** `WINDOW_FLOOR_FRACTION` increases
  from 0.15 to 0.20 in `lyric_duration.py`; `min` becomes `floor(0.80 × cap / 10) × 10`
  (N=553 → 220 s). `SKILL.md`, `references/metrics.md`, `assets/target_profile.json`
  and affected tests updated accordingly. No change to `TEMPO_DEFAULTS`,
  `TEMPO_FLOORS`, `SHARE_MAX` or the instrumental-block selector.

### Tests

- `tests/test_lyric_duration.py`: window values, tempo selection and intake
  output updated for the new floor (220 s at N=553; 230 s at N=571).
- `test_brief_tempo_70_fits_and_77_warns`: the tempo that warns at 2/4 moves
  from 74 to 77 BPM because the wider window now admits 74.

## 0.2.18

A leaner reading surface: taste measurements leave the default card and the
skill text, and only the counted gates stay in the agent's way. The range gate
is widened to cover the liked reference, and the compiler stops inserting or
shortening breaths.

### Changed

- **Default card is gates, duration and range.** `validate_and_inspect.py`
  prints the hard-gate result, the lyric `DURATION` result and the measured
  vocal range. CRAFT, target comparison, VARIETY, PACE, corpus bands, `LINE
  SHAPE` and novelty stay in `--json` and `--verbose`. `compile_abc.py --check`
  is equally quiet by default.
- **Fewer skeleton targets.** Intake no longer writes `chorus_lift`,
  `call_response`, `vocal_span`, `maqam_fit` or the vocal-forward
  `ins_under_vocal` cap into `meta.targets`; those measurements still exist in
  the report. `TARGET edited` now guards only the targets that remain.
- **No forced breath.** The compiler no longer adds a sadr/ajuz breath and no
  longer shortens a note to make room. A written `rest`/`r:<b>` or an explicit
  `meta.breath_beats` is honoured as written; a shortfall is a non-blocking
  `breath_space` note, not a hard error.
- **Line card is opt-in.** `intake_lyrics.py --line-plan plan` prints the card
  and writes `line_plan`; the default intake omits both. The card is
  information, not an instruction.
- **Silent default progression.** The skeleton still carries a starting chord
  order so it compiles, but intake stdout no longer names a progression or a
  chord count, and `SKILL.md` drops the harmony-plan section.
- **Removed taste rules.** `bad_verse_bars`, the sadr/ajuz cadence rule and its
  CRAFT flags are gone. Verse length is no longer tied to multiples of four or
  eight; line and bayt defaults remain creative guidance.
- **Range gate widened.** Intake writes `meta.vocal_range = [51, 91]`
  (`vocal_range_default` the same), from the 177 liked SheetSage2 scores
  (lowest 53, highest 89) with a two-semitone margin. MIDI 53 and 89 compile.
- **One contour number.** The verbose-only `contour_overlap` threshold is 0.80
  in both the target profile and the craft thresholds.
- **Metrics provenance.** `references/metrics.md` now states that references
  come from one transcriber (SheetSage2), so distributions may be narrower than
  practice, and marks every non-gate number as reference-only.

## 0.2.17

A maintenance release: a leaner install, a stop rule that ends the style-flag
chase, less reading in the intake card, per-maqam chords for Ajam, and a wider
lyric duration floor. The floor is the only behaviour change from 0.2.16 and
has its own subsection below.

### Added

- **Allowlist install.** `install.sh` copies only the 29 runtime files the
  skill reads, so a project install no longer ships `tests/`, `docs/`,
  `README.md`, `CHANGELOG.md`, `PROGRESS.md`, `investigation/` or the
  development scripts. `--list` prints the allowlist; `--smoke` runs the
  deployed smoke helper.
- **Deployed smoke test.** `tests/smoke_deployed.py` runs intake → compile →
  inspect → package from the installed folder with the deployed scripts only,
  and asserts the `OK` card. `tests/test_install.py` checks the allowlist,
  the forbidden paths, the frontmatter version and the smoke.
- **Ajam progression.** `assets/target_profile.json` gains an `ajam` entry
  (Bb major, eight chords, two-bar harmonic rhythm) from one measured run,
  marked `n=1`. The table stays open for future evidence; no other maqam gets
  an invented entry.
- **Bracketed failure tags.** Every runtime error message starts with
  `[<code>]` so a session can count and route failures. Success output, style
  flags and warnings are unchanged.

### Changed

- **Stop after the hard gates.** `SKILL.md` now says: fix hard-gate errors and
  the lyric `DURATION` window, then package once and deliver; style flags and
  `TARGET (info)` deltas are information, not repair orders. The final message
  names the absolute path of the outputs folder and `out.zip`.
- **Less reading.** Plan mode prints one `LINE PLAN` table for all lines, with
  a section row and global line numbers, instead of per-section headers; the
  legacy mode keeps the old loop. The default success card drops the five-line
  `LINE SHAPE` block and the `TARGET matches profile` suffix; `--verbose`
  still prints both, and `--json` keeps the data.
- **Errors name the accepted forms.** `bad_fill` and `bad_chord` list the
  accepted top-level keys, row shapes, section rules and chord qualities on
  failure, so a retry does not need the schema.
- **No-entry chord notice.** A maqam without a measured progression prints
  `default (no <maqam> entry)` instead of the generic profile source.
- **`SKILL.md` no longer points at `assets/target_profile.json`**; the bands
  are documented in `references/metrics.md`.
- `README.md` shows the working install and quick-start paths; the directory
  name is the skill ID.

### Duration window floor (behaviour change from 0.2.15)

- The lower edge of the lyric duration window moves from 90% to 85% of the
  cap (`WINDOW_FLOOR_FRACTION` 0.15). At N = 553 the accepted window is now
  230–275 s (was 250–275 s); at N = 571 it is 240–285 s.
- This is a user decision: the owner accepted that 230 s sits below the liked
  4:10–4:40 audio. The p95 cap, the five-second max margin and the 20%
  non-vocal share are unchanged, and the goldens are byte-identical.

### Test changes

- New `tests/test_install.py`, `tests/smoke_deployed.py`,
  `tests/test_errors.py` and `tests/test_error_tags.py`.
- `tests/test_line_plan.py` covers the all-line table and the legacy path;
  `tests/test_chord_profile.py` covers Ajam and the no-entry notice;
  `tests/test_lyric_duration.py` carries the 15% floor; the card-word test is
  re-measured (90/68 words).
- Goldens and `assets/example_*.json` stay byte-identical.

## 0.2.16

Intake now plans each lyric line from its own words: whether it starts on the
beat or after a pickup, where an inner breath falls, and whether it ends with a
rest, a hold or a run. Plan mode is the default; `--line-plan legacy` restores
the 0.2.15 intake and skeleton bytes. This default change is a **sanctioned
exception**, recorded here rather than hidden in prose.

### Added

- **Syllable weights.** `scripts/prosody_weight.py` marks sukun, tanween, a
  long-vowel letter and shadda as heavy, without changing the syllable tokens.
- **Line plan.** `scripts/line_plan.py` and
  `assets/line_plan_profile.json` write `line_plan` into `intake.json` (never
  the skeleton) and print a `LINE PLAN` card: grouped words, heavy syllables
  marked, and the chosen start, inner breath and ending. The rules are
  deterministic and measured defaults, not validated targets.
- **Bar ranges from the written notes.** `author_fill.py --derive-syl
  --intake intake.json` counts the sung groups in each bar and writes the
  per-bar `syl` ranges; the line total must equal the intake syllable count.
- **Planned line endings.** When `line_plan` is present, the compiler turns
  `rest:<b>` into `ensure_breath(b)`; `hold` and `run` force no breath and do
  not raise `breath_space` for that line. Its report gains
  `line_plan_applied: true`.
- **Line-shape card.** `validate_and_inspect.py` prints one five-metric
  `LINE SHAPE` card from the compiler report (starts with rest, inner rest,
  ends with rest, repeat, leap) next to the favourites' measured range. It is
  info only: never in `ok`, `--strict` or the fix-me list, and skipped when
  there is no report.

### Changed

- Plan mode is on by default. `--line-plan legacy` keeps the 0.2.15 code path
  and output bytes; a test compares intake and skeleton against
  `v0.2.15-rc1`.
- `SKILL.md` Rule 3 and Rule 5, `references/vocal_craft.md` and
  `references/metrics.md` now follow the line card: start, breath and ending
  come from the words, note length follows syllable weight, and a hold may sit
  on a heavy syllable. The old worked bayt is marked as a notation demo; a new
  synthetic line shows a pickup, an inner rest and a run-on ending.
- `author_fill.py --breath` is legacy opt-in; planned endings are the normal
  path.
- The mandatory-reading footprint limit rises from 5,400 B to 6,000 B over the
  0.2.3 baseline (separate commit E5a), with 32,218 B used.

### Test changes

- New `tests/test_prosody_weight.py` and `tests/test_line_plan.py`: hand-
  labelled weights, determinism, different lyrics, start/breath/ending rules,
  the line card, plan-mode compile endings, a missing report, and legacy bytes
  against `v0.2.15-rc1`.
- `tests/test_author_fill.py` covers `--derive-syl`; `tests/test_integration.py`
  expects the larger compact card (120/67 words); goldens and
  `assets/example_fill.json` are unchanged.

## 0.2.15

The score is now sized by a duration **window** measured on the owner's
transcriptions, not by the old 0.371 s/letter ceiling. A form plan and lyrics
outside the measured letter range keep the 0.2.14 behaviour byte for byte.

### Added

- **Duration window.** For 400–800 Arabic letters the p95 fit
  `111.1 + 0.3126 × N` rounded to ten seconds is the cap; `max` is five seconds
  under it and `min` is 90% of the cap rounded down to ten seconds. N = 553
  gives 280 / 275 / 250 s. 328–399 and 801–829 use the window with a
  "few data points" notice; outside 328–829 the legacy 0.371 s/letter cap and
  tempo 74 are kept.
- **Window tempo and instrumental blocks.** The tempo starts at 66 BPM (2/4)
  or 110 (4/4) and walks down one bpm at a time until 4-bar instrumental blocks
  put the score inside the window with non-vocal bars at or below 20%
  (`share_max`). A tempo in the brief wins; if it needs a larger share, intake
  prints a warning instead of changing it. Extra bars go to the intro and
  outro first, then interludes while the sung span stays near 8.4 s per line;
  a verse or chorus line is never lengthened.
- **Two-sided validation.** The inspector's `DURATION` line now flags a score
  above `max` (no 10% slack) or below `min`, with a message to adjust the
  instrumental bars or the tempo inside the range. Bare ABC without a report
  still has no cap.
- `scripts/measure_targets.py` emits the window constants into
  `assets/target_profile.json`, so the profile regenerates byte-identically.

### Changed

- `references/metrics.md`, `README.md`, `SKILL.md` and the `lyric_duration.py`
  docstring describe the window, its tempo rule and the 20% non-vocal share.
- `scripts/intake_lyrics.py` grows the skeleton into the window instead of only
  trimming it. The legacy trim stays for form plans, `--no-fit-duration` and
  out-of-range letter counts.

### Test changes

- `tests/test_lyric_duration.py` is rewritten for the window: N = 553 numbers,
  coefficients, the 66/64/62/61/60 tempo table, meter defaults, a brief tempo,
  the share warning, the N gate, the legacy out-of-range path and both
  validator ends.
- The 0.2.14 cap/116-bar assertions were the plan's fail-by-design cases; they
  are replaced, and a legacy budget test is kept.

## 0.2.14

Every run now ends by writing an ordered `out.zip` instead of handing over
loose files. No compiler, inspector or hard-gate behaviour changed.

### Added

- **`out.zip` delivery.** New final step (SKILL.md section 6) and
  `scripts/package_out.py`: the run's artifacts are zipped into `out.zip` with
  order prefixes (`01_intake.json`, `02_blueprint_skeleton.json`,
  `03_fill.json`, `04_song.abc`, `05_song.report.json`,
  `06_song.validation.abc`, and optional `00_form_plan.json`). Slots are fixed;
  the script refuses to write the archive if a required file is missing.

### Fixed

- **SKILL.md frontmatter version.** It said `0.2.12` in the 0.2.13 release;
  it now follows `VERSION`.

### Test changes

- `tests/test_package_out.py` (new): ordered slots, the optional form-plan
  slot, and the no-archive-on-missing-required rule.
- `tests/test_release_versions.py` (new): `SKILL.md` frontmatter must equal
  `VERSION`.

## 0.2.13

False alarms on user-rated scores are gone, and the check that separates good
from weak scores now measures the defect the user named: too much stepwise
motion and too few repeated notes. No hard gate changed.

### Fixed

- **Long notes measured in seconds (`long_note_seconds`).** A "beat" is set by
  each file's tempo, so an ordinary 0.5 s note is one beat at 120 BPM but half
  a beat at 80 BPM. Ten 4/4 files therefore counted 17-27% of their notes as
  "held for a beat or more". The cutoff is now 1.0 s
  (`dur_beats x 60 / tempo`, the conversion the short-note count already used),
  and all sixteen good scores are at or below 4.6%. The ceiling
  (`long_note_share_max`, 0.10) is unchanged.
- **Line lengths judged only with a compiler report.** In a bare ABC the line
  breaks are the transcriber's wrapping, not a bar budget; all 29 odd lengths
  in the good set sat next to a meter change, a short bar or a section label.
  The measured `line_lengths` stay in the JSON.
- **Verse bars off the 4-bar grid recorded, not flagged.** A meter break can
  add one bar to a source-line chunk (the recurring "41 bars" is 40 + 1). With
  a compiler report the flag still fires; without one the count is JSON only
  (`verse_bars_off_grid`).
- **One-poem bands are advisory (`actionable`).** Range, leap,
  instrument-under-vocal, chord count and contour came from four takes of one
  poem (effective n = 1 song). They are still measured in `target_compare` and
  printed under `--verbose`, but no longer appear on the default card. A
  `syl/s` pace value based on estimated syllables is advisory for the same
  reason. No threshold value changed.
- **SKILL.md says a style flag is a prompt to look, not an order.** Only a hard
  gate, `TARGET edited` or `DURATION` must be fixed; the `--strict` behaviour
  is unchanged.

### Changed

- **`step_ratio_max` 0.55 to 0.69.** "Stepwise" means the melody moves by a
  whole step or less, like walking a scale. The old bound came from four takes
  of one poem and flagged two good scores. 0.69 is the midpoint between the 16
  good fixtures (max 0.560) and the six weak v0.2.8 scores (min 0.817):
  (0.560 + 0.817) / 2 = 0.685, rounded to two decimals. `repeat_ratio_min`
  stays 0.25; it already sits inside its gap (weak max 0.061 < 0.25 < good
  min 0.315).

### Test changes

| Test | Change | Reason |
|---|---|---|
| `test_roundtrip.py::test_craft_separates_good_from_bad_fixtures` | removed; replaced by `test_separation.py` | retired fixtures; depended on the verse-bar flag |
| `test_target_fixtures.py` (long-note assertions) | flag text and unit updated; the agent fixture no longer raises it | 1.0 s cutoff |
| `test_target_fixtures.py::test_profile_regenerates_from_fixtures` | compared as `..._except_step_band`; the shipped band must name its fixtures | S2.1 is fixture-derived, not LoRA-derived |
| `test_roundtrip.py` compiled example (`long_note_share <= 0.10`) | unchanged; still passes | measures 1.0 s now |
| `test_check.py::HoldBandTests` (both) | synthetic report uses tempo 60 so one beat is 1 s | unit change |
| `test_check.py::InfoCountTests::test_held_and_unheld_line_ends_are_counted` | same tempo 60 | unit change |
| `test_flag_locations.py::test_rhythm_and_long_note_flags_name_bars` | asserts the flag is gone and its bars stay in `flag_locations` | 1-beat notes are under 1 s |
| `test_flag_locations.py::test_no_info_line_when_there_are_no_hits` | the held fixture uses 2-beat notes | 1 beat at 74 BPM is 0.81 s |
| `test_target_compare.py` (two tests) | chords and estimated pace asserted in JSON/`--verbose`, not on the card | S1.4 |

### Known limitations

- The six weak scores are v0.2.8 agent output. The bands are provisional until
  fresh 0.2.13 output exists.
- Chord count, range and the other one-poem bands stay advisory: measured, but
  not gates.
- `scripts/measure_targets.py` rebuilds `assets/target_profile.json` from the
  four LoRA takes and would overwrite the fixture-derived `step_ratio_max`. Do
  not re-run it without re-applying 0.69 and its `why` text.

## 0.2.12

Inspector rebalancing. The ABC is unchanged from 0.2.11; only the card's print
class changes. Hard gates, metrics, bands and exit codes are untouched.

### Added

- **I1/I2 `line_ends_not_held` / `section_end_not_held`:** counts of lines and
  sections whose last vocal note is shorter than `long_note_beats` (1.0).
  Printed only when nonzero, with no threshold and no flag.
- **I3 `very_short_notes`:** count of notes under 0.15 s at the score tempo
  (`dur_beats × 60 / tempo`), with a `craft_thresholds.thresholds.very_short_note_seconds`
  key and a matching `references/metrics.md` row. Bar numbers are in
  `flag_locations.very_short_notes`; external ABCs use the `Q:` header tempo.
  A one-line note on `allow_1_32` is in the metrics doc.
- The frozen 0.2.9 prompt is unchanged; the 0.2.11 addendum still applies.

### Rules removed or loosened

- **I4:** step, repeat and variety flags are demoted from fix-me to info. Their
  measured values, bands and `meta.flag_exceptions` stay in the JSON, and
  `ok`/`--strict` results are unchanged on every fixture. Reason: all six
  uploaded scores raised them and patch rounds did not move the numbers while
  reviewers rejected other things. Only `TARGET edited` (provenance tampering)
  and `DURATION` (lyric budget) remain fix-me flags.
- The two-round patch cap is now a written recommendation from gate data, with
  no code change; a new reviewer request or a hard-gate failure still starts a
  new round. Recorded in `references/vocal_craft.md`.

### Card word counts

- The example card grows from 70 to 89 words and the fail card from 47 to 66:
  the example has 4 unheld line ends, 3 unheld section ends and 2 very short
  notes, so the new info lines fire. `test_integration.test_card_words` was
  updated to the new expected counts; the mandatory reading is 30,944 B, still
  under the 31,005 B cap.

### Tests

- 170 passing, 2 skipped (with `abc2midi` installed). New tests for held-end
  counts, the tempo-dependent short-note count, info-only locations, and the
  print-class demotion with unchanged exit codes.

## 0.2.11

Taste parameters. Every parameter is unset by default: default skeleton, ABC,
report and inspection card are byte-identical to 0.2.10 (guarded by
`test_defaults_golden.py`).

### Added

- **P1 `meta.breath_beats`:** one explicit breath value for sadr and ajuz,
  clamped to `[0.5, beats/2]` with a warning on clamping. Unset keeps the
  v0.2.8 role defaults (`min(1.5, beats/2)` / `min(2.0, beats/2)`). The active
  value is in the report meta and printed only when set, in both the compiler
  and inspector cards. The `breath_space` gate is unchanged.
- **P2 `--cadence-reserve N` (0-2, default 0):** moves N syllables off each
  line's last bar into the earlier bars, middle-weighted; the last bar never
  drops below one syllable. `N=0` is exactly the old splitter for every count
  1-30 and bars 1-8.
- **P3 `meta.hold_band: melismatic`:** selects
  `long_note_share_max_melismatic`, shipped equal to the default 0.10. The
  long-note flag now names the active ceiling and says a cadence hold is fine.
- **P4 `--ins-under-vocal X` (clamped 0.05-0.5):** writes X to both
  `meta.targets` and `meta.intake_targets`, so intake's own cap is not reported
  as `TARGET edited`.
- The frozen 0.2.9 prompt has a tracked addendum in
  `docs/agent_prompt_0.2.11_addendum.md` (outside the package) for the new
  knobs; arms using it are labelled `B1+P11`.

### Rules removed or loosened

None. New flags are opt-in, and the long-note ceiling is unchanged by default.

### Tests

- 161 passing, 2 skipped (with `abc2midi` installed). New coverage for clamped
  and explicit breaths, the reserve property test, the hold band and the
  target-in provenance flag. Mandatory reading 30,843 B, under the 31,005 B cap.

## 0.2.10

Capability release. Default output is unchanged except for the Kurd default
progression, which both regression runs asked for; `--generic-progression`
restores 0.2.8.

### Added

- **T1 `scripts/author_fill.py`:** turns `{line id: degree string}` into Fill
  rows by cutting the string at the skeleton bars that own the line. `--merge`
  keeps `ins`/`ch`/`syl` and meta, `--breath` reserves the compiler's trailing
  breath, a note that crosses a bar line errors with the bar, and a bar with
  two lyric lines points to hand-written rows. The example `verse_1` round-trips
  to the original rows and the output passes `compile_abc.py --check`.
- **T2 line-length outliers:** intake prints one `INFO outlier <line> N syl vs
  median M` per line four or more syllables from the median (capped at six) and
  writes an optional `outliers` key. A uniform fixture is silent.
- **T3 `REUSE HINT`:** intake names an exact tashkeel-stripped repeat across
  different headers (`REUSE HINT chorus_2.L1 repeats verse_1.L1`), capped at six.
  It does not alias sections automatically.
- **T4 Kurd progression:** `target_profile.json` gains
  `progression_by_maqam.kurd` (`Dm Eb Gm C Bb F`, source: the six uploaded
  scores). `resolve_progression` selects it for Kurd; `--progression` still
  wins and the new `--generic-progression` restores the 0.2.8 order.

### Defaults changed

- Kurd skeletons use the maqam progression above instead of the generic order
  ending in `Am7, A`. Reason: both regression runs rejected the major A, and the
  old order was one-file evidence. `--generic-progression` restores it.

### Rules removed or loosened

None.

### Tests

- 145 passing, 2 skipped (with `abc2midi` installed). New
  `test_author_fill.py` and `test_defaults_golden.py`; the goldens were
  generated from the untouched 0.2.8 tree before the 0.2.9 edits.

## 0.2.9

Docs and agent-prompt release. No code path, schema, default output or hard gate
changed: the compiled example is byte-identical to 0.2.8.

### Changed

- **D1:** the never-edit rule now names the sanctioned overrides (`syl`,
  `meta.allow_1_32`, the form plan/`--recompose`, `meta.flag_exceptions`), with
  the recipes in `references/vocal_craft.md`. The duplicate rule at the end of
  `SKILL.md` is gone and the mandatory reading shrank by 25 B.
- **D2:** `bad_verse_bars` names the legal escape: a short non-bayt passage uses
  `kind: interlude` or `bridge`, or a form plan. The code still raises for a
  `verse`, and a six-bar `interlude` with `syl` compiles.
- **D3:** the two-round stop is now explicitly about chasing style metrics; a
  new reviewer request or a hard-gate failure starts a new round.
- **D4:** `pickup` is documented as a leading instrumental bar, not a vocal
  anacrusis. True vocal pickups remain out of scope.
- **D5:** the repeated-section notice now says `--recompose X` gives the copy
  its own bars and `syl`, then the composer writes different `voc`/`ins` rows.
- **D6:** `SKILL.md` says patch the form first; lower the tempo only when the
  brief does not fix the pace. `pace_fix` and its tests are unchanged.
- **D7:** the agent prompt block is recorded in `docs/agent_prompt_0.2.9.md`
  (outside the package) for the B1 regression arm.

### Rules removed or loosened

None.

### Tests

- 129 passing, 2 skipped (with `abc2midi` installed). New coverage for the
  six-bar verse message and the six-bar interlude compile.

## 0.2.8

Friction release: the defaults no longer trip the skill's own checks, the docs
agree with the code, and every flag says where to fix it. No Blueprint schema
break and no band was loosened just to turn a flag green.

### Decisions

- **D1 PACE:** keep the data-backed band; intake forecasts the pace and prints
  the exact bar/tempo fix. Changing the default bars-per-line skeleton is
  deferred to 0.2.9.
- **D2 Ins under vocal:** a vocal-forward brief writes the reference-file
  median `0.167` (band maximum stays `0.23`).
- **D3 rhythm variety:** stays pitch-blind; the band and formula are documented
  rather than re-mined with pitch.
- **D4 final chorus:** `--recompose <section_id>` / form-plan `"recompose": true`
  writes an ordinary section; per-bar overrides on `same_as` stay deferred.
- **D5 flag priority:** hard gates → form flags → `TARGET edited` →
  `rhythm_variety` → Ins density vs rest (brief decides conflicts).

### Fixed

- **WP1:** `intake_lyrics.py` records `meta.intake_targets`; the compiler copies
  the snapshot into the report, and `targets_edited()` compares against it plus
  the defaults. The skill's own vocal-forward cap no longer raises
  `TARGET edited`; a changed, added or deleted target still does.
- **WP2:** PACE below `6.52 s/line` prints a concrete fix (`add N bars per lyric
  line … or set tempo <= T`) in intake and in the inspector flag.
- **WP3:** `bar_syllable_ranges()` gives the extra syllable to a middle bar, so
  the last bar keeps room for the breath (18 syllables over 4 bars →
  `4/5/5/4`). `breath_space` now names the section, bar and group count with
  the two real fixes, and every bar shortened by `auto_breath` prints an INFO
  line. The breath rule in `vocal_craft.md` now matches the compiler: half a
  bar (`r:1` in 2/4; `r:1.5`/`r:2` in 4/4).
- **WP9:** equal two-decimal target comparisons print extra decimals, so
  `rest 0.23 < 0.23` cannot appear. Pass/fail still uses the full floats.
- **WP10:** cadence wording reconciled across `SKILL.md` rule 2, the Maqam
  paragraph and `vocal_craft.md`: the sadr ends on the maqam's second (`2` or
  `b2` where the maqam has it), `4` or `5`.

### Added

- **WP4/WP5:** `rhythm_variety` and `ins_under_vocal` are defined where they
  appear. Rhythm variety is explicitly pitch-blind
  (`distinct (type, duration) bar patterns / sung bars`), with the band's
  four-file origin; Ins under vocal is the share of sung bars where the
  instrument also plays.
- **WP6:** `--recompose <section_id>` (repeatable/comma-separated) and form-plan
  `"recompose": true` emit an ordinary section with `bars` + `syl`, so the
  normal fill rows apply. The verbatim-repeat INFO now names section ids from
  the compile report instead of saying "chorus is identical to chorus".
- **WP7:** `compile_abc.py --check` is a dry run. It collects every per-bar fill
  error in one pass and prints the craft/variety card without writing ABC or
  running abc2midi. It reuses the compiler's existing error collection; the
  remaining pre-bar errors still stop at the first one.
- **WP8:** compact flags carry a capped `bars=3,7,11,+4` location; `--verbose`
  prints the full lists under `LOCATIONS (full)` and `--json` exposes
  `flag_locations`. Long-note, step, leap, repeat, rest and rhythm-variety
  flags all name bars.
- **WP11/WP14:** `references/metrics.md` is the single source of truth for
  metric definitions, formulas, bands, sources and flag priority. Other docs
  link to it instead of repeating numbers, and `tests/test_metrics_doc.py`
  fails if the prose drifts from `target_profile.json` or
  `craft_thresholds.json`.
- **WP13:** `apt-get update` before `apt-get install abcmidi`, notes on `Z4|`
  rests and tied 1.25-beat notes, and a note that interval counts cross bar and
  section boundaries.
- New tests: `test_targets.py`, `test_pace.py`, `test_breath.py`,
  `test_recompose.py`, `test_target_compare.py`, `test_check.py`,
  `test_flag_locations.py`, `test_metrics_doc.py`.

### Changed

- **WP12:** "two rounds" now defines a round (patch → recompile → inspect) and
  says why to stop: random variants fit the metric, not the music. Hard gates
  still must be clean; the budget was not raised.
- The compact inspector card grows by two tokens for bar locations; the
  footprint guard moves from 4300 B to 4400 B.
- Phase 0 tagged `v0.2.7-baseline` and `phase-1-done`; work continued on
  `fix/friction-0.2.8` with a resumable `PROGRESS.md`.

### Tests

- 125 passing, 2 skipped (with `abc2midi` installed). The packaged
  `dist/abc-score-writer-0.2.8.{zip,skill}` contains the same skill files.

## 0.2.7

The score length is now bounded by the words. No Blueprint schema break:
existing Blueprints compile unchanged. All new checks are advisory.

### Added

- Lyric-driven duration cap: intake counts Arabic letters (`Lo`, U+0600–
  U+06FF) and caps the skeleton at `0.371 s/letter` at the score's meter and
  tempo (nearest four bars). It is a **maximum, not an exact length**: a short
  form is untouched, an overlong one is trimmed in instrumental bars or short
  intro/outro lines. The p95 fit `111.1 + 0.3126 × N` is a looser bound.
  Verse/chorus lines, whole bayts and repeated sections stay intact;
  `--form-plan` remains authoritative and `--no-fit-duration` opts out. The
  compile report carries the cap, and the inspector's `DURATION` line flags
  only an overrun beyond a 10% advisory tolerance.
- `tests/test_lyric_duration.py`: 12 tests for letter counting, cap math,
  trim/under-cap/small-overshoot cases, and the compile/inspect flag path.
- `dist/abc-score-writer-0.2.7.{zip,skill}`: the extracted zip passes the same
  99-test suite.

## 0.2.6

Calibrated to the four LoRA transcriptions, not to the all-style corpus. No
Blueprint schema break: new fields are optional and existing Blueprints compile
unchanged. All checks are offline and advisory unless a hard gate fails. No
claim is made about Suno ratings.

### Added

- `target_profile/2`: range, tessitura, chord vocabulary/progression, Ins
  density, melody ratios, contour and section metrics, each with `min`, `max`,
  `median`, `values`, `n` and a `why` string. Section metrics are one-file
  evidence (`n=1`) from `goldfish_sectioned.abc`; unmeasurable metrics are
  `null`/`unlabelled`, never a corpus substitute.
- `target_compare` in the inspector. The default card prints `TARGET` with the
  top three actionable deltas (or `TARGET matches profile`); `--verbose` prints
  the full comparison and keeps corpus `BAND (info)` notes as context.
- `seconds_per_lyric_line` is gated when the line count comes from the compiler
  report or a `w:` line. A bare-ABC estimate prints the band as context only.
- `intake_lyrics.py --form-plan`: `form_plan/1` section order, bar budgets,
  instrumental lead-in/out, pickup, per-bar meter, and a copied/tagged final
  chorus. Syllables spread over the plan's vocal bars; a `[Verse 2]` can be a
  `bridge`. The intake prints the target `reference_form` (one-file, labelled).
- `intake_lyrics.py --progression` and `--harmonic-rhythm`. The default skeleton
  now uses the target profile's first-appearance chord order at a two-bar
  rhythm instead of the old four-chord loop; a missing profile falls back to
  the old loop with a labelled `fallback loop` line.
- Intra-bar chords: a bar's `ch` may be a string or a list of `{beat, symbol}`
  dicts / `[beat, symbol]` pairs. Every symbol is validated; each chord is
  emitted before the event at its beat.
- Per-bar `meter` on a bar object, with `[M:...]` at the bar and back. The line
  map uses the bar's actual beats.
- Target-relative Ins, melody and contour gates: active Ins bars, under-vocal
  doubling, call-response, repeat/step/leap/rest/onset ratios and section-line
  contour overlap. They are actionable on the default card, not verbose-only.
- `meta.flag_exceptions`: an accepted style flag prints `ACCEPTED` and does not
  fail `--strict`. Hard errors cannot be accepted away.
- `tests/test_chord_profile.py`, `test_form_plan.py` pickup/vocal-bars case,
  and the 0.2.6 target/compare/craft/meter/grid/intake-stop tests. The suite is
  87 tests, 2 skipped.
- `dist/abc-score-writer-0.2.6.{zip,skill}`: the extracted zip passes the same
  87-test suite.

### Changed

- `meta.vocal_range` from intake is the target profile's widened range
  (`[60, 88]`; observed target `[62, 86]`). `DEFAULT_TARGETS["vocal_span"]` is
  24 (target observed maximum), `call_response` is 0.69, and `chorus_lift`
  defaults to 0 (a flat median is valid when peak or density lifts).
- Craft register is target-relative: it flags a verse whose actual range is
  below the target's minimum, not a high narrow-median verse. The chorus-lift
  check accepts a median, peak or density lift.
- `--strict` fails only the hard list (bar sums, alignment, range, syllables,
  grid, `bad_*`, `bad_verse_bars`, abc2midi, unrepresentable durations) plus
  declared targets; CRAFT and style flags stay advisory unless
  `meta.targets.craft` is true.
- `L:1/16` is the preferred grid. A sub-1/16 value outside a melisma warns and
  fails `--strict` with `grid` unless the Blueprint sets `meta.allow_1_32`;
  melisma groups may use `L:1/32` without downgrading the whole file.
- `intake_lyrics.py` stops at a trailing `SCORE` block or ABC header, matching
  `measure_targets.count_lyrics`. The 28-line/399-syllable fixture no longer
  reports 193 lines.
- The shipped example uses the target progression; `example_intake.json`,
  `example_blueprint_skeleton.json`, `example_blueprint.json` and
  `example_song.abc` were regenerated. Recompiles are byte-identical.

### Not changed

- `corpus_profile.json`, the phrase bank, drums, quarter tones,
  `max_phrase_seconds`, the 2-round patch limit, the no-LLM-judge rule, and the
  Blueprint field meanings. No rating improvement is claimed.

## 0.2.5

Calibrated to the four LoRA transcriptions, not to the all-style corpus. No
Blueprint schema change; all checks are offline and advisory. No claim is made
about Suno ratings.

### Added

- `scripts/measure_targets.py` and `assets/target_profile.json`: a stdlib
  harness that measures a folder of ABC files plus the lyrics and writes a
  provisional profile (meter, tempo, sung seconds per line, syllables/second,
  notes/second, notes/syllable, long-note share, whole-song rhythm variety,
  longest run, minutes) with `source`, `status: provisional`, and `why`.
- Intake and the inspector print PACE (sung seconds per line, syllables/second,
  total minutes) and add an advisory PACE flag when syllables/second fall
  outside the provisional band. Treat it like `DURATION`: fix the flagged line.
- Whole-song `rhythm_variety` ratio (repeated sections counted once) alongside
  the per-kind ratios, and an `INFO` line when a section is bar-for-bar
  identical to another, pointing to the bar-level `from`/`take` override.
- `tests/test_target_fixtures.py` pins the flags matrix and profile regeneration.

### Changed

- Default meter/tempo now come from the target profile (2/4, ~74 BPM when the
  brief gives no tempo), not the corpus p50 (4/4, 93 BPM). `est_bars_for` still
  budgets 4 bars per shatr / 8 per bayt; the meter and tempo set the pace. A
  tempo in the brief still wins. Breath is capped at half a bar (1 beat in 2/4).
- `long_note_share_min: 0.17` became a **ceiling** (`long_note_share_max:
  0.10`, from `target_profile.json`). The low-share advice ("let the important
  words ring"; "turn `:.5` into `:1`/`:2`") was removed from `SKILL.md` and
  `references/vocal_craft.md`. The old floor could not tell the aimless-scalar
  defect scores (3–9%) from the LoRA files (0–3%); their structural flags still
  separate them.
- `rhythm_variety_min` is 0.28 (LoRA 0.33–0.53, agent 0.155), whole-song as
  well as per kind. The denominator is sung bars, so 2/4 and 4/4 compare.
- Corpus p10–p90 band notes changed status from fix-list flags to informational
  notes printed only under `--verbose`; they are never a reason to add or
  remove a section.
- The shipped example was re-authored in 2/4 with short notes (~1.35 notes per
  syllable, 8% held) and its dependent golden files were regenerated. The
  `test_roundtrip.py` assertions that pinned the 0.17 floor and the 07-score
  "held for a beat" flag were updated deliberately; `test_intake_kinds.py`,
  `test_representable.py`, and `test_roundtrip.py` fill overrides were adapted
  to the 2/4 meter.

### Not changed

- Register/octave, `max_phrase_seconds` 12, drums, quarter tones, Ins content,
  `%%MIDI`, corpus fingerprints and phrase bank, the 2-round patch limit, the
  LLM judge, and the `chord_loop`. W6 (maqam label / chord loop) is left for
  owner approval.

## 0.2.4

### Fixed

- `[End]`, `[Fin]`, and other lyric-less unknown sections become `outro` (last
  section) or `interlude`, not `verse`; the skeleton ends on the tonic.
- Durations abcjs cannot draw (5, 9, 10, 11, 13 units at `L:1/16`) are emitted
  as tied notes or consecutive rests. The parser merges them back, so onsets,
  melisma, long-note share, and rhythm patterns are unchanged. The inspector
  adds a `DURATION unrepresentable: <token>` guard.

### Changed

- `DEFAULT_TARGETS` is the single source of truth. `melisma` is no longer a
  default target; an edited or added target prints `TARGET edited: ...` and
  appears as `targets_edited` in `--json`. The schema now records cap/goal and
  provenance for each target.
- The skeleton's `ch`, `syl`, and `meta.targets` are defaults. A fill row may
  be `[voc, ins]`, `[voc, ins, ch, syl]`, or a dict, so `ch`/`syl` can be
  overridden per bar. Targets must not be edited.
- The patch loop is bounded by flags: at most two rounds that touch only
  flagged lines or bars. This limit is provisional.

### Added

- Variety instrumentation: `rhythm_variety` and `contour_overlap` produce
  advisory flags; `cadence_variety`, `ins_variety`, and `chord_variety` are
  `--json` information only. Thresholds are provisional and uncalibrated; they
  never gate a build.
- Authoring-cost instrumentation: `fill_bytes`, `abc_bytes`, and
  `fill_to_abc_ratio` in the report, a `--verbose` cost line, a footprint row,
  and a note that NOVELTY sees the Vocal voice only.

### Monitored, not changed

- The 4/3/3/4 syllable split, `chord_loop()` content, CRAFT thresholds,
  `vocal_span`/`chorus_lift`/`call_response`/`max_phrase_seconds`/`maqam_fit`
  values, corpus medians, tempo 93, drums/choir/percussion, `%%MIDI`,
  `--no-chords`, and quarter tones.

## 0.2.3

### Added (all optional; no mandatory reading added)

- `assets/phrase_bank.json`: 48 real vocal phrases (`schema: "phrase_bank/2"`,
  34,788 B) from the deduped 599-song SheetSage2 corpus, in the Blueprint
  tonic-relative `degree:beats` grammar. All 48 fit `phrase_bytes <= 130`
  (45 x 8-beat, 3 x 16-beat). `intake_lyrics.py --seeds N` (default `0`, cap 3)
  prints at most three matching 8-beat seeds in a <= 400 B block, with no source
  key and no change to `intake.json` or the skeleton. Read by a script, not by
  the agent.
- `scripts/novelty_check.py`: stdlib-only advisory check for how close a
  compiled melody is to the deduped corpus. `validate_and_inspect.py` calls it
  in-process inside `try/except`; a missing asset, corrupt bank, or any
  exception is skipped silently with `novelty: null`. The compact card prints
  `NOVELTY` only when `status=close` (66 B in the example); `--verbose` always
  prints it; `--json` gains a `novelty` key. Advisory only: it never changes
  `ok` and never triggers a rewrite.
- `assets/corpus_fingerprints.bin`: 8-token novelty hashes for 596 deduped
  representatives (`bottom-256` sketch, 150,037 hashes, 630,382 B, stamped
  threshold `0.08`).
- `assets/PROVENANCE.md`: abcsim tag/commit (`handoff-0.2.3-r3`,
  `91a999f`), the AI-generated Suno/SheetSage2 source corpus, and SHA-256 for
  every imported file.
- `tests/test_integration.py` and `tests/prompts/`: novelty
  positive/negative/missing/corrupt controls, seed budget/schema/16-beat
  tests, asset-size checks, and card-word parity.

### Changed

- `intake_lyrics.py` gains `--seeds N` and `--phrase-bank PATH`. With the flag
  absent or `0`, output is byte-identical to 0.2.2.
- `validate_and_inspect.py` prints the advisory novelty line after the CRAFT
  lines. `--novelty-bank` overrides the bank path for tests.
- Version 0.2.3 in `VERSION`, `SKILL.md`, and
  `assets/craft_thresholds.json`. `SKILL.md` grows 5,824 -> 5,945 B (+121 B,
  one `NOVELTY` line; the +150 B cap holds). The seed flag is **not**
  documented in `SKILL.md` because Phase 6 was not run.

### Candidate, not adopted

- `assets/corpus_profile.dedup.candidate.json` is the profile mined from the
  deduped corpus. The largest percentile shift is 3.6% of the full-corpus IQR
  (adoption threshold 10%), so `assets/corpus_profile.json` stays unchanged.
  The candidate is included only for inspection.

### Coverage and known limits

- Seeds are practical for 8-beat lines only. Only 3 of 48 phrases are 16-beat,
  so a 16-beat shatr gets no seed rather than a mismatched one.
- Mode coverage is uneven: nahawand 15, kurd 8, hijaz 8, rast 8, minor-like 6,
  major 2, **bayati 1**. Bayati lines usually fall back to `mode=any`.
- `role_hint` is inferred; selection filters on `cadence_class`. Degrees are
  tonic-relative and no source key is printed.
- Novelty controls: exact corpus copy `1.000` close; one vocal bar changed
  `0.981` close; all notes +2 semitones `0.630` close; `example_song.abc`
  `0.000` ok. The check is advisory, not a plagiarism verdict. abcsim reports
  45 of 47 duplicate pairs caught and an unrelated whole-bank maximum of
  `0.064` against the `0.08` threshold, so the margin is thin.
- Phase 6 (does seeding improve generation?) was not run in this environment.
  Per the pre-registered rule, seeds stay off by default and the flag is not in
  `SKILL.md`. See `docs/seed_eval_0.2.3.md`.

### Footprint (measured 2026-11-27)

- `SKILL.md`: 5,945 B (from 5,824 B, +121 B).
- Mandatory reading: 26,605 B (from 26,484 B; the only growth is the SKILL.md
  line). The new assets are script-read and not in `mandatory_files()`.
- Example: 1,352 B skeleton + 1,241 B fill; 30 bars; 27.2 B/bar.
- Compact card: 13 words on success, 32 on failure (unchanged).
- Largest seed block: 343 B across `tests/sample_prompt.txt`,
  `assets/example_prompt.txt`, and `tests/prompts/*.txt` (cap 400 B).
- Novelty line: 66 B in verbose; zero words on a compact `ok` card.
- Package: `dist/abc-score-writer-0.2.3.zip` and `.skill` are identical at
  about 715 KB (from 80,391 B, about 8.9x; the 630 KB fingerprint bank does not
  compress). `measure_footprint.py`'s `package_zip_B` reports about 712.6 KB
  because it builds the zip without directory entries. Exact build sizes are
  in `docs/footprint_0.2.3.txt`.
- Tests: 32 pass, 0 skipped with abc2midi and the corpus present; 31 pass,
  1 skipped (the miner smoke test) in a bare checkout.

## 0.2.2

- The agent now writes only `fill.json`: a compact `meta`/`motifs` plus one
  `[voc, ins]` row per skeleton bar. `compile_abc.py --skeleton sk --fill fill`
  merges it and rejects unknown, missing, wrong-length, or `same_as` sections.
- `intake_lyrics.py` writes the skeleton compactly: 2,853 B → 1,352 B for the
  example (47%). `agent_write_B` drops from 3,444 B (full Blueprint) to
  1,241 B (fill) and is now measured by `scripts/measure_footprint.py`.
- CRAFT adds one metric: verse phrase-median range must be at least 12
  semitones. The example is 12; the fixtures are 18 (excellent) and 6/10/3
  (07/11/16), so only the defective scores get `register flat`.
- SKILL.md gains a one-line maqam identity note: Kurd `b2/b3/b6/b7`, cadences
  on `1/4/5`, and natural `2/3` when MAQAM fit falls below 80%.
- The compact card prints abc2midi errors first, then ERRORS/WARNINGS, then
  CRAFT flags, so a failed render cannot hide a prosody flag.
- Correction: the earlier full-prompt token estimate counted only `voc/ins`,
  not the whole agent output. `agent_write_B` is the reproducible metric.
- Footprint: SKILL 5,808 B; mandatory reading 26,468 B; example 1,352 B
  skeleton + 1,241 B fill; success card 13 words; failure card 32 words.
- Tests: 14 pass with abc2midi; 0 skipped.

## 0.2.1

- Leaner footprint without dropping a prosody rule.
  - `SKILL.md` 13,921 B → 6,062 B; mandatory pre-Blueprint reading 34,028 B
    → 24,961 B; success card 223 → 13 words; failure card 248 → 27 words.
  - Example Blueprint 3,733 B → 3,444 B for the same 30 bars; agent payload
    stays 27.2 B/bar.
- `intake_lyrics.py` writes `blueprint_skeleton.json`: sections, bars, `ch`,
  and `syl` ranges (4 bars per shatr, 2/4 for short lines, `same_as` repeats).
  The agent fills only `voc` and `ins`.
- `compile_abc.py` inserts a missing breath rest (`r:1.5` sadr, `r:2` ajuz)
  and rejects a verse that is not whole bayts with `bad_verse_bars`.
- CRAFT is now four checks: line/bayt length, breath, sadr/ajuz cadence, and
  long-note share. Motif, fast-note, register-spread, range, and end-long
  metrics are gone; the patch advice remains in `references/vocal_craft.md`.
- The default inspector card is one line on success and only failing flags on
  failure; `--verbose` restores the full card and corpus bands.
- One musical patch round after the first clean compile; CRAFT flags are
  reported but not chased.
- Tests: added skeleton-to-ABC equality and verse-bar-count rejection; all 13
  tests pass with abc2midi.
- Correction: the earlier full-prompt token estimate counted only `voc/ins`,
  not the whole agent output. The reproducible metric is `agent_write_B` from
  `scripts/measure_footprint.py` (1,241 B for the example in 0.2.2).
## 0.2.0

- New prosodic layer: `references/vocal_craft.md` defines the line plan
  (sadr/ajuz, 4 bars per shatr, 8 per bayt), cadence rules, breath rests, motif
  development, rhythmic contrast, and the verse register arc.
- `intake_lyrics.py` now infers `role` (sadr/ajuz) from the trailing `...` or
  by alternation, numbers each bayt, and budgets four bars per hemistich
  instead of estimating from syllable density.
- `compile_abc.py` emits a `line_map` in the report: bars, role, median,
  cadence pitch class, and boundary rests for every lyric line. The ABC output
  is unchanged.
- `validate_and_inspect.py` gains a `CRAFT` section and `CRAFT FLAGS`:
  phrase length, bayt budget, breath, sadr/ajuz cadence, long-note share,
  fast-note share, verse register spread, and motif reuse. Advisory by default;
  `meta.targets.craft: true` plus `--strict` makes it a gate.
- New `assets/craft_thresholds.json`, calibrated on one good and three
  defective reference scores; thresholds are marked provisional.
- Rewritten 30-bar example with two hemistichs per section, repeated-with-
  variation motif, distinct cadences, breath rests, and a verse register arc.
- New tests: role inference, `line_map`, a craft-clean example, and craft
  separation on the four reference fixtures.

## 0.1.0

- Clean-room replacement for the legacy `02_maqam-score` architecture. The old
  workflow patched ABC directly and mixed composition with notation repair;
  this version separates the Blueprint (model) from the compiler/inspector
  (deterministic Python).

- Blueprint -> ABC compiler with bar-sum, voice-alignment, chord, range,
  tie, and syllable checks.
- `intake_lyrics.py` with a tashkeel-aware Arabic syllabifier (the sample's
  first two lines count 16 and 12) and an unvocalized fallback.
- `mine_corpus.py` over the 670-file SheetSage2 corpus, with empty-vocal
  filtering, isolated meter-slip logging, percentiles, chord loops, and Ins
  riff shapes.
- `validate_and_inspect.py` with abc2midi stdout/stderr parsing, corpus band
  flags, maqam fit, melisma, chorus lift, call-response, and phrase length.
- Lean `SKILL.md`, `references/blueprint_schema.md`,
  `references/corpus.md`, `references/maqam.md`.
- 18-bar working example and 9 deterministic tests.
- End-to-end full-prompt run: 129 bars, 366/366 syllables, 0 abc2midi
  errors/warnings, maqam fit 100%, melisma 1.44, chorus lift +4, call-response
  0.92, no validator flags.
