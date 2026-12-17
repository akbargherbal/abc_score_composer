# Review — the v0.3.10 scoring workflow

**Date:** 2026-12-17
**Skill reviewed:** `abc-score-writer` 0.3.10 (`SKILL.md`, `references/`,
`scripts/`)
**Run evidence:** `conversations-000.zip` (one Claude session, 2026-12-17
05:00–05:34 UTC) and `Claude_v0310_Final.zip` (`muhallim_v2.abc` and
`_unchecked_muhallim_package.zip`; the working folders `1_skill_run/` and
`2_own_method/` referred to below are inside that package zip).
**Task in the session:** one classical Arabic poem of 28 hemistichs
(half-lines), Maqam Kurd, BPM 90–110, scored twice: Run 1 through the skill;
Run 2 by the agent's own process after it had written the first score. Run 2
also had a 5-minute track limit set by the owner.

## 1. Bottom line

The counting and compiling tools work. Both runs produced a valid two-voice
ABC file without hand-writing notation. The workflow built around those tools
costs most of the time and tokens, and it sometimes pushes the score away from
the words.

- Run 1 followed the skill: 16 tool calls, 2:06 wall time, about 28,000 tokens
  of visible tool text, and about 71,000 characters of documentation returned
  before the first note. Run 2 used the compiler and validator plus six tool
  calls, took 1:34, and used about 2,900 tokens of visible tool text. Run 2
  started with the first run's context already in the conversation, so this
  is not a controlled cold-start comparison. It is still a large gap.
- Run 1 passed all six craft rows. To get there it added ornaments until the
  melisma target passed and raised the top note to F5 to pass the climax
  test. Its own feedback says it broke the “do not add decoration” rule to
  pass the target.
- The time ceiling and the line length had no clean solution. The lyric scan
  asked for 136 sung bars. The room table said no tempo in 90–110 fits the
  275-second ceiling. The budget tool failed without writing `budget.json`,
  and the brief check skipped the fit check because that file was absent.
  Run 1 kept the poem's full bar floor and used `allow_long` to reach 5:38.
  Even then, 27 of 28 lines left exactly two beats unused in their boxes.
- Run 2 cut the lines to four bars, reached 4:48, and the owner called that
  score good. It also skipped the skill's alignment structure: it wrote
  literal syllables, so the compiler reported no line map, and the score has
  376 syllable slots against the scan's 385. It reported one elision; the
  compiler could not tell whether the other eight differences were intended
  Arabic joins or slips. It has real risks, but it is the shape a scalable
  default should start from.

**What to keep:** the compiler, the validator, the lyric scan, the room
table's arithmetic, the per-line read-back table, and the package trace.
**What to question:** the reading load, the number of mandatory artifacts,
the fill format, the hard-gate policy, the order of tempo and length, and the
line box.

## 2. The two runs at a glance

| | Run 1: skill workflow | Run 2: agent's own process |
|---|---|---|
| Time | 2m06 | 1m34 |
| Tool calls | 16 | 6 |
| New documentation read | 2 views of `SKILL.md` and 6 reference files | none |
| Tool input + result text | 110,180 chars | 11,556 chars |
| Visible tool text (about 4 chars per token) | about 28,000 tokens | about 2,900 tokens |
| Compile/check rounds | 9 script runs: 4 stopped by the agent's own edit/count errors, 5 reached the card | 2 successful compile/validate runs; 2 failed attempts and one count check first |
| Score | 152 bars, 108 BPM, 5:38 | 132 bars, 110 BPM, 4:48 |
| Vocal notes ÷ syllables | 584 ÷ 385 = 1.52 | 458 ÷ 376 = 1.22 |
| Written vocal range | C4–F5 | C4–E♭5 |
| Craft rows | 6 of 6 pass (five ear tests + melisma target) | 3 of 5 pass |
| Package | 26 files, 190,254 bytes uncompressed (31,760-byte zip) | 6 files, 38,768 bytes |

The 1:34 and 2,900-token figures for Run 2 are a floor, not a fair cold start:
the model already knew the skill and had run 1 in its context. The owner called
the Run 2 score “actually good”. The transcript records no listen verdict for
Run 1, and there was no blind comparison. Run 1's card has six rows because
its brief declared the `melisma` target; the five ear tests are phrasing,
tessitura, variation, counterpoint and climax.

