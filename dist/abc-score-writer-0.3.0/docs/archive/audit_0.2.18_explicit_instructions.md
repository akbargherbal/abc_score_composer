# 0.2.18 audit: explicit instructions vs. `y`

**Date:** 2026-12-07  
**Inputs:** `local_workspace/y.zip` (`y.abc`, `lyrics_and_style.txt`),
`local_workspace/y-hat.zip` (the six run artifacts plus `critique.md`), and
`local_workspace/y-hat.json` (the session log).  
**Base:** `abc-score-writer` 0.2.18 (`VERSION` and `SKILL.md` frontmatter).  
**Scope:** explicit, agent-facing instructions only — orders, prohibitions and
recommendations in `SKILL.md`, `references/`, and the messages the scripts
print. Numbers and bands are used as evidence, not audited as goals.  
**Method:** ran the skill's own intake on the `y` lyrics, compiled/inspected
`y-hat` with its report, inspected `y.abc` with `--verbose`, and read the full
session log. `abc2midi` 4.88 was installed for the check. Commands are in the
appendix.

This document does not propose or assess a release. It is an audit of 0.2.18's
agent-facing text and of what one real session did with it.

---

## 0. Bottom line

1. **The artifacts reproduce the earlier picture.** `y` has 44% repeated
   pitches, 39% steps, 40% vocal rest, 26% of bars with the instrument, and a
   chorus 5 semitones *below* the verse. `y-hat` has 5% repeats, 84% steps, 28%
   rest, the instrument in every bar, and a chorus 4 semitones above the verse.
2. **Most of the gap is decided before the agent writes a note.** Feeding the
   same lyrics to intake produces a **120-bar, 65 BPM, 221.5 s** plan with 24
   instrumental bars — the `y-hat` frame, not `y`'s 164-bar/89 BPM frame. The
   brief contains no BPM. Tempo, sections, bar growth and the chord vocabulary
   are tool defaults, not explicit orders to the agent.
3. **The explicit-instruction list is short.** Of the eleven claims in the
   earlier audit prompt, only **three** are genuine imperatives that `y` would
   violate: the `DURATION` release rule, the chorus-lift diagnostic, and the
   12-second phrase diagnostic. The last two are `--verbose` only. One is
   **partial** (the motif/cell rule). Six are rejected or are tool defaults,
   not instructions. The skill already asks for most of what `y` does (“sung
   bayt, not a scale”, “write each line's own rhythm”, “do not loop one
   template”); the gap is tool defaults and agent compliance, not a missing
   prohibition.
4. **The session log settles the `--verbose` question: the agent ran
   `--verbose` twice, on its own initiative.** It saw the diagnostics, read
   “measurements are information, not repair orders”, and still acted on them
   because “this is a composition task, and quality matters”. The largest
   concrete effect: the breath order (`end the hemistich with at least r:0.5`)
   took line-end rests from 6/24 (25%) to 18/24 (75%), even though the same
   card said 25% was already above the 11–20% “favourites” band. **The text
   contradicts itself, and the imperative wins.**
5. **No broad text patch is justified by this evidence.** The session shows the
   model treats verbose measurements as a quality checklist, selectively:
   it acted on breath, register and phrase length, and ignored the repeat,
   step and instrument targets. The cell rule and the “do not loop” rule were
   read and still violated. Adding more rules is unlikely to fix compliance.
   The concrete text-level defects are listed in §6; none is a change request.

---

## 1. `y` vs. `y-hat`: the measured facts

All numbers below come from the skill's own inspector, except the `y`
vocal-silent bar count, which I counted from the ABC because `y` has no
compiler report. The two sources agree on the headline.

