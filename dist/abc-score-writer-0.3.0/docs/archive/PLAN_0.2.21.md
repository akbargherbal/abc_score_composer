# Implementation Plan — 0.2.21 fixes

**Date:** 2026-12-08  
**Status:** ready to execute  
**Base:** `p0/charter-fix` at `2ab6a5e`  
**Worktree:** `/home/akbar/Jupyter_Notebooks/OpenCode/abc-score-writer-p0`  
**Skill version:** 0.2.21 (no bump)  
**Package revision:** r2.4  
**Merge:** `main` receives a fast-forward from `p0/charter-fix`; no new branch.

---

## 0. Decisions locked

- Skill version stays **0.2.21**. No 0.2.22.
- Fixes are committed on `p0/charter-fix`; no new branch or worktree.
- `main` (`ec8de83`) is an ancestor of `p0/charter-fix`; merge with
  `git merge --ff-only p0/charter-fix`.
- `session/from-the-end` stays separate. Do not merge it.
- Template revision becomes **r2.4**; the zip is updated in place.
- Out of scope: `place_ins` refusal, `plan_rhythm` generator, band retuning,
  T3/T4 as defaults, changing the golden example texture.

---

## 1. Baseline

Verified on `p0/charter-fix`:

- `python3 -m pytest -q` → **243 passed, 3 skipped**.
- Worktree clean except untracked `runs/` (ignore; do not commit).
- Do not edit the 0.2.20 checkout at
  `/home/akbar/Jupyter_Notebooks/OpenCode/abc_score_composer`.

Before each commit: run the focused tests, then the full suite.

---

## 2. Commit 1 — inspector references and rest ratio

**Message:** `fix(inspector): profile bands are references; add sung rest ratio`

### G1 — profile is a reference, not a target

Files:

- `scripts/validate_and_inspect.py`
- `references/metrics.md`
- `tests/test_target_compare.py`
- `tests/test_separation.py`
- `tests/test_must_pass_set.py`
- `tests/test_metrics_doc.py`

Changes:

1. **Do not load the LoRA profile by default.**
   - `build_report(... target_profile_path=None)` loads only when the caller
     passes a path.
   - CLI help: `--target-profile` is an opt-in reference for the reviewer.
   - Intake's own use of `target_profile.json` for defaults/progression is
     unchanged; this is about the inspector's bands.

2. **All profile comparisons are non-actionable.**
   - `target_compare` entries keep `"actionable": False` for compatibility.
   - Remove the stale comment claiming they are "actionable on the default
     card"; they never were on the default card.

3. **Separate the two lists.**
   - `reference_deltas`: text list of profile comparisons, filtered by
     `meta.flag_exceptions` (so `ACCEPTED` still suppresses a repeated
     question).
   - `target_deltas`: **only** owner `meta.targets` failures. If no owner
     target fails, it is `[]`.
   - Keep `target_compare`, `target_loaded`, `bands`, and `band_flags` for
     tooling/JSON consumers.

4. **Verbose wording.**
   - Replace `TARGET (profile) ...` with:
     `REFERENCE (profile, n = 4; context only) ...`
   - Print owner failures as:
     `TARGET (owner) ...`
   - Non-actionable profile lines no longer carry the ambiguous `(info)`
     suffix; the header itself says "context only."

5. **Strict behavior unchanged.**
   - `--strict` still fails only on owner `meta.targets` (and the existing
     `craft` opt-in), never on profile references.

Expected JSON shape:

```json
{
  "target_loaded": false,
  "target_compare": [],
  "reference_deltas": [],
  "target_deltas": []
}
```

With `--target-profile assets/target_profile.json`:

```json
{
  "target_loaded": true,
  "target_compare": [{"metric": "step", "actionable": false, "...": "..."}],
  "reference_deltas": ["step 0.84 > 0.69; bars=..."],
  "target_deltas": []
}
```

### G2 — sung rest ratio

Files:

- `scripts/validate_and_inspect.py`
- `references/metrics.md`
- `tests/test_metrics_doc.py` (or a focused test module)

Changes:

1. Compute `rest_ratio_sung`:
   - `sung_bars = [b for b in v_bars if bar_has_notes(b)]`
   - `sung_total = sum(bar_total_beats(b) for b in sung_bars)`
   - `sung_rest = sum(bar_rest_beats(b) for b in sung_bars)`
   - `rest_ratio_sung = sung_rest / sung_total` when `sung_total > 0`.
