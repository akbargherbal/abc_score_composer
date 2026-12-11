# Plan 0.2.18: take taste judgements out of the agent's way

**ملخص بالعربي:** نقلّل ما يقرؤه الوكيل من أحكام ذوق مبنية على 4 ملفات، ونُبقي الأدوات التي تعدّ وتتحقق فقط. والـ177 أغنية مرجع للمراجِع وليست قالبًا ولا تُعرض للوكيل. الاستثناء الوحيد: بوابة `range` عائق صلب يمنع 40% من المحبوبة فنوسّعها. جولتان: **A** (حذف وتحويل) و**C** (إصلاح `range` وتنظيف الأرقام).

- Author of plan: the reviewer (no code written by the reviewer). Implementer: a separate agent. Verifier: the reviewer, after the implementer reports.
- Base: branch `release/0.2.17`. Work on a new branch (suggest `release/0.2.18`); follow the tag/branch convention in `PROGRESS.md`; do not tag old commits.
- Classification source: `tools_classification_0.2.17.md` (31 items, categories A/B/C). Item numbers below (`#n`) refer to it.

## 0. Why (one paragraph, do not copy into the skill)

The user wants an agent whose effort goes into creativity, helped by cheap tools for counting, memory and lookups. Review of 0.2.17 found that most of what the agent reads is not counting: 15 of 31 checks or defaults are taste judgements or creative choices made by tools, and 10 more are real measurements with thresholds taken from four LoRA takes of one poem (n=1 in effect). The agent reads the skill literally, so these numbers either get chased (when phrased as orders) or ignored (when phrased as info) and in neither case help. We do **not** add a melody-quality gate: that would be another ruler on taste.

## 1. Rules for the implementer

1. **Do only what this plan lists.** Anything else you think is needed goes in the report, not in the code.
2. **Replace, never add.** `SKILL.md` and the listed assets are size-capped (see `README.md`/`PROGRESS.md`). Net size of `SKILL.md` must go down.
3. **One source of truth per rule.** If a number or rule stays, it lives in one place; delete every other copy. No contradicting wording left behind: after each removal, grep all agent-facing text (`SKILL.md`, `references/*.md`, `assets/example_*`, script `--help` and printed output) for the old term and fix or remove every hit.
4. **Prefer demoting over deleting code.** "Demote" = stays computed and stored in `*.report.json` and under `--verbose`, but is gone from `SKILL.md`, from default `validate_and_inspect` output and from intake output. Delete code only where this plan says "remove".
5. **Do not touch** (user requirements and category A): lyrics handling and order, `--derive-syl`, syllable counting, bar-sum and other hard gates in `#1` (except `range`, see C1), `DURATION` window and 20% non-vocal cap (`#2`, `#3`), abc2midi checks, `out.zip` delivery, form plan, `recompose`. Line length 2/4 (`#9`) is out of scope.
6. **Tests:** many tests pin defaults (`test_defaults_golden`, `test_metrics_doc`, `test_must_pass_set`, `test_target_*`, `test_line_plan`, `test_breath`, `test_chord_profile`, golden fixtures). Update an expectation only when this plan changes that behaviour, and list every changed test and why in the report. Never weaken a test of a hard gate.
7. **Dev material must not ship.** Any helper you write for measuring stays out of `dist/` and out of the `.skill`.
8. **Release:** bump version everywhere the repo requires (`test_release_versions`), build the paired `dist/...<ver>.zip` and `.skill`, `CHANGELOG.md` entry, `PROGRESS.md` entry. Keep `README.md` consistent.

## 2. Round A: remove and demote (no data needed)