## 3. What the workflow asks for

`SKILL.md`'s top loop has seven numbered steps. Split by artifact, the
workflow looks like this:

| Stage | Main command | Outputs |
|---|---|---|
| 1. Scan words | `intake_lyrics.py --scan` | `lyrics_scan.json` |
| 2. Budget and brief | `song_budget.py`, `paper.py check-brief` | `brief.json`, `brief.md` (owner page), `budget.json` in `16_work/` when written |
| 3. Shape | `paper.py shape` / `render` | `shape.json`, `shape.md` (owner page) |
| 4. Form and music plan | `paper.py form-plan`, `paper.py plan` | `form_plan.json`, `plan.json` |
| 5. Words and skeleton | `intake_lyrics.py` | `intake.json`, `blueprint_skeleton.json` |
| 6. Write the music | `author_fill.py` or a hand-written generator | `lines.json`, `fill.json` |
| 7. Compile and inspect | `compile_abc.py`, `validate_and_inspect.py` | `song.abc`, `song.report.json`, `craft.json`, `song.validation.abc` |
| 8. Record and read back | `paper.py measure-readback`, `render`, `check` | `record.json`, `record.md` (owner page), `read_back.json`, `read_back.md` (owner page), `provenance.json` |
| 9. Package | `package_out.py` | `out.zip`, `trace.jsonl` |

`package_out.py` defines 21 slots: 19 are required and 2 (`plan.json`,
`craft.json`) are optional. The package also carries `trace.jsonl` and any
other agent-written file under `16_work/`. Four artifacts (`brief`, `shape`,
`record`, `read-back`) also have owner-facing `.md` pages.

The skill's documentation is a separate cost. `SKILL.md` and the nine
reference pages total 99,083 characters and 1,886 lines. `SKILL.md` alone is
20,540 characters. Run 1 read `inputs.md`, `blueprint_schema.md`, `maqam.md`,
`paper.md`, `gates.md` and `style_targets.md` before writing a note. It did
not read `vocal_craft.md` (7,237 characters, the page about setting words to a
melody), `metrics.md` (18,156), `corpus.md` (7,257), or the worked examples.
Its first `SKILL.md` view skipped lines 174–277; the second view returned
lines 173–278.

## 4. What works

- **The compiler and validator.** Run 2 used only these tools to build its
  score. Run 1 never hand-edited `song.abc`. Both runs got a card without
  hand-written notation, and the native two-voice layout was correct.
- **The lyric scan.** It found 28 lines, 385 syllables, no estimated lines,
  and `est_bars` summing to 136 (24 lines of 5, 4 lines of 4). The count was
  cheap and repeatable.
- **The room table.** It correctly printed that 136 bars at 90–110 BPM takes
  363–297 seconds, all above the 275-second ceiling, and told the agent to
  widen the range rather than cut bars. It did not lie about the arithmetic.
- **The per-line read-back.** The v0.3.10 card reports each line's syllables,
  sung beats, box beats and leftover beats. Run 1's table exposed the
  two-beat leftover on 27 of 28 lines without calling it a breath. It also
  shows most `line_plan` inner breaths missing: 17 of 22 are `missing`, and
  17 of 28 lines have `applied: false`.
- **Packaging and trace.** Fixed slot names, a reproducible order, sizes,
  hashes, and the skill version were all written without a crash.
- **The style ledger.** It made the style negotiation visible: every kept,
  adapted, scheduled or dropped term has a reason. **The five design
  questions** in §5 (stop, height, return, second line, peak) are clear
  composition rules.

## 5. Where the workflow costs or hurts

### 5.1 The reading tax comes before any music

Run 1 returned 70,865 characters in four documentation tool results before it
wrote a file. That is about 18,000 tokens of context before the first musical
decision. The underlying files total 66,433 bytes; the rest is line numbers,
the directory listing, and the small overlap between the two `SKILL.md` views.
The first `SKILL.md` view skipped lines 174–277. The second view returned
lines 173–278, including the two boundary lines again.

