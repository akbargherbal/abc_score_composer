# Implementation Plan — 0.2.22 native ABC output + final stop bar

**Date:** 2026-12-09  
**Status:** ready to execute  
**Base:** `main` at `ebdc3d8` (VERSION 0.2.21)  
**Source issue:** `local_workspace/v0221/downstream_issues/abc_trunation_issues.txt`  
**Target consumer:** arabmaqamrock's YuE2 native two-voice dialect  
**Reference score:** `arabmaqamrock/scores/llm_score_writer/s2_ibn_zuraiq_song_03/s2_score_endrest.abc`

---

## 0. Decisions locked

- **Format is top priority.** This repository is the upstream of arabmaqamrock.
  The delivered `song.abc` must match the native dialect the runtime parser
  accepts.
- **The composer's creative input is unchanged.** This release changes the
  serializer, the inspector, and stop-bar handling. It adds no musical rule,
  threshold, band, or target.
- **Native layout is a hard gate for compiler output.** It is a closed
  grammar: a file either parses or it does not. See §2.
- **The final full-bar rest is a default stop bar, not a hard musical gate.**
  It is a technical tail. The compiler adds it when needed; the inspector
  excludes it from musical metrics and reports it separately. A score that
  deliberately ends on a note is not rejected.
- **The validation `.abc` keeps the current lyric-annotated layout.** It is an
  auxiliary artifact (`06_song.validation.abc`) for abc2midi/lyrics, not the
  runtime score. Only `04_song.abc` changes to native.
- **Do not import downstream's numbers.** The 3% cap, quantile, duration
  statistics, and truncation heuristic stay in arabmaqamrock. They are not
  composition rules.
- **The debug template ships with this release.** Rebuild
  `docs/templates/abc-debug-template-0.2.22.zip` from the 0.2.22 skill and
  update the template docs/hashes. This is part of 0.2.22, not a follow-up.
- **Out of scope:** downstream `TRUNC_RE`/duration-heuristic fixes; any change
  to the fill/Blueprint grammar.

### Charter alignment (`docs/ai_tools_principles.md`)

| Item | Class | Why |
|---|---|---|
| Native layout | Hard gate | Closed parser grammar, like a file format. No aesthetic exceptions. |
| Native duration set / `M:` lines / `\|` / no `]` | Hard gate | Same closed grammar. The compiler already owns notation. |
| Final stop bar | Default + soft report | A stop-signal convention, not closed grammar. The composer may still end on a note. |
| Stop bar in metrics | Excluded | It is a technical tail; counting it would create a false rest/bars signal. |
| Downstream 3% cap, quantile, truncation stats | Out of scope | Reference/detection numbers, not composition targets. |

**What the composer loses:** nothing musical. The same fill produces the same
melody, harmony, rhythm, form, tempo, and ending. It gains a one-bar silent
tail in the serialized file and a paired-group line layout.

---

## 1. Baseline

Verified on `main` at `ebdc3d8`:

- `python3 -m pytest -q` → **252 passed, 3 skipped** (abc2midi present).
- Clean tree.
- `abc2midi` available at `~/.local/bin/abc2midi` or via `ABC2MIDI`.
- The current `validate_and_inspect.py --strict` passes the v0221 kurd score;
  it does **not** enforce the native format or the final rest.

Before each commit: run the focused tests, then the full suite.

### Evidence from the v0221 issue

- `kurd_antara.abc` is 148 bars of 2/4 at ♩=80 → **222.0 s**; downstream's
  cap is `ceil(222.0 × 1.03 × 25) = 5717` frames (228.68 s).
- Vocal's last bar is `"Dm"z8` (full-bar rest). Ins's last bar is `D,8`
  (a note). The downstream final-rest warning is therefore triggered by Ins
  only.
- The strict native parser rejects the file at
  `group 1, Ins: expected V: Ins` because the compiler writes one `V:` per
  section and then several music lines. Re-chunking the same 148 bars into
  paired 4-bar lines parses cleanly.
