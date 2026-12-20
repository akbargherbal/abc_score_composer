# v0.3.16 facts report

**Started:** 2026-12-20. **Baseline:** skill `0.3.16`
(`origin/release/0.3.16`, commit `f9c088c`).
**Status:** measurement and record for the three-model rerun. It proposes no
gate, target or release change. The research branch rules and
`docs/ai_tools_principles.md` still apply.

This file is the durable measurement record for the first v0.3.16 run on the
same 44-line Ajam qasida used in v0.3.15. Companion files:
`research/FEEDBACK_0.3.16.md` (feedback intersection),
`research/v0316_output/` (the three packages and compare reports against the
same reference), and `research/FACTS_0.3.15.md` (prior defects and owner
decisions). Linked from `research/CONTEXT.md` §10 and §14.

## 0. What was measured

Inputs:

- v0.3.16 tree extracted from `origin/release/0.3.16` into
  `/tmp/opencode/v0316_src`.
- Three packages copied from `/content/v0316_output.zip` into
  `research/v0316_output/`: `claude_v0316.zip` (Claude Sonnet),
  `ds_l_v0316.zip` (DeepSeek 4.1 flash), `nsuper_v0316.zip` (Nemotron Ultra
  550B). Hashes and file map are in `research/v0316_output/README.md`.
- Reference `y` unchanged at
  `research/v0315_output/REFERENCE/ajam_f9cb7bf5.abc` (sha256
  `70e3475c...`), the SheetSage2 transcription of a Suno track from the same
  prompt, style and lyrics. Direction, not template.
- All three runs: 44 lines, 429 syllables, 5:00 ceiling, Ajam, `skill_version`
  0.3.16, `ok: true`, 429/429 syllables matched, 100% Ajam, tonal close on F.
- Identity: DeepSeek and Nemotron `16_work/input.txt` byte-identical to the
  reference `.txt`; Claude `input.txt` equals its `00_lyrics.txt` (hash
  `a8eab53e...`, same as v0.3.15 Claude package) and its 153 Arabic word
  tokens match the reference after removing tashkeel.
- Analyzer: v0.3.16 `validate_and_inspect.py --abc2midi none --json --pretty`
  ("validator") on all four ABCs; `audit_score.py --max-seconds 300 --maqam
  ajam --json` ("audit") on all four. Do not mix their bar/rest definitions.

### Score facts side by side (validator unless marked audit)

| Measure | Reference y | DeepSeek | Claude | Nemotron |
|---|---:|---:|---:|---:|
| meter / tempo | 2/4 · 72 | 2/4 · 100 | 4/4 · 110 | 2/4 · 96 |
| bars (validator; audit) | 174 (175) | 209 (210) | 134 (135) | 204 (205) |
| duration (audit) | 292 s | 252 s | 295 s | 256 s |
| key (spelling) | Dm* | F | F | F |
| vocal / instrument notes | 579 / 187 | 520 / 428 | 575 / 544 | 429 / 200 |
| repeat / step / leap share | .381 / .498 / .121 | .100 / .792 / .108 | .110 / .688 / .202 | .164 / .741 / .096 |
| notes per beat (`onsets_per_beat`) | 1.664 | 1.244 | 1.073 | 1.051 |
| distinct bar rhythms | 76 | 10 | 41 | 7 |
| full-bar vocal rests | 39 | 21 (all structural) | 0 | 28 (all interludes) |
| full-bar answered | 32/39 (.821) | 21/21 (1.0) | 0/0 (null) | 28/28 (1.0) |
| inner rest beats / in-bar gaps | 52.0 / 68 | 12.0 / 12 | 30.0 / 24 | 42.0 / 42 |
| in-bar gap answered | 12/68 (.176) | 12/12 (1.0) | 22/24 (.917) | 41/42 (.976) |
| rest share in sung bars | .193 | .032 | .056 | .119 |
| longest vocal run | 13 b · 10.83 s (50–56) | 71 b · 42.6 s (168–203) | 107 b · 58.36 s (8–34) | 15 b · 9.38 s (45–52) |
| range | 22 st D4–C6 | 19 st C4–G5 | 31 st F3–C6 | 23 st F3–E5 |
| leaps ≥ 8 st / largest | 3 / 12 | 0 / 7 | 6 / 12 | 13 / 17 |
| instrument active share (bars) | .253 (44) | .493 (103) | .776 (104) | .348 (71) |
| instrument under vocal | .089 | .436 | .776 | .244 |
| instrument notes / pitch classes / range (audit) | 187 / 8 / 62–89 | 428 / 7 / 60–79 | 544 / 7 / 53–81 | 200 / 4 / 65–74 |
| chorus lift; verse→chorus median; density | +2; 74→76; 1.83→1.86 | +6; 70→76; 1.42→1.27 | +7; 69→76; 1.09→1.10 | +1; 69→70; 1.22→1.22 |
| distinct interlude blocks | 1 | 2 | 0 | 1 (7 interludes) |
| craft rows pass / below | not checked | 3 / 2 | 4 / 1 | 1 / 4 |
| in maqam (audit) / ends tonic | 68% / false | 100% / true | 100% / true | 100% / true |

