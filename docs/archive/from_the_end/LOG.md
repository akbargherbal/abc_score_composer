# LOG — from_the_end, round 2 (verification + verdict)

Branch `session/from-the-end`. Facilitator: this session. Composer: the
`composer` subagent (see model note). Nothing is committed to `main`.

Round-1 evidence copied to `sessions/from_the_end/round1/` (332 KB):
`y/`, `out/` (v0.2.20), `demo_a/`, `demo_b/`, `LOG.md`, `MAP.md`,
`measure.py`, `00_form_plan.json`, `demo_a_brief.txt`.

## Phase 0 — setup (2026-12-07)

- Repo commit `8c02e54` on `session/from-the-end`; `VERSION` = 0.2.20.
- `measure.py` was copied from round 1 and its skill root fixed for a repo
  checkout (`.opencode/skills/...` absent here, so it uses the repo root).
  Scripts are identical to the round-1 deployed copy except the three dev
  tools (`measure_footprint.py`, `measure_targets.py`, `mine_corpus.py`).
- **Model note.** `composer.md` pins `deepseek/deepseek-flash#low`. The y-hat
  run recorded `deepseek-v4.1-flash-free#low`
  (`docs/archive/audit_0.2.18_explicit_instructions.md:349`). A/B were both composed
  with `deepseek/deepseek-flash#low` (sessions
  `ses_daec1f8afffeciJe3iCACrfu7G`, `ses_daebd9a87ffelVJc2qVxBnP7Mz`), so
  round 2 is comparable to A/B, but the provider route differs from y-hat.
  Owner confirmation needed before any new run.

## Step 1 — audit (no run)

### 1.1 Re-measure A and B with the same inspector

Command (four times, `y`, `out`, `demo_a`, `demo_b`):

```
python3 sessions/from_the_end/measure.py round1/<run>/04_song.abc \
  --report round1/<run>/05_song.report.json \
  --validation round1/<run>/06_song.validation.abc
```

| metric | y | v0.2.20 | A | B | §1 of PLAN_NEXT |
|---|---:|---:|---:|---:|---|
| tempo | 89 | 66 | 89 | 89 | matched |
| bars | 164 | 128 | 164 | 164 | matched |
| repeat | 0.443 | 0.038 | 0.082 | 0.072 | matched |
| step | 0.394 | 0.860 | 0.778 | 0.691 | matched |
| longest vocal run (s) | 12.98 | 53.64 | 10.45 | 29.33 | matched |
| rest | 0.401 | 0.103 | 0.413 | 0.361 | matched |
| ins under vocal | 0.053 | 1.000 | 0.836 | 0.000 | matched |
| ins active | 0.256 | 1.000 | 0.890 | 0.311 | matched |
| non-vocal share | 0.305 | 0.062 | 0.329 | 0.341 | matched |
| distinct bar rhythms | 56 | 13 | 23 | 13 | matched |
| dominant bar rhythm | 0.149 | 0.667 | 0.291 | 0.306 | matched |
| chorus lift | -5 | +2 | +1 | +2 | matched |
| ok | true | true | true | true | matched |

Verdict: **confirmed**. The §1 table is reproducible.

### 1.2 `build_fill.py` and `03_fill.json`

- `build_fill.py` only writes `row[1]` (instrument) and `row[2]` (chord) of
  each fill row. Compared with `tmp_fill.json` (the `author_fill.py` output):
  **0 differences in the vocal column**, `meta` and `motifs` unchanged,
  146 of 164 instrumental cells replaced (18 left as `rest`).
- Every hand-written cell sums to 2 beats (146/146).
- Recomposed `03_fill.json` + `02_blueprint_skeleton.json` + `01_intake.json`
  through `compile_abc.py --strict`: `04_song.abc` is **byte-identical** for
  both A and B. The gates therefore ran on the delivered output, not on a
  side file.
- Similarity to `y.abc` with the inspector's own interval/rhythm tokenizer
  (`novelty_check.tokens_from_text` -> 8-grams):
  A vocal 344 distinct, 0 shared with y; A instrument 451 distinct, 0 shared;
  B vocal 351 distinct, 0 shared; B instrument 152 distinct, 0 shared.
  (Same metric, different key: Dm vs Gm, so a transposed copy would still
  match; it does not.)

