# Hard gates

A gate is closed. Fix the source, then run the tool again. No report, band or
score can accept a gate away.

## Notation and compile

| Gate | What it checks | Fix |
|---|---|---|
| `bar_sum` | the notes and rests in a bar add up to its metre | rewrite that bar |
| `syl_mismatch` / `no_syl` | every syllable reference resolves, and every bar with words has one | fix the `syl` reference or the line split |
| `grid` | durations fit the `L:1/16` grid (or the declared finer grid) | use a legal duration |
| `range` | the vocal line stays inside a declared `meta.vocal_range` | move the line or remove the declaration |
| `bad_chord` | a `ch` value, when present, is a legal chord | write a legal chord or remove `ch` |
| `bad_motif` / `bad_repeat` / `bad_group` / `bad_tie` | a motif, repeat, group or tie resolves | fix the name or the syntax |
| `bad_meter` / `bad_section` / `bad_fill` / `bad_meta` / `bad_syl` / `bad_duration` | the field has the shape the compiler expects | fix the field |
| `empty_section` / `empty_song` | the score has music | write the missing bars |
| `voice` / `bar_count` | both voices cover the same bars | align the voices |
| `native_format` | the file uses the compiler's two-voice layout | recompile; never hand-edit `song.abc` |
| `abc2midi` | when the binary is present, abc2midi reports no error or warning; when absent the card says `NOTATION not checked (abc2midi missing)` | fix the notation |
| `DURATION unrepresentable` | a duration cannot be written on the grid | change the duration |
| `duration_over` | the finished file is longer than the brief's `duration.ceiling_seconds` | trim non-vocal bars, return to the brief for a fitting tempo or wider range, or record `duration.allow_long`; never cut a line below its scan floor |

`ch` is optional and never required. A chord-free score is clean.

## Words

`check_lyrics.py` compares `lyrics.txt` with `lyrics_working.txt`. Tags,
punctuation, line breaks and whitespace are free. The word sequence is not.
A moved, added, dropped or changed word exits 1 with one line. A tashkeel-only
difference names the word but exits 0; restore the marks when you can.

## Paper

`paper.py check` exits 1 on the first break:

- a `serves` value that is not `-`, a brief id or a relation id;
- a record or read-back bar outside `1..bars`;
- an anchor outside every section span;
- a form plan whose order or bar counts differ from the shape;
- a read-back with a missing, duplicate or unknown question, or an empty
  answer.

`null` is a valid read-back bar: it says the shape asked for something the
score did not deliver. The text must still say what happened.

## Craft

A craft result is a gate, not a taste note. `validate_and_inspect.py` prints
five ear tests on every run that has a `song.report.json`:

| Test | What must be true |
|---|---|
| `phrasing` | every sung verse or chorus of 8+ bars stops for a full bar |
| `tessitura` | the chorus lifts by 3 st, or the last section moves 2 st from the first |
| `variation` | 0.28 distinct bar patterns, 3 cadence types, and a returning cell with a changed tail or pitch |
| `counterpoint` | every non-final section of 8+ sung bars with an instrument line has a 3-pitch phrase |
| `climax` | one unique peak, 2 st above the next bar or prepared by a thinning bar |

The numbers live in `assets/craft_thresholds.json`; the definitions are in
`references/metrics.md`. A declared style target in `meta.targets` is hard for
the same reason: the interpreter wrote the number, so the score proves it.

- Under `--strict`, any `FAIL` row closes the gate.
- A waiver in `brief.json` lifts one rule and prints the reason. There are two
  kinds. `{"kind": "test", "name": <one of the five>, "why": ...}` lifts an ear
  test. `{"kind": "target", "name": <a key in `targets`>, "why": ...}` lifts a
  declared target. A waived target is still measured and printed:
  `WAIVED <key>: <value> vs <target> — <reason>`.
- Waive a target only when the music cannot reach it without decoration or
  padding. A target waiver must name a declared target, and it cannot sit
  beside a `kept` ledger row for the same target; change that row to `adapted`
  with a reason first.
- An edited target or waiver is a hard gate: `meta.targets` must equal
  `meta.intake_targets`, and the waivers must equal `meta.intake_waivers`.
- A bare ABC with no `song.report.json` prints `CRAFT not checked (no report)`
  and does not gate. The tests need a section map and the compiler's line map;
  guessing them would invent a result.

Bands, p50s and the corpus target comparison remain reviewer view. They are
not gates.

## Packaging

`package_out.py` runs the words gate, the paper check and the craft gate
before writing a zip. A missing fixed-name file, a broken word, a broken
citation, or an unwaived `FAIL` in `craft.json` writes no zip and prints one
line. `--require-craft` makes a missing `craft.json` a failure; the composer
passes it. `--allow-craft "reason"` records why a failing row is delivered.
`empty_provenance` is the last check: slot 14 must be a list (`[]` when
nothing was reused, or the entries from `corpus_use.py`), never `{}`.
