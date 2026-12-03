# abc-score-writer: implementation plan, 0.2.9 to 0.2.12

Planning session, 30 Nov 2026. Basis: the v0.2.8 zip and the decision log. I read code; I did not re-run the audit's behavioral reproductions.

## 1. Checked against the source

Every code and SKILL.md cite in the decision log held. Four places where the source changes the plan:

1. **Breath default is not 1.0 everywhere.** The compiler uses `min(1.5, beats*0.5)` for sadr and `min(2.0, beats*0.5)` for ajuz (`compile_abc.py:731,733`). 1.0 is right for 2/4 only; in 4/4 v0.2.8 uses 1.5 and 2.0. So `meta.breath_beats` unset must mean v0.2.8 behavior, not 1.0, or 4/4 output changes.
2. **Breath rule and `breath_space` gate are one code path.** The value built at `:722-733` is passed as `required` to `ensure_breath` (`:735`), which raises `breath_space` at `:318` from the same number. One edit feeds both; there is no second gate to change. The CRAFT breath check (`craft_checks.py:237-240`; floor `craft_thresholds.json:31`, duplicated in `craft_checks.py:29`) is separate and advisory; any `breath_beats >= 0.5` cannot trip it. For planning this settles open question 1: 0.5 is allowed as a real compiled value.
3. **`--ins-under-vocal` collides with `TARGET edited`.** `ins_under_vocal` is already a `meta.targets` key (`validate_and_inspect.py:827-833`; intake writes it at `intake_lyrics.py:739` for vocal-forward styles). A value added later in fill meta differs from `meta.intake_targets` and trips `TARGET edited`. The new flag must write both.
4. **Decision log is inconsistent on the long-note flag.** Section 3 puts the reworded flag text in 0.2.12; sections 2 and 4 bundle it with the hold band in 0.2.11. This plan ships text and band together in 0.2.11.

Constraints found in the tree:

- **Footprint guard.** `measure_footprint.py:84-100` counts SKILL.md, `blueprint_schema.md` and the example files as mandatory reading: 30,904 B now against a cap of 31,005 B (baseline 26,605 + limit 4,400, `:36-37`). Headroom is 101 B. Over the cap it prints GUARD FAIL and exits 1 (`:338-341`). `vocal_craft.md` and `metrics.md` are not counted. Rule for every release: recipes go to `vocal_craft.md`; SKILL.md gets one-line pointers paid for by deleting duplicates (`SKILL.md:186` repeats `:18` and `:146`). If a release must exceed the cap, raise `MANDATORY_GROWTH_LIMIT` in the same commit and say so in the CHANGELOG.
- **Test runner.** No pytest; run `python3 -m unittest discover -s tests -p "test_*.py"` from the skill root. Baseline in this sandbox: without abc2midi 16 failures and 4 skips; after `apt-get install abcmidi`, 127 tests OK, 2 skipped (ABCJS\_DIR/node, corpus). `README.md:172` says 125; leave it.
- **Metrics doc test.** `test_metrics_doc.py` compares rows in `references/metrics.md` that cite `craft_thresholds.thresholds.*` with the JSON. Every new threshold needs a matching row in the same commit.
- **Interlude workaround.** `bad_verse_bars` fires only for `kind: verse` (`compile_abc.py:680`; `blueprint_schema.md:48`); intake maps interlude/break/instrumental to `interlude` (`intake_lyrics.py:80`).

## Evidence from the six uploaded scores

All six are hard-gate clean (abc2midi OK, no errors, CRAFT OK). I read files 01-03 as Run A rounds 1-3 (L:1/32, 72 BPM) and 04-06 as Run B rounds 1-3 (L:1/16, 73 BPM), from the headers and the chord drift; please confirm. The two reviewer-pasted ABCs have still not arrived.

