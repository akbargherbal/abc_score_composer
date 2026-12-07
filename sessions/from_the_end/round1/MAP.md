# MAP: y vs v0.2.20 — the "start from the end" discovery

Status: phases 1-2 done, **2 runs spent (A+B), verdict below**. Branch
`session/from-the-end`.
Inputs: `y/04_lyrics_and_style.txt`, `y/y.abc`, `v0220/out/`.
Metrics: `demo_a/metrics.json`, `demo_b/metrics.json` (this session; the
original `metrics/` note is superseded).

## 1. Baseline (both measured with the skill's own inspector)

| metric | y | v0.2.20 | gap |
|---|---:|---:|---|
| tempo | 89 | 66 | frame |
| bars / duration | 164 / 221 s | 128 / 233 s | frame |
| vocal notes | 443 | 345 | melisma |
| notes per syllable | 1.30 | 1.01 | y splits notes |
| step ratio | 0.39 | 0.86 | **2.2x** |
| repeat ratio | 0.44 | 0.04 | **11x** |
| rest ratio | 0.40 | 0.10 | **4x** |
| instrumental active | 25.6% | 100% | **4x** |
| ins under vocal | 5.3% | 100% | **19x** |
| longest vocal run | 13.0 s | 53.6 s | **4x** |
| dominant bar rhythm | 20% (17/83) | **67% (80/120)** | regularity |
| distinct bar rhythms | 35 | 14 | regularity |
| chorus lift | -5 | +2 | direction |
| syllables / second | 1.69 | 1.57 | close |

## 2. Failure taxonomy, ranked by breadth

| # | failure | count / evidence | suspected cause |
|---|---|---|---|
| F1 | **One bar rhythm everywhere** | `224` (eighth, eighth, quarter) in 80/120 vocal bars; only 14 distinct bar rhythms (y: 35) | 3 tool: 5 bars per line at 66 BPM leaves 40 sixteenths for 14 syllables, so the eighth is the natural unit |
| F2 | **Scale walk, no recitation** | step 86% (y 39%), repeat 4% (y 44%), 1.01 notes/syllable (y 1.30) | 2 docs + 4 composer: no example of a reciting note; cell rule encourages runs |
| F3 | **No breathing** | longest run 53.6 s (y 13.0), rest 10% (y 40%), 13/24 lines end without a rest | 2 docs: the 12 s nudge was demoted to information in 0.2.19 and the agent ignored 53.6 s |
| F4 | **Instrument never steps aside** | ins active 100% (y 25.6%), under vocal 100% (y 5.3%) | 4 composer choice; no doc forces it |
| F5 | **Frame fixed at 66 BPM** | tempo 66 (y 89), non-vocal 6.2% (y 30.5%), intro 4 bars (y 13) | 3 tool: default 66 + down-only search + 20% share cap |
| F6 | **Chorus lifted** | +2 st (y -5) | 2 docs: the "lift the chorus" line survived 0.2.19 |
| F7 | **Uniform form** | 24/24 lines exactly 5 bars; no interlude | 3 tool: the grid is a fixed 5 after 0.2.20 |

F1, F2 and F3 cover most of what the owner calls "monotony"; F4 is the main
textural difference; F5 is the frame. F6 and F7 are secondary.

## 3. Constraint arithmetic (computed, no runs)

Window for these lyrics: 210-265 s. Share cap: 20%. 24 lines, 342 syllables.

| tempo | bars/line | vocal bars | instrumental to reach 210 s | duration | share | admissible |
|---:|---:|---:|---:|---:|---:|---|
| 66 | 5 | 120 | 0 (+8 furniture) | 218-233 s | 6.2% | yes (current) |
| 66 | 6 | 144 | 0 | 262 s + 8 = 270 s | 0% | **over max** |
| 72 | 5 | 120 | 8 | 213 s | 6.2% | yes |
| 80 | 5 | 120 | 20 | 210 s | 14.3% | yes |
| 89 | 4 | 96 | 60 | 210 s | 38.5% | no (cap) |
| 89 | 5 | 120 | 36 | 210 s | 23.1% | no (cap 20%) |
| 89 | 6 | 144 | 12 | 210 s | 7.7% | yes (but 2.4 syl/bar) |

`y` itself sits at 30.5% non-vocal, so **the tool cannot emit y's frame with the
current 20% cap**. Minimal corrections to admit a y-like frame:

- **C1 (screening, no code):** a `form_plan` (164 bars, ~110 vocal, ~54
  instrumental, 89 BPM in the brief). A form plan wins and the window is
  reported, not enforced, so tempo, grid and share are all free.
- **C2 (one constant):** `SHARE_MAX` 0.20 → 0.25 plus `89 BPM` in the brief:
  120 vocal + 36 instrumental = 210 s at 23.1%, close to y.
- **C3 (grid):** 6 bars per line + 89 BPM: no cap change, but 2.4 syllables per
  bar and no instrumental, i.e. further from y than C2.

## 4. Experiments (2 runs: A + B)