`*` Reference key `Dm` and 68% Ajam fit are likely SheetSage2 artifacts. Audit
also reports: reference `chorus_lift` 3.0, 1 interlude; DeepSeek 3.6, 3
interludes; Claude 5.5, 0 interlude; Nemotron 1.7, 7 interludes. Audit bar
counts are one higher than validator because the validator trims the final
native double-rest stop bar (`scripts/validate_and_inspect.py:551-563`).
Package report actual durations: Claude 292.4 s, DeepSeek 250.8 s, Nemotron
255.0 s (the audit row includes the trimmed stop bar).

Craft rows (package `12_report.json`):
- Claude: `phrasing` below (no full-bar rest in chorus, verse_2, verse_3,
  chorus_2, verse_4); `tessitura` pass +6; `variation` pass .306 (5 cadence
  types); `counterpoint` pass 5/5; `climax` pass bar 97 C6 (+3 st); register
  flat flag (verse medians span 4 st).
- DeepSeek: `phrasing` below (verse_1, chorus_1, verse_2, verse_3, chorus_2,
  verse_4); `tessitura` pass +5;
  `variation` below .053 (6 cadence types, 2597 returning cells); `counterpoint`
  pass 7/7; `climax` pass bar 199 G5 (+2 st); register flat flag (span 8 st).
- Nemotron: `phrasing` below; `tessitura` pass +2 (first to last −14 st);
  `variation` below .04 (7 cadence types, 3618 returning cells); `counterpoint`
  below 5/7 (no 3-pitch phrase in verse_3, verse_4); `climax` below bar 134
  E5 (+2 st over next bar, not unique).

### Forms

- Claude: intro 1–6, verse_1 7–12, chorus 13–25, verse_2 26–54 (29),
  verse_3 55–84 (30), chorus_2 85–97, verse_4 98–126 (29), outro 127–134.
  All 134 bars have vocal; no instrumental-only section.
- DeepSeek: intro 1–12 (voice enters bar 5), verse_1 13–20, interlude_1
  21–24, chorus_1 25–43 (19), interlude_2 44–51 (8), verse_2 52–91 (40),
  verse_3 92–131 (40), chorus_2 132–151 (20), interlude_3 152–155, verse_4
  156–199 (44), outro 200–209. Three interludes, two distinct blocks.
- Nemotron: intro 1–8, seven 4-bar interludes (9–12, 21–24, 41–44, 85–88,
  129–132, 149–152, 193–196), verse_1 13–20, chorus 25–40 (16), verse_2 45–84
  (40), verse_3 89–128 (40), chorus_2 133–148 (16), verse_4 153–192 (40),
  outro 197–204. All seven interludes use the same cell and one distinct
  block.

## 1. Package facts (mechanical and observations)