2. Add it to `metrics` next to `rest_ratio`; no band, no target, no flag.
3. Verbose: print both, e.g.
   `rest 0.13 (all bars) / 0.03 (sung bars)`.
4. `references/metrics.md`:
   - `rest_ratio`: "Share of all beats in the Vocal voice that are rest,
     including whole-bar rests in instrumental-only bars."
   - Add `rest_ratio_sung`: "Share of beats that are rest in bars with at
     least one vocal note." Source: derived; no band.
5. Tests:
   - `assets/example_song.abc`: all ≈ 0.287, sung ≈ 0.109.
   - `tests/fixtures/target/agent/bear_agent_4-4_93bpm.abc`:
     all ≈ 0.308, sung ≈ 0.169.
   - Assert both keys exist and match within 0.005.

### Test updates for G1

- `tests/test_target_compare.py`: `inspect()` passes
  `--target-profile assets/target_profile.json` for profile tests. Add a test
  that the default run has `target_loaded == False` and empty lists.
- `tests/test_separation.py`: pass the profile explicitly; assert
  `reference_deltas` carries step/repeat for weak scores, and
  `target_deltas` stays empty unless owner targets exist.
- `tests/test_must_pass_set.py`: pass the profile to the JSON run; assert
  `reference_deltas == []` and `target_deltas == []` for good scores.
- `tests/test_target_compare.py::test_accepted_style_flag_suppresses_delta`:
  assert `reference_deltas` drops the accepted metric and `flags` contains
  `ACCEPTED`.

### Acceptance

- Default run on the two delivered scores: `target_deltas == []`.
- With `--target-profile`: `reference_deltas` has the four lines
  (step/repeat/rest/rhythm_variety) for both runs; `target_deltas == []`.
- `--strict` exit codes unchanged.
- `rest_ratio` / `rest_ratio_sung` match the table below.

---

## 3. Commit 2 — fill delimiter and cue headers

**Message:** `fix(fill): accept bar delimiter; merge cue headers`

### G4 — `author_fill.py` bar delimiter

Files:

- `scripts/author_fill.py`
- `tests/test_author_fill.py` (create if absent, or extend the current fill test)
- `SKILL.md` (one sentence about `--merge` and `ins`)

Design:

- Accept `|` as an explicit bar boundary in a line string.
- A `|` is legal only when the current bar is exactly full (`pos == 0`,
  after the bar advanced). Otherwise:
  `[bad_fill] <line>: bar delimiter inside <section> bar N at beat X`.
- An empty segment between two delimiters, or a leading/trailing empty
  segment, is an error naming the bar.
- Too many segments → `[bad_fill] <line>: line has N bars, skeleton has M`.
- Do not write `|` into the fill cell; it is a boundary token only.
- Existing strings without `|` keep byte-identical behavior.
- `sung_groups` already skips `|`; keep that guard.
- **Do not add `ins` authoring in this commit.** `--derive-syl` still writes
  `voc`/`syl`; document that `--merge` preserves `ins`/`ch` from an existing
  fill.

Tests:

- `"1:1 | b2:1"` → two cells.
- `"1:0.5 b2:0.5 | 1:1"` → two cells.
- `"1:1.5 | b2:0.5"` → error "bar delimiter inside bar" (not `ValueError`).
- `"1:1 || b2:1"` → empty-bar error.
- `"| 1:1"` → empty-bar error.
- `"1:1 | b2:1 | 1:2"` with two skeleton bars → too-many-bars error.
- `"1:1"` with two skeleton bars → existing "stops before bar" error.

Acceptance:

- Reproduce the delivered `voc`/`syl` from the kurd/nahawand `lines.json` by
  inserting `|` at every 2-beat boundary; compare with the delivered fill.
- No raw `ValueError` reaches the user.

### G5 — cue header merge

Files:

- `scripts/intake_lyrics.py`
- `tests/test_intake.py` or the current intake test module

Design:

- In the header loop, if `current` exists, has **no lyric lines**, and the new
  header's `known_kind(...) is None` (an arrangement cue such as
  "distorted guitar swell"):
  - append the new header's name (and its bracket cues) to `current["cues"]`;
  - do **not** create a new section;
  - continue reading following lyric lines into `current`.
- If the new header is a known kind (`Verse`, `Chorus`, `Instrumental`, ...),
  keep the normal behavior: start a new section.