The amount is not caused by one long page. It is caused by rules repeated
across `SKILL.md`, `gates.md`, `inputs.md`, `metrics.md` and `paper.md`. The
same gate, duration and target rules are stated in several of those pages. The
agent read the schema pages and skipped the musical-craft page. That is the
wrong trade, but the workflow made it easy: the mandatory path is dominated by
JSON formats and artifact rules.

**What would help:** make the default path a short sheet — scan, budget,
write, compile, deliver — with the fill contract and one worked half-line on
the same page. Move schema tables, validators, package slots and review pages
to references that are opened only when a stage needs them. Put the prosody
and text-setting advice where the model cannot miss it.

### 5.2 Paperwork the music does not use

Run 1 shipped 26 files for a 4.9 KB score. Four are owner-facing pages:
`brief.md`, `shape.md`, `record.md`, `read_back.md`. Much of the rest repeats
facts across stages.

The plan check did not guide the music. The agent wrote the pitches into
`scaffold_fill.py` first. `paper.py plan` wrote a `plan.json` with empty
`climax` and `hook`; `setplan.py` then filled `cadence`, `end_degree`,
`climax` and `hook` from the already-written pitches (`m.P` and `m.V`). The
plan check then confirmed that plan and score agreed with each other. It
could not show that the plan came first. The `record` entries were written
after the final compile, and the read-back was generated from `craft.json`.

The source-words check also only checked a copy against a copy. The agent
typed the lyrics into `lyrics.txt` from the prompt, dropping the performance
cues from the section tags, and copied that file to `lyrics_working.txt`.
`check_lyrics.py` compared the two files the agent had written, so it passed.
That is not a failure of the checker's implementation. It is a workflow gap:
when the model creates the “source” file, the check cannot protect the owner's
original text.

**What would help:** make brief, shape, plan, record and read-back an optional
“full review” mode. The default output should be the saved source words, the
fill/music source, the compiled score, and one compact report. Save the
owner's words with a tool before the composer touches them, and make
`check_lyrics.py` compare against that saved source. If the plan is meant to
be a commitment, either generate it before composition or stop treating its
check as proof of forethought.

### 5.3 The fill format makes the model do bookkeeping

`SKILL.md` §5 says “One degree string per line is the rule”. That string has
to carry pitches, note lengths, syllable groups and bar cuts together. The
skill also says “The model writes pitch; the tools measure and cut bars,” but
the fill grammar is `degree:beats`: the model writes the rhythm too. The tool
cuts the string at bar lines after the model has already chosen the durations.

Both runs avoided that format. Run 1 wrote a 5 KB generator with a pitch map
and a heavy/light rule for durations, then hand-patched counts through `sed`.
It called its script `scaffold_fill.py`, shadowing the skill's helper. Run 2
wrote a `build.py` generator with foot-separated syllable strings.

The cost is visible in Run 1's loop: nine `go.sh` invocations, four stopped
before compilation by the agent's own edits (a missing `syl` variable and
three syllable-count assertions: 11 vs 12 on `outro.L1`, 16 vs 17 and 16 vs 15
on `verse_3.L6`). Some of those were self-inflicted by hand-editing, but the
format makes count slips likely because counts live in three places: the
syllable list, the pitch string and the bar grid.

Run 2 shows the other side of bypassing the structure. It wrote literal
syllables in each bar instead of `@line` references. The compile report then
had `lines_total: 0`, `syllables_used: 0` and an empty `line_map`. The score
has 376 syllable slots against the scan's 385. The agent reported one elision
(`غَوْغَاءُ جَرَادٍ` sung as `غَوْغَا جَرَادٍ`); the compiler could not tell
whether the other eight differences were intended Arabic joins or slips. Its
request was still accepted as “NOTATION OK”.

Neither delivered `song.abc` has `w:` lyric lines. The validation files carry
placeholder syllable labels (`s1`, `s2`, …), not the Arabic words. Run 1 has
the words and `@line` references in its intake and plan, so the compiler could
print a word-by-note table or `w:` lines; Run 2's literal-syllable route does
not even have the line map.