- **All three pass the mechanics.** `ok: true`, no errors or warnings,
  `skill_version` 0.3.16, 429/429 syllables, 100% Ajam, end on tonic F. The
  remaining gaps are musical shape, not validity.
- **All three `provenance.json` are `[]`.** No model reused a phrase from
  `corpus_use.py`; the files are `14_provenance.json` inside `out.zip` (and a
  copy beside it in the DeepSeek and Nemotron packages).
- **The main score has no words.** `09_song.abc` has 0 `w:` lines in all
  three; `11_song.validation.abc` carries the words (38 / 53 / 51 `w:` lines).
- **Craft decision records diverge.** Claude: 8 answers + 1 deviation on
  breath_and_answer (its judge says "seven answered, one departure"; the file
  has eight answers). DeepSeek: 8 answers + 0 deviations;
  skipped optional `revision.md`. Nemotron: 6 answers + 5 deviations; its
  file is invalid JSON (trailing comma line 49) yet packaged because no tool
  parses the file; its feedback and judge say "all six craft cards" while
  `assets/craft_cards.json` has eight (missing `meter_tempo_choice` and
  `small_chorus_lift`); it has `revision.md`.
- **Both Claude and DeepSeek packaged a melody generator** (`make_melody.py`,
  `build_melody.py`); Nemotron's stayed in `/tmp`.
- **Judge pages are in-package, review-alone, self-written.** No reference and
  no audio on any of the three; Claude's feedback names the self-review.
  Nemotron's judge says "abc2midi notation check passed", but the packaged
  report has no `abc2midi` record; our re-run with `--abc2midi none` reports
  none. Do not treat notation/audio as checked.
- **Post-hoc cards.** All three feedback files say the cards were answered
  after the melody/second voice were written; none is enforced before writing.

## 2. What changed from v0.3.15 (facts, not judgments)

- **Meter and tempo moved toward the reference for two models.** v0.3.15 all
  three used 4/4 at 108–110; v0.3.16 DeepSeek 2/4 at 100 and Nemotron 2/4 at
  96, Claude still 4/4 at 110. Reference is 2/4 at 72.
- **Interludes multiplied.** v0.3.15 DeepSeek already had two 6-bar
  interludes, while Claude and Nemotron had none. v0.3.16 DeepSeek has 3
  interludes (2 distinct blocks; 21–24, 44–51, 152–155), Nemotron 7 identical
  4-bar interludes, Claude none (`arrange.py options` offered Claude only one
  4/4 `poem` option with 0 instrumental bars).
- **Breath counts changed but full-bar breaths inside sung sections are still
  zero.** DeepSeek 21 full-bar rests (intro/interludes/tail only), Nemotron 28
  (the seven interludes only), Claude 0. `phrasing` is below in all three, as
  in v0.3.15; longest vocal run improved for Nemotron (37.5 s → 9.38 s),
  halved for Claude (111.8 s → 58.4 s), worsened for DeepSeek (21.0 s →
  42.6 s).
- **Rhythm variety:** Claude improved to 41 distinct bar rhythms (from 16);
  DeepSeek fell to 10 (from 36); Nemotron 7 (from 4). Reference 76.
- **Motion:** repeated-pitch share rose slightly (.06/.10/.01 → .10/.11/.164)
  but remains far from the reference .381; stepwise remains dominant
  (.792/.688/.741 vs reference .498).
- **Second voice:** under-vocal was .43/.46/.95 in v0.3.15; now .436/.776/.244.
  Nemotron moved closest on overlap and activity; Claude moved toward a
  continuous bed (544 instrument notes, active 104/134 bars). Reference .089
  under vocal, 44 active bars.
- **Chorus lift:** v0.3.15 14/7/8 st; now DeepSeek 6, Claude 7, Nemotron 1;
  reference 2. Claude and DeepSeek keep density roughly level or falling.
- **Judge and cards exist now**, as designed; both remain advisory and
  post-hoc, and no reference or ear is in the loop. Every `provenance.json`
  is still `[]`.

## 3. Causes for the remaining gaps (v0.3.16 source)