- Three of four takes ran to ~228.7 s, i.e. the cap. The `trunc` column is the
  downstream duration heuristic, not a decoded end-token verdict. The missing
  Ins stop bar is the likely reason the model did not stop earlier; the stop
  bar is a default, not a hard musical rule.

---

## 2. Native format contract

The compiler must emit this shape for `song.abc`:

```abc
X:1
T:
M:2/4
L:1/16
Q:1/4=80
V: Vocal clef=treble name="Vocal Melody" snm="Vocal"
V: Ins clef=treble name="Ins Melody" snm="Inst."
K:Dm
% intro
V: Vocal
"Dm"z8|D8|
V: Ins
D8|Z|
V: Vocal
D8|D8|
V: Ins
Z|Z|
...
V: Vocal
Z|
V: Ins
Z|
```

Closed rules:

1. Header lines 1–8 in this order and shape: `X:1`, empty `T:`, `M:<n>/<d>`,
   `L:1/<power of two>`, `Q:1/4=<int>`, the two exact voice definitions,
   `K:`. The meter/tempo/key values vary; the field order and formats do not.
2. Each `V:` block has exactly **one** music line, ending with a plain `|`.
3. Each music line has **1–4 bars** after expanding `Z` rests.
4. Groups alternate `V: Vocal` then `V: Ins`; both voices in a group have the
   same bar count.
5. A meter change is written as an `M:<n>/<d>` field after the `V:` line, not
   inline `[M:...]`. A group contains at most one meter change, at its start.
6. Only the native duration set is used: units `1,2,3,4,6,8,12,16,24,32,48`
   at the chosen `L:`. No `7`, `14`, `15`, etc.
7. Chord symbols appear only in the Vocal voice.
8. No `]`. Every music line ends with `|`.
9. The final bar of both voices is a full-bar rest (`Z` or `z<n>`). This is
   the stop bar; it is a technical tail, not a musical requirement.

---

## 3. Commit 1 — compiler: native serialization

**Message:** `feat(compile): emit the native paired-voice layout`

### Files

- `scripts/compile_abc.py`
- `scripts/abc_common.py`

### Changes

1. **Native duration splitting.**
   - Add `NATIVE_UNITS = (48, 32, 24, 16, 12, 8, 6, 4, 3, 2, 1)` and
     `split_units_native(units)` in `abc_common.py`.
   - Greedy split into supported units; assert the sum and each part.
   - Keep `split_duration()` (abcjs) unchanged for the validation `.abc`.

2. **Two render modes.**
   - Add a `native: bool = False` parameter to `render_events()` and
     `make_tokens()`.
   - `native=True` uses `split_units_native`; `native=False` keeps
     `split_duration` for the validation body.
   - The `w:` token generation is unchanged; it depends on the fill events,
     not on the split.

3. **Native body builder.**
   - For each section, build bar-level tokens for Vocal and Ins:
     - expand `Z<n>` runs into single-bar `Z` tokens;
     - carry the bar's meter change as metadata, not as inline `[M:...]`.
   - Pair the two bar streams:
     - assert equal total bars per section;
     - start a new group when the next bar has a meter change, or when the
       current group already has 4 bars;
     - emit `V: Vocal` [`M:<meter>`] `<1–4 bars>|`
       then `V: Ins` [`M:<meter>`] `<1–4 bars>|`.
   - Emit the `% <kind>` marker once at the start of the section.
   - `body_lines` becomes the native `song.abc`. `validation_lines` stays the
     current 4-bar layout with inline `[M:...]` and `w:` rows.

4. **Final stop bar.**
   - After all sections, test the last bar of both voices after stripping
     chord symbols:
     - a full-bar rest is `Z` or `z<n>` and spans the bar.
   - If **either** voice is not a full-bar rest, append a new group:
     ```abc
     V: Vocal
     Z|
     V: Ins
     Z|
     ```
   - If **both** are already full-bar rests, do not append.
   - The stop bar is always one full bar in each voice, so the paired bar
     counts stay equal.

