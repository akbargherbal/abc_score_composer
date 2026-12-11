# Plan: abc-score-writer 0.2.12 → 0.2.13

**Audience:** an AI coding agent working in a clone of
`https://github.com/akbargherbal/abc_score_composer.git` (start commit `e9fbba8`, v0.2.12).
**Verifier:** `verify_plan.py` (delivered next to this file; read-only; never ship it inside the `.skill`).
**Status:** approved by the user in principle (session 5). Stage 3 needs a second approval (see 3A).

---

## 0. How to use this plan

1. Do the stages **in order**. Each stage ends with a verifier command. Do not start the next stage until it prints `0 FAIL`.
2. Work on a branch `plan/v0.2.13`. One commit per numbered task, message `S<stage>.<task>: <what>`. Do not push.
3. **No threshold nudging.** If a check outside this plan fails (for example a good score still shows a style line after the listed changes), **STOP**. Write down the file, the metric and the value, and report it. Do not move a number to make it pass. The user dislikes "patching mentality": the aim is root causes.
4. **Keep three things separate** in every note, commit message and doc you write: (a) measured facts, (b) unknowns, (c) judgments that belong to the user.
5. The user is **not a musician**. Any musical word you put in a doc, flag text or changelog gets a plain-language explanation the first time it appears.
6. Write reports and docs in Markdown.
7. **Do not change** these tools: `bar_sum`, `syl_mismatch`, voice alignment, skeleton syllable slots. Do not edit any `.abc` fixture. Do not delete fixtures `07-score.txt`, `11-score.txt`, `16-score.txt`.
8. If a task tells you to edit a test, add a row to the **test-change log** (§7). A test edit without a row is a violation.

## 1. Facts, unknowns, user decisions

**Measured (session 5, read-only, on the unmodified repo):**

| Fact | Value |
|---|---|
| Baseline test suite | 170 tests, OK, 2 skipped |
| Good set (16 scores) exit codes | all exit 0, plain and `--strict` |
| Craft layer flags | 13 of 16 (clean: g06, g13, g14) |
| Whole compact card shows a style line | **16 of 16** (chord, range, pace or step lines add to the craft ones) |
| step_ratio | good 0.366–0.560, weak 0.817–0.903 (no overlap) |
| repeat_ratio | good 0.315–0.443, weak 0.016–0.061 (no overlap) |
| Current bands | `step_ratio_max` 0.55 (below two good scores), `repeat_ratio_min` 0.25 (already inside the gap) |
| Contour overlap | mostly measures how many distinct 3-move patterns a score has; shuffling the move order inside a line barely changes it on good scores (observed 0.21–0.42 vs shuffled 0.21–0.36); correlation with the repeated-note share is −0.91 |
| Agent 01's 0.83 overlap | did print, as `VARIETY (info)`; it never reaches `flags` by design |

**Unknown (do not claim these):** whether v0.2.12 still produces the stepwise, no-repeat output the six v0.2.8 scores show; how the agent reacts to a style flag on a good score; whether the four-bar chunking affects contour overlap; why g07 has a 41-bar verse (one extra full bar).

**User decisions (binding):**
1. Skeleton line length: the agent picks from a **range** (e.g. 3–6 bars); the compiler does the counting.
2. Inspector verse-bar check: informational on external ABC; the compiler's check stays for skeleton-generated scores.
3. Rewrite the separation test around a metric that measures the real defect (step and repeat).
4. The 16 good scores are a **must-pass set**. The duration cap may be made more lenient.
5. Fixtures 07, 11, 16 are retired (skip them; keep the files).
6. Long notes: measure in **seconds**, cutoff **1.0 s**. Chord floor, range, `ins_under_vocal`: **advisory only**. Step upper bound: **inside the gap** (midpoint). *(Delegated to the planner by the user in session 5.)*

## 2. Definitions the checks rely on

- **Must-pass set (16):** labels `s00`, `g01`…`g15`. **Weak set (6):** `a01`…`a06` (agent output from v0.2.8, rated mediocre).
- **Clean card** for a score means all of:
  - `python3 scripts/validate_and_inspect.py <abc>` exits 0 and so does `--strict`; JSON `ok` is true; abc2midi has no errors or warnings.
  - JSON lists `craft.flags`, `variety_flags`, `pace_flags`, `target_deltas`, `flags`, `errors`, `warnings` are all empty.
  - The first card line contains `CRAFT OK` and `TARGET matches profile`, and no later line starts with `CRAFT (info)`, `TARGET`, `VARIETY (info)`, `PACE`, `DURATION`. Lines starting `INFO` are allowed.
  - **Assumption to confirm with the user:** `band_flags` and `diagnostics` appear only under `--verbose` and are not part of "clean". They are not changed by this plan.