| Measure | `y` | `y-hat` | Gate / meaning |
|---|---:|---:|---|
| Bars / meter / tempo | 164 / 2/4 / 89 | 120 / 2/4 / 65 | — |
| Duration | 218.4 s | 221.54 s | `y` is 1.6 s under the 220 s floor |
| Vocal-silent bars | ~50/164 (30.5%) | 24/120 (20.0%) | `y` is above the 20% fitting cap; `y-hat` sits exactly on it |
| Step / leap / repeat | 0.39 / 0.16 / 0.44 | 0.84 / 0.11 / 0.05 | `y` is the recitation case |
| Vocal rest (beats) | 0.40 | 0.28 | `y` is more restful |
| Chords distinct / per bar | 4 / 0.34 | 8 / 0.53 | `y` is below the 4.5 reference; `y-hat` is above |
| Bars with Ins | 42/164 (26%) | 120/120 (100%) | — |
| Longest vocal run | 12.98 s | 12.46 s | both exceed the 12 s target |
| Chorus lift | −5 st | +4 st | `y`'s chorus is lower |
| Rhythm variety (verse) | 0.54 | 0.22 | `y-hat` loops more |
| Melisma | not reported | 1.14 notes/syl | `y-hat` uses 390 notes for 342 syllables |
| `auto_breath` | — | `[]` | the compiler inserted no breath |
| Session cost | — | 33 tool calls; 65,031 input / 11,160 output / 19,346 reasoning / 1,175,040 cache-read tokens; 5.9 min | — |

**`y` passes the syntax gates.** `abc2midi` reports 0 errors and 0 warnings;
the range is D4–Bb5, inside `[51, 91]`; the grid is `1/16`; the bar sums are
valid in the ABC. If `y` is evaluated against the intake window for its own
lyrics, the only gate-level mismatch is the lyric `DURATION` window, and it is
marginal: four bars in `y` are `M:1/4` rather than `2/4`, which costs 2.7 s.
Normalising those four bars to `2/4` gives 221.1 s, which passes. **Do not
claim that the skill rejects `y` on duration** without that caveat. The robust
mismatch is the instrumental share (30.5% vs. 20%), which is a *fitting*
default, not a validator gate.

**Same lyrics, different frame.** Running `intake_lyrics.py` on `y`'s own
lyrics returns the same brief as `y-hat`: 507 Arabic letters, window
220–265 s, tempo auto 65, `grow.added = 24` (8 intro + 16 outro), predicted
221.5 s. So the default pipeline will always start from the `y-hat` frame for
this lyric, not from `y`'s frame. That is the single largest structural fact in
this audit, and it is not an explicit instruction to the agent.

---

## 2. Claim-by-claim audit

Verdicts: **confirmed** = explicit agent-facing imperative that `y` violates;
**partial** = explicit but indirect, or the causal link is weaker than claimed;
**rejected** = not an instruction, not supported by the files, or both;
**default** = tool behaviour described to the agent, but not an order.

| # | Claim from the earlier prompt | Verdict | Evidence (file:line) | Visibility | Type |
|---|---|---|---|---|---|
| 1 | The 4–6-note cell rule drives N1–N4 and conflicts with one-pitch recitation | **partial** | `SKILL.md:185-186`; `references/vocal_craft.md:60-74` | always | explicit guidance |
| 2 | `vocal_craft.md` calls literal repetition a failure while its example repeats notes | **rejected** | `references/vocal_craft.md:73-74` vs `:142-144` | always | wording; different objects |
| 3 | The tempo instruction keeps the agent at the tool tempo (66/110) | **rejected as instruction** | `SKILL.md:45-48`; `scripts/intake_lyrics.py:238-246`; `references/blueprint_schema.md:18` | always | tool default |
| 4 | The minimum-duration rule forces silent bars / prevents a short score | **confirmed (as tool behaviour), not a text order** | `SKILL.md:22-24,45-50`; `scripts/intake_lyrics.py:1284-1322`; `05_song.report.json` `grow` | always | tool default + release rule |
| 5 | Sections come from lyrics headers; the agent cannot change the form | **rejected** | `SKILL.md:40,52-72`; form plan schema | always | default with a sanctioned override |
| 6 | The chord progression is fixed; the agent cannot simplify it | **rejected as instruction** | `SKILL.md` has no harmony section; `references/blueprint_schema.md:18` | always | tool default |
| 7 | "Raise the chorus above the verse" | **confirmed for `y`; not triggered by `y-hat`** | `scripts/validate_and_inspect.py:961-968` | `--verbose` only | explicit imperative |
| 8 | "Longest run >12 s; add `r:` at a hemistich" | **confirmed; the agent acted on it** | `scripts/validate_and_inspect.py:940,955` | `--verbose` only | explicit imperative |
| 9 | "End each hemistich with `r:0.5`" causes 75% of lines to end with a rest | **confirmed as the cause of the increase** | `scripts/craft_checks.py:241-244`; session msgs 20–27; `05_song.report.json` `line_map` | `--verbose` only | explicit imperative |
| 10 | "Distinct chords <4.5" orders the agent to add chords | **rejected as instruction** | `scripts/validate_and_inspect.py:1317`; `references/metrics.md:79` | `--verbose` only | measurement |
| 11 | Other explicit instructions were missed | **several additions, no further blocker** | see §2.11 | mixed | — |

