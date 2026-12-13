# Verification — the v0.3.5 maintainer fix report

**Date:** 2026-12-12
**Checked against:** `release/0.3.5` at `2701beb`, `VERSION` 0.3.5, suite
452 passed / 4 skipped with `abc2midi 20240222`, and the shipped
`dist/abc-score-writer-0.3.5-claude.skill`.
**Purpose:** say which claims in the fix report hold, which do not, and what the
0.3.6 plan should therefore do.

The report's example test was reproduced exactly: compiling
`assets/example_blueprint_skeleton.json` with `assets/example_fill.json` and
`assets/example_intake.json` gives 30 bars, `CRAFT 1 pass / 4 fail`, variation
0.29 against a target of 0.75, and a climax at bar 9 only +1 st over the next
bar.

## 1. Result per item

| # | Report claim | Result | What the code or the run showed |
|---|---|---|---|
| 2.1 | `--plan` line-end check can never match | **Confirmed** | `line_map.line` stores the full id (`verse_1.L1`). The lookup uses `(sec, line)` with `line = "L1"`. A real example plan prints `PLAN line:verse_1.L1 no line end in the report` for all six lines. |
| 2.2 | `16_work/` is prefixed twice | **Confirmed** | `work_files()` returns `16_work/compose.py`; the zip writer and `write_trace()` both add `WORK_PREFIX`, giving `16_work/16_work/compose.py` in the archive and the trace. |
| 2.3 | Missing `abc2midi` is hard in code, soft in docs | **Confirmed**, with a location correction | The code sets `metrics.abc2midi = {available: False}` and also appends an error; `hard_fail = bool(errors)` runs before `--strict`. `--strict` on a clean score exits 1. The promised string is in `packaging/claude/environment.md`, which is merged into the shipped `SKILL.md` §Environment — not in `SKILL.md` lines 22–24 and not in the code. The same shipped file says "Do not install packages", while Ground rules say `apt-get install abcmidi`. |
| 2.4 | Tempo ownership is ambiguous in one conversation | **Confirmed** | `environment.md` says the brief, score and package happen in one conversation. `SKILL.md` §1 says the tempo is the interpreter's and §3 says "return the brief to the interpreter". There is no paragraph making the single agent the interpreter. |
| 3.1 | `form-plan` dead-ends when growth passes the ceiling | **Confirmed** | Reproduced: growth of verse_1 and chorus by 4 bars each gives 47 s against a 40 s ceiling; the command exits 2, writes no `form_plan.json`, and names no flag for keeping the written bars. `form_plan.json` is a required packaging slot. |
| 3.2 | `--allow-dense` is undocumented in `SKILL.md` | **Confirmed** | The flag exists (`intake_lyrics.py`, argument, `density.allowed`, error text). `SKILL.md` §5 shows only `--strict-density`; §3 says "density waiver" without naming the flag. |
| 3.3 | The scan runs before the tempo, so `est_bars` is wrong | **Partly wrong** | `est_bars_for()` accepts `tempo` but ignores it; the docstring says so. Scanning the same lyric at 80 and 104 BPM gave identical `est_bars`; only `seconds` changed. `song_budget.py` sums `est_bars` and computes seconds from its own tempo, so the budget card is not skewed. The stale fields are the scan's `parameters.tempo` (80, the placeholder) and its `seconds`. The order and the misleading card are real; the stated cause and impact are not. |
| 3.4 | The 3-sung-plus-1-answer layout is not taught | **Confirmed** | No reference describes the answer bar or a silent bar at the end of a line. |
| 4.1 | The variation gate is miscalibrated | **Confirmed** | `variation_bars` 0.75 sits above every reference take (0.454, 0.325, 0.525, 0.471) and above the example (0.29). `metrics.md` says the metric "never asks the composer to avoid reuse" while the gate punishes reuse. `SKILL.md` §5 rule 3 asks for a returning cell with a changed tail. |
| 4.2 | The agent generated rhythms to game the gate | **Reported, consistent** | The "good" fixture passes all five ear tests at 0.98 distinct bars, and its own read-back says `no section returns with the same head`. That is the shape the report describes. |
| 5.1 | Plan enums are undocumented | **Confirmed** | `paper.md` shows one example. The code accepts free text for `texture` and `cadence`; `second_voice` is `answer`, `silent` or `pedal`; `voices` is any non-empty string list; `prepared_by` must be a plan section id. None of this is in a table. |
| 5.2 | The `fill.json` envelope is undocumented | **Confirmed** | `blueprint_schema.md` says `fill[section]` is one row per bar and that `meta`/`motifs` are optional, but shows no envelope. `SKILL.md` §5 says only "takes `voc` and `ins` rows". |
| 5.3 | A silent bar with `"syl": ""` is undocumented | **Confirmed** | A direct compile of a line whose second bar has `"syl": ""` and `"voc": "rest"` passes and ends the line on bar 1. No document mentions it. `author_fill.py --derive-syl` with a trailing rest bar was not tested by the report and is not tested here. |
| 5.4 | Key choice versus vocal range is not explained | **Confirmed** | `blueprint_schema.md` has "`1` is tonic in octave 4" and `vocal_range [51, 91]`, with no worked interaction. |
| 5.5 | Command names, melisma wording, merged-verse counting | **Confirmed, small** | `SKILL.md` names `--check-fill`, `blueprint_schema.md` names `--check`; both are real flags with different jobs. `style_targets.md` says "over the whole song" but not "total notes ÷ total syllables". The phrasing test runs per compiled section, so two merged verses get one rest test. |
| 6.1 | Style-ledger rows cannot cover a group | **Confirmed** | A `{"terms": [...]}` row is rejected with `style_terms[1]: term is required`. The status prose is mechanical; nothing says when `scheduled` is meaningful. |
| 6.2 | The minimum record is unstated | **Partly** | No code path rejects an empty record; `paper.py check` accepts it and packaging only needs a non-empty file. The problem is the prose: "no quota" beside a required `record.md` leaves the agent unsure. This is a doc fix, not a gate. |
| 6.3 | The read-back labels every answer `(admission)` | **Confirmed, stronger** | `measure-readback` writes `question`, `measured`, `text` and never a `bar`. `render_read_back` then prints `(admission)` for all five answers, even the peak whose text says "bar 30". This is not only an anchors problem. |
| 6.4 | `breath_space` warns when the rest is in the next bar | **Confirmed** | `breath_shortfall()` and `trailing_rest()` read only the bar that holds the line end. A 3+1 line has no trailing rest in its last sung bar, so the warning fires although the next bar is silent. |