- **Advisory** means: the value is still measured and shown in JSON (`target_compare`) and under `--verbose`, but it is not in `target_deltas` and not on the default card. Mechanism that already exists: `compare(..., actionable=False)` in `scripts/validate_and_inspect.py` (~line 727).

## 3. Stage 0: fixtures and baseline (no behaviour change)

**Goal:** the 22 scores live in the repo as read-only fixtures, and a baseline is recorded.
**Needs from the user:** the three attachments `score.abc`, `good_abc.zip`, `6_mediocre_abc_scores.zip`. If they are not in the sandbox, ask for them explicitly, once.

| Task | Action |
|---|---|
| S0.1 | Create `tests/fixtures/good/` with `s00.abc` (= `score.abc`) and `g01.abc`…`g15.abc` = the files of `good_abc/` **in sorted filename order**. Create `tests/fixtures/weak/` with `a01.abc`…`a06.abc` = `v028_claude_01..06_song.abc`. Copy bytes unchanged. |
| S0.2 | Create `tests/fixtures/FIXTURES.md`: the mapping table below, who rated what (user rated all 16 good ones 8/10 or better; weak ones are v0.2.8 agent output), and the retirement of 07/11/16. |
| S0.3 | Commit. Change nothing else. |

Mapping for `FIXTURES.md`:

| label | original file | label | original file |
|---|---|---|---|
| g01 | 05ded404-a6b0-4380-9147-2c256ed32a31.abc | g09 | 72283fe1-2b5f-4268-bd72-5442484204e1.abc |
| g02 | 100eb2ec-8574-43b7-9067-4bc816d28f50.abc | g10 | 8ea19939-73b9-49f7-a9c9-654837016d23.abc |
| g03 | 1c04c6a7-8936-41c8-908e-6fe05b9a01b8.abc | g11 | 99dd0dab-38a5-48cf-b97b-c5d4d9e06f8a.abc |
| g04 | 272ac238-23d6-4d57-a35c-f0b53049e9d9.abc | g12 | a5ef80bd-c453-4e19-8f40-b960da341296.abc |
| g05 | 28df4f0d-1d66-45b1-8766-d457cc45da48.abc | g13 | c54d343c-2884-4fd3-947a-cb3dbda1fec8.abc |
| g06 | 51aa3856-0b16-42cc-ac94-32f17b557eff.abc | g14 | e4a4138a-ff90-4a1c-9103-18a8e41ca3f6.abc |
| g07 | 57012957-7e5f-4d68-9a74-965b8f811e43.abc | g15 | f59546b6-afa8-4139-a1b2-a3f9a6160f23.abc |
| g08 | 6fce90eb-5e78-42cc-a418-a2e00d347d03.abc | s00 | `score.abc` |
| a01–a06 | `v028_claude_01..06_song.abc` | | |

**Evidence / acceptance:** `python3 verify_plan.py --stage 0 --originals <folder with the attachments>`
→ S0.1–S0.3 `PASS`, S0.4 shows only `tests/fixtures/` paths (test suite is checked from Stage 1 on).

## 4. Stage 1: remove the false alarms on the must-pass set

**Goal:** all 16 good scores have a clean card (§2), without moving any threshold. Root causes are in the left column of each task.

**Task S1.0 (write the gate first, expect it red).** Create `tests/test_must_pass_set.py`: for each of the 16 good fixtures (use `subTest`), run the inspector as `tests/test_roundtrip.py::_inspect` does, and assert every bullet of "Clean card" in §2. Run it: it must **fail** on the unmodified code (this proves the test can detect the problem). Commit the red test.