### 2.1 The cell rule (partial)

The exact text is:

- `SKILL.md:185-186`: “**Motif:** state a 4–6 note cell, vary it with
  `vary:end-`, `+oct` or `shift:<n>`; avoid literal copies.”
- `references/vocal_craft.md:60-74`: “Use a four-to-six-note motif with a clear
  rhythm. State it in the first sadr… Literal repetition is the other failure:
  the same phrase opening in every line sounds mechanical.”

`y` is a one-pitch recitation with 44% repeated pitches; it does not develop a
four-note cell. `y-hat` does the opposite: its `03_fill.json` defines `N1`–`N4`
as four-note instrumental cells and reuses them across 64 bars. The causal link
is real but indirect: the `N1`–`N4` entries in `motifs` are **`ins` motifs**,
not vocal motifs, and the vocal lines are the agent's own rows. The vocal rows
use a similar four-note contour, but that link is an inference from the fill,
not a line in the file. The rule invited the shape; it did not force it.

Do **not** delete the rule. It prevents the exact failure the skill was built
to fix — aimless scalar noodling (`vocal_craft.md:20`). The honest finding is:
the rule is compatible with `y-hat`'s monotony, and it does not explicitly
legitimise recitation. If recitation is a real goal, a one-sentence
clarification is defensible; deleting the rule is not.

### 2.2 The alleged contradiction (rejected)

`vocal_craft.md:73-74` says literal repetition of the *phrase opening* is
mechanical. `vocal_craft.md:142-144` says “The repeated `1` and `b3` are the
repeated notes” in a line that repeats pitches. These are different objects:
phrase-level copying vs. pitch-level repetition inside a line. The text is
already qualified by “the same phrase opening in every line”. There is no
contradiction to fix. If the agent misreads it, the fix is a clarification, not
a correction of an error.

### 2.3 Tempo (rejected as instruction)

`SKILL.md:45-48` describes intake: tempo starts at 66 (2/4) or 110 (4/4),
walks down until 4-bar instrumental blocks fit. `intake_lyrics.py:238-246`
reads a BPM from the brief and lets it win; `blueprint_schema.md:18` lists
`meta.tempo` as an editable report label. So the agent is **not** ordered to
keep 65. The default is 65 because the brief has no BPM, and the profile's
default is 65. If the owner wants 89, putting `89 BPM` in the brief is the
sanctioned path. Do not edit the text; the tool default is the issue, and the
brief can override it.

The session confirms the default was accepted without evaluation: the agent's
first reaction to intake was “Intake: tempo 65, duration window 220-265 s,
bars 120”, and it never considered another tempo. That is a default being
mistaken for a brief, not a prohibition.

### 2.4 Duration and the 20% instrumental share (confirmed as tool behaviour)

`SKILL.md:22-24` says: “Fix hard-gate errors and the lyric `DURATION` window
until they pass.” `SKILL.md:125-127` repeats: fix only a hard gate, `TARGET
edited` or `DURATION`. This is explicit. But the mechanism is the tool:
`intake_lyrics.py:1284-1322` chooses the window tempo and calls
`grow_sections_to_bars`, which adds 24 bars to the `y-hat` skeleton (8 intro,
16 outro). The agent does not write those bars.