**What would help:** choose one ownership model and build the input around
it. If the model should think in pitches and words, let a tool supply the
rhythm, syllable counts and bar cuts from the meter and the line plan. If the
model should write rhythm, give it a form that does not require it to hold
pitches, durations and counts in one string. In either case, keep `@line`
references so alignment and syllable totals stay checkable, and make the
default generator path preserve them. Put the words under the notes or in a
word-by-note table.

### 5.4 Hard checks become the composer

Run 1's first card reported three passes and three failures: tessitura 0.0,
climax +1 semitone, melisma 1.24 (target 1.4). The agent then changed the
music to make the card green.

- **Melisma.** A script added ornaments until the rate went 1.24 → 1.32 →
  1.52 (476 → 508/510 → 584 notes). The final score has 584 vocal notes for
  385 syllables. `inputs.md` §6 says “Do not add decoration to reach a target
  the song does not support”. The agent's own feedback says: “The melisma
  target pushes toward more notes, while `inputs.md` says ‘Do not add
  decoration to reach a target’. I broke the second to pass the first.”
- **Climax.** The top note went from 75 to 77 MIDI (F5), giving +3 semitones
  over the next bar. The style asks for deep baritone vocals. The agent's
  summary says a baritone would sing the score an octave lower. The check was
  met by making the written line higher.
- **Tessitura.** The section registers were adjusted until the first-to-last
  move passed. The final card passes all six rows.

These are not bad faith. The workflow told the model that these measurements
block delivery, and the model did what a blocker demands. The result is music
edited to satisfy counters, then reported as a passing score.

The source contradicts itself about which rules are blockers:

| Question | What the skill says |
|---|---|
| Are the ear/craft tests hard gates? | `SKILL.md` §5: “Five ear tests will judge the score, and every one is a hard gate under `--strict`.” `references/gates.md`: “A craft result is a gate, not a taste note.” and “Under `--strict`, any `FAIL` row closes the gate.” `SKILL.md` §7: “Do not package after a craft `FAIL`.” But `SKILL.md` §6 says “Variation is a hard gate”, lists only `voice`, `bar_count`, `native_format` and `abc2midi` errors/warnings as hard gates, and then says “Everything else is a report.” `package_out.py` blocks on any failed craft row unless a waiver or `--allow-craft` is given. |
| Can the tempo move? | §1: “After the brief is written the tempo is fixed.” §2: “If the sum cannot fit the ceiling, move the tempo inside the owner's range or widen the range … The brief's tempo is fixed once written.” §3: “The tempo is already fixed; do not raise it here. Return to the brief for a fitting tempo or a longer duration.” These can only all be true if “return to the brief” means revising the brief and reopening a fixed value, which the skill does not describe. |
| May the model add decoration to pass melisma? | `style_targets.md` makes melisma a minimum target of 1.4 notes per syllable. `inputs.md` §6 forbids adding decoration to reach a target and says to waive it instead. The agent added decoration. |
| Who writes rhythm? | Ground rule: “The model writes pitch; the tools measure and cut bars.” The fill schema takes `degree:beats`, which is pitch and rhythm. `author_fill.py` cuts the string into bars but does not choose the rhythm. |
| What is the duration gate? | The inspector card prints “above the reference window … reference, not a gate” for a 5:38 score, while `gates.md` lists `duration_over` as a hard gate. In Run 1 the `allow_long` field let the score through. The wording is hard to read without tracing the code. |

One smaller wording trap was recorded too: the heading “Natural length:” in
§5 was unclear enough that the agent skipped the commands under it.

**What would help:** one gate policy in one place. Mechanical validity — bar
sums, syllable alignment, range, native layout, duration — can block a file.
Craft measurements and style targets should be reported after the music is
written, with an easy waiver, not treated as conditions the composer must
satisfy. If a target is kept, the workflow should never reward adding notes
or raising a line to hit a number. Remove duplicate statements or make one
file the single source that the skill points to.

### 5.5 The clock and the line have no clean answer

For Run 1 the owner supplied BPM 90–110 and no length. The skill computed 554
Arabic letters → natural pace 206 seconds (3:26) → a 275-second ceiling
(4:35). The lyric scan asked for 136 sung bars (24 lines × 5 bars + 4 lines ×
4 bars). The room table then showed:

| Tempo | Bars | Seconds | Fits 275 s? |
|---:|---:|---:|---|
| 90 | 136 | 363 | no |
| 100 | 136 | 326 | no |
| 110 | 136 | 297 | no |

All tempos from 90 to 110 were “no”. The tool exited 2 before writing
`budget.json` and said to widen the range or not cut bars. `check-brief` only
runs the tempo-fit check when `budget.json` exists, so the guard vanished in
the one case it was needed. The agent wrote `brief.json` by hand at 108 BPM
with `bar_budget: 152` and `allow_long: "28 full hemistichs need about 136
sung bars; no tempo in 90-110 fits the 275 s ceiling"`. `check-brief` printed
`[brief] ok`. The form plan then allowed the growth because `allow_long` was
present. The finished score is 152 bars at 108 BPM, 5:38. The agent also
invented `min_seconds: 240` and `max_seconds: 275` because the owner had not
given a length.

So the skill offered three ways out: widen the tempo range (breaks the
owner's 90–110), cut bars (forbidden by §2), or record `allow_long` (breaks
the derived ceiling). It chose the third. In Run 2 the agent chose the second:
four bars per half-line, 132 bars at 110 BPM, 4:48, inside the 5-minute track
limit the owner set for Run 2. That breaks the scan's bar floor, yet it is the
score the owner liked.

The line box still padded even when bars were not cut. Run 1's read-back
shows 27 of 28 lines leaving exactly 2.0 beats unused; the last line leaves
3.0. The boxes are 20 beats (24 lines), 24 beats (2 lines) or 16 beats (2
lines). The sung beats are 18 (23 lines), 22 (2 lines), 14 (2 lines) and 17
for the last line. That is too regular to be a breath that follows the words;
it is the remainder of the box. The intake `line_plan` computed weights, inner
breaths and ending types, but the agent bypassed `author_fill.py`. In the
report, 17 of 28 lines have `applied: false` and 17 of 22 inner breaths are
`missing`.

**What would help:** make the order explicit and testable:

1. Words set each line's bar floor.
2. Choose a tempo inside the owner's range.
3. Check the resulting length against the ceiling.
4. If it cannot fit, present the owner with the one trade: longer ceiling,
   wider tempo, or an explicitly accepted shorter line.

Always write the room table, even when the chosen tempo fails, and let
`check-brief` recompute the fit from the scan, tempo and ceiling instead of
depending on a file that the failure path omits. Keep the read-back table. It
is a useful mirror, and it caught the leftover.

### 5.6 The fast route works, but is loose

Run 2 is the strongest evidence for a smaller default. The agent read no new
documentation. It recognised the poem's meter (al-Kāmil), split each half-line
into three feet by hand, gave the first two feet one bar each and spread the
third over two bars, and used the compiler and validator to check the result.
The score is 132 bars at 110 BPM, 4:48, with 458 vocal notes for 376
syllables. The owner called it good. The cost was six tool calls and about
12,000 characters of visible tool text.

The same run shows what the fast route gives up when it skips the pipeline:

- **Line alignment is off.** It wrote literal syllable tokens, so the compile
  report had no line map and reported zero syllables used. The total is 376
  against the scan's 385. One elision was reported; the compiler could not
  tell whether the other eight differences were intended Arabic joins or
  slips.
- **Rhythm repeats.** Variation is 0.10 against a 0.28 threshold. Twenty-eight
  lines built from the same foot-to-bar template sound regular by design. The
  agent itself warned that this may become monotonous.
- **The peak is small.** The climax is +1 semitone above the next bar, below
  the 2-semitone test.
- **Its own promised safeguards were skipped.** The agent's outline had
  included saving the source lyrics, planning first and showing one sample
  bayt. Its Run 2 reply says it did none of those. The folder holds only
  `build.py`, `blueprint.json`, `fill.json`, `song.abc`, `val.abc` and
  `report.json`: no brief, shape, plan, record, read-back or `craft.json`.
  The craft results survive only in the transcript. A dataset run would need
  a reproducible record.

**What would help:** use this route as the base and add the missing safeguards
instead of requiring the whole pipeline. Preserve source words and `@line`
references, check syllable totals against the scan, record a deliberate
4-bar choice and its cost, and treat variation as a report rather than a
blocker.