| Task | Root cause (measured) | Change |
|---|---|---|
| **S1.1 Long notes in seconds** | A "beat" is whatever the transcriber's tempo says: 4/4 files write ordinary 0.5 s notes as one beat, 2/4 files write them as half a beat, so 17–27% of notes count as "long" in ten 4/4 files. In seconds all 16 are at or below 4.6% (at 0.75 s). | In `scripts/craft_checks.py`: rename threshold `long_note_beats` → `long_note_seconds` (value `1.0`) in `DEFAULTS` and in `assets/craft_thresholds.json`. A note is long when `float(ev["dur"]) * 60.0 / tempo >= th["long_note_seconds"]`, the same `dur_beats × 60 / tempo` conversion the very-short-note check already uses. Move the `tempo = float(tempo or …)` line (~line 311) to the top of `analyse_craft` so it exists before first use. Apply at the four sites that read the old key (~lines 155, 160, 302, 314: long share, long bars, `line_ends_not_held`, `section_end_not_held`). Change the flag text from "held for a beat or more" to "held for 1.0 s or more" (read the value from `th`). Leave `long_note_share_max` (0.10) unchanged. Update `references/metrics.md` row for the key. |
| **S1.2 Line lengths** | For ABC without a compiler report, "line length" is how many bars the transcriber wrote on one text line. All 29 odd lines in the good set sit next to a meter change, a short bar or a section label. The code contradicts its own comment (`unusual = … and not all(b == 1 …)` still flags). | `scripts/craft_checks.py` ~line 232–234: flag only when `compiler_report` is present (`if bad_lengths and compiler_report:`). Delete the `unusual` variable and fix the comment. Keep `metrics["line_lengths"]` in the JSON. |
| **S1.3 Verse bars** | The mod-4 check runs on source-line chunks; meter-break bars add odd lengths (the recurring "41 bars" is a 40-bar verse plus one extra bar). | `scripts/craft_checks.py` ~line 220: raise the "not whole bayts" flag only when `compiler_report` is present. Otherwise record `metrics["verse_bars_off_grid"] = [{"section": …, "bars": …}]` (JSON only). Do **not** touch `bad_verse_bars` in `compile_abc.py`. |
| **S1.4 Advisory target deltas** | Bands for chords, range, leap, `ins_under_vocal`, contour came from four takes of one poem (effective n = 1 song). Pace uses syllable counts that are only *estimated* when there are no lyrics. | In `scripts/validate_and_inspect.py`: pass `actionable=False` to `compare()` for `range`, `leap`, `ins_under_vocal`, `chords`, `contour`; pass `actionable=pace.get("source") in ("report", "w:")` for `syl/s` (as `s/line` already does). In the `pace_flags` block (~lines 538–550) emit the syl/s flag only when `pace["source"]` is not `"estimated"`. Do **not** edit `assets/target_profile.json` in this stage. |
| **S1.5 Wording** | `SKILL.md` §3 tells the agent "Patch the form first" when a style check fires, so a wrong flag still steers the agent; §5 says to "fix them". | Reword `SKILL.md` §3 and §5: a style flag is a prompt to look, not an order; only hard gates and `TARGET edited` / `DURATION` must be fixed. Keep the `--strict` description accurate. |

**Evidence / acceptance:**

```bash
python3 -m unittest discover -s tests -q          # OK, no new skips
python3 verify_plan.py --stage 1                   # 0 FAIL
```

Expected: `S1.6` PASS for all 16 scores; `S1.7` PASS; `S1.8` PASS (the six weak scores still show both a step and a repeat delta); `S1.1e` PASS (only the long-note key changed in `craft_thresholds.json`).

**STOP and report if:** any good score still shows a style line (name the metric and value, as in the verifier output); or a test outside §7's list fails.

## 5. Stage 2: detect the real defect

**Goal:** the checker separates the 16 good scores from the six weak ones on step and repeat, with one number that has a stated origin.

| Task | Change |
|---|---|
| S2.1 | In `assets/target_profile.json` set `bands.step_ratio_max.max` to the **midpoint of the measured gap**, rounded to 2 decimals: `(0.560 + 0.817) / 2 = 0.69`. Rewrite its `why` to say: derived from the 16 good fixtures (max 0.560) and six v0.2.8 agent fixtures (min 0.817); the old 0.55 came from four takes of one poem and flagged two good scores; provisional. Leave `repeat_ratio_min` (0.25): it already lies in the gap (0.061 < 0.25 < 0.315). |
| S2.2 | Create `tests/test_separation.py`. It measures step and repeat on the 22 fixtures and asserts: (a) the groups do not overlap; (b) the two bands lie strictly inside the gaps; (c) no good score has a step or repeat entry in `target_deltas`; (d) every weak score has both. The test must read the fixtures at run time, with no hard-coded numbers. Docstring: fixtures 07, 11, 16 were retired by the user. |
| S2.3 | Remove `test_craft_separates_good_from_bad_fixtures` from `tests/test_roundtrip.py` (it relied on retired fixtures and on the verse-bar flag). Leave a one-line comment pointing to `tests/test_separation.py`. Log it in §7. |
| S2.4 | Add a CHANGELOG known-limitation line: `scripts/measure_targets.py` would regenerate `step_ratio_max` from the LoRA takes and overwrite S2.1; do not re-run it without re-applying the fixture-derived value. |

