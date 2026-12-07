# MAP: y vs v0.2.20 — the "start from the end" discovery

Status: phases 1-2 done, **0 runs spent**. Branch `session/from-the-end`.
Inputs: `y/04_lyrics_and_style.txt`, `y/y.abc`, `v0220/out/`.
Metrics in `sessions/from_the_end/metrics/`.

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

## 4. Experiments (the only runs)

- **Demo A (screening):** C1, composer blind to `y.abc`, same lyrics and style.
  Question: with the whole frame free, does the output move toward y on F1-F5?
  - moves → the frame binds; go to C2 as the minimal patch, one run.
  - does not move → run Demo B.
- **Demo B (guidance):** C1 plus `y.abc` in context, with "do not copy y's
  notes". Question: is the missing piece an example rather than a constraint?
- **Demo C (minimal patch):** C2 in the scratch worktree with the normal
  skeleton. Does it reproduce Demo A? If yes, the patch is one constant plus
  the brief.

Budget: A + one of B/C, 2 runs; C adds one. Nothing is committed to `main`.

## 5. Out of scope

- No new threshold, band or gate (owner's charter).
- No copying y's notes; success is measured on a fresh run.
- No fix without a measurement that moves.
