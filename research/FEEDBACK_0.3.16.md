# v0.3.16 feedback intersection

Sources: the three `llm_feedback.md` files inside the packages saved in
`research/v0316_output/` (DeepSeek 4.1 flash, Claude Sonnet, Nemotron Ultra
550B), all on the same
44-line Ajam qasida with `skill_version` 0.3.16. Every claim below was checked
against the v0.3.16 tree (`origin/release/0.3.16`, commit `f9c088c`); line
numbers are v0.3.16. Package-side facts are in `research/FACTS_0.3.16.md`.

## What all three hit (3/3)

1. **`melody.json` is the hardest step; all three wrote a generator script.**
   Claude: step 4 hardest, wrote `16_work/make_melody.py`; DeepSeek: "by far
   the hardest", wrote `16_work/build_melody.py`; Nemotron: steps 4–5 hardest,
   wrote `/tmp/opencode/build_melody.py`. Verified: `sketch_melody.py` prints
   a card only (`SKILL.md:91-94`); `author_fill.py` checks counts only on
   write (`references/arrangement.md:151-156`). Claude and DeepSeek packaged
   their generator; Nemotron's stayed in `/tmp`.
2. **Prosody weights are computed but not linked to notes or rhythm; the scan
   leaves almost every line free.**
   Each scan has 429 syllables, 1 line scanned as `al-Kāmil`, 43 `free`
   (`05_lyrics_scan.json` `prosody.scanned=1`, `free=43`). The per-line weights
   string (for example `HHLHHHHLH`) is printed, but no tool or example maps
   heavy/light syllables to durations or pitches. Claude did not audit the
   mapping; DeepSeek placed pitches by list index and checked only afterwards;
   Nemotron asks for a tool that suggests durations/pitches from the weights.
3. **Contracts are buried in `references/` or absent at the step where they
   are needed — and the docs contain more than some claims suggest.**
   `SKILL.md:48-54`, `94-101`, `115-121` name fields, not shapes; the
   references list is only at the bottom (`SKILL.md:205-209`). Claude found the
   brief schema only in `references/paper.md`; Nemotron invented `lines`
   (`B1/B2/B3`) and arbitrary targets. DeepSeek says `craft_decisions.json`
   has no shape, key names or example. Verified: most of it does exist off the
   step — `references/inputs.md:161-177` gives the `craft_decisions.json`
   example and says no tool gates it; `references/arrangement.md:184-202`
   explains `density`, `on`, `rest_bars` and `vocal_gaps`;
   `references/metrics.md:185` gives the beats-per-syllable formula. The
   packages show the cost of not pointing to it at the step: three different
   `craft_decisions.json` shapes (Claude 8 answers + 1 deviation; DeepSeek
   8 + 0; Nemotron 6 + 5, and the file is invalid JSON — trailing comma at
   line 49).
4. **Craft cards were answered after the music; nothing enforces or checks the
   timing.**
   Claude: "written after the melody and ins were done, not before... they are
   rationalizations, not decisions." DeepSeek: "wrote all eight... answers
   after compiling." Nemotron: cards "just ask me to answer questions about
   them after the fact." Verified: `SKILL.md:69-70`, `115-116` says to answer
   in the file; `references/gates.md:44-46` and
   `references/vocal_craft.md:208-210` say no tool gates a missing answer or
   deviation; `scripts/craft_cards.py:2-3,56-58` only prints cards.
5. **The required style ledger forces claims a two-voice score cannot back.**
   `scripts/package_out.py:329-333` calls `paper.py check-brief` with
   `--require-style`; `scripts/paper.py:635-640,891-915` refuses any
   `style.txt` phrase without a row. Claude marked rhythm guitar and electric
   oud `scheduled` though the stave has only generic notes, and used `adapted`
   where `kept` would not validate. DeepSeek rewrote two rows that claimed
   `b2`/half-flat ornaments in a strictly 12-tone Ajam score. Nemotron calls
   its ledger rows "filler... just to pass a mechanical gate" and marks
   `symphonic metal`, `rhythm guitar`, `electric oud`, `massive choir` and
   `melismatic` as `kept` — with one monophonic instrument track and 429 vocal
   notes for 429 syllables (no melisma).
6. **No ear, no reference; hidden report numbers still steer; the judge is
   post-hoc and self-written.**
   All three say the output was never heard and never compared to a reference;
   the `judge.md` sits in the same package, written by the same agent after
   composing (Claude names it a self-review). `references/gates.md:47-50` and
   `SKILL.md:154-157` make the judge read-only advice, while single-agent mode
   asks the composer to write it. Hidden numbers still pull: DeepSeek removed
   `2+` from lines to satisfy the `climax` row and calls that
   "reverse-engineering, not craft"; the `variation` and `phrasing` rows still
   print `pass`/`below` from fixed thresholds (`references/metrics.md:206-212`).
   `references/metrics.md:159-161` calls the reference bands "not goals" and
   `references/style_targets.md:17-22` makes the four behavior keys
   observation-only, but the craft thresholds remain visible targets.
7. **No Ajam vocal-melody example or phrase-bank use; all three
   `provenance.json` files are `[]`.**
   Claude: no Arabic bayt example in the skill; the asset example is Kurd-based
   on D. DeepSeek: "no model of typical Ajam phrase shapes" beyond the allowed
   pitch classes. Nemotron: the phrase bank is wired only for `ins`; all 429
   vocal degrees were invented. `assets/phrase_bank.json` has 48 phrases,
   mostly `nahawand-like` (15), `kurd-like` (8), `hijaz-like` (8),
   `rast-like` (8); only 2 are `major-like`. Every package has
   `provenance.json` = `[]`; `SKILL.md:150-151` makes import optional.