**Evidence / acceptance:** `python3 verify_plan.py --stage 2` → `0 FAIL` (includes all of Stage 1). Key lines: `S2.2`, `S2.3`, `S2.5` (only `step_ratio_max` changed), `S2.6b` (value equals the midpoint), `S2.7`, `S2.8`, `S2.10`.

**Caveat to state in the changelog:** the six weak scores are from v0.2.8. The bands are provisional until fresh output exists (Stage 3C).

**Release point:** after Stage 2 passes, do Stage 5 (version 0.2.13). Stage 3 ships later as 0.2.15.

## 6. Stage 3: generation design (needs a second approval)

**Why:** `intake_lyrics.py::est_bars_for` gives every line 2 bars (8 syllables or fewer) or 4 bars, so the skeleton, not the agent, sets line length. Six v0.2.8 agent scores: 138 of 138 sung lines were exactly 4 bars. This is a root cause of the uniform output.

**3A: design document only. No code.** Create `docs/design_line_length_range.md` with exactly these `##` sections (the verifier checks the titles):
`Current behaviour`, `Proposed behaviour`, `Who counts the bars`, `Validation of lengths`, `Verse and section totals`, `Craft check changes`, `Tests that will change`, `Must-pass set impact`, `Open questions for the user`.
It must answer: where the range lives (skeleton field names); what the agent writes in `fill.json`; which module counts bars and which hard gate rejects out-of-range lines; whether skeleton verses must still be a multiple of 4 bars (decision 2 keeps the compiler check for skeleton scores; say what it becomes once lengths vary); how `line_bars_allowed` follows the range; which golden tests (`tests/fixtures/golden_0_2_8`, `test_defaults_golden.py`) change and why; proof the 16 stay clean.
**Acceptance:** `python3 verify_plan.py --stage 3a` → `0 FAIL`.
**STOP.** Give the user the design doc and wait for approval. Do not write code for 3B before that.

**3B: implement the approved design.** Acceptance (manual until the verifier is extended as part of 3A approval): all Stage 1 and 2 checks still pass; a skeleton built with a 3–6 bar range compiles; a line outside the range is a hard error; every test change is in §7; golden files are regenerated only with a reviewed diff.

**3C: measure, do not tune.** Needs **fresh output**: ask the user for at least three scores produced by the new skill. Report, per score: step ratio, repeat ratio, histogram of line lengths in bars, bar totals per section. Say whether step and repeat fall on the good side of the Stage 2 bands. These are measurements for the user to judge, not pass/fail criteria. If they land in the weak range, report that; do not edit thresholds.

## 7. Test-change log (fill in as you go)

Allowed edits are listed here. Anything else that fails: STOP.