`y` is 218.4 s; the window for its 507 letters is 220–265 s, so it is 1.6 s
under the floor. Four `M:1/4` bars account for 2.7 s of that; they are a
transcription artifact. Normalised to 2/4, `y` is 221.1 s and passes. The 30.5%
instrumental share is the robust difference: the fitting cap is 20%, `y-hat`
sits exactly at 20%, and `y` is at 30.5%. That cap is a **fitting constraint**
in intake (and a sentence in `SKILL.md:46-48`), not a validator hard gate (no
`non_vocal` check exists in `validate_and_inspect.py`).

The session shows the agent accepted the window and the grown form without
using the sanctioned escape: at the end it asked itself “Package with form
plan? No form plan.” It never weighed a longer intro or interlude against the
brief. This is the only release rule that can block a `y`-like form, but it is
a policy/tool decision, not a wording bug.

### 2.5 Sections and form (rejected)

`SKILL.md:40` calls the skeleton's sections and bars “defaults”;
`SKILL.md:52-72` documents `--form-plan`; `SKILL.md:49-50` says a form plan
wins and the window is reported, not enforced. The agent can change the form.
`y`'s extra intro and 31-bar interlude are expressible with a form plan. This is
not a prohibition.

One observation, not a blocker: `y-hat` sings the `[Intro]` lyric lines in the
intro **and** again in verse 1, because the lyrics file duplicates them. `y`'s
intro is instrumental and the same lines are sung once in the verse. The
default intake follows the headers literally; a form plan with
`instrumental_before`/`vocal_bars` can reproduce `y`'s choice. This is a form
default, not an explicit order against `y`.

### 2.6 Chords (rejected as instruction)

The 0.2.18 release removed the harmony-plan section from `SKILL.md`. The
skeleton still carries a default progression so it compiles. The verbose line
`TARGET (profile) chords 4.00 < 4.50 (info)` is a measurement; `SKILL.md:127`
says not to fix it. `y` itself has 4 distinct chords, so the reference band
would flag the target score too. Do not add chords to satisfy it; if anything,
the label is the problem, not the agent.

The session supports this: the `TARGET (profile)` line listed `step`, `repeat`
and `ins_active` warnings, and the agent changed none of them. It kept repeat
at 0.05 and the instrument active in 120/120 bars. The target line did not
drive this run.

### 2.7 Chorus lift (confirmed for `y`; not triggered by `y-hat`)

`validate_and_inspect.py:961-968` appends: “chorus is not above the verse; lift
the chorus register by peak, tessitura or density.” `y` triggers it with a −5
semitone lift and is still rated 8.5–9. It is an explicit imperative, but only
under `--verbose`; the default card never shows it.

`y-hat` did **not** trigger it: its first verbose card shows `REGISTER verse 65
chorus 69.0 lift +4 st`, and no chorus DIAGS line. The agent raised the chorus
anyway, because the style asks for “soaring operatic” and its range was narrow
(`C4–D5`). So this run is not evidence that the chorus order steered it; the
`y` file is. The measured `REGISTER` line and the `BAND (info)` line already
carry the fact, so the imperative is redundant where it fires.

### 2.8 The 12-second phrase (confirmed; the agent acted on it)

`validate_and_inspect.py:940,955` does two things: a `FLAGS` line “longest
vocal run 21.23s > target 12s” and a `DIAGS` line “longest vocal run 21.23s;
add `r:` at a hemistich.” `y` is 12.98 s; `y-hat` started at 21.23 s. The 12 s
target is written by intake into `meta.targets`, and `blueprint_schema.md:23`
says “Do not edit” targets. So the agent cannot adapt the threshold to a tarab
phrase, and the `DIAGS` line tells it to cut the phrase.

The session shows the effect directly. After the first verbose card the agent
listed “longest vocal run 21.23s > 12s target (craft flag, not hard)” and
edited line endings; the second card reports **18.0 s**. It then reasoned:
“18s phrase at 65 BPM is long but tarab phrases can be long; the target 12s is
a default”, and stopped. So the order moved the score 3.2 s toward the cap but
did not fully enforce it. `y` at 12.98 s would still be told to add `r:`.

### 2.9 The breath flag (confirmed as cause — corrected)

This is the claim the session log changes. The old reading — “`auto_breath` is
empty, so the compiler did not inject the rests, so the flag is not the cause”
— is wrong. `auto_breath: []` only proves the compiler did not insert rests. It
does not prove the agent was not following the flag.