8. **Setup choices (meter, tempo, form, key/register, trade) lack decision
   support, and the step commands can conflict with the owner's numbers.**
   Claude picked 4/4 without comparing 2/4 and hit the trade-cost check;
   DeepSeek had no key/register guidance and changed Bb→F mid-run, forcing a
   re-apply; Nemotron guessed `poem_interludes`, targets and 96 BPM. Verified:
   `SKILL.md:42-44` uses 72 BPM, 2/4, 60–150; `SKILL.md:65-66` uses 90–115;
   the owner's style said 90–110. Claude and DeepSeek both name the conflict.
   `arrange.py options` now offers more than v0.3.15 (Claude got 1 option:
   4/4 `poem`, 132 bars, 0 instrumental; DeepSeek and Nemotron got 4 including
   `poem_interludes` at 2/4), but still picks no default and gives no meter
   comparison table. `arrange.py:633,660-663` checks the aggregate
   `beats_per_syllable` (sung bars × beats per bar ÷ total syllables), not the
   per-line mean; the formula in `references/metrics.md:185` does not spell
   out that weighting.

## What two of three hit (2/3), verified

1. **Melisma duration split is undocumented at the step.** Claude learned it
   by grepping `author_fill.py`; DeepSeek inferred it from output and asks for
   it in the docs. `scripts/author_fill.py:498-545` splits `dur*4` quarter-beat
   units evenly, with remainder units given to earlier pitches; more pitches
   than units is an error. `SKILL.md:94-101` says only "nested list = melisma".
2. **Duplicate "before" in card labels.** Claude and DeepSeek report
   `(before before melody.json and ins.json)`. Verified:
   `scripts/craft_cards.py:27` prints `(before {when})` while every `when` in
   `assets/craft_cards.json` already starts with "before ..." — all 8 labels
   duplicate the word.
3. **`--engine <skill>` vs `--engine .`.** Claude and DeepSeek report the
   ambiguity. Verified: `SKILL.md:80` says `--engine <skill>`;
   `references/arrangement.md:25` says `--engine .`.

## Verified package/tool friction (not consensus)

- **Bar counts differ by one.** Validator trims the final double-rest native
  stop bar (`scripts/validate_and_inspect.py:551-563`): Claude 134 vs audit
  135, DeepSeek 209 vs 210, Nemotron 204 vs 205. DeepSeek reported
  compile/validator disagreement; `SKILL.md` does not mention the trim.
- **`craft_decisions.json` is never parsed by any tool.** Nemotron's file has
  an illegal trailing comma (line 49) and its judge page still lists the
  answers and five deviations; nothing in `package_out.py` reads the file.
- **The main score carries no words.** `09_song.abc` has 0 `w:` lines in all
  three packages; the words are only in `11_song.validation.abc`
  (38 / 53 / 51 `w:` lines for Claude / DeepSeek / Nemotron).
- **Nemotron counted six cards, not eight.** Its feedback and judge say "all
  six craft cards"; `assets/craft_cards.json` has eight and the missing two
  are `meter_tempo_choice` and `small_chorus_lift`.
- **Reference-band mismatch stays.** `references/metrics.md:163-180` still
  lists corpus bands, and `validate_and_inspect.py` on the reference `y` itself
  still prints four `band_flags` (`vocal_span`, `onsets_per_beat`,
  `vocal_active_ratio` above band; `chord_changes_per_bar` below).
  `style_targets.md:17-22` relaxes only the four behavior keys, not the craft
  thresholds.

## Claims checked with a caveat

- DeepSeek says `ins.json` semantics (density, `on`, `rest_bars`, `vocal_gaps`)
  are "only discoverable by reading `write_ins.py`"; they are written in
  `references/arrangement.md:184-202`. The gap is that `SKILL.md:115-121` does
  not point there at the step.
- Claude says `arrange.py options` lacks a 2/4 vs 4/4 comparison: for this
  brief it returned a single option (`poem`, 4/4, 0 instrumental bars), while
  DeepSeek and Nemotron got four options (2/4, `poem` and `poem_interludes`).
  The menu still shows no side-by-side meter choice.
- Nemotron's judge says "abc2midi notation check passed"; the packaged
  `12_report.json` has no `abc2midi` pass record, and our re-run with
  `--abc2midi none` reports none. Do not treat notation or audio as checked.

## Conflicts with the charter (do not "fix" as gates)

- Requests for validators that reject a melody, prosody mismatch or style
  claim are taste gates. Mechanical pre-checks (cell counts, bar sums, rest
  fit before `author_fill.py`, as all three ask) are safe.
- Prosody alignment and melody "goodness" belong in a post-score mirror or an
  ear, not a pass/fail gate or a number the composer chases.
- Craft cards should stay expected standards with a written reason. A numbered
  step and template before writing is process, not a gate.
- A short Ajam vocal example or seed-phrase helper is useful; a full 44-line
  template or a numeric reference target would become the template the charter
  forbids.
- Make `style_terms` honest by giving the row its real status and by not
  forcing padding rows; turning the whole style ledger advisory reopens a
  settled design choice and should be said so explicitly.

## One line

All three agree on the friction: `melody.json` needs a count pre-check,
prosody weights and schemas should sit at the step, the style ledger creates
padding, and the loop has no ear or reference. The mechanical fixes are clear;
the melody, breath and second-voice quality still need short examples and an
ear, not new gates.