| Measure | A1 | A2 | A3 | B1 | B2 | B3 |
| --- | --- | --- | --- | --- | --- | --- |
| Long-note share (1 beat or more) | 0.05 | 0.04 | 0.03 | 0.09 | 0.07 | 0.04 |
| Step ratio (target max 0.55) | 0.84 | 0.82 | 0.82 | 0.90 | 0.88 | 0.89 |
| Repeat ratio (target min 0.25) | 0.02 | 0.05 | 0.06 | 0.03 | 0.02 | 0.02 |
| Notes under 0.15 s | 0 | 60 | 0 | 0 | 0 | 0 |
| Rests after a note that are 1 beat | 26/26 | 26/26 | 22/26 | 28/28 | 24/28 | 24/28 |
| Line ends with a held last note (rough count) | 0/25 | 0/25 | 0/21 | 0/27 | 23/23 | 18/23 |
| Ins under vocal (cap 0.167) | 0.125 | 0.125 | 0.125 | 0.152 | 0.152 | 0.152 |

What it changes in the plan:

- **T4 (Kurd progression).** A1, B1 and B2 use the major A (B1 and B2 also Am7). Both runs then moved off it: A2 and A3 use only Dm Eb Gm C Bb F; B3 swaps A for Asus4 and adds Eb. Candidate Kurd default: Dm Eb Gm C Bb F. Replicated in two runs; reviewers should confirm it.
- **P1 (breath).** Every rest after a note is exactly 1 beat, except four longer instrumental gaps (3 beats in A3, 5 beats in B2 and B3). That matches the fixed compiler value; these files carry no evidence about a shorter breath.
- **P3 (hold band).** Long-note share never exceeds 0.10 and falls round by round in both runs, so the ceiling did not cause the drift and no band value can be derived. The agent prompt (D7) is the lever. P3 ships text and key only.
- **I3 (very short notes).** Only A2 has any: 60 of 388 notes (15.5%) at 0.104 s. A1 and A3 carry L:1/32 yet by my count hold nothing under 0.25 beat, so allow\_1\_32 was probably set but unused (unverified).
- **I1, I2 (held ends).** Run B went from no held line ends in B1 to all of them in B2 (most in B3) after review; Run A never did. That is a real before-and-after pair for the new flags.
- **I4 (demotions).** Step and repeat flags fire in all six scores and the values barely move across rounds, so patching never cleared them. Variety flags fired only in A1.
- **P4.** Ins under vocal is below the 0.167 cap in all six; no evidence for the flag, so it stays P2.

## 2. Releases at a glance

| Release | Theme | Changes | Output vs 0.2.8 by default |
| --- | --- | --- | --- |
| 0.2.9 | Docs, agent prompt | D1-D7 | Identical (text only) |
| 0.2.10 | Capabilities | T1-T4 | Identical, except Kurd default chords (T4; `--generic-progression` restores) |
| 0.2.11 | Taste parameters | P1-P4 | Identical (every parameter unset or equal to old value) |
| 0.2.12 | Inspector rebalancing | I1-I4 | Same ABC; card gains info lines, loses some fix-me flags |

Each release: bump `VERSION` and `SKILL.md:3`, add a CHANGELOG entry, tag `v0.2.x`, ship `abc-score-writer-0_2_x.zip`. Never changed in any release: `bar_sum`, `syl_mismatch`, `range`, `grid`, `bad_verse_bars`, `breath_space`, abc2midi errors, representability gate (only message text may change).

## 3. Release 0.2.9: docs and agent prompt

All P0, risk none, no code path changes, rollback is reverting the text, no LLM/code shift. SKILL.md net size must be 0 B or less.

