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
| `abc2midi` | abc2midi reports no error or warning | fix the notation |
| `DURATION unrepresentable` | a duration cannot be written on the grid | change the duration |
| `duration_over` | the finished file is longer than the brief's `duration.ceiling_seconds` | cut about the named bars, add words to the lyric, or record `duration.allow_long` |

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

## Declared targets

There are no default targets. If the owner declares a target in
`meta.targets`, `compile_abc.py --strict` and
`validate_and_inspect.py --strict` can fail it. That is an owner decision, not
a composer default. Bands, p50s and the target comparison are reviewer view,
never gates.

## Packaging

`package_out.py` runs the words gate and the paper check before writing a zip.
A missing fixed-name file, a broken word, or a broken citation writes no zip
and prints one line. `empty_provenance` is the fourth: slot 14 must be a list
(`[]` when nothing was reused, or the entries from `corpus_use.py`), never `{}`.