- Keep the existing post-parse unknown-kind rule for genuinely empty unknown
  sections (`[End]`, `[Fin]`).
- Emit a visible notice for any section that still has zero lyric lines
  (e.g. `section verse_3 has no lyric lines`), so it is not silent.

Tests:

- Fixture: `[Verse 3]` + `[distorted guitar swell]` + 8 lyric lines →
  one `verse_3` section, 8 lines, `cues` contains "distorted guitar swell",
  no `distorted_guitar_swell` section, no empty section.
- Fixture: `[Instrumental]` with no lyrics followed by `[Verse]` → the
  instrumental section remains a section (known kind).
- Fixture: two known headers with no lyrics between them → an empty section
  remains and the notice appears.

Acceptance:

- Run intake on the kurd `prompt.txt`: sections are intro, verse_1, verse_2,
  verse_3 (8 lines + cue), outro; no 38-bar `distorted_guitar_swell` section.

---

## 4. Commit 3 — craft example and documentation accuracy

**Message:** `docs(craft): respondent texture example; fix duration and test refs`

### G3 — texture example

Files:

- `references/vocal_craft.md`

Changes:

1. Add a short **Instrument texture (reference)** section:
   - instrument is a respondent, not a bed;
   - in a sung bar it may rest, or answer in the rest at the bar's end;
   - it speaks in vocal gaps;
   - a pad is a choice, not the default;
   - `call_response` and `ins_under_vocal` are references, not orders.
2. Add a 2-bar example showing `voc` + `ins: "rest"` in the first bar and
   `voc` ending in `r:1` + `ins: "r:1 5:1"` in the second.
3. Add one sentence to the existing worked bayt:
   "The `ins` line here demonstrates bar-filling grammar, not the reference
   texture; see Instrument texture above."
4. Do **not** change `assets/example_fill.json` or `assets/example_song.abc`
   in 0.2.21. No golden churn.

Acceptance:

- The note and the new section are present.
- No code or fixture changes; `example_song.abc` metrics unchanged.

### G6 — accuracy fixes

Files:

- `references/metrics.md`
- `scripts/compile_abc.py`
- `SKILL.md`

Changes:

1. **DURATION wording.** In the "Hard gates and context" section, remove
   "and the lyric `DURATION` window" from the blocking list. Keep
   `DURATION unrepresentable`. Add: "The lyric window is a reference; see
   Duration window."
2. **`predicted_seconds`.** In `compile_abc.py`, when copying the intake
   `duration` block:
   - preserve the intake value as `intake_predicted_seconds`;
   - set `predicted_seconds = round(bar_cursor * beats_per_bar(meter) * 60 / Q, 1)`;
   - set `duration["tempo"] = Q`;
   - keep `grow`, `tempo_auto`, and the rest of the intake metadata for
     provenance.
3. **Dangling `tests/` references.** In `SKILL.md:55`, replace
   `tests/fixtures/form/` with a pointer to
   `references/blueprint_schema.md`. In `references/metrics.md:5`, refer to
   "the source repository's test suite" instead of a path the packaged skill
   does not ship.
4. **`--merge` note.** In `SKILL.md` section 2, add one sentence:
   "`--derive-syl` writes `voc` and `syl`; pass `--merge` to keep `ins`/`ch`
   from an existing fill."

Tests:

- Compile `assets/example_blueprint_skeleton.json` + `example_fill.json`:
  `predicted_seconds` equals `bars × beats × 60 / Q`; `intake_predicted_seconds`
  is present.
- `test_metrics_doc` still passes after the doc row changes.
- `test_skill_md_contract` word budget stays under 1050.

Acceptance:

- The delivered kurd/nahawand scores report 253.3 / 255.8 s (not 228 / 243).
- No dangling `tests/` paths in `SKILL.md` or `metrics.md`.

---

## 5. Commit 4 — release metadata

**Message:** `release: 0.2.21 changelog and dist`

Files:

- `CHANGELOG.md`
- `VERSION` (confirm `0.2.21`)
- `SKILL.md` frontmatter (confirm `0.2.21`)
- `assets/craft_thresholds.json` (confirm `0.2.21`)
- `dist/abc-score-writer-0.2.21.zip`
- `dist/abc-score-writer-0.2.21.skill`
- `README.md` if it states a version/tests count

Changes:

1. Add the `0.2.21` changelog section covering:
   - the P0 charter fix already on the branch (demote taste checks, SKILL
     rewrite, tests);
   - the four fix groups in this plan;
   - the test count.
2. Build the dist pair using the same packaging convention as 0.2.20.
3. Verify `VERSION`, `SKILL.md`, and `craft_thresholds.json` all say 0.2.21.
4. Do not tag or push until the merge is green.

---

## 6. Merge and template

### Merge

1. In the P0 worktree: full `python3 -m pytest -q` green.
2. Commit all four groups on `p0/charter-fix`.
3. In the 0.2.20 checkout:
   - resolve the uncommitted deletion on `session/from-the-end`
     (`sessions/from_the_end/bug_reports/session-e90aa765-...json`);
   - `git checkout main`;
   - `git merge --ff-only p0/charter-fix`;
   - `git push origin main`.
4. `main` is now 0.2.21 with the fixes. No merge commit.

### Template r2.4

1. Rebuild `abc-debug-template-0.2.21.zip` from the r2.3 template tree with
   the fixed `p0/charter-fix` skill.
2. Set `PROVENANCE` to `r2.4`; update the `sha256` in
   `docs/DEBUG_SESSION_TEMPLATE.md` (and any other doc that pins it).
3. Commit on `session/from-the-end`; do not merge that branch into `main`.
4. Keep the old r2.3 zip in git history; do not create a parallel file.

---

## 7. Manual acceptance table

Extract `debugging_v0221_03.zip` to a temp dir and run the fixed inspector.

| Check | kurd | nahawand |
|---|---|---|
| `target_deltas` (default) | `[]` | `[]` |
| `reference_deltas` (with profile) | 4 lines | 4 lines |
| `target_loaded` (default) | `false` | `false` |
| `rest_ratio` (all bars) | 0.128 | 0.164 |
| `rest_ratio_sung` | 0.026 | 0.018 |
| `call_response` | 1.0 | 1.0 |
| `ins_under_vocal` | 0.029 | 0.232 |
| `predicted_seconds` (compile report) | 253.3 | 255.8 |

Additional checks:

- `"1:1 | b2:1"` works; `"1:1.5 | b2:0.5"` returns `[bad_fill]`, not
  `ValueError`.
- Kurd intake: no empty `verse_3`; no `distorted_guitar_swell` section; the
  cue is attached to `verse_3`.
- `--strict` exit codes on the delivered scores are unchanged.

---

## 8. Risks and rollback

| Risk | Mitigation |
|---|---|
| G1 changes the JSON shape (`reference_deltas`) | Keep `target_compare`; document; update tests; no alias to `target_deltas` |
| Default profile off hides bands from the composer | Document `--target-profile` for the human reviewer; preflight prints a note |
| `|` edge cases | Exhaustive unit tests; clean `[bad_fill]` messages |
| Header merge heuristic | Only merge unknown-kind after a zero-line section; test known `[Instrumental]` |
| `predicted_seconds` changes report values | Update goldens/tests; keep `intake_predicted_seconds` |
| Test churn from G1 | Update `test_separation`, `test_target_compare`, `test_must_pass_set` in the same commit |

Rollback: each commit is independent; use `git revert` on the offending commit.
No merge commit exists to unwind; `main` can be reset to the previous commit if
the release is not pushed.

---

## 9. Out of scope for 0.2.21

- `place_ins.py` that refuses or writes only in gaps.
- `plan_rhythm.py` that chooses durations.
- `texture_craft.md` as a rule/obligation.
- Lowering or retuning reference bands to make output pass.
- T3 (`reference.abc` attachment) and T4 (4-bar form) as defaults; test only.
- Changing the golden example's `ins` texture (defer to 0.2.22 if desired).
- `author_fill` writing `ins` (defer; document `--merge`).
- Beat-level `ins_under_sung_note` metric (defer; current bar-level metric is
  documented).

---

## 10. Definition of done

- [ ] Four commits on `p0/charter-fix`.
- [ ] Full suite green (`pytest -q`).
- [ ] Manual acceptance table matches.
- [ ] No hard-gate regressions on the delivered scores.
- [ ] `CHANGELOG.md` and `dist/` for 0.2.21.
- [ ] `main` fast-forwarded to `p0/charter-fix`.
- [ ] Template rebuilt as r2.4 with updated `PROVENANCE` and hash.
- [ ] `session/from-the-end` remains an archive branch.