| ID | Problem and change | Files | Acceptance |
| --- | --- | --- | --- |
| D1 (C2) | Sanctioned overrides are scattered, so the never-edit rule reads as absolute. Keep `Never edit song.abc`. Add one line listing `syl`, `meta.allow_1_32`, form plan and `--recompose`, `meta.flag_exceptions`; detail in `vocal_craft.md`. Delete the duplicate at `:186`. | `SKILL.md:18,184-186`, `vocal_craft.md` | grep finds the list and the never sentence; footprint guard passes |
| D2 (C4, B10) | `bad_verse_bars` offers no way out; both runs found the interlude kind by trial. Add the recipe (short non-bayt passage: kind `interlude` or `bridge`, or a form plan); error text names it; code and condition unchanged. | `compile_abc.py:680-686`, `blueprint_schema.md:186`, `vocal_craft.md` | `test_form_plan.py`: a 6-bar `verse` still raises `bad_verse_bars` with `interlude` in the message; a 6-bar `interlude` section with syl compiles (check this on a fixture before relying on it) |
| D3 (C14, B3) | Two-round stop reads as a hard stop. Add one clause at `:23-25`: it applies to chasing style metrics; a new reviewer request or a hard-gate failure starts a new round. | `SKILL.md:20-25` | grep; footprint |
| D4 (B12) | `pickup` is a leading instrumental bar, not a vocal anacrusis. Say so; true vocal pickup stays P2, out of scope. | `blueprint_schema.md:124,135`, `vocal_craft.md` (code read-only: `intake_lyrics.py:638-640`) | `test_form_plan.py`: `pickup:1` adds one leading bar with no syl |
| D5 (B11) | Notice implies `--recompose` alone de-duplicates. Reword: `--recompose X` gives its own bars and syl; then write different voc/ins rows for them. | `validate_and_inspect.py:977-981` | `test_recompose.py` text assertions updated; message still names `--recompose` |
| D6 (B5) | `pace_fix` says add bars or set `tempo <= N` (`abc_common.py:269-271`); SKILL.md says patch the form, not the tempo. Default proposal: keep code and tests (`test_pace.py:29,46,64` assert `tempo <= 73`); change SKILL.md to patch the form first, lower tempo only if the brief does not fix it. If you prefer the opposite, edit `pace_fix` and those three assertions instead. | `SKILL.md:133-134` | `test_pace.py` green and unchanged |
| D7 (C9/B1, C12, C18) | Agent behavior, not skill. Prompt block in Appendix A; it lives outside the zip. | agent prompt | measured by regression arm B1 (section 8) |

## 4. Release 0.2.10: missing capabilities

**T1. `scripts/author_fill.py` (C16) - P1, risk low.**

- Problem: both agents wrote their own fill builder (about 6 lost calls in Run A, 1 in Run B).
- Change: input is JSON `{line id: degree string}` (voc only). The script cuts each string into the skeleton bars that own the line (via their `syl` ranges) where cumulative beats equal the bar length, emits `[voc, "rest"]` rows in section order, and with `--merge fill.json` keeps existing `ins`, `ch`, `syl` and meta. `--breath` leaves the compiler's required trailing rest at each line's last bar (reads `meta.breath_beats` once P1 ships). A note crossing a bar line is an error naming the bar (use `~`). A bar that carries two lines is an error pointing to hand-written rows (v1 limit).
- Files: new `scripts/author_fill.py`, new `tests/test_author_fill.py`, one-line pointer in SKILL.md section 2 (paid for by trimming).
- Acceptance: (a) rebuild `verse_1` from `assets/example_fill.json` into line strings, run the script, JSON equals the original rows; (b) bar-crossing note exits non-zero naming the bar; (c) output passes `compile_abc.py --check` on the example skeleton with 0 errors.
- Tokens/code: moves bar splitting and JSON assembly from LLM to code. Default equals 0.2.8: yes (opt-in script). Rollback: delete script and pointer.

**T2. Line-length outlier info (C7) - P2, risk low.**

- Problem: 18- and 11-syllable lines printed without a warning.
- Change: in the intake table printer, one `INFO` line per line 4 or more syllables from the median, capped at 6 lines; optional `outliers` key in `intake.json`. Locate the printer with grep before editing.
- Files: `intake_lyrics.py`, `tests/test_intake_kinds.py`.
- Acceptance: a fixture with one 18-syllable line among 11s prints the INFO; a uniform fixture prints nothing; exit code and skeleton unchanged.
- Tokens/code: adds a few words to intake output only when triggered. Default equals 0.2.8: yes (output identical when no outlier). Rollback: delete the print.

**T3. `REUSE HINT` advisory (C8) - P2, risk low (noise).**

- Change: after intake, print `REUSE HINT chorus_2.L3 repeats chorus.L3` for lines whose tashkeel-stripped text matches exactly and that are not already `same_as`. No automatic aliasing. Cap at 6 lines.
- Files: `intake_lyrics.py`, `tests/test_intake_kinds.py`.
- Acceptance: fixture with a repeated chorus line under different headers prints one hint per repeat; fixture without repeats prints nothing; skeleton unchanged.
- Default equals 0.2.8: yes. Rollback: delete the print.