5. **Report additions.**
   - Keep `report["bars"]` = musical bars (unchanged).
   - Add:
     ```json
     "native": {
       "layout": "native",
       "stop_bars": 0,
       "file_bars": 148,
       "file_seconds": 222.0
     }
     ```
   - If `duration` exists, keep `predicted_seconds` as the musical duration
     and add `file_seconds` for the serialized file (including the stop bar).
   - The report must not call the stop bar a warning or an error.

6. **Validation `.abc`** stays musical (no stop bar). It is not the runtime
   deliverable and keeps its `w:` rows.

---

## 4. Commit 2 — inspector: native gate + stop-bar trim

**Message:** `fix(inspector): native-format gate; exclude the stop bar`

### Files

- `scripts/abc_common.py`
- `scripts/validate_and_inspect.py`
- `references/metrics.md`

### Changes

1. **`native_format_errors(abc_text)`** (in `abc_common.py`):
   - checks §2 rules 1–8;
   - returns a list of precise messages (`[native_format] ...`);
   - does not check the final rest here.

2. **Gate policy.**
   - If a compiler report is present (`--report`), native-format errors are
     **hard errors** in `build_report` (the compiler wrote this file).
   - Without a report (bare external ABC), they are **informational** notes,
     not failures. The skill does not edit external transcriptions.

3. **Stop-bar trim.**
   - Before section/metric computation, if the last bar of both voices is a
     full-bar rest, drop that bar from `v_bars`/`i_bars` and set
     `native_stop_bar = true`.
   - This applies to both compiler output and external ABC.
   - `metrics["bars"]` is the musical bar count; the file may be one bar
     longer.
   - The last section's bar count is also the musical count.

4. **Report/JSON fields.**
   - Add `"native": {"layout": "native"|"other", "stop_bar_trimmed": true|false}`
     to the inspector JSON.
   - `--verbose` prints one line:
     `native: layout native, stop bar trimmed` or `native: layout native, no stop bar`.
   - Do not add a gray warning to the default card.

5. **Docs.**
   - `references/metrics.md`: define the stop bar and why it is excluded from
     `bars`, `rest_ratio`, and section metrics.
   - Document that a trailing full-bar rest in both voices is treated as a
     technical tail.

---

## 5. Commit 3 — tests, example, goldens

**Message:** `test: native format, stop bar, and golden refresh`

### New tests — `tests/test_native_format.py`

- `test_compiled_example_is_native`: compile the example; run
  `native_format_errors`; assert `[]`.
- `test_note_ending_gets_stop_bar`: a 2/4 blueprint whose Ins ends on a note;
  assert the last group is `Z|` in both, `report["native"]["stop_bars"] == 1`,
  and `report["bars"]` is unchanged.
- `test_both_rest_endings_get_no_stop_bar`: a blueprint ending with rests in
  both voices; assert no extra bar and `stop_bars == 0`.
- `test_meter_change_uses_M_field`: a per-bar meter change; assert the main
  ABC contains `M:1/4` and not `[M:1/4]`.
- `test_native_durations_only`: a fill with 7/16, 14/16, 15/16 units; assert
  the main ABC uses only units from `NATIVE_UNITS` and the bars still sum.
- `test_inspector_trims_stop_bar`: inspect a compiled note-ending score;
  assert `bars` equals the musical bars and `native.stop_bar_trimmed == true`;
  compare the core metrics with the same score without the stop bar.

### Updates

- `tests/test_meter_per_bar.py`: assert `M:1/4` in `res["abc"]`, and
  `[M:1/4]` is absent from `res["abc"]` (the validation file may keep it).
- `tests/test_form_plan.py`: same `M:1/4` assertion on the main ABC.
- `tests/test_representable.py`:
  - keep the abcjs `split_duration` tests;
  - add native-split coverage;
  - make the parity test disable the native splitter too, or parameterize it.
- `tests/test_roundtrip.py`: update `test_skeleton_plus_fill_matches_example_abc`
  after regenerating `assets/example_song.abc`.