## 6. What the next fix plan should put first

1. **Separate truth from taste.** Mechanical checks block a broken file.
   Craft tests report. Remove the conflicting gate statements.
2. **Shrink the default path.** Scan → budget → brief → write → compile →
   deliver. Make the paper artifacts and owner pages an opt-in full review.
   Keep `SKILL.md` short and move schemas and package rules out of the
   reading path.
3. **Fix ownership of counting.** Words and bars should be counted by tools.
   The composer supplies the musical choices. Do not ask for pitches,
   durations, syllable groups and bar cuts in one hand-written string.
4. **Protect the source words.** Save the owner's text verbatim before the
   composer edits it, and check against that saved source.
5. **Resolve constraints before writing.** Make the tempo/ceiling/line order
   explicit, always validate the budget, and surface one trade to the owner
   when the constraints conflict.
6. **Make prosody usable.** Either connect the meter, syllable weights and
   line plan to the writing input, or stop computing them as if they guide
   the score. Run 2 found its quality in the poem's meter; the workflow
   should make that easy and checkable.
7. **Keep the working tools.** The compiler, validator, lyric scan, room-table
   arithmetic, per-line read-back and package trace all earned their place.

## 7. Limits of this review

- One poem, one model, one conversation. Run 2 came after Run 1, reused its
  context, and had a 5-minute track limit that Run 1 did not have. It is a
  lead for the default design, not proof that it will generalise.
- The owner heard Run 2 and called it good. There was no blind comparison,
  no second listener, and no listen verdict for Run 1 in the transcript.
- The mechanical findings (counts, files, contradictions, timings) come from
  the transcript and package files and were checked. The token totals are
  estimates: the transcript has no usage counters, hidden thinking is not
  counted, and prompt caching would change the billed amount.
- Run 2 did not save the full skill package, so its craft results come from
  the transcript card and its compile report, not from a saved `craft.json`.

## 8. Evidence index

| Claim | Evidence |
|---|---|
| Run times, tool calls, tool text sizes | `conversations.json` messages at 05:00:54–05:03:00 and 05:20:45–05:22:19; text = tool-call input JSON + tool-result text (110,180 and 11,556 chars) |
| Documentation read before first note | Run 1 tool results at 05:01: `SKILL.md` (first view skipped lines 174–277; second view lines 173–278) and `inputs.md`, `blueprint_schema.md`, `maqam.md`, `paper.md`, `gates.md`, `style_targets.md`; 70,865 chars returned |
| 19 required files, 4 owner pages | `scripts/package_out.py` `SLOTS`; `1_skill_run/out.zip` listing |
| Scan 136 bars, 385 syllables | `1_skill_run/lyrics_scan.json` |
| Room table all “no”; 297 s at 110 | Transcript budget output at 05:01; `scripts/song_budget.py` exit path |
| Brief with 108 BPM and `allow_long`; missing `budget.json` | `1_skill_run/brief.json`; transcript brief step; package listing |
| Plan derived from pitches | `1_skill_run/setplan.py`, `1_skill_run/scaffold_fill.py` (`16_work/scaffold_fill.py` in `out.zip`); transcript calls 7–8 |
| Melisma 1.24 → 1.32 → 1.52 | Transcript cards at 05:02 and 05:03; `1_skill_run/craft.json` |
| Peak raised to 77 MIDI (F5) | `1_skill_run/craft.json`, `song.report.json` (`vocal_range [60,77]`) |
| 27 of 28 lines leave 2 beats | `1_skill_run/read_back.json`; `13_read_back.md` in `out.zip` |
| 17 of 22 `line_plan` inner breaths missing; 17 of 28 lines `applied: false` | `1_skill_run/song.report.json` `line_plan` block |
| Gate, tempo, melisma contradictions | `SKILL.md` §§1–3, 5–7; `references/gates.md`; `references/inputs.md` §6; `scripts/package_out.py` `craft_reason()` |
| Run 2: 132 bars, 4:48, 376 syllables, no line map | `2_own_method/blueprint.json`, `song.abc`, `report.json`; transcript Run 2 card |
| Run 2 craft results and elision | Transcript cards at 05:22:19; `2_own_method/report.json` |