**T4. Kurd-aware default progression (C10, B6) - P1, risk low-medium.** The only 0.2.10 change that alters default output.

- Problem: the default order ends `Am7`, `A` (`target_profile.json:72-83`, source `goldfish_lora_2-4_74bpm.abc`, one file); `SKILL.md:79` shows the same `A`. Both reviewers rejected the major A.
- Change: `resolve_progression` (`intake_lyrics.py:554`) takes `maqam`; the profile gains `progression_by_maqam.kurd` with its own `source` and `why`; the generic list stays for every other maqam; `--progression` still wins; new `--generic-progression` restores 0.2.8. Candidate Kurd list from the six scores: Dm Eb Gm C Bb F (Run A's final set; Run B's final also adds Eb and drops the major A). Reviewers confirm it. Change the `SKILL.md:79` example so the mandatory text does not show the rejected chord.
- Files: `intake_lyrics.py`, `assets/target_profile.json`, `SKILL.md`, `tests/test_chord_profile.py`.
- Acceptance: (1) non-Kurd skeleton `ch` byte-identical to v0.2.8 (golden); (2) Kurd skeleton differs, and its default cycle contains Eb and neither A nor Am7; (3) `--progression` output unchanged; (4) `--generic-progression` equals the v0.2.8 skeleton.
- Tokens/code: none. Rollback: pass `--generic-progression`, or drop the profile key.

## 5. Release 0.2.11: taste rules as parameters

Every parameter ships unset or equal to the old value. The golden test (section 7) is the guard.

**P1. `meta.breath_beats` (C1, C3, B9) - P1, risk medium.**

- Change: number, unset means v0.2.8. When set, clamp to `[0.5, beats*0.5]`, use it for both sadr and ajuz in place of the two `min(...)` terms (`compile_abc.py:731,733`), and emit a warning when clamped. Add `breath_beats` to report meta (`:1198-1203`). Print the active value only when set, so default cards do not grow: `INFO breath 0.75 beats (meta.breath_beats; v0.2.8 default 1)` in both printers (`compile_abc.py:1321-1323`, `validate_and_inspect.py:984-992`). The `breath_space` message at `:318-319` already shows `required`, so it shows the active value.
- Files: `compile_abc.py`, `validate_and_inspect.py`, `blueprint_schema.md` (one meta row), `tests/test_breath.py`.
- Acceptance: (a) unset: compile of example skeleton+fill is byte-identical to the v0.2.8 golden; (b) 2/4 bar with a 0.75 trailing rest and no shortenable note: v0.2.8 raises `breath_space`, `breath_beats: 0.75` compiles; (c) `breath_beats: 0.25` compiles with 0.5 and a warning; (d) 4/4 with `breath_beats: 1.0` gives trailing rest of at least 1.0 for sadr and ajuz; (e) CRAFT shows no breath flag at 0.5.
- Risk: very short breaths make run-on phrases. Tokens/code: removes hand-edited breath rests. Rollback: ignore the field.

**P2. `--cadence-reserve N` (C5, C6) - P1, risk medium, default 0.**

- Change: `bar_syllable_ranges(line_id, count, bars, reserve=0)` (`intake_lyrics.py:585`; callers `:671,786,799`). The last bar of a line gives up `reserve` syllables (never below 1) to the earlier bars, middle-weighted; single-bar lines are unchanged. New CLI flag 0-2; print the value in the skeleton table when non-zero.
- Files: `intake_lyrics.py`, `tests/test_breath.py`.
- Acceptance: for every `count` 1-30 and `bars` 1-8, `reserve=0` returns exactly the v0.2.8 result (property test against a frozen copy of the old function); `reserve=1` keeps ranges contiguous, covering 1..count, with the last bar one syllable smaller when it had two or more; a skeleton with reserve 2 compiles with no `syl_mismatch`.
- The default flip is a composer decision, not scheduled (open question 2). Rollback: leave at 0.

**P3. Hold band and flag text (C12) - P2, risk medium.**