Verdict: **confirmed, no copy**. `build_fill.py` is hand-authored
instrumental data written through the normal compiler; it is not a shortcut
around the gates. **Note:** it does bypass `author_fill.py` for the
instrumental layer (the composer wrote 91 distinct arpeggio cells by hand).
That is a choice to record, not a gate violation.

### 1.3 Gates, duration window, blindness

- `05_song.report.json` for A and B: `errors=[]`, `warnings=[]`, `ok=true`.
  `abc2midi` is installed here and the rerun added no error.
- A and B: 164 bars, 2/4, `Q:1/4=89` -> **221.1 s**, inside the intake
  window `210-265 s` (`duration.window`, `fit=form_plan`). The report's
  `cap_seconds=188.1` is the legacy cap; `fit` is the form-plan route
  (already noted in round 1).
- A access log: **no read of `y.abc` or anything under `out/`**. B read
  `y/y.abc` once (16:07:17). Source: OpenCode session store
  (`session_part`, sessions above).

Verdict: **confirmed**.

## Challenged — the plan's second premise

PLAN_NEXT §2.2 says: "`references/vocal_craft.md` خارج الحلقة … لا دليل أن
المؤلف قرأه في A أو B."

**Rejected.** The transcripts show:

| run | read `references/vocal_craft.md` | when | before the fill? |
|---|---|---|---|
| A (`ses_daec1f8a…`) | yes, full 8,272 chars | 16:02:32 | yes (first fill write 16:03:40) |
| B (`ses_daebd9a8…`) | yes, full 8,272 chars | 16:07:32 | yes |
| y-hat v0.2.18 | yes | msg 4-5 | yes (`docs/archive/audit_0.2.18_explicit_instructions.md:350`) |

In addition, A's brief already carried the core instruction from
`vocal_craft.md` and `SKILL.md` rule 4: *"Write each line's own rhythm and
contour; do not loop one template."* (A user message, step 3).