- `tests/test_integration.py`: `test_example_compiles` keeps `bars == 30`;
  add `native.stop_bars == 1`.
- `tests/test_defaults_golden.py`: update the comment; refresh the main
  `song.abc` goldens (`example`, `form`) and the form report golden. The
  validation goldens stay.

### Assets and goldens

- Regenerate `assets/example_song.abc` from
  `example_blueprint_skeleton.json` + `example_fill.json` + `example_intake.json`
  with the new compiler. It is native and has a stop bar.
- Regenerate `tests/fixtures/golden_0_2_8/example/song.abc` and
  `tests/fixtures/golden_0_2_8/form/song.abc`. Keep the validation goldens.
- Regenerate `tests/fixtures/golden_0_2_8/form/song.report.json` because the
  report gains the `native` block / `file_seconds`. The example report golden
  is read but not byte-compared; update it only if its `native` block is
  needed for the edited-target test.
- No `PROVENANCE.md` change: `example_song.abc` is not in its hash table.

### Verification

- `python3 -m pytest -q` → all pass, same skip count.
- `python3 -m unittest discover -s tests -p 'test_*.py'` if used.
- `abc2midi` reports zero errors/warnings for the native `song.abc`.

---

## 6. Commit 4 — release 0.2.22

**Message:** `release: 0.2.22 native ABC output`

### Files

- `VERSION` → `0.2.22`
- `SKILL.md` → frontmatter `version: "0.2.22"`; add a short **Output format**
  section:
  - `song.abc` is the native paired-voice layout;
  - the compiler appends a stop bar when needed;
  - the stop bar is a technical tail, excluded from musical metrics;
  - `song.validation.abc` is auxiliary, not the runtime score;
  - no new musical rule is imposed on the composer.
- `assets/craft_thresholds.json` → `"version": "0.2.22"` (no threshold change;
  update the `why` text only if it names 0.2.21 as the current card).
- `README.md` → current version, test count, and a format note.
- `PROGRESS.md` → add the 0.2.22 section with the checklist.
- `CHANGELOG.md` → add the 0.2.22 entry.
- `dist/abc-score-writer-0.2.22.zip` and `.skill`.
- `install.sh` unchanged (no new runtime script; the check lives in
  `abc_common.py`/`validate_and_inspect.py`, both installed).
- `tests/test_install.py` and `tests/test_release_versions.py` must pass.

### Release checklist

- [ ] `VERSION`, `SKILL.md`, `craft_thresholds.json` agree.
- [ ] Full suite green.
- [ ] `install.sh --smoke` green.
- [ ] `dist/` pair built.
- [ ] `CHANGELOG.md` and `PROGRESS.md` updated.
- [ ] No downstream numbers or heuristics imported.
- [ ] `docs/templates/abc-debug-template-0.2.22.zip` built and hashed.

---

## 7. Commit 5 — debug template 0.2.22

**Message:** `template: 0.2.22 native-format debug package`

The debug workspace must ship the skill it is debugging. A 0.2.21 template
would test the old serializer and miss the native-format/stop-bar behaviour.

### Files

- `docs/templates/abc-debug-template-0.2.22.zip` (new)
- `docs/templates/abc-debug-template-0.2.21.zip` (remove; git history keeps it)
- `docs/DEBUG_SESSION_TEMPLATE.md`
- `docs/TOOL_E2E_TEST_PLAN.md`
- `docs/SESSION_CONTEXT.md`
- `README.md` (template file list / current version)

### Build steps

1. Unzip the 0.2.21 template into a staging directory.
2. Rename the inner folder to `abc-debug-template-0.2.22/`.
3. Replace `.opencode/skills/abc-score-writer/` with the 0.2.22 runtime tree:
   `SKILL.md`, `VERSION`, `scripts/`, `references/`, `assets/` from this repo.