| # | Item (class B unless noted) | Action | Where to look (grep, not line numbers) | Acceptance |
|---|---|---|---|---|
| A1 | **Harmony plan** and chord checks (`#29`, `#18`) | Remove the "Harmony plan" section and the `--progression/--harmonic-rhythm` mention from `SKILL.md`. Demote `chord_distinct` (no flag, no target delta in default output). Keep a silent default progression so the skeleton still compiles; keep `bad_chord` hard gate. Do not delete the maqam progression tables yet. | `SKILL.md`, `metrics.md`, `validate_and_inspect.py`, `intake_lyrics.py` (`resolve_progression`), `target_profile.json` | Default intake, compile and inspect output contain no chord vocabulary text. Compile of the two example prompts still passes. |
| A2 | `bad_verse_bars` (`#6`) | Remove the rule per closed decision 3 (verse length is not tied to multiples of 4/8). Update every text that teaches it. | `compile_abc.py` (`bad_verse_bars`), `craft_checks.py`, `craft_thresholds.json` (`verse_bars_mod`), `SKILL.md`, `metrics.md`, `blueprint_schema.md`, `vocal_craft.md`, tests | No hit for `bad_verse_bars` / "whole bayts" / `verse_bars_mod` in agent-facing text. **Report every place anything keys on the label `verse`** (reviewer will check). |
| A3 | Cadence rule (`#10`, `#28`) | Remove "Five rules" rule 2 and the CRAFT flags for sadr/ajuz cadence and "both halves alike". Keep the maqam note in `references/maqam.md` as a fact only if it is a fact about the maqam, not a rule for cadence. | `SKILL.md`, `craft_checks.py`, `vocal_craft.md`, `metrics.md` | Rule and flags gone. Renumber "Five rules" to match; no dangling references. |
| A4 | Demote to `--verbose`/JSON only: `call_response` (`#16`), `ins_active`, `ins_under_vocal` (`#17`), register-flat (`#8`), `chorus_lift` (`#22`), long-note share (`#7`), `vocal_span` (C2) | Remove from `SKILL.md` and from default CRAFT/TARGET/VARIETY output. Remove them from the default `meta.targets` that intake writes into the skeleton (so the `TARGET edited` check has nothing to guard for them). Remove `--ins-under-vocal` and `--cadence-reserve` from `SKILL.md`. | `SKILL.md`, `intake_lyrics.py`, `validate_and_inspect.py`, `craft_checks.py`, `metrics.md` | Default inspect output shows only hard gates, `DURATION` and the `range` result. `--verbose` still shows everything. |
| A5 | Forced breath (`#5`) | Stop injecting a breath after every sadr/ajuz line when nothing asked for one, and stop silently shortening the agent's notes to make room. A rest the agent wrote itself, or `meta.breath_beats` set by the agent, is honoured as written. Demote `breath_space` from hard gate to a non-blocking note. **Before changing, report** which of the compiler paths (`breath_override`, line-plan `ending`, role default for sadr/ajuz) fire in a default run, and how the line card interacts, so the reviewer can confirm the scope. | `compile_abc.py` (`ensure_breath`, role defaults), `SKILL.md` hard-gate list, `vocal_craft.md`, `blueprint_schema.md`, `test_breath.py` | A fill with no rest at line ends compiles without any note being shortened, and `auto_breath` in the report is empty. |
| A6 | Line card and meter/tempo choice (`#26`, `#27`) | The line card becomes optional information: printed only with a flag (`--line-plan plan` stays available), and `SKILL.md` stops saying "follow it". The agent may pick meter (2/4 or 4/4) and tempo itself; the duration-window tempo walk (closed decision 2) stays as arithmetic. **First report:** how the agent can currently set the meter (brief, skeleton `meta`, or only by editing the script default). If there is no clean way, say so; do not invent one. | `SKILL.md`, `vocal_craft.md` ("The line plan" section), `intake_lyrics.py`, `line_plan.py`, `target_profile.json` defaults | `SKILL.md` has no instruction to follow a card or to keep 2/4. Default intake output no longer prints the card unless asked. |
| A7 | Phrase bank seeds (`#30`) | No action beyond confirming `--seeds` stays off and unmentioned. | `intake_lyrics.py`, `README.md` | Report only. |
| A8 | `TARGET edited`/`ACCEPTED`/`flag_exceptions` (`#25`) | Keep the machinery but make sure it only refers to flags that still exist in default output. | `validate_and_inspect.py`, `SKILL.md`, `vocal_craft.md` | No mention of an accepted exception for a demoted flag in agent-facing text. |
| A9 | **Rewrite the text around the demoted checks** | `SKILL.md` section 3 bullet "Style checks" (lists CRAFT, target deltas, Ins/melody/contour, variety, PACE), the "Flag order and bands" pointer, the **Maqam** paragraph that cites "MAQAM fit below 80%", and `Five rules` 3 (line card) must be rewritten to match what the default output now shows. Rules 1, 4, 5 are creative guidance, not checks: leave them (rule 1 is out of scope). `maqam_fit` and PACE: demoted per C3; keep the maqam degree table in `maqam.md` as fact. | `SKILL.md`, `metrics.md`, `vocal_craft.md`, `maqam.md` | No sentence in agent-facing text refers to a flag or number the default output no longer prints. |

**Do not do in A:** change `step_ratio`, `repeat_ratio`, `rhythm_variety`, `leap`, `onsets`, `rest`, pace, `vocal_span`, `maqam_fit`, `BAND`, `novelty` (all class C; handled in C3: demoted from default output, not recalibrated).

### Must stay intact (verify after every round)
Run-to-run variation and its log (the agent picks or adapts a form and logs it, closed decision 1); lyric order and untouched lyrics; non-vocal bars at or under 20%; the lyric `DURATION` window; one source of truth per rule.

### A, stop conditions
Stop and report instead of continuing if: a hard-gate test fails after your change; removing a rule changes the compiled bytes of an example in a way not listed above; any code path other than the listed ones keys on a removed rule.

## 3. Round C: fix the one real blocker, retire the weak numbers

**Principle (user decision):** the 177 liked scores are a *reference*, not a template, and are **not shown to the agent**. Test for anything agent-facing: "if the agent did not know it, what hard error would it hit?" Only `range` passes that test. Everything else from the 177 is for the reviewer.

**Input:** the 177 scores (`transcripts.zip`) go to the implementer too, to reproduce the numbers in `liked177_reference.md` independently (reviewer cross-checks). If the folder is unavailable, apply C1 with the numbers given here and report it.