`craft_checks.py:241-244` prints, for every line without a trailing breath:

> no breath after `<line>`; end the hemistich with at least r:0.5

The first verbose card (`y-hat` msg 20) reports `breath-misses 18` and prints
that sentence for seven of the lines (the card caps the flag list at eight
entries, including the register flag). The agent reads it and writes:

> many breath misses … Better to add inner breaths (r:0.5/1) in some lines.

It then edits the line endings, and the second card reports `breath-misses 8`.
The final report's `line_map` has `end_rest > 0` on **18 of 24 lines (75%)**.
The initial card's `LINE SHAPE` block says, on the same screen:

> `ends with rest 25% (fav 11%-20%)`

So the card simultaneously says “25% is already above the favourites band” and
“add a rest after every line that lacks one”. Once more than a handful of lines
lack a rest, the two messages cannot both be satisfied. The imperative wins;
the result is 75%, far outside the band it printed. This is the clearest
internal contradiction found in the audit.

`y` is not affected in the same way: it has `breath-misses 0` and `rest 0.40`.
The flag is not steering `y` away; it is steering `y-hat` past `y`'s rest
profile while trying to satisfy a per-line order.

### 2.10 Chord count (same as 2.6)

Rejected as an instruction. The line is verbose-only and marked `(info)`.
`y`'s 4 chords are below the 4.5 reference; the target score would be flagged.
Do not chase it.

### 2.11 Additional explicit instructions found

I searched all agent-facing text and the printed messages. The additions are:

- `SKILL.md:17`: “Compose a **sung bayt**, not a scale walked up and down.”
  This is correct and directly names `y-hat`'s failure. It is not a blocker;
  `y-hat` violated it.
- `SKILL.md:90`: “Write each line's own rhythm and contour; do not loop one
  template over lines or sections.” This is the instruction `y-hat` most
  clearly violated: 14 bar patterns over 64 sung bars, rhythm variety 0.22.
  It is already explicit. Adding another rule will not help; the next lever is
  an example or a check.
- `vocal_craft.md:58`: “Do not end every line the same way.” `y`'s final
  degrees are 7 distinct (top share 0.37), so `y` does not end every line the
  same way either. Not a blocker.
- `vocal_craft.md:83-88`: “Use mostly short notes (1–1.3 per syllable)… a score
  made mostly of held notes drags against the text.” `y`'s pace is 1.69
  syllables/s vs. `y-hat`'s 1.93; `y` is slower, but both are inside the
  1.51–2.51 band. The “notes per syllable” evidence is not reliable from the
  bare ABC (no syllable map), so this is **unverified**, not a confirmed
  conflict. Do not edit on this basis.
- `blueprint_schema.md:23`: “`targets` … Do not edit.” This locks the 12 s
  phrase target and any other intake target. It is the instruction behind
  claim 8. It is provenance, not a quality rule; treat it with the phrase
  issue, not separately.
- `SKILL.md:40`: “The skeleton's sections, bars, `syl` and `meta.targets` are
  **defaults**.” Tempo and meter are not listed. `blueprint_schema.md:18` says
  they are editable report labels, but the default sentence does not say so.
  The session shows the agent treated 65 BPM and 120 bars as fixed. This is an
  ambiguity, not a blocker: a BPM in the brief already wins. If you want the
  agent to feel free to set meter/tempo, add one word to that sentence; it
  costs tokens and may not be worth it.
- `craft_checks.py` “register flat: verse range … is below the target's 12 st;
  **widen the verse**” is another explicit imperative. `y` passes it
  (`register-range 13`, `CRAFT OK`); `y-hat` triggered it at 10 st and the
  agent widened `C4–D5` to `A3–E5`. It is not a `y` conflict, but it is one
  more place where a measurement is phrased as an order.
- `validate_and_inspect.py` `INFO chorus_2 is bar-for-bar identical to chorus
  (8 bars); --recompose chorus_2 …` is an invitation, not an order. The agent
  read it and left the repeat (`y-hat` ends with “Chorus 2 is a literal repeat
  of Chorus 1”). No conflict.

