# P0 result — one free composer run (2026-12-07)

**Worktree:** `../abc-score-writer-p0`, branch `p0/charter-fix`, commit
`2ab6a5e`. **Rollback:** tag `pre-p0-0.2.20` (see `docs/P0_CHECKPOINT.md`).
**Run:** `p0_run/` (composer, session `ses_dae31f834ffeyPr6Ko9j6vtxj0`).
**Listen:** `p0_run/p0.mp3` (General MIDI render of the delivered ABC).

## What P0 removed

- `SHARE_MAX` (20% non-vocal cap), `TEMPO_DEFAULTS`/`TEMPO_FLOORS` and the
  down-only walk.
- Default targets (`max_phrase_seconds`, `vocal_forward`), and the default
  `vocal_range`.
- The duration window as a hard failure: it is a report.
- `SKILL.md` rewritten (894 words); contract test added.

## The run

No BPM and no form plan in the brief. The composer chose:

- **Tempo 72 BPM** (the skeleton's 80 was a placeholder; it changed it).
- **Form plan:** intro 18 (8 guitar + 10 sung) · verse 1 40 · chorus 10 ·
  verse 2 40 · chorus 2 10 (recomposed) · outro 26 (10 sung + 16 coda).
- **144 bars, 240.0 s**, inside the 210-265 s reference window.
- **Non-vocal share 16.7%** (24/144), under the old cap but chosen freely.
- **Hard gates:** clean (`bar_sum`, `syl`, `grid`, range not set, abc2midi
  0/0). Two non-blocking `breath_space` advisories; no hard error.

## Comparison

| metric | y | v0.2.20 | P0 free |
|---|---:|---:|---:|
| tempo | 89 | 66 | **72** |
| bars | 164 | 128 | 144 |
| duration | 221 s | 233 s | 240 s |
| non-vocal share | 30.5% | 6.2% | 16.7% |
| repeat | 0.443 | 0.038 | 0.052 |
| step | 0.394 | 0.860 | **0.878** |
| longest vocal run | 12.98 s | 53.64 s | **200.0 s** |
| rest | 0.401 | 0.103 | 0.167 |
| instrument under vocal | 0.053 | 1.000 | **1.000** |
| instrument active | 0.256 | 1.000 | **1.000** |
| distinct bar rhythms | 56 | 13 | **11** |
| dominant bar rhythm | 14.9% | 66.7% | 60.0% |
| chorus lift | -5 st | +2 | +5 |

## Reading

- **The tool no longer forces the frame.** The composer picked 72, not 66,
  and a 144-bar form with 16.7% instrumental. That part of P0 works.
- **The output did not improve.** On the dimensions the owner cares about,
  this run is **worse than v0.2.20**: a 200 s unbroken vocal, the instrument
  under every vocal bar, 11 distinct rhythms, step 0.878. The composer chose a
  continuous arpeggio bed and long vocal notes despite the craft document.
- **The constraints were not the cause.** Removing the 20% cap and the tempo
  walk did not produce a y-like score. This is the same conclusion as round 2,
  now without the tool's taste gates: **the model's choices are the ceiling**
  for this brief and model.
- **P0 is still correct by the charter.** It removes arbitrary taste from the
  tool. But it does not, by itself, make the music better. That distinction
  matters: a cleaner tool is not a better composer.

## Decision

The owner can:

1. **Keep P0** as the architecture, accept that the model is the ceiling, and
   stop adding gates.
2. **Revert P0** if the old constraints are wanted as a crutch; the checkpoint
   is one command away.
3. **Try a stronger model** with the P0 architecture; that is the only
   untested treatment that could move F1/F2/F3/F4.
4. **Add guidance/examples** (not gates) to `vocal_craft.md`; the A/B runs
   show the current model read the document and still did not apply it, so
   the expected effect is small.

Listen to `p0_run/p0.mp3` before deciding. The metrics say it is more
monotonous; the ear is the judge.