4. Keep the template-only files:
   `.opencode/agents/composer.md`, `sessions/from_the_end/` (`PROTOCOL.md`,
   `FACILITATOR_PROMPT.md`, `preflight.py`, `freeze.py`, `ask.py`,
   `snags_lint.py`), `docs/SESSION_SNAGS_TEMPLATE.md`,
   `docs/ai_tools_principles.md`, and the template `.gitignore`.
5. Update the template docs:
   - `README.md`: version 0.2.22, the native-format/stop-bar note, and what
     the debug session should check.
   - `docs/SESSION_CONTEXT.md`: 0.2.22, the upstream format/length issue, and
     the acceptance criteria the session should verify.
   - `docs/PROVENANCE.md`: 0.2.22, the source commit, the skill asset hashes,
     and the template revision.
   - `docs/charter_audit.md` / `docs/skill_md_rot_audit.md`: only if they name
     the current version or the old output layout.
6. Check the template's own checks:
   - `python3 sessions/from_the_end/preflight.py --help` (or the documented
     dry run) succeeds;
   - the skill `VERSION` inside is `0.2.22`;
   - `grep -R "0.2.21"` in the template returns only historical notes, not the
     current version or package path.
7. Zip as `docs/templates/abc-debug-template-0.2.22.zip`; record size and
   SHA-256.
8. Update the docs:
   - `docs/DEBUG_SESSION_TEMPLATE.md`: archive name, hash, size, inner folder,
     skill version, package revision, and the verification command.
   - `docs/TOOL_E2E_TEST_PLAN.md`: package line and hash.
   - `docs/SESSION_CONTEXT.md`: package reference, if present.
   - `README.md`: the template file line.

### Acceptance

- The zip contains one inner folder, `abc-debug-template-0.2.22/`.
- The skill inside is 0.2.22 (`VERSION`, `SKILL.md` frontmatter).
- The documented SHA-256 matches the built zip.
- The debug session context names the native output + stop bar, so a session
  can catch a regression.
- No stale 0.2.21 package path remains in the active docs.

---

## 8. Acceptance criteria

- The compiled `song.abc` passes `native_format_errors` with `[]`.
- The v0221-style case (2/4, Ins ends on a note) produces a native file whose
  final group is:
  ```abc
  V: Vocal
  Z|
  V: Ins
  Z|
  ```
- `report["bars"]` and `duration.predicted_seconds` remain the musical values.
- `report["native"]` reports the stop bar and file length.
- The inspector reports `bars` excluding the stop bar; `rest_ratio` and craft
  metrics match the same score without the stop bar within exact equality.
- Meter-change scores use `M:` lines, not `[M:...]`.
- All main-ABC durations are from the native set.
- `abc2midi` reports no errors or warnings.
- The full suite and the deployed smoke test pass.
- The composer's fill/Blueprint input is unchanged; no new agent-facing gate
  was added for melody, harmony, rhythm, form, tempo, or style.

---

## 9. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Golden byte churn | Update the main `song.abc` goldens and the form report golden; keep validation goldens byte-identical. |
| Stop bar contaminates metrics | Trim it before sections/metrics; test parity with/without it. |
| Meter-change scores | Split groups at meter changes; add `M:` lines; test `1/4`. |
| Native duration set rejects 7/14/15 | Use `split_units_native` for `song.abc`; keep abcjs split for validation. |
| Example metrics change | The musical bars are unchanged; the inspector trims the stop bar. Test. |
| Validation/main divergence | Document that `song.validation.abc` is auxiliary and keeps `w:` rows. |
| Runtime accepts more than the strict grammar | Native output is still valid ABC; the stricter shape is a safe subset. |
| Debug template drifts from the skill | Build it from the 0.2.22 tree in the same release; verify the inner VERSION and SHA-256. |

---

## 10. Out of scope

- Downstream `TRUNC_RE` / `duration_heuristic` / truncation reporting.
- Downstream 3% cap, quantile, or duration statistics.
- Any new musical constraint, reference band, or "quality" threshold.
- Rewriting the validation `.abc` to native.
- `place_ins` refusal, `plan_rhythm`, band retuning, or changing the example's
  music.