No other explicit instruction was found that orders the agent away from a
`y`-like score. The absence is itself a finding: the skill never says “do not
use one-pitch recitation”, “do not let the instrument rest”, or “do not use a
long instrumental intro”. The defaults do that.

---

## 3. The session log: what the agent actually saw and did

`local_workspace/y-hat.json` is one 32-message session, model
`deepseek-v4.1-flash-free` (low variant), 33 tool calls, 5.9 minutes. It is a
single sample, but it answers the questions the artifacts could not.

| Step | What happened | Effect |
|---|---|---|
| msg 1 | Loads the `abc-score-writer` skill | Has `SKILL.md` |
| msg 3 | Runs intake on the brief | `tempo=65`, window 220–265 s, 120 bars |
| msg 4–5 | Reads skeleton, `blueprint_schema.md`, `vocal_craft.md`, `maqam.md`, example fill, phrase bank | Sees the craft rules |
| msg 8–18 | Writes 24 vocal lines, runs `author_fill.py`, adds instrumental motifs and chords | First draft |
| msg 19 | Runs the default inspector | `OK 120 bars … 221.54 s`; only range and duration shown |
| msg 20 | **Runs `--verbose` voluntarily** | Sees 18 breath misses, longest run 21.23 s, rhythm 0.20, register flat, `TARGET` line, `LINE SHAPE` |
| msg 21 | Decides to revise | “These are info, but I should improve craft reasonably … quality matters” |
| msg 22–24 | Adds line-end rests, widens range, cuts the long run | Line-end rests 25% → 75%; range 14 → 19 st; run 21.23 → 18.0 s |
| msg 25 | Runs `--verbose` again | `breath-misses 8`, `longest 18.0s` |
| msg 26–27 | Adds a rest at the chorus repeat; leaves the 18 s run | Final score |
| msg 28 | Packages | “Package with form plan? No form plan.” |
| msg 30 | Delivers | Notes the identical chorus and the 18 s run |

Three quotes matter:

1. **The advisory framing is read and overridden.**
   > “These are info, but I should improve craft reasonably: this is a
   > composition task, and quality matters. The instructions say measurements
   > are information, not repair orders; fix hard gates only. But some
   > improvements are easy and musically meaningful.”

2. **The breath order is what produces the line-end rests.**
   > “many breath misses … Better to add inner breaths (r:0.5/1) in some
   > lines.”

3. **The frame is never questioned.**
   > “Package with form plan? No form plan.”

The selectivity is the important part. The agent acted on the breath flag,
the register-widen flag, the 12 s phrase flag, and its own “soaring” reading of
the style. It did **not** act on `repeat 0.05 < 0.25`, `step 0.84 > 0.69`,
`ins_active 1.00 > 0.50`, or the `chorus_2` recompose invitation. It touched
the “do not loop one template” instruction only lightly: rhythm variety moved
from 0.20 to 0.22, still far below the band. So “the diagnostics cause metric
chasing” is too broad: the diagnostics that read as musical advice are followed;
the ones that read as statistical targets are ignored. The breath order reads as
musical advice, and it is the one that produced the clearest over-correction.

**Cost baseline (one run, no comparison):** 65,031 input tokens, 11,160 output,
19,346 reasoning, 1,175,040 cache-read, 0 cache-write, 33 tool calls, ~5.9 min.
No second run exists in the supplied artifacts, so this is not a before/after
measurement.

---

## 4. Who decides what

“Agent” means a row the model writes; “tool” means intake, the skeleton, the
compiler or the inspector.

| Dimension | Decided by | Evidence in `y-hat` | `y` |
|---|---|---|---|
| Tempo | tool (`intake` auto) | 65, `tempo_auto: true` | 89 |
| Meter | tool/skeleton | 2/4 | 2/4 |
| Sections and bar budget | tool (`grow`) | 120 bars, 24 added | 164 bars, different form |
| Chords | skeleton default | 8 distinct, 0.53/bar | 4 distinct, 0.34/bar |
| Vocal contour | agent | step 0.84, repeat 0.05 | step 0.39, repeat 0.44 |
| Rhythm | agent | 14 patterns / 64 bars | verse variety 0.54 |
| Instrument activity | agent | 120/120 bars | 42/164 bars |
| Line endings / rests | agent, nudged by the breath flag | 75% end with rest; `auto_breath: []` | more rest overall |
| Duration | tool | 221.54 s, in window | 218.4 s, marginal |
| All hard syntax gates | tool | pass | pass |

