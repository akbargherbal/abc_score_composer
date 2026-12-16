# Bug report: the line is sized before the words (0.3.7–0.3.9)

- **Component:** `SKILL.md` §2, `agents/interpreter.md`,
  `paper.py form-plan` (`--keep-bars`), `intake_lyrics.py`, `song_budget.py`
  (room table), and the composer's generator (`16_work/gen2.py` in the case
  study)
- **Status:** open. Found on the `research` branch; proposed for a v0.3.10 fix.
  Nothing is changed here.
- **Severity:** High. The written score lands below the LoRA-alone baseline:
  the owner hears hurried and elongated words and wrong pronunciation, and
  rates the result around 6–6.5 where the LoRA alone gives 7.5.
- **Date:** 2026-12-16
- **Filed from:** the v0.3.7 `baghdad_score` package
  (`research/case_study/baghdad_score_v0.3.7/`) and sessions 1–3
  (`research/sessions/2026-12-15.md`, `2026-12-16.md`, `2026-12-16-3.md`).

## Summary

The workflow fixes the tempo before it checks whether the words fit the time
ceiling. When the two disagree, the skill protects the tempo and cuts the bar
count. So the line's length comes from the clock, not from its words.

The cut then travels through every later stage: into the form plan, into the
intake share, and into the composer's own generator. The breath and ending
plan that intake computed is never read. Every line stops short of its box and
leaves a rest; the checks count that leftover as breathing.

This is not a tuning bug. It changes who owns the line's length.

## What the owner heard and measured

The owner's ear: the words sound hurried and stretched in odd places, and
pronunciation trips. This is audible on the raw MIDI/SoundFont cover before
the LoRA runs, so the render is not the cause and does not repair it.

Measured on `09_song.abc` (session 2, `MEASUREMENTS.md`):

- 24 sung lines, every one exactly 4 bars; 97 bars including the stop bar.
- 9/9 craft tests pass; the read-back reports "24 of 24 lines end with a rest".
- **No line ever fills its four bars.** All 24 leave something over: 11 lines
  leave a whole silent bar (`Z`), 13 leave a single beat (`z4`).
- The leftover has two sizes only, a beat or a bar. A real breath changes with
  the words; this one cannot, because it is what remains after the words were
  poured into a fixed box.

Earlier wording that said the score "never lets the singer breathe" was wrong:
it breathes, but on the bar's schedule. The finding is the leftover, not the
silence.

## Evidence in the v0.3.7 package

| Step | File | Value |
|---|---|---|
| Ceiling | `06_intake.json` `duration` | 507 letters → p95 fit 269.59 s, cap 270 s, minus 5 s margin → **265 s** (4:25) |
| Words' need | `05_lyrics_scan.json` | 24 lines, 342 syllables, every line `est_bars: 5` (14–15 syllables), total **120 bars** |
| Tempo chosen | `02_brief.json`, `16_work/budget.json` | tempo **92**; `tempo_range: [85, 95]`; reason says "owner range 85-95" |
| The cut | `02_brief.json` assumption | "the full lyric (120 bars) overruns the 265 s ceiling at every tempo in range, so the form is compressed to 96 bars at 4 bars per line" |
| Room table | `16_work/budget.json` | `bars_needed: 120`, `bars_source: "planned"`, `table_bars: 96`, `first_fitting_tempo: 87` |
| Form plan | `04_form_plan.json` | 6 sections, 96 bars; `keep_bars.reason: "4 sung bars per line to fit the ceiling"` |
| Intake | `06_intake.json` `density` | 21 warnings (line 4 bars, budget 5), 0 errors; `allowed: "4 sung bars per line to fit the ceiling"` |
| Breath plan | `06_intake.json` `line_plan` | inner breath given on 24/24 lines; endings: rest 2, hold 7, run 15 |
| Score | `09_song.abc` | 0 inner breaths; all 24 lines end with a rest (11 `Z`, 13 `z4`) |
| Generator | `16_work/gen2.py` | `line(i, bars, ans)`: 3 pitch bars + answer bar, or 4 pitch bars ending `r:1`; the 4-bar box is hardcoded |
| Checks | `10_craft.json`, `13_read_back.md` | 9/9 pass; `24 of 24 lines end with a rest`; instrument 36 of 97 bars |

Note on the room table: the run passed `--bars 96`, the already-cut form
(`bars_source: "planned"`). Run on the scan's true need of 120 bars, no tempo
in the 85–95 range fits the 265 s ceiling (at 85 it is 339 s, at 95 it is
303 s). Run on 96 bars, the first fitting tempo is 87. The table only saw the
form after it had been shrunk.

## The cascade

One rule plus one fixed number produces the whole chain:

1. **A corpus statistic becomes a wall.** The 265 s ceiling is a p95
   duration fit from the 177 liked tracks, used as a hard gate (`references/
   metrics.md`). The charter says corpus statistics are for the human
   reviewer, never an input to the agent.
2. **The tempo is fixed before the fit is known.** The interpreter chooses 92
   in the brief. (The brief attributes 85–95 to the owner; the owner recalls
   90–110; the original paste is not in the package.)
3. **The skill freezes it.** `SKILL.md` §2: *"If the sum cannot fit the ceiling,
   change the bar count, not the tempo; the brief's tempo is fixed once
   written."*
4. **The bar count shrinks.** All 24 lines go from 5 bars to 4; the form plan
   records `keep_bars` with the ceiling reason. Intake lists 21 warnings and
   then accepts it through `--allow-dense` with the same reason; nothing
   refuses a plan that is short of the words.