- Change: default ceiling stays `long_note_share_max` 0.10. Add `long_note_share_max_melismatic` under `thresholds` (a plain scalar, so the existing `test_metrics_doc.py` parser handles it), selected by `meta.hold_band: melismatic`. Reword the flag (`craft_checks.py:159-163`) to say which ceiling is active and that a cadence hold is fine. The six scores do not support a band value (long-note share is 3-9%, never above 0.10); reviewers' 6-8% already sits inside 0.10, so no number is chosen yet: ship the reworded text and the key with the band equal to the default (0.10).
- Files: `craft_thresholds.json`, `craft_checks.py`, `references/metrics.md` (matching row), `tests/test_check.py`, `tests/test_metrics_doc.py` (no code change expected).
- Acceptance: with the band set to 0.15 in a test config, a 12% fixture flags under default and not under `melismatic` (0.15); flag text contains the active ceiling; metrics doc test green; with the shipped value (0.10) both bands behave the same.
- Rollback: remove the meta key; default behavior is unchanged.

**P4. `--ins-under-vocal X` (C11, B7) - P2, risk low.**

- Change: intake flag, clamped 0.05-0.5, writes both `meta.targets` and `meta.intake_targets` so no `TARGET edited` fires. Unset leaves the 0.167 vocal-forward cap and DEFAULT\_TARGETS as they are.
- Files: `intake_lyrics.py` (near `:739`), `tests/test_targets.py`.
- Acceptance: with the flag, skeleton targets and intake\_targets both hold X and the inspector prints no `TARGET edited`; without it the skeleton equals the golden.
- Rollback: remove the flag.

## 6. Release 0.2.12: inspector rebalancing

Info flags only; none enters `ok` or `--strict`. All metric values in the JSON stay, so rollback is a print-class change. Success card for the example must stay at its current word count when no info flag fires (`measure_footprint.py` ok\_W, fail\_W).

**I1. `line_ends_not_held` (C13, B8) - P2.** Count of lines whose last vocal note before the breath is shorter than `long_note_beats` (1.0). Print the count only; no threshold exists yet. **I2. `section_end_not_held` (C13) - P2.** Same test on each section's last vocal note. A tonic check is a possible extension; not planned. **I3. `very_short_notes` (C15) - P2.** Count notes under 0.15 s at score tempo (`dur_beats * 60 / tempo`); new `very_short_note_seconds: 0.15` in `craft_thresholds.json` with a `metrics.md` row. At 74 BPM only 1/32 notes qualify; at 120 BPM a 1/16 does. Reuse the flag-location machinery (`test_flag_locations.py`). Real fixture: Run A round 2 (file 02) has 60 of 388 notes (15.5%) at 0.104 s; the other five scores have none. One-line doc note on `allow_1_32`.

- Files for I1-I3: `craft_checks.py`, `validate_and_inspect.py`, `craft_thresholds.json`, `references/metrics.md`, `tests/test_check.py`, `tests/test_flag_locations.py`, `tests/test_metrics_doc.py`.
- Acceptance: fixtures with and without hits (Run B round 1 versus round 2 is a real pair); no hit prints nothing; hard-gate results and exit codes identical to 0.2.11 on every existing fixture.

**I4. Demote step, repeat and variety flags to info; review patch-round cap - P2, risk medium.** This is the one loosening. All six uploaded scores raise the step and repeat flags and the values do not move across rounds, so patching cannot clear them. Change the print class (`print_compact`, `vflags` and target-delta handling in `validate_and_inspect.py`) and `SKILL.md:21,154-155` so only `TARGET edited` and `DURATION` are fix-me flags. Metrics, bands and `meta.flag_exceptions` stay. The patch-round cap gets a written recommendation from gate data (rounds to acceptance); no code change.

- Acceptance: `test_variety.py` and `test_target_compare.py` still produce the same measured numbers; only the label changes; `ok` and `--strict` results match 0.2.11 on all fixtures.
- Rollback: revert the print class.

## 7. Test strategy

**Before and after each release:** run the full unittest suite and `python3 scripts/measure_footprint.py`. Record test count, skips and mandatory bytes. Install `abcmidi` first or 14 tests fail for the wrong reason.

**New:** `tests/test_author_fill.py` (T1); `tests/test_defaults_golden.py` plus `tests/fixtures/golden_0_2_8/`. Generate the goldens from the untouched v0.2.8 tree before any edit: skeleton, `song.abc` and `song.report.json` from the example prompt, fill and form-plan fixtures, plus a Kurd and a non-Kurd skeleton. The test asserts byte-equality for every default invocation. This is the single guard for the rule that unset parameters equal v0.2.8.