The agent controls the part that makes `y-hat` sound like `y-hat`: contour,
rhythm and instrument density. The tool controls the frame: tempo, form, bar
count and the chord vocabulary. The breath flag straddles the line: it is an
agent-facing order, and the agent obeyed it. A text-only audit cannot close the
gap by itself.

---

## 5. What the artifacts and the session say about the causes

1. **The compiler did not force the breath; the flag did.** `auto_breath: []`
   means no injected rest. The session shows the agent adding `r:.5`/`r:1`
   after reading `breath-misses 18` and “end the hemistich with at least
   `r:0.5`.” The 75% is an agent action, but a prompted one.
2. **The motifs are instrumental.** `03_fill.json` defines `G1`–`G4`,
   `N1`–`N4`, `O1`–`O3`, `C1`–`C3` with `ins` keys. The `N1`–`N4` cells are
   not a vocal template copied by the compiler; the agent wrote the vocal rows.
3. **The frame is intake's.** `01_intake.json` has `tempo_auto: true`,
   `fit: "window"`, `grow.added: 24`, and the same 220–265 s window. The agent
   did not choose 65 or the 24 silent bars.
4. **The line card was off.** `01_intake.json` has no `line_plan`; the 0.2.18
   default is `--line-plan off`. We cannot blame the card for the line shape.
5. **The agent did use `--verbose`.** The session shows two runs (msgs 20 and
   25). The default card hid the craft messages, but the agent went looking
   for them. Any theory that depends on the diagnostics being invisible is
   false for this run.
6. **The agent's own choices are the monotony.** Step 0.84, repeat 0.05,
   14 rhythm patterns over 64 bars, instrument in every bar. The skill already
   says “write each line's own rhythm and contour; do not loop one template.”
   The agent did not comply. That is a capability/steering question, not a
   missing sentence.

---

## 6. Text-level issues observed (no release proposed)

These are the places where the agent-facing text is wrong or self-defeating,
independent of any version plan. They are ordered by evidence strength.

1. **Breath order vs. line-shape band (highest confidence).**
   `craft_checks.py:241-244` orders a rest after every line that lacks one;
   `validate_and_inspect.py` prints `ends with rest 25% (fav 11%-20%)` on the
   same card. The session followed the order to 75%, far above the band. Once
   several lines lack a rest, the two messages cannot both be satisfied. Either
   the order should be a suggestion (“add a rest where the phrase needs air”)
   or the band should not be shown on the same card as the order. This is a
   genuine contradiction, not a threshold question.
2. **12 s cap + “Do not edit” + “add `r:`”.**
   `blueprint_schema.md:23` forbids editing the target; the DIAGS line tells
   the agent to cut the phrase; `y` is 12.98 s and is a valid seed. The agent
   split the difference at 18 s. The cap is a heuristic, not a hard gate, and
   tarab phrasing can exceed it. If the intent is “information”, the imperative
   clause is the part to soften; the number is a separate decision.
3. **Chorus-lift order.** `y` (−5) triggers “lift the chorus register”, and is
   still good. `y-hat` (+4) did not trigger it. The order is redundant with
   the `REGISTER` and `BAND (info)` lines where it fires. This is the same
   “measurement vs. order” issue, but with less evidence of harm than the
   breath order.
4. **Cell rule vs. recitation (partial).** The 4–6-note cell is explicit and
   `y` does not follow it. Do not delete it; it prevents aimless noodling. If
   one-pitch recitation is a real target, the text needs to distinguish it from
   phrase-level copying. If it is a transcription artifact, leave the rule
   alone.
5. **`TARGET (profile)` label.** The word “TARGET” invites chasing, but this
   session ignored the `step`, `repeat` and `ins_active` targets. The label is
   less harmful than the earlier audit assumed. Do not rename it on theory
   alone; the session is evidence against the strong version of that claim.
