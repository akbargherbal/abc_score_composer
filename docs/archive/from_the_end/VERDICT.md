# VERDICT — from_the_end, round 2

Date 2026-12-07. Branch `session/from-the-end`, commit `8c02e54`, skill
v0.2.20. Evidence: `sessions/from_the_end/round1/`, measurements in `LOG.md`.
No run was made in round 2.

## Settled

| # | question | verdict | evidence |
|---|---|---|---|
| F5 | Does the tool's frame explain the 66 BPM / 128 bar / 6.2% shape? | **Yes.** A form plan + `89 BPM` produces 164 bars / 89 BPM / 32.9-34.1% non-vocal with no code change. | A and B reports; `LOG.md` §1.1 |
| F1 | Is the one-bar-rhythm monotony imposed by the frame? | **No.** Freeing the frame moves it only 13 -> 23 distinct (y 56), and still below the 25 screen. | A metrics |
| F2 | Does the skill/documentation forbid recitation and note repetition? | **No.** `vocal_craft.md` teaches both and was read in full in A, B and y-hat; A's brief also said "do not loop one template". Repeat stays 0.07-0.08 vs y 0.443; step 0.69-0.78 vs 0.394. | transcripts; `LOG.md` "Challenged" |
| F3 | Is the long unbroken run a fixed tool effect? | **No.** 53.6 s (v0.2.20) -> 10.5 s (A) -> 29.3 s (B). The free frame closes it; the y reference reopens it. | A/B metrics |
| F4 | Is "instrument never rests" a fixed tool effect? | **No.** 100% (v0.2.20) -> 83.6% (A) -> 0% under vocal (B). It tracks the reference, not the tool. | A/B metrics |

## Rejected hypothesis

**"Guidance placement: the composer never read `vocal_craft.md`."**
Rejected. All three transcripts show a full read before the fill (A
16:02:32, B 16:07:32, y-hat msg 4-5). Adding an explicit "read this first"
line to a composer that already read it is a salience nudge, not the
single-variable experiment PLAN_NEXT §3 describes. It is not run.

## What the numbers support

1. The frame is the one confirmed tool cause (F5). It travels through the
   existing `--form-plan` route plus a BPM in the brief. No patch is needed
   to get it.
2. F1 and F2 are not explained by the frame or by missing guidance. With the
   frame free and the craft document read, the model still writes a
   scale-walk with low repetition and 13-23 bar rhythms.
3. F3 and F4 are guidance-sensitive and trade off against each other when
   `y.abc` is in context. Neither is a stable tool defect.

## Final (owner decision, 2026-12-07)

The owner dropped Step 3: the guidance-placement treatment is invalid, so
there is no run. Consequence, per PLAN_NEXT Step 5:

- **No 0.2.21.** No file under `SKILL.md`, `scripts/`, `references/` or
  `assets/` was edited and nothing is committed to `main`.
- **The tool is not the obstacle for F1/F2.** The frame is confirmed as the
  cause of F5 and travels through the existing form-plan route plus a BPM in
  the brief; the remaining gap is the composer's choices of rhythm and
  contour.
- **`vocal_craft.md` existed, was read in full in A and B, and was not
  enough.** It is recorded here so the topic is not re-opened without a new,
  different treatment.
- **"Ceiling" is scoped.** Within the tested charter (same model, no new
  text, no new threshold, two runs), no remaining treatment moves F1/F2. This
  is not a claim that a stronger model would fail; that is an owner decision
  and has not been measured.
- **Judge signals conflict.** A quick Suno render preferred B; after the
  preset C unification a second listen preferred A and called B crowded. Both
  are unblinded and one composition per condition. No run instruction is
  formalised; a second composition pair would be needed to attribute either
  preference.

## Not claimed

- Not a general claim about other models or other briefs. The evidence covers
  `deepseek/deepseek-flash#low`, this brief and two runs.
- No new threshold, band or gate is proposed. No file under `SKILL.md`,
  `scripts/`, `references/` or `assets/` was edited.