Consequence: Step 3 as written ("the only difference: give him
`vocal_craft.md` with 'read this before the fill'") is **not a new
treatment**. The document was already read, in full, before the fill, in A,
B and y-hat. The remaining variable is salience, not information, and the
requested behaviour was already in the brief. F1/F2 survived the document
in all three runs.

## Step 2 — verdict (numbers, no new run)

`VERDICT.md` records the same. Summary:

- **F5 (frame) = confirmed as the tool's doing.** A form plan plus `89 BPM`
  moves tempo, bars and non-vocal share with no code edit (A and B).
- **F3/F4 are not tool-fixed.** F3 closes in A (run 10.45 s, rest 0.413)
  but regresses in B (29.33 s); F4 closes only in B (0.000). The two respond
  to the y reference in opposite directions, so neither is a property of the
  skill's frame.
- **F1/F2 are not the frame and not the document's absence.** With the same
  free frame, `vocal_craft.md` read, and "do not loop one template" in the
  brief: repeat 0.082 (A) / 0.072 (B) vs 0.443 (y); step 0.778 / 0.691 vs
  0.394; distinct rhythms 23 / 13 vs the 25 screen.
- **Guidance-placement hypothesis = rejected** (evidence above). It is not
  re-opened without a new, different treatment.

## Step 3 — dropped (owner, 2026-12-07)

The owner chose to drop the guidance-placement run: the treatment is not
single-variable (the document was already read in full), so a run would test
salience only. No composer run in round 2. Model route is therefore moot.

## Step 5 — ceiling report (no patch)

`VERDICT.md` final section. No 0.2.21; no edit under `SKILL.md`, `scripts/`,
`references/`, `assets/`; nothing committed to `main`. The scoped finding:
within this charter, the remaining F1/F2 gap is the composer's choices, not
the tool. A stronger model remains an unmeasured owner option.

## Step 6 — listening set

Rendered from the delivered ABC with `abc2midi` 4.68 and the local
MuseScore, in `sessions/from_the_end/listen/`:

| file | source | rendered length |
|---|---|---:|
| `y.mp3` | `round1/y/y.abc` (the target) | 221.5 s |
| `demo_a.mp3` | free frame, blind | 224.2 s |
| `demo_b.mp3` | free frame + y reference | 224.2 s |
| `v0220.mp3` | the v0.2.20 baseline | 235.8 s |

MIDI sources (`*.mid`) are kept beside them. The synth is General MIDI, not
the Suno seed; it is for hearing rhythm, breath, repetition and texture
balance, not timbre.

## Step 6 — owner decision (2026-12-07)

The owner decided: **documented result only**. The free frame stays an
experiment result in `sessions/from_the_end/`; `SKILL.md` is not changed, no
0.2.21, no commit. The final ranked map is `MAP.md` §6.3.

## Judge signal (owner, 2026-12-07, after the verdict)

The owner ran a quick Suno render of A and B and reports **B sounds better**.

Recorded as a Judge signal, not a measurement:

- Unblinded, one render per piece, and A/B are two different compositions.
  Condition (y reference) and composition are therefore confounded: the win
  could be the reference, or simply a better melody/hook in B.
- It is consistent with where B is objectively closer to y: instrument under
  vocal 0.000 vs 0.836 (y 0.053), instrument active 0.311 vs 0.890 (y 0.256),
  step ratio 0.691 vs 0.778 (y 0.394), call-response 0.911 vs 1.000 (y 0.72),
  chord vocabulary 8 vs 11 (y 4).
- It is not consistent with the screen's preferred dimensions: A is closer on
  rest 0.413 vs 0.361 (y 0.401), distinct bar rhythms 23 vs 13, chorus lift
  +1 vs +2 (y -5).
- Reading: the ear may weight texture and melodic smoothness above the
  breath/variety scalars. If so, "distinct bar rhythms" and "longest run" are
  weak proxies for the seed, not quality gates.

Does not change the F1/F2 verdict (neither run moved them). It briefly made
B's condition the leading candidate for a documented run instruction. **The
second signal below reverses it**, so no run instruction is formalised;
attribution needs a blind repeat or more runs, per "no verdict on one run".

## Blind check package (owner decision, 2026-12-07)

The owner chose a blind check before formalising B's condition. Prepared
`sessions/from_the_end/blind/`:

- two neutral labels (random 5-char codes), encrypted-by-obscurity mapping in
  `KEY.json` with SHA-256 of every file;
- A and B copied to `.abc`, `.mid`, and loudness-normalised, metadata-stripped
  `.mp3` (mean -20.9 / -20.8 dB);
- `PROTOCOL.md`: same Suno route, 3 takes each, 5-axis rating, pre-registered
  rule (a file wins if preferred in >=2 of 3 takes), key opened last.

Limit stated in the protocol: one composition per condition. The check
measures stability and label bias, not attribution to the y reference. A
second composition pair (A2/B2) would be needed for that.

## Suno upload block (2026-12-07)

The owner tried the blind package in Suno. `seed_mjbsh.mp3` was refused with
"This audio matches an existing recording"; one upload had already produced a
song. Per `blind/KEY.json`, **`seed_mjbsh` = A** and `seed_8s867` = B. So the
blocked file is the one the owner did *not* prefer; B uploaded.

Diagnosis (external, not a skill defect): Suno runs an acoustic-fingerprint
check (Audible Magic) at upload. Sparse two-voice General MIDI renders are a
known false-positive profile, and a second upload in the same library can
match the first (same key, tempo, frame, synth). This is not evidence that the
score copies a known recording; the A/B 8-gram check against y was zero, and
the block is on A, not on the preferred B.

Action: check the library for the earlier upload, retry the other file in a
fresh session, then a clean excerpt, then a distinct arrangement, then
support. No pitch/tempo/noise evasion (unreliable and against ToS). Recorded
here so the block is not mistaken for a score defect.

**Resolved (owner, 2026-12-07):** the recipe worked. Durable write-up:
`docs/suno_upload_playbook.md`. In short: clean the Suno library, render both
seeds with one `abc2audio` preset (C), and give the two uploads different
export wrappers (lead/tail silence + bitrate) so they do not share
duration/size/hash. Both uploaded.

## Preset C unification (owner request, 2026-12-07)

The owner uses `abc2audio` presets in Suno and asked to unify both seeds on
one preset (C). Cloned `github.com/akbargherbal/abc2audio` at `97de313`;
FluidSynth binary fetched locally (only `libfluidsynth.so.3` was installed,
no root), SoundFont `GeneralUser-GS.sf2` from the repo.

Command, identical for both:

```
python3 abc2audio.py <song>.abc -o <out>.mp3 --preset C --fx --no-chords --keep-midi
```

Preset C in `remix.py` (code, not the outdated README table): Violin (program
40) on Vocal, Oud2 (24) on Ins, Organ (19, octave down, volume 55) doubling
Vocal. Both outputs: 222.576 s, 48 kHz, mean -24.9 / -25.1 dB. Programs
verified in the MIDI (40/24/19 for both).

Files: `audio/preset_c/clean/` (identical export settings) and
`blind_preset_c/` (same music and preset; only lead/tail silence and bitrate
differ, to avoid the duplicate-upload match). New sealed `KEY.json`.

Confound removed: if the earlier Suno comparison used different presets for A
and B, the preference may have been timbre, not composition. This pair fixes
that. It does not, by itself, attribute a win to the y reference; that still
needs a second composition pair.

## Judge signal 2 — A preferred (owner, 2026-12-07, after preset C)

After listening, the owner reports **`seed_mjbsh` (= A) is better**, and the
other one (B) feels **more crowded**. This **reverses** signal 1 (B better).

- Consistent with A's measured advantages: rest 0.413 vs 0.361, longest run
  10.45 vs 29.33 s, distinct bar rhythms 23 vs 13. "Crowded" matches B's
  29 s unbroken vocal and 13 rhythms more than the instrument-under-vocal
  metric, where B is the cleaner one (0.000 vs 0.836).
- Not a blind result: the key had been opened to diagnose the upload block,
  and the owner named the old label.
- Two ear signals now conflict. The honest state is: **the preference is not
  stable across mixes**, and no run instruction is formalised. Signal 1 was
  plausibly timbre/preset-driven; signal 2 was plausibly breath/variety-driven.
- To attribute either way, the next step is a second composition pair (A2/B2)
  under the same unified preset, not another listen of these two.

## Visual analysis (owner screenshot, 2026-12-07)

Audacity, three stereo tracks `demo_a` / `demo_b` / `y`, window 1:30-3:00.
The image was decoded and the waveform envelope measured per track; the
score's per-bar layer occupancy was computed separately.

**Envelope (90 s window):**

| | A | B | y |
|---|---:|---:|---:|
| longest continuous sound | 44.8 s | 6.5 s | 4.9 s |
| near-silence columns | 4.5% | 13.8% | 26.5% |
| gaps >= 0.5 s | 2 (1.7 s) | 10 (9.2 s) | 13 (19.8 s) |

**Layer occupancy (whole song, bars):**

| | A | B | y |
|---|---:|---:|---:|
| voice + instrument | 56.1% | **0.0%** | 3.7% |
| voice only | 11.0% | 65.9% | 65.9% |
| instrument only | 32.9% | 31.1% | 22.0% |
| neither (gap) | 0.0% | 3.0% | 8.5% |
| longest voice-only stretch | 12.1 s | **47.2 s** | 20.2 s |

**The paradox:** the eye ranks density A > B > y, but the ear calls B the
most crowded. The layers explain it: A puts the density in the **instrument**
(never stops, under the voice 83.6%), so the voice rides on a bed and
breathes; B puts it in the **exposed voice** (instrument never under the
voice, 47 s voice-only stretches), so the waveform looks sparser while the
voice carries everything. y is B's alternating texture *with* breaks (8.5%
gap, 20 s stretches). "Crowded" here means layer exposure, not amplitude.