**Extend:** `test_form_plan.py` (D2, D4); `test_recompose.py` (D5); `test_chord_profile.py` (T4); `test_intake_kinds.py` (T2, T3, P4); `test_breath.py` (P1, P2); `test_check.py` and `test_metrics_doc.py` (P3, I1-I3); `test_flag_locations.py` (I3); `test_variety.py` and `test_target_compare.py` (I4); `test_cost.py` (footprint). `test_pace.py` stays unchanged under D6's default proposal; `test_integration.py` runs unchanged as the smoke check.

## 8. Regression gate

**Sets:** Run A lyrics, Run B lyrics, `tests/prompts/short_kurd.txt` plus one new Kurd set. **Repeats:** at least 2 per set per arm (8 runs per arm). Same agent, model and prompt within a comparison.

**Arms:** B0 = v0.2.8 with the old agent prompt. B1 = v0.2.9 with the Appendix A prompt. Run B0 and B1 once; this separates the prompt effect from later code effects. Freeze the prompt after B1. Each later release is compared with B1, and B1 is not rerun. In 0.2.11 the prompt may mention the new parameters (as a tracked change to the frozen prompt, and the arm is then labeled with it).

**Measures:** bar-sum errors and voice-alignment errors from `song.report.json` and `--check`; rounds and tool calls to an accepted score; total tokens; blind reviewer score 1-10 (reviewer does not know the version); inspector flags that gate versus what reviewers reject.

**Pass rule (from the decision log):** no increase in validity errors; lower cost or higher reviewer score without meaningful loss on the other; if both cost and quality rise, decide consciously. With n=2 per set I would only call a win when the direction agrees in at least 3 of the 4 sets.

**Needed from you:** the two reviewer-pasted ABCs (they settle P3's band value and confirm T4's chord list), the lyric prompts for Run A and Run B (the regression sets need them to re-run intake), a second Kurd lyric set, and a blind reviewer. The six song.abc files arrived; copy them to tests/fixtures/runs/ as fixtures.

## 9. Changelog

Add a section **Rules removed or loosened** to each entry:

- **0.2.9:** none.
- **0.2.10:** none. Under **Defaults changed:** Kurd default progression (T4), reason: both reviewers rejected the major A; one-file evidence for the old order; `--generic-progression` restores.
- **0.2.11:** none. New parameters listed with their unset defaults. Long-note flag text reworded; ceiling unchanged by default.
- **0.2.12:** step, repeat and variety flags demoted from fix-me to info. Reason: both runs spent rounds on them while reviewers rejected other things. Patch-cap recommendation recorded.
- **Never changed:** the hard-gate list in section 2.

If any release exceeds the footprint cap, record the new `MANDATORY_GROWTH_LIMIT` and why.

## 10. Open questions and what I assumed

1. `breath_rest_min` 0.5 versus compiler 1.0: planned as intentional-but-unexplained; `breath_beats` accepts 0.5 as a compiled value and the JSON floor is untouched.
2. `cadence_reserve` default: stays 0 through 0.2.12.
3. Deep male to a register hint: not planned; the agent only asks (Appendix A).
4. Reviewer-edited ABCs as authority for intent: not received. T4 has a candidate chord list from the six scores for reviewers to confirm; P3's band value and any evidence for a 0.5-0.75 beat breath still wait on them. Everything else can proceed.

Not in this plan: B4 (variety metric versus word stress), a true vocal pickup, `--voice` hint, the `cadence_reserve` default flip, anything for C18 beyond the prompt.

## Appendix A. Agent prompt block (for 0.2.9, D7)

- If the brief says deep, male or female, ask the voice type once before filling. Do not turn it into an octave shift (`SKILL.md:170`).
- After intake, read the syllable table and name any line 4 or more syllables from the median before writing fill.
- CRAFT and variety flags are advisory. A flag the reviewer did not raise is not a reason to rewrite a bar.
- A reviewer-requested hold of 6-8% of notes is inside the 0.10 ceiling. Do not shorten holds below what the reviewer asked for.
- A new reviewer requirement starts a new round; the two-round stop is for chasing metrics.
