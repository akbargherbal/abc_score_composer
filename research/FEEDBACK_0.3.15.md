# v0.3.15 feedback intersection

Sources: `llm_feedback.md` from the three models in `/content/v0315_output.zip`
(DeepSeek 4.1 flash, Claude Sonnet, Nemotron Ultra 550B), all on the same
44-line Ajam qasida with skill_version `0.3.15`. Every claim below was checked
against the v0.3.15 tree (`git archive v0.3.15`); line numbers are v0.3.15.

## What all three hit (verified, mechanical)

1. **Input contracts are not in the skill.** All three rewrote `brief.json`
   4-6 times, `ins.json` up to 5, `melody.json` 4. `SKILL.md` steps 2-5 name
   fields, not shapes. The tools check late and one error at a time:
   `paper.py:700-708` needs `where` or `why` on every style row;
   `references/paper.md:73` gives a `kept` row with neither, so the doc's own
   example fails its validator. `provenance.json` is required by
   `package_out.py:91`, but no step creates it; `SKILL.md:177` only says who
   owns it.
2. **`arrange.py options` is a narrow menu.** Six fixed knob tuples
   (`arrange.py:332-334`). In all three runs it returned exactly two options
   (`epic_arc`, `plain`), both `trade=yes`, `inst=0`, `sung=132`. A
   symphonic-metal / oud brief got no option with instrumental bars. All
   three wrote their own section map.
3. **Melisma target vs no-padding.** `style_targets.md:10` defaults melisma
   to 1.4 (min); the worked example says "never add notes to raise a melisma
   number". DeepSeek and Claude lowered their declared target to 1.1; Nemotron
   wrote 0 melisma groups.
4. **Breath/phrasing vs the ceiling.** `craft_checks.py:1019` asks for a
   full-bar vocal rest in each sung section. After the `shorter_line` trade no
   bar is free; all three left `phrasing` below.
5. **No ear, no reference.** Step 6 review reads only its own reports. No
   audio, no compare step. That is why the three scores diverge so widely:
   melisma groups 43 / 42 / 0, ties 0 / 30 / 0, vocal rest bars 17 / 2 / 28.
6. **Silent maqam default.** `sketch_melody.py:76-77` and `write_ins.py:505`
   fall back to `kurd` when the brief has no maqam, with no warning. Claude
   and Nemotron saw it; Claude's sketch printed Kurd for an Ajam song.

## Real tool bugs (fix without touching taste)

- `save_lyrics.py` `split_paste()` keeps everything before `---` as style, so
  a `Lyrics:` heading line lands in `style.txt`; `_source_style_phrases()`
  then demands a ledger row for `"Lyrics:"`.
- `references/paper.md:73` kept-row example lacks `why`/`where` (see above).
- `author_fill.py` `_degree_token_dur()` (line 498): when a melisma has more
  pitches than `duration*4`, later pitches get `:0`; the error surfaces only
  in `compile_abc.py:245` as `bad_duration`, with no line id. One model
  burned round trips on it.
- `song_budget.py:245` prints "do not cut bars to fit the ceiling" while
  `SKILL.md` step 3 sanctions the `shorter_line` trade.

## Not confirmed (model misreads)

- Nemotron says the options table lists `lines` as `[1,2,3,4]`. The actual
  `arrangement_options.json` in all three packages uses `[first, last]`
  (`[1,2]`, `[3,44]`).
- Claude says audit counted 137 bars vs compile 136. The delivered
  `09_song.abc` audits 136 bars / 297 s, so this was probably a stale
  intermediate after an interlude cut, not a current bug.

## Conflicts with the charter (do not "fix" these as gates)

- The models ask for validators that reject bad melody/second voice. Counting
  and bar sums are safe; "maqam conformance", "returned-line variation" or
  reference bands as rejection rules are taste gates (`ai_tools_principles`).
- A full worked melody example helps, but only as a half-line schema example;
  a complete 44-line template would become the template the charter forbids.
- Making the reference mandatory, or its numbers a target, is the forbidden
  move. Using it as a direction is a separate design question.

## Blind spot shared by all three

None wrote what the reference does differently. The reference (SheetSage2,
Ajam, 2/4, 72 BPM) has a fast surface with short notes (mean 1.5/16),
37 ties, 42 vocal rest bars of 159, and an instrument voice that carries its
own melody in the intro and answers gaps. The candidates: 4/4 at 108-110,
mean note 3.4-4.7/16, 0-30 ties, 2-28 rest bars, instrument running arpeggios
(DS 387 notes, Claude 257, Nemotron 450). Audit reference bands matched:
DS 7/8, Claude 3/8, Nemotron 2/8 — DS scores highest on the bands yet does
not sound like the reference. The bands do not carry the reference's way.

## One line

All three agree on the friction: contracts, the narrow options menu, and
one-error-at-a-time tools. None of them can aim at the reference because the
skill never shows it and the loop has no ear. Fix the mechanical bugs; the
reference's way of writing is a separate decision this release did not take.