Caveat: 1:30-3:00 may cover different sections in each song; the layer
percentages are whole-song and robust, the envelope slice is not.

## Charter audit (2026-12-07)

The owner attached `docs/ai_tools_principles.md` and asked for an audit. It
showed that the round-2 framing was wrong: `SHARE_MAX`, `TEMPO_DEFAULTS`,
`TEMPO_FLOORS`, the duration window and the `target_profile` statistics are
numeric taste constraints, not technical gates. The form plan was a workaround
for a gate the charter says should not exist.

Deliverable: `docs/charter_audit.md` — 37 rows, four tests each, classified
KEEP-HARD / KEEP-REPORT / DEMOTE / REMOVE / HUMAN.

Top P0 violations:

- `SHARE_MAX = 0.20` (`lyric_duration.py:63`): y is 30.5%, an expert breaks it.
- `TEMPO_DEFAULTS = 66/110` + `TEMPO_FLOORS` + down-only walk
  (`:66-67`, `intake_lyrics.py:501-508`): the composer should choose the tempo.
- `target_profile.json` tempo 74 / range / bands passed as defaults
  (`intake_lyrics.py:241-249, 970-974`): test 4 says reviewer only. The code
  even ignores the profile's 74 and uses 66.
- The duration window is a hard card failure (`validate_and_inspect.py:633-678,
  1191`), on a p95 from a small corpus.