| # | Action | Detail | Acceptance |
|---|---|---|---|
| C1 | **Widen the `range` gate** (`#4`) | Measured on the 177: lowest vocal note min 53 (p10 57, median 60), highest max 89 (p10 82, median 84, p90 86). With the current `[60, 88]`, 71 of 177 liked scores (40%) would be rejected (70 have a note below 60). Set intake's written `vocal_range` and `vocal_range_default` to cover the liked range with a 2-semitone margin: **`[51, 91]`**. Reproduce the min/max yourself first and use your own figures if they differ; report the difference. Delete the sentence "do not widen `meta.vocal_range`" and the "observed target `[62, 86]`" wording everywhere. The gate itself stays (a note outside any sane singing range is a real error). | A fill using MIDI 53 and 89 compiles. Grep finds no "do not widen". Text in `blueprint_schema.md` matches the new numbers. |
| C2 | **Drop `vocal_span` cap from agent view** | Skill cap is 24; the liked median is 24 (p75 25, p90 27), so it contradicts half of them. Demote with the A4 group (JSON and `--verbose` only). | Not in default output or `SKILL.md`. |
| C3 | **Class-C bands that stay in JSON** | `step_ratio`, `repeat_ratio`, `rest_ratio`, `leap_ratio`, `onsets_per_beat`, `rhythm_variety`, `contour_overlap`, pace, `maqam_fit`, `BAND`, `novelty`: not shown in default output (they are taste, per the principle above). Keep them computed in JSON/`--verbose`. In `target_profile.json`/`craft_thresholds.json` rewrite each `why` to state its real sample (n, transcriber) and drop the claim of being a target. | Default inspect output = hard gates + `DURATION` + `range` result. `--verbose` still lists them. |
| C4 | **One `contour_overlap` number** | Two numbers exist (0.38 in `target_profile`, 0.80 in `craft_thresholds`). Keep one source (verbose-only, low confidence: section labels in the 177 are parser-inferred). | One value in the repo; `test_metrics_doc` passes. |
| C5 | **Doc hygiene** | `metrics.md` stays the single place for numbers. Add one sentence: references come from one transcriber (SheetSage2) and distributions may be narrow because of it. | `test_metrics_doc` passes. |

**Not done on purpose:** no liked-range line in agent output; no change to default meter/tempo (`#26` stays an A6 matter); no 4/4-versus-2/4 numbers in the skill. Reviewer-side facts live in `liked177_reference.md` (not shipped).

## 4. Report the implementer must send back

0. `git diff --stat` against `release/0.2.17`, and a table mapping **every changed file/hunk to a plan item id**. A hunk with no id goes in a separate "outside the plan" list with the reason.
1. List of changes by item id (A1..A9, C1..C5): files touched, one line each.
2. Answers to the "report first" items: A5 breath paths, A6 how meter can be set, A2 everything keyed on `verse`, A7 seeds.
3. Tests: full run result; every test changed with reason.
4. Size of `SKILL.md` before and after.
5. Default output of `intake` and `validate_and_inspect` on two prompts (Kurd and Ajam from `tests/prompts`), pasted raw.
6. Anything done outside the plan, or skipped, with the reason.

## 5. What the reviewer will verify (so you can self-check first)

- Grep of `SKILL.md`, `references/`, `assets/example_*`, `--help` and default outputs for: `Harmony plan`, `chord_distinct`, `bad_verse_bars`, `whole bayts`, `cadence`, `call_response`, `ins_under_vocal`, `chorus_lift`, `register flat`, `follow it`, `line card`, `maqam_fit`, `MAQAM fit`, `PACE`, `target delta`, `Style checks`, `vocal_span`, `do not widen`. Expect zero hits except where this plan says to keep.
- Hard-gate list in `SKILL.md` equals the hard gates in code.
- Default inspect output on the Kurd and Ajam runs: only hard gates, `DURATION` and the `range` result. Nothing from the liked-songs figures appears.
- Reviewer re-measures min/max pitch on the 177 and compares with the implementer's C1 figures.
- A fill with no end-of-line rests: no note shortened.
- Full tests, `test_release_versions`, paired `dist` zip and `.skill`, no dev material inside either.
- Every changed number appears once and is consistent between JSON and `metrics.md`.

- **Traceability:** the reviewer maps each item of this plan and each decision in `context.md` section 5 to a diff hunk, and each diff hunk back to a plan item. Empty on either side is a finding.
- **Intact list:** the "Must stay intact" items above, checked on the example prompts (form log present, durations in window, lyrics unchanged).
- **Before/after:** default `intake` and `validate_and_inspect` output on the Kurd and Ajam prompts at 0.2.17 versus 0.2.18, compared line by line against the list of removed items.

## 6. Not in this plan (next stage)

Examples shown to the agent (single two-note cell, intro as a looped 4-note cell, no guidance on intros) and the intro/instrument-answers-every-gap pattern. After round A and C, one run per maqam and a listening comparison decide whether those need work. No A/B test is planned.
