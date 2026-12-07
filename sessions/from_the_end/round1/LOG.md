# LOG — from_the_end discovery session

Branch `session/from-the-end`. Facilitator: this session. Composer subagent:
`deepseek/deepseek-flash#low` (agent `composer`). Never commit to `main`.

## Phase 0 — skill/copy check (2026-12-07)

Command:

```
python3 .opencode/skills/abc-score-writer/scripts/intake_lyrics.py \
  --in sessions/from_the_end/y/04_lyrics_and_style.txt \
  -o /tmp/opencode/phase0/intake.json \
  --skeleton /tmp/opencode/phase0/blueprint_skeleton.json
```

Output (`sessions/from_the_end/y/04_lyrics_and_style.txt:1-41`):

```
STYLE maqam=Nahawand mood='yearning, deep sorrow, lamenting' tempo=66
SECTIONS 6  LINES 24  BAYTS 12  SYLLABLES 342  EST_BARS 128
DURATION letters=507  cap=270 s (4.5 min)  p95=270 s  bars=128 (cap 148, was 120)  [window]
WINDOW 210-265 s (cap 270 s, p95 raw 269.59 s)
```

Confirmed: `bars=128`, `WINDOW 210-265 s`. Correct v0.2.20 copy.

Note: an early check passed the skill asset as `--skeleton`; intake writes that
path. The asset was restored with `git checkout --` before any run and the
check re-run against `/tmp`. Working tree clean apart from session files.

## Experiment A — screening (form plan, no SHARE_MAX change, composer blind)

Inputs: `demo_a_brief.txt` = `y/04_lyrics_and_style.txt` + `, 89 BPM` on the
style line; `00_form_plan.json` (form_plan/1).

Plan check with intake (no composer):

```
STYLE ... tempo=89
SECTIONS 6  LINES 24  BAYTS 12  SYLLABLES 342  EST_BARS 164
WINDOW 210-265 s (cap 270 s, p95 raw 269.59 s)   [form plan]
intro 21 bars (9 vocal, 12 inst); verse_1 36/36; chorus 10/10;
interlude 28 inst; verse_2 36/36; chorus_2 10/10; outro 23 (9 vocal, 14 inst)
TOTAL 164 bars, 110 vocal, 54 instrumental = 32.9% non-vocal
```

### Result — composer `ses_daec1f8afffeciJe3iCACrfu7G`

`demo_a/out.zip` delivered; hard gates clean (`errors=[]`, `warnings=[]`,
abc2midi 0/0), 164 bars, 89 BPM, sections exactly as planned.

Command: `python3 sessions/from_the_end/measure.py
sessions/from_the_end/demo_a/04_song.abc --report .../05_song.report.json
--validation .../06_song.validation.abc --out .../metrics.json`
(same inspector as baseline; `measure.py` adds whole-song bar-rhythm counts).

| metric | y | v0.2.20 | **A** | screen |
|---|---:|---:|---:|---|
| tempo | 89 | 66 | **89** | frame |
| bars | 164 | 128 | **164** | frame |
| non-vocal share | 30.5% | 6.2% | **32.9%** | frame |
| repeat | 0.443 | 0.038 | **0.082** | fail (<25%) |
| step | 0.394 | 0.860 | **0.778** | fail (>65%) |
| longest vocal run | 12.98 s | 53.64 s | **10.45 s** | PASS |
| rest | 0.401 | 0.103 | **0.413** | PASS |
| ins_under_vocal | 0.053 | 1.000 | **0.836** | fail (>50%) |
| distinct bar rhythms | 56* | 13 | **23** | fail (<25) |
| notes/syllable | 1.30 | 1.01 | **~1.00** | unchanged |
| chorus lift | -5 | +2 | **+1** | little move |

\*MAP records 35 distinct / 17-of-83 dominant under its bar-value count; this
session's inspector-side count is 56 typed patterns over 114 sung vocal bars.
The canonical metric is `references/metrics.md:86` (typed `(type,duration)`
patterns ÷ sung vocal bars). A = 23 there, below 25; counting instrumental bars
too would give 26, but that is not the metric and F1 is about vocal bars.

Screen: **2 of 6** predicates pass (longest run, rest). Frame moved fully
(tempo, bars, non-vocal), but F1/F2/F4 did not. Per the rule, go to Experiment B
(guidance), not C.

Files: `demo_a/out.zip`, `demo_a/metrics.json`.

## Experiment B — guidance from y (only because A passed 2/6)

Fresh composer `ses_daebd9a87ffelVJc2qVxBnP7Mz`, same brief + form plan, plus
`y/y.abc` with: "read y for shape and delivery; do not copy its notes,
intervals or rhythm; your setting of the words must be your own". One run.

`demo_b/out.zip` delivered; hard gates clean (`errors=[]`, `warnings=[]`),
164 bars, 89 BPM, 221 s (inside 210-265), sections as planned.

| metric | y | v0.2.20 | A | **B** |
|---|---:|---:|---:|---:|
| repeat | 0.443 | 0.038 | 0.082 | **0.072** |
| step | 0.394 | 0.860 | 0.778 | **0.691** |
| longest vocal run | 12.98 s | 53.64 s | 10.45 s | **29.33 s** |
| rest | 0.401 | 0.103 | 0.413 | **0.361** |
| ins_under_vocal | 0.053 | 1.000 | 0.836 | **0.000** |
| ins_active | 0.256 | 1.000 | 0.890 | **0.311** |
| distinct bar rhythms | 56* | 13 | 23 | **13** |
| dominant bar rhythm | 14.9% | 66.7% | 29.1% | **30.6%** |
| non-vocal share | 30.5% | 6.2% | 32.9% | **34.1%** |
| chorus lift | -5 | +2 | +1 | **+2** |

Screen on B: **2 of 6** again (rest, ins_under_vocal). Against A: F4 closes
(ins_under_vocal 0.836 -> 0.000, ins_active 0.890 -> 0.311, y 0.053/0.256),
step improves 0.778 -> 0.691, but F3 regresses (run 10.45 -> 29.33 s) and F1
does not move (distinct 23 -> 13; dominant 29.1% -> 30.6%). B is not a copy of
y: repeat 0.072 vs 0.443, distinct 13 vs 56.

Protocol says stop after B. C was not run because A did not pass 3/6, and no
constant change is validated by a measurement that moves.

Files: `demo_b/out.zip`, `demo_b/metrics.json`.