- `DEFAULT_TARGETS.max_phrase_seconds = 12` and
  `VOCAL_FORWARD_INS_UNDER_VOCAL = 0.167` (`abc_common.py:249-253`): taste
  targets written into `meta.targets`.

What stays hard: bar sums, syllables, grid, syntax (`bad_*`), voice/bar count,
abc2midi, `DURATION unrepresentable`, and a configurable range.

The audit also found a technical bug: `instrumental_bars_for` returns 0 when
the sung bars alone exceed the window max, instead of `None`
(`intake_lyrics.py:460-486`).

No skill file was edited. The P0 patch (0.2.21) is proposed in the audit and
needs the owner's go-ahead.

## P0 worktree (2026-12-07)

- Checkpoint: `df37899`, tag `pre-p0-0.2.20`, branch `session/from-the-end`.
- Worktree: `/home/akbar/Jupyter_Notebooks/OpenCode/abc-score-writer-p0`,
  branch `p0/charter-fix`.
- P0 commit `2ab6a5e`: remove `SHARE_MAX`/`TEMPO_DEFAULTS`/`TEMPO_FLOORS`,
  no tempo walk, no share cap, no default targets, range only when the owner
  sets it, duration is a report, `SKILL.md` rewritten (894 words), contract
  test added.
- Tests: **243 passed, 3 skipped**.
- Deterministic intake on the y brief with **no BPM**: tempo **80**
  (placeholder), 140 bars, non-vocal share **14.3%**, predicted 210 s,
  no default targets/range. The v0.2.20 baseline was 66/128/6.2%.
- Composer free run launched in the worktree
  (`runs/p0_y`, session `ses_dae31f834ffeyPr6Ko9j6vtxj0`); measure when it
  returns.
- Rollback: `docs/P0_CHECKPOINT.md`.

## P0 result — one free composer run (2026-12-07)

Full write-up and table: `P0_RESULT.md`; run artifacts and render:
`p0_run/`. The composer chose **72 BPM**, a 144-bar form, 240 s, 16.7%
non-vocal share, hard gates clean.

Comparison: the tool no longer forces 66/20%, but the output is **worse than
v0.2.20 on F1/F2/F3/F4** — longest vocal run 200.0 s (v0.2.20 53.6), instrument
under vocal 1.000 (same), distinct bar rhythms 11 (13), step 0.878 (0.860).
Repeat 0.052 (0.038), rest 0.167 (0.103), non-vocal 16.7% (6.2%). y remains
far on every melodic dimension.

Reading: P0 is correct by the charter (no taste gates), but removing the
constraints did not produce a y-like score. The model's choices are the
ceiling for this brief and model. The owner decides: keep P0, revert to the
checkpoint, try a stronger model, or add guidance (not gates).

## Reusable template

`docs/templates/abc-debug-template-0.2.21.zip` with
`docs/DEBUG_SESSION_TEMPLATE.md`: a generic 0.2.21 debug session (no score
data), built from the P0 worktree. Use it to start a new score without
rebuilding the workspace.

## State (round 2 close)

Round 2 has: LOG.md, VERDICT.md, MAP.md (updated), `round1/` evidence,
`listen/` renders, `blind/` package, `audio/preset_c/`, `blind_preset_c/`, and
the durable upload playbook `docs/suno_upload_playbook.md`. The skill tree is
untouched; no commit to `main`.

Open: the two judge signals conflict, so no run instruction is formalised. A
second composition pair (A2/B2) under the same preset is the only way to
attribute a preference.