Measurement for both: `python3 sessions/from_the_end/measure.py
<run>/04_song.abc --report <run>/05_song.report.json --validation
<run>/06_song.validation.abc --out <run>/metrics.json` (the skill's own
inspector; `measure.py` adds whole-song bar-rhythm counts). Raw numbers:
`demo_a/metrics.json`, `demo_b/metrics.json`.

### A — screening, blind to y (`demo_a/`, run 1)

Inputs `demo_a_brief.txt` (style line + `, 89 BPM`) and `00_form_plan.json`
(164 bars = 110 vocal + 54 instrumental). Hard gates clean; 89 BPM, 164 bars,
221 s (inside 210-265), non-vocal 32.9%. Screen: **2 of 6** (longest run 10.45 s
<= 20; rest 0.413 >= 0.20). Fails: repeat 0.082 (<0.25), step 0.778 (>0.65),
ins_under_vocal 0.836 (>0.50), distinct rhythms 23 (<25).

- **F5 frame: fully moves.** tempo 66 -> 89 (y 89), bars 128 -> 164 (y 164),
  non-vocal 6.2% -> 32.9% (y 30.5%).
- **F3 breathing: closes.** longest run 53.64 -> 10.45 s (y 12.98), rest
  0.103 -> 0.413 (y 0.401).
- **F1 regularity: partial.** dominant bar rhythm 66.7% -> 29.1% (y 14.9%),
  distinct 13 -> 23 (y 56*). Still fails the 25-rhythm screen.
- **F2 scale walk: barely.** step 0.860 -> 0.778 (y 0.394), repeat
  0.038 -> 0.082 (y 0.443).
- **F4 texture: barely.** ins_under_vocal 1.000 -> 0.836 (y 0.053).

### B — guidance from y (`demo_b/`, run 2, because A passed 2/6)

Same brief/form plan plus `y/y.abc` and "read y for shape and delivery; do not
copy its notes, intervals or rhythm". Hard gates clean; 89 BPM, 164 bars, 221 s.

| metric | y | v0.2.20 | A | B |
|---|---:|---:|---:|---:|
| repeat | 0.443 | 0.038 | 0.082 | 0.072 |
| step | 0.394 | 0.860 | 0.778 | 0.691 |
| longest run | 12.98 s | 53.64 s | 10.45 s | 29.33 s |
| rest | 0.401 | 0.103 | 0.413 | 0.361 |
| ins_under_vocal | 0.053 | 1.000 | 0.836 | 0.000 |
| ins_active | 0.256 | 1.000 | 0.890 | 0.311 |
| distinct rhythms | 56* | 13 | 23 | 13 |
| dominant rhythm | 14.9% | 66.7% | 29.1% | 30.6% |
| non-vocal | 30.5% | 6.2% | 32.9% | 34.1% |

B closes **F4** (instrument steps aside: 0% under vocal, 31.1% active vs y
25.6%) and improves step to 0.691, but loses A's breath gain (run 29.33 s) and
does not move F1/F2. B is not a copy of y (repeat 0.072 vs 0.443; distinct 13
vs 56). Screen on B: 2 of 6. Protocol says stop.

\*MAP's original count was 35 distinct / 17-of-83 dominant; the same
inspector-side count gives y 56 and v0.2.20 13. The canonical metric is
`references/metrics.md:86`: distinct `(type,duration)` patterns ÷ **sung vocal**
bars. A is below 25 under it (23). Counting instrumental bars too would give A
26, but that is not the metric and F1 is explicitly about vocal bars.

## 5. Verdict

**The constraints explain F5, not the score.** The 66-BPM default plus the 20%
non-vocal cap are why v0.2.20 is fixed at 128 bars / 66 BPM / 6.2% non-vocal.
The existing `--form-plan` route plus `89 BPM` in the brief frees the frame with
**no code change**: A lands on 164 bars / 89 BPM / 32.9% non-vocal / 221 s, and
also closes F3. But with the same free frame, F1, F2 and F4 do not close
(A: distinct 23, step 0.778, ins_under 0.836); B closes F4 only, by example,
and costs F3. So no single constant change is shown to close the 7.5 -> 9 gap.
C (`SHARE_MAX` 0.20 -> 0.25 + `89 BPM`) was **not run**: A failed the 3/6 screen,
so the protocol routes to B and stops, and there is no measurement that moves
to justify the constant.

Smallest verified change: **run instruction, not code** — put `89 BPM` in the
brief and use a form plan (or expose the same choice). It buys F5 + F3. The
residual F1/F2 needs a craft/example change (reciting note + per-line rhythm
variety), which B shows is not supplied by the y example alone.

Incidental: the inspector's DURATION line compares 221 s to the legacy 188 s cap
because the form-plan report stores the window under `duration.window` but no
`max_seconds` (`validate_and_inspect.py:637-666`); both composers ignored it and
kept 221 s, so it did not change either seed. Not part of the score verdict.

Seeds to listen to: **demo_a** (frame + breath) and **demo_b** (instrument
steps aside), each against y.

## 6. Out of scope

- No new threshold, band or gate (owner's charter).
- No copying y's notes; success is measured on a fresh run.
- No fix without a measurement that moves.