## 2. New findings not in the report

- **The plan tests could not catch 2.1.** `tests/fixtures/craft_good` and
  `tests/fixtures/review_0_3_4` store `line_map.line` as `L1`, while the
  compiler writes `verse_1.L1`. The fixtures make the broken lookup work. The
  regression test must compile a score, not reuse those reports.
- **`form-plan` warns about non-lyric sections.** On the shipped example it
  prints `no scan section matches intro, interlude` because those sections have
  no lyric words. That is noise on a normal song and belongs with 6.4.
- **The 0.3.5 dist tree matches the repo.** The shipped claude artifact has the
  same `est_bars_for()` behaviour, so 3.3 is wrong in the artifact too, not a
  repo-only difference.

## 3. What this means for 0.3.6

The report's main line holds: several rules cannot be satisfied together, and
the variation gate rewards the opposite of the musical rule beside it. The
release should:

1. fix 2.1, 2.2, 2.3, 2.4, 6.3 and 6.4 as bugs;
2. give the over-ceiling lyric the `--keep-bars` path (3.1), document
   `--allow-dense` (3.2), and teach the 3+1 layout (3.4);
3. fix 3.3 as a doc and card truth issue, not as a reorder;
4. lower `variation_bars` to the calibrated 0.28 and add the return check
   (4.1, 4.3), then make the shipped example and the good fixture pass it;
5. add the one authoring page (5.1–5.5);
6. allow group rows and state the minimum record (6.1, 6.2).

## 4. Claims not re-run

The report's statements about prosody, singability and maqam behaviour (no seyr,
no jins movement, 194 notes under 0.15 s, rest ratio 0.01) come from the agent's
own measurements. They were not re-run and are treated as leads, not evidence.
