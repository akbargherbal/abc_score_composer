# MAP: y vs v0.2.20 — the "start from the end" discovery

Status: **round 2 closed, 2026-12-07**. Two runs total (A + B); round 2 made
none. Final map and decision in §6. Branch `session/from-the-end`.
Inputs: `round1/y/04_lyrics_and_style.txt`, `round1/y/y.abc`,
`round1/out/` (v0.2.20). Metrics: `metrics/` (baseline) and
`round1/demo_{a,b}/metrics.json`.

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

---

## 6. Round 2 final — verification and decision (2026-12-07)

### 6.1 What was verified

- The §1 table reproduces exactly with the same inspector (`LOG.md` §1.1).
  A and B: 164 bars, 89 BPM, 221.1 s inside 210-265, `errors=[]`,
  `warnings=[]`, `ok=true`.
- `demo_a/04_song.abc` and `demo_b/04_song.abc` are byte-identical to a
  fresh compile of their `03_fill.json` (gates ran on the delivered file).
- `build_fill.py` changes only the instrumental and chord columns: 0 changes
  to the vocal column, 146/164 instrumental cells authored by hand, every
  cell sums to 2 beats. No 8-gram overlap with `y` in either voice (A or B).
- A never read `y.abc`; B read it once. Source: OpenCode session store.

### 6.2 The rejected premise

PLAN_NEXT §2.2 said there was no evidence the composer read
`references/vocal_craft.md` in A or B. The transcripts show a full read
(8,272 chars) before the fill in **A (16:02:32), B (16:07:32) and y-hat
(v0.2.18, msg 4-5)**. A's brief also carried the core rule: "Write each
line's own rhythm and contour; do not loop one template." Step 3 is
therefore a salience nudge, not a new treatment; the owner dropped it.

### 6.3 Ranked map

| dimension | cause | what exactly it blocks | does y pass? | cost to remove | risk |
|---|---|---|---|---|---|
| **F5 frame** | 3 tool | default 66 BPM, down-only walk, 20% non-vocal cap; cannot emit 164/89/30.5% | no by default, **yes via form plan** (window reported) | 0 code: form plan + BPM in the brief | manual step, not a default |
| **F1 rhythm variety** | 4 composer (grid contributes) | 56 distinct bar rhythms; A=23 with the frame free | yes (56) | none in code; needs composer behaviour | a gate would be a new threshold (forbidden) |
| **F2 recitation/repeat** | 4 composer | repeat 0.44 and step 0.39; A/B stay 0.07-0.08 / 0.69-0.78 | yes | none in code; doc already read | none under the charter |
| **F3 breath** | 4, guidance-sensitive | long run; A closes it, B reopens it | yes | none | not a fixed tool defect |
| **F4 instrument rests** | 4, guidance-sensitive | ins under vocal 100%; B closes it, A does not | yes | none | not a fixed tool defect |
| **F6 chorus lift** | 2 docs | y is -5 st; A/B are +1/+2 | yes (negative) | one doc line, unmeasured | y is a band outlier; no round-2 evidence |
| **F7 uniform form** | 3 tool (default grid) | 24 lines at 5 bars; A/B use 7 sections + interlude | yes | form plan | none; already demonstrated |

### 6.4 Decision (owner, 2026-12-07)

- **Documented result only.** The free frame (form plan + BPM in the brief)
  stays an experiment result in this folder; `SKILL.md` is not changed.
- **No 0.2.21**, no edit under `scripts/`, `references/` or `assets/`, no
  commit to `main`.
- F1/F2 remain the composer's choices within this charter. A stronger model
  is a new session with its own protocol, not a claim made here.
- Listening set: `listen/{y,demo_a,demo_b,v0220}.mp3` (General MIDI renders,
  for rhythm/breath/texture, not timbre).
- **Judge signals (after the verdict) conflict.** Signal 1, one quick Suno
  render, preferred B; it matched B's wins on texture (instrument under vocal
  0.000 vs 0.836), step (0.691 vs 0.778) and chord vocabulary (8 vs 11).
  Signal 2, after the preset C unification and a second listen, preferred
  **A**, and called B **more crowded**; that matches A's wins on rest (0.413
  vs 0.361), longest run (10.45 vs 29.33 s) and distinct rhythms (23 vs 13).
  Both are unblinded, one composition per condition, so neither identifies a
  cause. The preference is not stable across mixes; no run instruction is
  formalised. Recorded in `LOG.md`.

### 6.5 What would reopen it

A new treatment that is not "read the same document again": a stronger
model, a different worked example, or a different chunk of the score. Each
needs its own pre-registered single variable and a measurement that moves.