| Test | Expected action | Reason | Done (commit) |
|---|---|---|---|
| `tests/test_roundtrip.py::test_craft_separates_good_from_bad_fixtures` | remove; replaced by `tests/test_separation.py` | retired fixtures; depended on verse-bar flag | 73b12a6 |
| `tests/test_target_fixtures.py` (lines ~46, ~58 look for "held for a beat") | update the expected text, and re-check what the fixture really shows in seconds; if the assertion was about a flag that no longer fires, rewrite the test to assert the new behaviour | flag text and unit changed (S1.1) | a71b5ea |
| `tests/test_roundtrip.py` (compiled example, `long_note_share <= 0.10`) | should still pass; confirm the compile path uses the real tempo (compile call passes no `tempo=`, so it relies on `report["meta"]["tempo"]`) | S1.1 | a71b5ea (passes; now measures 1.0 s) |
| `tests/test_check.py::HoldBandTests` (both tests) | give the synthetic report `tempo: 60` so one beat is 1 s; keep the 12.5% expectation | long-note unit changed (S1.1) | 6a7fcc0 |
| `tests/test_check.py::InfoCountTests::test_held_and_unheld_line_ends_are_counted` | same: `tempo: 60` where the test means "held for one beat" | S1.1 | 6a7fcc0 |
| `tests/test_flag_locations.py::test_rhythm_and_long_note_flags_name_bars` | assert the long-note flag is gone and its bars stay in `flag_locations` | the agent fixture's 1-beat notes are 0.65 s at 93 BPM (S1.1) | 6a7fcc0 |
| `tests/test_flag_locations.py::test_no_info_line_when_there_are_no_hits` | the "held" fixture uses 2-beat notes (`D8`) | 1 beat at 74 BPM is 0.81 s, under the 1.0 s cutoff (S1.1) | 6a7fcc0 |
| `tests/test_target_compare.py::test_reference_is_clean_and_candidate_shows_deltas` | assert `chords` is advisory: present in JSON and `--verbose`, absent from the card | S1.4 | 6a7fcc0 |
| `tests/test_target_compare.py::InfoCardTests::test_style_flags_are_printed_as_info` | the agent fixture now prints `VARIETY (info)` only; assert no `CRAFT`/`PACE` info line and that their values stay in JSON | S1.1 made its long-note flag go away, S1.4 made estimated pace advisory | 6a7fcc0 |
| `tests/test_target_fixtures.py::test_profile_regenerates_from_fixtures` | rename to `..._except_step_band`; compare the regenerated profile after removing `step_ratio_max`, and assert the shipped band names its fixture provenance | S2.1 makes the shipped band derived from the 22 rated fixtures, so `measure_targets.py` intentionally no longer reproduces it | 8a42520 |

## 8. Stage 4: deferred (do not start)

- **Pace** on estimated syllables: Stage 1 stops it from flagging; real checking needs lyrics for the 15 good scores. Entry condition: the user supplies lyrics.
- **Duration cap** (`0.371 s/letter × letters`, +10%): rejects the real 3:35 track of `score.abc` even with tolerance. Only runs with a compile report, so no bare score is affected today. Options to discuss once lyrics exist: cap only the sung part, use the corpus p95 (269.6 s for `score.abc`), or make it advisory when pace passes.

## 9. Stage 5: release 0.2.13 (after Stage 2)

| Task | Action |
|---|---|
| S5.1 | `VERSION` → `0.2.13`. |
| S5.2 | `CHANGELOG.md`: new top entry `## 0.2.13` with sections *Fixed* (S1.1–S1.5, each with its measured root cause), *Changed* (S2.1), *Test changes* (copy of §7), *Known limitations* (S2.4; weak set is v0.2.8; chord/range advisory). Mention `long_note_seconds` and `actionable`. |
| S5.3 | `PROGRESS.md`: tick this plan's stages. |
| S5.4 | Package `dist/abc-score-writer-0.2.13.skill` and `.zip` (byte-identical), with the same file layout as `dist/abc-score-writer-0.2.12.skill` (inspect with `unzip -l`): top folder `abc-score-writer/`, same file set. Use the repo's current files; the plan's new test fixtures go in if `tests/` is packaged. |

**Evidence / acceptance:** `python3 verify_plan.py --stage 5 --originals <attachments>` → `0 FAIL`.

## 10. Verification by the user's assistant (afterwards)

Run from the repo root of the agent's branch, with the attachments available:

```bash
python3 verify_plan.py --stage all --originals <folder with the three attachments>
git diff --stat e9fbba8..HEAD
git diff e9fbba8..HEAD -- assets/ SKILL.md references/
```

The verifier prints one `PASS`/`FAIL`/`SKIP`/`INFO` line per check and exits non-zero on any `FAIL`. Then read the diff for what the verifier cannot see: wording of flag text and docs, the §7 log, commit messages (facts vs unknowns vs judgments), and that nothing in "Do not change" (§0.7) was touched.

| Stage | Verifier IDs |
|---|---|
| 0 | S0.1–S0.4 |
| 1 | S1.1a–e, S1.2, S1.3, S1.4, S1.5a–b, S1.6 (×16), S1.7, S1.8 (×6), S1.9, S1.10 |
| 2 | S2.1–S2.11 |
| 3A | S3A.1–S3A.3 |
| 3B, 3C | manual (see §6) |
| 5 | S5.1–S5.6 |

## 11. Not changed by this plan (on purpose)

`band_flags` and `diagnostics` (verbose only); `phrase_break_beats` (still beat-based); intake `targets` for skeleton scores (`vocal_span` 24 and friends); the contour-overlap check (kept informational: it measures note variety more than contour); `repeat_ratio_min`; the long-note share ceiling (0.10); all hard gates.