5. **The box multiplies.** It is now in three places: the form-plan budget,
   the intake share, and the composer's generator (`16_work/gen2.py`), which
   hardcodes three pitch bars plus an answer bar or four pitch bars.
6. **The words' plan is dropped.** Intake's `line_plan` gives a breath after a
   computed syllable on every line and three ending types (rest 2, hold 7,
   run 15). The score has no inner breaths and every line ends the same way.
   On line 1 the planned breath falls after syllable 7, exactly on the bar
   line; the next note starts bar 2.
7. **The box pads the line.** Because the length was set before the words, no
   line fills it. The words use 3 or 3.75 bars; the wall takes the remainder.
8. **The checks bless the padding.** "Every line ends with a rest" is read as
   breathing. The craft suite passes 9/9.
9. **The ear hears the grid.** The melody does not follow the words; the
   score drags the LoRA below its baseline.

The root cause is the order: **tempo is fixed first, the line pays the bill.**
The ceiling is a legitimate outer wall, but in this workflow the line is the
only variable allowed to move, so the words always lose.

## Correction to the report

`research/REPORT.md` cause 4 says "14-syllable lines compressed into four
bars." The measurement says the opposite: the four-bar box is roomy and every
line leaves a rest. The words were not compressed; they were placed in a box
set before the words, and they stop short of its wall. Correct this when the
report is reviewed; do not edit the report silently.

## What the v0.3.10 fix should change (proposal, not implementation)

Order and ownership, not thresholds:

1. **Words decide bars first.** The scan's bar need sets the line and section
   bars. The room table runs on that need, never on a planned form that was
   already cut (`bars_source` must not be `planned` for this decision).
2. **The clock is paid with tempo, not line length.** Choose the slowest tempo
   in the allowed range that fits the ceiling. For this poem at quantile 0.975
   (ceiling 4:35), 120 bars fit at **105 BPM → 4:34**. If no tempo in range
   fits, the answer is to widen the range (with a recorded reason) or drop
   whole bayts with the owner's consent—not to shrink the line.
3. **`--keep-bars` must not be the ceiling-fit path.** "To fit the ceiling"
   is not a reason to under-budget the words. If the flag stays for a
   deliberate musical choice, it cannot silently override the lyric budget.
4. **The box has one owner.** The line's bar count from the scan must survive
   into the form plan, the intake share, and the generator. The composer's
   generator must not hardcode four bars.
5. **The breath plan must be used or deleted.** `line_plan` currently computes
   inner breaths and ending types that the score never reads. Either the fill
   consumes them or the tool stops claiming them. A plan nobody reads is worse
   than no plan: it looks like the work was done.
6. **Read-back must not call a leftover a breath.** Report per line: syllables,
   sung beats, box beats, leftover beats. That is a mirror for the reviewer,
   not a gate or a target.
7. **Ceiling tension stays on the owner's desk.** The ceiling is still a
   corpus statistic used as a wall. Session 3 accepted quantile 0.975 (4:35)
   for now; the charter conflict (README agenda item 7) is not settled.

Do not fix this by merely raising the ceiling. That treats the symptom: any
shorter ceiling or longer poem hits the same order bug.

## Verified reproduction (current scripts on the research branch)

```text
$ python3 scripts/intake_lyrics.py --scan 00_lyrics.txt -o lyrics_scan.json
# 24 lines; every line est_bars: 5; scan total 120 bars, 342 syllables

$ python3 scripts/song_budget.py --lyrics 00_lyrics.txt \
    --scan lyrics_scan.json --tempo 92 --meter 4/4 \
    --tempo-min 85 --tempo-max 95 --quantile 0.95
[budget] 507 letters -> natural 188 s (3:08) -> ceiling 265 s (4:25)
tempo  bars  seconds  fits
   85   120     339    no
   ...
   95   120     303    no
[budget] no tempo in 85.0-95.0 fits the 265 s ceiling.

$ python3 scripts/song_budget.py --lyrics 00_lyrics.txt \
    --scan lyrics_scan.json --bars 96 --tempo 92 --meter 4/4 \
    --tempo-min 85 --tempo-max 95 --quantile 0.95
[budget] room table for 96 planned bars (the scan asks 120)
tempo  bars  seconds  fits
   87    96     265 yes *
   ...
[budget] first fitting tempo: 87 BPM

$ python3 scripts/paper.py form-plan <song-dir> \
    --keep-bars "4 sung bars per line to fit the ceiling" --apply
[form-plan] keep-bars: the written bars are short of the lyric budget
in 6 section(s); intake will list the lines and --allow-dense accepts them
```

The current script already warns when the table uses planned bars instead of
the scan's need. The warning was added after v0.3.7. A warning is not a fix:
the form plan still writes 96 bars and intake still accepts it. The 0.3.9
release notes say the gate relaxations did not change this architecture; the
reproduction above is on the 0.3.8 research scripts and the v0.3.7 package.

At quantile 0.975, with the same 24 × 5 = 120 bars, the table's first fitting
tempo is 105 BPM (274 s, ceiling 275 s = 4:35).

## Not addressed

- The **chorus**: 8 bars after a 32-bar verse, the same size as intro and
  outro; `chorus_2` copies the chorus head. Untouched (agenda item 2).
- The **answer bar**: in this score often an empty vocal bar or a one-bar
  instrument fill. Whether it is an idea or a hole with a name is still open.
  Current `SKILL.md` documents "3 sung bars + 1 answer bar" and says the intake
  option to reserve it is planned for 0.4.0.
- The **original paste** that set the tempo range: not in the package, so
  85–95 vs 90–110 cannot be confirmed.
- No code, gate, or skill change is made on the research branch. This report is
  the input for the v0.3.10 fix.