6. **Register-widen flag.** “widen the verse” is another imperative; `y` passes
   it, `y-hat` triggered it and complied. Not a `y` conflict, but it belongs in
   the same “order vs. information” inventory.
7. **Tempo/meter defaults (not a defect).** The brief has no BPM; intake
   chooses 65; the agent never questions it. This is a default, not an
   instruction. A BPM in the brief is the sanctioned override. Do not change
   the text to compensate for a missing brief field.

**What would still be wrong to do:** add a quality gate on step/repeat/ins/line
shape; recalibrate bands from `y`; delete the cell or breath rules; chase the
chord count; or turn `y` into a template. `y` is one sample and a
transcription, not a specification.

---

## 7. Open interpretation questions

These are not release decisions. They only affect how the audit is read.

1. **Is the 44% repeated pitch a real recitation, or a SheetSage2 artifact?**
   `y` is a transcription of a Suno render. A sustained sung tone can be split
   into repeated notes by the transcriber. If the repeats are an artifact, the
   recitation reading is wrong and the cell-rule finding should be dropped. If
   they are the sound, the rule needs the clarification in §6.4.
2. **Is the 30.5% instrumental share a form you want?** `y` has a long intro
   and a 31-bar interlude; intake's fitting cap is 20%, and the default form is
   the `y-hat` shape. If the long-instrumental form is intended, the cap/window
   is a policy question. If not, `y` is simply outside the default form and the
   duration finding is informational.

Neither answer changes the session findings in §3.

---

## 8. Appendix: reproduction

The two zips each contain a top-level folder (`y/` and `y-hat/`), so extract
them before running:

```bash
mkdir -p local_workspace/y local_workspace/y-hat
unzip -o local_workspace/y.zip -d local_workspace/y
unzip -o local_workspace/y-hat.zip -d local_workspace/y-hat
# paths are then local_workspace/y/y/... and local_workspace/y-hat/y-hat/...
```

```bash
# 1. y's own intake (same lyrics, default path)
python3 scripts/intake_lyrics.py \
  --in local_workspace/y/y/lyrics_and_style.txt \
  -o /tmp/y_intake.json --skeleton /tmp/y_skel.json

# 2. y-hat, default and verbose
python3 scripts/validate_and_inspect.py \
  local_workspace/y-hat/y-hat/04_song.abc \
  --report local_workspace/y-hat/y-hat/05_song.report.json \
  --validation local_workspace/y-hat/y-hat/06_song.validation.abc

python3 scripts/validate_and_inspect.py \
  local_workspace/y-hat/y-hat/04_song.abc \
  --report local_workspace/y-hat/y-hat/05_song.report.json \
  --validation local_workspace/y-hat/y-hat/06_song.validation.abc --verbose

# 3. y, default and verbose
python3 scripts/validate_and_inspect.py local_workspace/y/y/y.abc
python3 scripts/validate_and_inspect.py local_workspace/y/y/y.abc --verbose
```

Key raw lines:

```text
y:      OK 164 bars 2/4 Gm 89 BPM | abc2midi OK
        VOCAL range D4-Bb5 (20 st)
        MOTION step 0.39 leap 0.16 repeat 0.44
        INS active 42/164 bars
        DURATION 3.64 min (218.4 s)

y-hat:  OK 120 bars 2/4 Dm 65 BPM | abc2midi OK
        DURATION 221.54 s vs lyric window 220-265 s OK
        MOTION step 0.84 leap 0.11 repeat 0.05
        INS active 120/120 bars
        LINE SHAPE ends with rest 75% (fav 11%-20%)
        auto_breath []
```

Session usage from `local_workspace/y-hat.json`:

```text
model        deepseek-v4.1-flash-free#low
input        65,031
output       11,160
reasoning    19,346
cache read   1,175,040
cache write  0
tool calls   33
wall time    5.9 min
```

**Artifact inventory:** `y/y/y.abc` (223 lines), `y/y/lyrics_and_style.txt`
(37 lines); `y-hat/01_intake.json`, `02_blueprint_skeleton.json`,
`03_fill.json`, `04_song.abc`, `05_song.report.json`,
`06_song.validation.abc`, `critique.md`; `y-hat.json` (32 messages, 33 tool
calls). No audio.