- **Breath inside sung sections.** Cards ask for a full-bar breath
  (`scripts/craft_checks.py:1005-1022`), but `author_fill.py` inserts none
  (`SKILL.md:112-113`) and no tool checks that the card was answered before
  writing (`references/gates.md:44-46`). Claude had a real clock squeeze (44
  lines in 134 sung bars; 292 s) and recorded a deviation; DeepSeek and
  Nemotron had room (252 s and 256 s against 300 s) and still wrote no
  full-bar rest inside a sung section. Nemotron used its repeated interludes
  as breath instead. The card witness was not carried into a full-bar rest;
  no ear/reference feedback.
- **Motion, memory and rhythm.** No Ajam vocal melody example; the shipped
  phrase bank has only 2 `major-like` phrases of 48 and `corpus_use.py` is
  written for the instrument voice; prosody weights exist in
  `05_lyrics_scan.json` but nothing maps them to durations or pitches, and
  43/44 lines scan `free`. The visible `variation` threshold (0.28) and
  `climax` row (`references/metrics.md:206-212`) pulled DeepSeek into
  composing to the report; cards answered after the fact did not change the
  cells.
- **Second voice.** `ins/2` allows a cell on `all` or `line_heads` in every
  section (`references/arrangement.md:184-202`); the counterpoint check asks
  only for one 3-pitch phrase in each eligible section
  (`references/metrics.md:211`); `ins_under_vocal` is report-only with no
  band (`references/metrics.md:169`). Claude's `ins.json` uses `riff`/`turn`/
  `pedal` on `all` in verses 1–4 and `arp` on `all` in intro/outro;
  DeepSeek's `chug`/`chop` play under verse line heads and line ends;
  Nemotron's 3-cell instrument is sparse but narrow (4 pitch classes) and
  reuses one 4-bar motif seven times.
- **Form and contrast.** `arrange.py options` picks no default; Claude got one
  option and chose 4/4 without comparing 2/4 (`SKILL.md:55-56` says both are
  valid). DeepSeek and Nemotron chose `poem_interludes`: DeepSeek's three
  interludes carry 2 distinct blocks, while Nemotron's seven breaks reuse one
  4-bar block (`distinct_interlude_blocks` 1; `chorus.L4` vs `chorus_2.L4`
  similarity 1.0 in the report). No reference or ear to hear the loop.
- **Style ledger and contracts.** `package_out.py:329-333` enforces
  `--require-style`; `paper.py:635-640,891-915` demands a row per
  `style.txt` phrase, so all three wrote rows their two-voice scores cannot
  substantiate (see `research/FEEDBACK_0.3.16.md` 3/3 item 5). Schemas live in
  `references/inputs.md` and `references/arrangement.md` but `SKILL.md` steps
  2, 4 and 5 point to shapes incompletely.
- **No ear, no reference.** The loop still ends at validity plus advisory
  reports; `judge.md` is written by the same single agent after composing,
  with no reference and no audio. `SKILL.md:154-157` and
  `references/gates.md:47-50` define it as read-only advice.

## 4. Not a gap / probable artifacts

- Reference y's 68% Ajam fit, key spelling `Dm`, off-tonic ending, and
  SheetSage2 block lengths are likely transcription noise. Candidate 100%
  Ajam, tonic close, 2/4 choices and under-ceiling durations are strengths.
- Nemotron's 28 full-bar rests, DeepSeek's 3 interludes and Claude's varied
  bar rhythms (41 distinct) are real improvements in their own right; the gap
  is how they are used (identical 4-bar loops, structural only, rhythm varied
  but breathless).
- The reference has only one distinct interlude block too; its single
  8-bar interlude sits in a different place from the same block repeated
  seven times.

## Update log

- 2026-12-20 — file created after the v0.3.16 three-model run. Sources:
  `research/v0316_output/` packages, the unchanged v0.3.15 reference,
  v0.3.16 tree (`origin/release/0.3.16`, `f9c088c`). Validator and audit
  measurements recorded; package facts and causes added.
