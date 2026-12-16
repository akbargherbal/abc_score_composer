# Implementation Plan — 0.3.10: the words own the line

**Date:** 2026-12-16
**Status:** proposed; §3 holds the decisions to approve.
**Base:** `release/0.3.10`, branched from `v0.3.9` (or from
`release/0.3.9` at `8d1e6c6` if the `v0.3.9` tag is still pending). The
baseline tag for this release is `pre-0.3.10`. The bug report and its evidence
commit (`b689709`, currently on `main`) are brought onto the branch in W0.
**Source:** `docs/BUG_REPORTS/bug_report_0.3.10_line_box.md` and the evidence in
`docs/BUG_REPORTS/evidence/baghdad_score_v0.3.7/`.
**One sentence:** the scan's bar need sets every line's box, tempo pays the
clock, and every later stage carries the same box instead of re-making it.

---

## 0. In plain words

The last workflow decided the song's length in the wrong order.

The lyrics were scanned and the scan said each line needed 5 bars. Then the
skill picked a tempo, saw that 120 bars were too long for the ceiling, and cut
every line to 4 bars so the clock would fit. Nobody changed the tempo or asked
whether the words could use the shorter line.

The 4-bar box then showed up in three places: the form plan, the intake
allocation and the composer's own script. The words stopped short of the box
on every line. The checks counted the leftover silence as breathing. The owner
heard hurried and stretched words.

0.3.10 changes the order:

- The scan's bar need is the line's box (5 bars stays 5 bars).
- If the song is too long, the tempo is chosen or the tempo range is widened
  with a written reason. The line is not cut.
- The form plan, the intake skeleton and the fill helper all use the same
  per-line bar count.
- The breath and ending plan that intake computes is actually used by the fill
  helper, or not claimed.
- The read-back shows per line: syllables, sung beats, box beats and leftover
  beats. It reports the leftover; it does not call it a breath.

This is an order-and-ownership fix. It does not raise the ceiling to hide the
bug.

---

## 1. What the code does now

Checked against the repository and the v0.3.7 evidence package.

| Point | Current behaviour | Evidence |
|---|---|---|
| The line is sized before the fit | `SKILL.md` §2 says: if the sum cannot fit the ceiling, change the bar count, not the tempo | `SKILL.md:115-116`; the run chose 92 BPM in a 85–95 range and cut 24 lines from 5 bars to 4 |
| The room table can answer the cut form | `song_budget.py --bars 96` runs the table on planned bars; `bars_source` becomes `planned` | `16_work/budget.json`: `bars_needed: 120`, `table_bars: 96`, `bars_source: "planned"` |
| `--keep-bars` is the ceiling door | `paper.py form-plan --keep-bars "…to fit the ceiling"` skips growth and writes the short form | `04_form_plan.json`: 96 bars, `keep_bars.reason: "4 sung bars per line to fit the ceiling"` |
| Intake accepts the short form | Density warnings list every 4-bar line; `--allow-dense` records the ceiling reason and clears errors | `06_intake.json`: 21 warnings, 0 errors, `density.allowed` names the ceiling |
| Intake allocates by syllable share | `build_plan_sections` divides section `vocal_bars` by syllable share, not by each line's `est_bars` | `intake_lyrics.py:759-770`; every line in the run had 14–15 syllables and got 4 bars |
| The box has three owners | form-plan budget, intake allocation, and the echoed `gen2.py` (`line(i, bars, ans)` hardcodes 3 pitch bars + answer or 4 pitch bars) | `16_work/gen2.py`; `09_song.abc` has 24 lines of 4 bars |
| The line plan is computed and ignored | Intake writes start, inner breath and ending per line; `compile_abc.py` reads only `ending rest:<b>` and never reads `inner_breaths` | `line_plan.py`; `compile_abc.py:668-760`; score has 0 inner breaths and all 24 endings are rests (11 `Z`, 13 `z4`) |
| Read-back blesses the leftover | "24 of 24 lines end with a rest"; the craft test counts a trailing rest or a following empty bar as a breath | `craft_checks.py:871-879`; `13_read_back.md` |
| The diagnosis wording is wrong in one place | Earlier text said "14-syllable lines compressed into four bars"; the measurement shows the 4-bar box was roomy and every line left a rest | Bug report §"Correction to the earlier diagnosis" |

The current script already prints a warning when the room table uses planned
bars. It still allows the planned-bars path, writes the short form and accepts
it. A warning is not an owner.

---

## 2. What changes

| Piece | From (0.3.9) | To (0.3.10) |
|---|---|---|
| `song_budget.py --scan` | `--bars N` moves the room table to a planned form; no fit still exits 0 with a density-waiver hint | Room table always uses the scan's `bars_needed`; `--bars` is removed; no fit exits 2 and says widen the tempo range; the slowest fitting tempo is named |
| `SKILL.md` §2 | "change the bar count, not the tempo" | Scan bar need sets the box; tempo pays the clock; if no tempo in range fits, widen the range with a recorded reason; never cut a line to fit the ceiling |
| `brief.json` / `check-brief` | Copies `ceiling_seconds`, `natural_seconds`, `bar_budget`; tempo fit is not rechecked against the scan need | Records the chosen tempo and any widened range in `assumptions`; `check-brief` rejects a tempo that cannot fit `bars_needed` at the ceiling when `budget.json` is present |
| `form_plan.json` | Sections only; `--keep-bars` writes a short form with a reason | Adds `line_bars` (line id → bars) from the scan; grows every short section by the exact deficit; `--keep-bars` cannot accept a shortfall and writes no `keep_bars` block |
| `intake_lyrics.py` density | Warnings by default; `--allow-dense` accepts a short form | Any line below its scan `est_bars` is an error; intake exits 1; `--allow-dense` is removed; `--strict-density` remains as a compatibility no-op |
| Intake allocation | Splits section `vocal_bars` by syllable share | Uses `form_plan.line_bars` (or scan `est_bars` for an old plan); never allocates below a line's need; writes `line_bars` into `intake.json`; skeleton gets that many bars per line |
| `author_fill.py` | Cuts a line to the skeleton's bars; `--breath` legacy only; inner breaths ignored even with `--intake` | Uses the skeleton's per-line bars as the only box; consumes `line_plan` inner breaths and `rest:<b>` endings; errors if the line does not fill its box or a planned rest has no room |
| `compile_abc.py` line plan | Sets `line_plan_applied: true` merely because `intake.line_plan` exists | Reports planned breaths and endings that are actually present or missing; no false "applied" flag |
| Read-back / craft | Stop answer counts lines ending with a rest as breathing | Per-line accounting: `syllables`, `sung_beats`, `box_beats`, `leftover_beats`; shown in `read_back.json` and `read_back.md`; mirror only, no gate and no target |
| Docs and contracts | `--keep-bars` and `--allow-dense` ceiling recipe; 3+1 recipe; `--bars`; line plan optional and unread | All pages tell the same story: line box from scan, tempo from room table, line plan used by `author_fill`, no ceiling cut |
| Version and artifacts | 0.3.9 | 0.3.10, changelog, four artifacts, E2E log, tag after the owner run |

No notation gate, craft threshold, target, mood, melody rule or score shape is
loosened. No new taste gate is added.

---

## 3. Decisions

**D1. The scan's `est_bars` is the line's floor, not its ceiling.** A line may
take an extra bar; it may not take fewer. `form_plan` copies each line's
budget into `line_bars`. Intake and the skeleton use that count. This reverses
the 0.3.2 wording that called `est_bars` "a budget, not a floor" only in the
sense that extra bars were allowed; the floor part was never enforced and is
now enforced.

**D2. The room table always uses the scan's `bars_needed`.** `song_budget.py
--bars N` is removed from the room table. `bars_source` disappears or is
always `scan`; there is no path that asks the ceiling arithmetic about a form
that was already cut. A form that is shorter than the words is caught by
`form-plan` and intake, not by the room table.

**D3. The clock is paid with tempo.** When `--scan` is present, the room table
reports the slowest tempo inside the allowed range that fits the ceiling at
`bars_needed`. The interpreter uses that tempo. If the chosen `--tempo` does
not fit at the scan need, `song_budget.py` exits 2 and says to widen the tempo
range; if no tempo in the range fits, it exits 2 with the same instruction and
does not suggest a density waiver. If the interpreter chooses a faster tempo
that fits, the brief records why in `assumptions`; the slower fitting tempo is
still printed. The tempo remains fixed once the brief is written.

**D4. Widening the range is an interpreter assumption, not a line cut.** If
the owner's range fits no tempo at the scan need and ceiling, the interpreter
reruns the room table with a wider range and writes the old range, new range,
chosen tempo and reason in `assumptions`. When `budget.json` is present,
`check-brief` checks that the chosen tempo fits `bars_needed` at the brief's
ceiling. The widened range itself is recorded in the interpreter's
`assumptions`; the interpreter document and its fixture test make that row
mandatory.

**D5. A form that still cannot fit at the chosen tempo returns to the brief,
not to a shorter line.** `form-plan` grows short sections to the scan's
`line_bars` before writing. If that growth would exceed the brief's ceiling,
it writes neither file, exits 2, and names the bars needed, seconds at the
brief tempo, the ceiling, and the slowest fitting tempo or the instruction to
widen the range. A composer may trim non-vocal extra bars; it may never trim a
line below its scan budget. If the brief already carries a non-empty
`duration.allow_long`, the growth is allowed and recorded as today.

**D6. `--keep-bars` is no longer a ceiling-fit path.** If the written shape
already meets or exceeds every line's budget, the normal `form-plan` keeps
the extra bars; no flag is needed. If the written shape is short of the scan
need, `form-plan` exits 2 and writes nothing. The flag is kept as a
compatibility spelling only when the shape is not short; it writes no
`keep_bars` block and never overrides the lyric budget. Existing
`form_plan.keep_bars` data is read as legacy but no new run writes it.

**D7. Intake refuses a short allocation by default.** A line allocated fewer
bars than its scan `est_bars` is a hard error (exit 1). `--allow-dense` is
removed because every use of it was a ceiling cut. `--strict-density` stays as
an accepted no-op for old commands; it does not change the result. If a
section has more vocal bars than the sum of its lines' needs, the extra bars
are recorded explicitly in `form_plan.line_bars` before intake; intake does
not re-invent the split by syllable share.

**D8. One box owner, from scan to fill.** `form_plan.line_bars` is copied into
`intake.json` as `line_bars` and into each line's skeleton bars. The composer
writes one degree string per line and lets `author_fill.py` cut it using the
skeleton's bars. A hand-rolled generator is allowed only if it reads those
bars; docs state the 4-bar constant is forbidden. The fill helper already
errors when a line stops before the last bar of its box; this behaviour is
tested as the guard against a hardcoded 4-bar generator.

**D9. The line plan is consumed, not displayed.** `line_plan.py` keeps
producing start, inner breaths and endings. When `author_fill.py` receives
`--intake` with a line plan, it applies the plan: an inner breath becomes a
rest at the planned syllable boundary (using the written rest if one is
already there, otherwise inserting up to the planned maximum), and a
`rest:<b>` ending reserves at least `b` trailing rest beats in the line's last
bar. A `hold` or `run` ending adds no forced rest. If a planned rest has no
room in the bar, `author_fill.py` exits 2 naming the line and bar; it does not
silently drop the plan. `compile_abc.py` stops claiming `line_plan_applied`
just because the block exists; it reports which planned breaths and endings
were found or missing. No breath is inserted by the compiler after the fill.

**D10. Read-back reports the leftover; it does not call it a breath.** The
compiled line map and the read-back carry per line: `syllables`,
`sung_beats` (vocal note durations), `box_beats` (the line's bars) and
`leftover_beats` (`box_beats - sung_beats`, including any rest inside the
line and after it). `read_back.md` prints the table. The stop sentence no
longer says a leftover is breathing, and the craft gate numbers do not change.
This is a mirror for the reviewer, never a gate or a target.

**D11. The ceiling default does not move.** The default quantile stays 0.95.
The evidence's 0.975 run is a supported option (`--quantile 0.975`) and a test
fixture, not a new default. The charter conflict — a corpus statistic used as
a wall — stays with the owner. This release does not fix the bug by raising
the ceiling.

**D12. The 3-plus-1 answer-bar recipe waits for 0.4.0.** The current hand
recipe subtracts a line's bar to buy an answer bar and relies on
`--allow-dense`. With D1 and D7 that is a short line, so the 0.3.10 docs stop
presenting it as a legal fit path. An explicit answer-bar reservation that is
added on top of the scan budget remains a 0.4.0 item. The chorus and the
answer-bar design are not changed by this release.

**D13. This is an order fix, not a gate relaxation.** No craft threshold,
notation gate, target range or ceiling formula changes. The two removals
(`--bars` for the room table and `--allow-dense` for intake) close paths that
let the clock own the line. A new validation test uses the bug report's
numbers: 24 lines × 5 bars = 120 bars; at quantile 0.95 (265 s) no tempo in
85–95 fits and the tool refuses; at quantile 0.975 (275 s) the slowest fitting
tempo is 105 BPM (274 s).

---

## 4. Workstreams

### W0 — baseline

- Branch `release/0.3.10` from `v0.3.9` (or `release/0.3.9` at `8d1e6c6` if
  the tag is still pending); tag the base `pre-0.3.10`; push branch and tag.
- Bring the bug report and its evidence from `main` (`b689709`) onto the
  branch if the base does not already contain them. Do not alter the report.
- Run the suite twice with and without `abc2midi`; record the result.
- Archive the 0.3.9 `PROGRESS.md` page to `docs/archive/PROGRESS_0.3.9.md`
  (or keep the existing archive if the release branch already has it) and
  write the 0.3.10 page. The plan commit (`plan: 0.3.10`) holds this plan and
  the progress page.
- If the tree is dirty, stop and inspect. Do not fold unrelated changes in and
  do not discard them.

**Done when:** branch and tag are pushed; the suite result is recorded both
ways; `PROGRESS.md` names this plan and the next item; the bug report and
evidence are present on the branch.

### W1 — the room table owns the clock (D2, D3, D4, D11, D13)

**Files:** `scripts/song_budget.py`, `scripts/paper.py` (`check-brief`),
`SKILL.md` §1–2, `agents/interpreter.md`, `references/metrics.md`,
`tests/test_song_budget.py`, `tests/test_brief_contract.py` (or the existing
brief check test), a review-fixture test.

**Change:**

- `song_budget.py`:
  - Remove `--bars` from the parser and from `build(...)`'s room-table path.
  - When `--scan` is present, build the tempo table only from the scan's
    `bars_needed`; record `bars_needed`, `tempo_range`, `tempo_table`,
    `recommended_tempo` (the slowest tempo in range that fits), and whether
    the chosen `--tempo` fits. `bars_source` is always `scan` (or omitted).
  - If no tempo in the given range fits `bars_needed` at the ceiling, exit 2
    and print one clear line: widen `--tempo-max` (or the range) and record
    the reason; do not cut bars. Do not print a density-waiver choice.
  - If the chosen `--tempo` is slower than the ceiling allows at
    `bars_needed`, exit 2 and name the slowest fitting tempo or the widen
    instruction.
  - If the chosen `--tempo` fits but is faster than `recommended_tempo`, print
    one note naming the slower fitting tempo; the card still writes the
    budget so the brief can record why.
  - Keep the no-scan path working as today; `--tempo` stays required.
  - Update the module docstring and card text: the table moves tempo while
    bars stay at the words' need.
- `paper.py check-brief`:
  - When `budget.json` exists in the song folder, verify that
    `brief.parameters.tempo` fits `bars_needed` at `brief.duration.ceiling_seconds`
    and `meter`. Reject a tempo that cannot fit, with a message pointing at
    the room table.
  - The interpreter's process (documented in `agents/interpreter.md` and
    exercised by a fixture test) records a widened range in `assumptions`:
    old range, new range, chosen tempo and why the old range had no fit. Do
    not add a new free-text field to `brief.json` for this.
- Docs: rewrite `SKILL.md` §1–2, `agents/interpreter.md`'s length-card
  section, and `references/metrics.md`'s duration/room-table rows to say:
  scan bars set the need; the table picks the slowest fitting tempo; no fit
  means widen the range with a recorded reason; never cut a line to fit.
  Remove the `--bars N` instructions.
- Tests:
  - the evidence fixture at `--quantile 0.95`, range 85–95, tempo 92 exits 2
    and says widen the range, not cut bars;
  - the same fixture at `--quantile 0.975`, range 100–110 recommends 105 BPM
    and 120 bars = 274 s against a 275 s ceiling;
  - a chosen tempo that does not fit exits 2; a fitting chosen tempo succeeds
    and records `recommended_tempo`;
  - `--bars` is an unknown argument;
  - `check-brief` accepts a fitting tempo and rejects a non-fitting one;
  - an existing no-scan budget test still passes.

**Done when:** the room table cannot see a planned form, no-fit exits non-zero
with the widen instruction, and the 0.975 reproduction returns 105 BPM.

### W2 — the scan owns the form plan and intake (D1, D5, D6, D7, D8)

**Files:** `scripts/paper.py` (`form-plan`, plan/check helpers as needed),
`scripts/intake_lyrics.py`, `SKILL.md` §2–5, `agents/composer.md`,
`references/paper.md`, `references/inputs.md`, `tests/test_form_plan.py`,
`tests/test_density.py`, `tests/test_intake_kinds.py`, `tests/test_live_docs.py`.

**Change:**

- `paper.py form-plan`:
  - Compute each section's need from the scan's per-line `est_bars`, exact
    (remove the 10% `threshold` tolerance in `_fit_vocal_bars`). Match lines
    to shape sections with the existing section matching rules.
  - Write `line_bars` into `form_plan.json`: one entry per lyric line
    (`{"verse_1.L1": 5, ...}`). Default allocation is each line's `est_bars`.
    If a shape section has more vocal bars than the sum of its lines' needs,
    distribute the extra bars deliberately and record the result in
    `line_bars`; if it has fewer, grow `vocal_bars` and section `bars` by the
    exact deficit.
  - Remove the shortfall path from `--keep-bars`. Keep the flag parsed for
    compatibility: when the shape already covers the need it behaves like the
    normal form plan and writes no `keep_bars` block; when the shape is short
    it exits 2 and writes neither `form_plan.json` nor `shape.json`.
  - Over-ceiling growth: if the brief has a non-empty `duration.allow_long`,
    grow and write as today. Otherwise write nothing, exit 2, and print the
    needed bars/seconds, the ceiling, and the slowest fitting tempo or the
    widen-range instruction. It must not suggest cutting lyric bars or
    `--keep-bars`.
  - `paper.py check` still compares section order and bars; old short plans
    remain readable but are rejected by intake until fixed.
- `intake_lyrics.py`:
  - Load per-line budgets from `form_plan.line_bars` when present; otherwise
    use the scan/record `est_bars`. Allocate each line at least its budget.
    If `form_plan.line_bars` sums to less than section `vocal_bars`, allocate
    the surplus explicitly (do not split by syllable share). If the plan gives
    a line fewer bars than its budget, or the form has fewer vocal bars than
    the sum of line budgets, record a hard density error and exit 1.
  - Remove `--allow-dense` from the parser and from the density handling.
    Keep `--strict-density` as a no-op compatibility flag. Default and strict
    both fail on a short line.
  - Write `line_bars` into `intake.json` and print each line's bars in the
    line/section cards. Build the skeleton's `bar_syllable_ranges` with the
    line's allocated bars, not a fixed 4 and not syllable-share of the
    section.
  - Keep `line_plan` generation as in 0.3.9; it will be consumed by W3.
- Docs: rewrite `SKILL.md` §2–5, `agents/composer.md` step 3–5,
  `references/paper.md` form-plan section/schema (include `line_bars` and the
  legacy `keep_bars` note), and `references/inputs.md` §3. Remove the 3-plus-1
  ceiling recipe and the `--allow-dense` instructions; state that an answer
  bar reservation waits for 0.4.0 (D12). Add the one-owner sentence: write
  one degree string per line and let `author_fill.py` use the skeleton's
  bars; never hardcode a fixed bar count in a helper script.
- Tests:
  - the 24-line, 120-bar fixture through `form-plan`: a 96-bar shape grows to
    120, every line gets 5 bars in `line_bars`, and no `keep_bars` block is
    written;
  - `--keep-bars` on a short shape exits 2 and writes nothing; on a
    sufficient shape it writes no `keep_bars` block;
  - `form-plan` with growth over the ceiling exits 2 and names the fitting
    tempo; with `duration.allow_long` it writes;
  - intake allocates a mixed section by each line's budget (for example a
    2-bar line and a 5-bar line, not a syllable-share split);
  - intake with a short form exits 1; `--allow-dense` is rejected as an
    unknown flag; `--strict-density` still exits 1 on the same short form;
  - the skeleton carries 5 `@line` bars for every 5-bar line;
  - doc contract tests assert the ceiling-cut wording and the old flags no
    longer appear in live docs.

**Done when:** the v0.3.7 plan cannot be written from the short shape;
intake refuses a short allocation; the skeleton has 5 bars per 14–15 syllable
line at the scan budget.

### W3 — the line plan and the fill use the same box (D8, D9)

**Files:** `scripts/author_fill.py`, `scripts/compile_abc.py`,
`scripts/line_plan.py` (only if a field needs clarifying),
`SKILL.md` §5, `agents/composer.md`, `references/inputs.md`,
`tests/test_author_fill.py`, `tests/test_line_plan.py`, `tests/test_breath.py`.

**Change:**

- `author_fill.py`:
  - Keep the skeleton's line bars as the only box; print the line bar count
    on error and in a short summary when a line is cut if helpful. A 5-bar
    line requires 5 bar cells; a string that stops after 4 fails naming the
    5th bar (the existing stop-before error is kept and tested).
  - Consume `intake.line_plan` when `--intake` is supplied:
    - inner breath at `after_syl` with `max_beats`: keep a written rest at
      that syllable boundary if present; otherwise insert a rest up to
      `max_beats` at that boundary; if the bar has no room, fail naming line
      and bar;
    - ending `rest:<b>`: reserve at least `b` trailing rest beats in the
      line's last bar using the existing trailing-shortening logic; fail if
      there is no room;
    - ending `hold` or `run`: no forced rest; `hold` must not be shortened by
      another reservation.
    - If `--intake` has no `line_plan`, do not claim one.
  - Update the docstring: `--breath` stays legacy; the line plan is the
    normal source of planned rests.
- `compile_abc.py`:
  - Remove the claim `line_plan_applied = bool(line_plan)` that says the plan
    was applied just because intake carried it.
  - In the report, record planned versus present inner breaths and endings
    per line (present/missing), using the compiled vocal events. Do not add a
    new hard gate for a missing breath in this release; the fill helper
    already fails a plan it cannot place, and a hand-written fill must not be
    able to claim a plan it ignored. Keep the existing `breath_space`
    warning behavior.
- Docs: update `SKILL.md` §5 and `agents/composer.md` to say the fill helper
  consumes the line plan; show the 5-bar line example, not a 4-bar box; state
  that `lines.json` is cut by the skeleton's bars and a generator must read
  those bars.
- Tests:
  - a 5-bar line from the evidence skeleton is cut into 5 cells; a 4-cell
    string fails naming the missing bar;
  - a line with an inner breath after syllable 7 gets a rest at that
    boundary and the planned ending rest is present in the score; a line
    without `line_plan` gets no forced rest;
  - a plan whose rest cannot fit fails clearly instead of dropping it;
  - `compile_abc` reports actual present/missing planned breaths and does not
    set `line_plan_applied` when the fill ignored them;
  - a filled score from the fixture still compiles with normal bar sums and
    syllable counts.

**Done when:** a 5-bar line stays 5 bars through skeleton → fill → compile,
and the line plan's inner breath and ending types are visible in the compiled
score when the plan asks for them.

### W4 — the read-back shows the leftover (D10)

**Files:** `scripts/compile_abc.py`, `scripts/craft_checks.py`,
`scripts/paper.py`, `references/paper.md`, `references/metrics.md`,
`tests/test_readback.py`, `tests/test_craft_report.py`,
`tests/test_check.py`.

**Change:**

- `compile_abc.py` line report: add per line `syllables`, `box_beats`,
  `sung_beats` and `leftover_beats` (`box_beats - sung_beats`). Keep the
  existing fields used by craft checks. Use the line's own bars from its
  `@line` references; a bar shared by two lines is out of scope for v1 as
  already documented.
- `craft_checks.py` read-back stop block: include the per-line accounting
  list from the compiler report. Keep the first-full-rest measurement and the
  existing craft threshold untouched. Remove the wording that treats a
  leftover trailing rest or next empty bar as a breath.
- `paper.py`:
  - `measure-readback` carries the line accounting into `read_back.json`
    under the measured stop answer (or a top-level measured block compared by
    `check --craft` as today).
  - `_readback_text("stop")` reports the first stop and points to the per-line
    table; it does not say a leftover is breathing.
  - `render_read_back` renders a per-line table with the four columns
    (`syllables`, `sung beats`, `box beats`, `leftover beats`) under the
    answers when measured data is present. An old unmeasured read-back still
    renders.
- No gate or target is added for leftover beats. A score with a large
  leftover still passes exactly as it did if the existing craft tests pass.
- Docs: `references/paper.md` describes the four per-line fields and the
  "mirror, not a gate" rule; `references/metrics.md` adds the definitions
  beside the other derived metrics.
- Tests:
  - read-back includes all four fields for every line; `leftover_beats`
    equals `box_beats - sung_beats` within rounding;
  - `read_back.md` contains the table and the stop sentence does not call a
    leftover a breath;
  - `check --craft` still compares the measured read-back and passes;
  - changing leftover beats alone does not fail any craft gate (mirror-only);
  - old read-back fixtures still validate.

**Done when:** a reviewer can see for every line how many syllables, sung
beats, box beats and leftover beats it has, without the skill calling the
leftover breathing or turning it into a threshold.

### W5 — docs contract sweep, release build and owner run

**Files:** `SKILL.md` (frontmatter and remaining references), `agents/*.md`,
`references/*.md`, `README.md` (only where the loop is described),
`tests/test_skill_md_contract.py`, `tests/test_roles_contract.py`,
`tests/test_live_docs.py`, `VERSION`, `CHANGELOG.md`, `dist/`, `PROGRESS.md`,
`docs/DECISIONS.md`, `docs/archive/E2E_0.3.10.md`.

- Read every changed page top to bottom for rot, contradiction and confusion.
  In particular:
  - no page says to change bar count to fit the ceiling;
  - no page recommends `--keep-bars` or `--allow-dense` for compression;
  - no page says "3 sung bars + 1 answer bar" as a ceiling fit for 0.3.10;
  - `--bars` is gone from the room-table instructions;
  - the line plan is described as consumed by `author_fill.py`;
  - the read-back table is described as a mirror, not a breath gate.
- Contract tests assert the removed strings/flags do not return and the new
  required names appear: `line_bars`, `recommended_tempo`, per-line
  `leftover_beats`, and the widened-range assumption instruction.
- `VERSION` and `SKILL.md` frontmatter to 0.3.10; `CHANGELOG.md` in the
  release voice: what changed for the composer, not a file list.
- Build all four artifacts with the existing build scripts. Extract them and
  run the suite from the extracted tree.
- Write `docs/archive/E2E_0.3.10.md` with the automated reproduction:
  - `song_budget.py` at q0.95 / 85–95 / 92 BPM refuses and says widen;
  - `song_budget.py` at q0.975 / 100–110 / 105 BPM reports 120 bars = 274 s
    against 275 s;
  - `form-plan` on the 96-bar shape grows to 120 bars with 5 bars per line,
    no `keep_bars`;
  - intake allocates 5 bars per line, no `--allow-dense`;
  - `author_fill` cuts five bar cells per line and applies the line plan;
  - read-back shows the four per-line numbers and calls the leftover a
    leftover;
  - the owner's live run on the Baghdad lyrics: the run's tempo, the score's
    line bars and the read-back table. That run is the release test.
- Run the suite twice, with and without `abc2midi`; run the extracted zip
  suite too.
- Update `PROGRESS.md` with last item, next item and suite result; add the
  decision rows in §9 to `docs/DECISIONS.md`.
- Tag `v0.3.10` only after the owner's live run passes. Archive this plan to
  `docs/archive/PLAN_0.3.10.md` and leave the pointer in `PROGRESS.md`.

**Done when:** all docs agree, artifacts build, the E2E log is true, the suite
is green both ways and from the extracted tree, and the tag is the owner's
call.

---

## 5. Housekeeping: branch, checkpoints, pushes, resume

This release changes the room table, the form plan, intake, the fill helper
and the read-back. The VM can drop. A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md`
or a remote URL.

**1. Branch and baseline first.** `git switch -c release/0.3.10` from
`v0.3.9` (or from `release/0.3.9` at `8d1e6c6` if the `v0.3.9` tag is pending);
tag the base `pre-0.3.10`; push the branch and tag. Bring the bug report and
evidence onto the branch before any code change. The plan commit
(`plan: 0.3.10`) is the first commit and holds this plan, the new
`PROGRESS.md` page and the archived 0.3.9 page. If any other tracked file is
dirty, stop and inspect. Do not fold it in and do not discard it.

**2. One commit per workstream item.** Message:
`W1: the room table owns the clock [suite: green]`. Never one big commit at
the end. Split only if a change genuinely spans two ideas.

**3. Push after every commit.** `git push -u origin release/0.3.10`. A step
that is not pushed is not done.

**4. Green at every checkpoint.** Intermediate commits may be red only when
the message names the expected failures and why. The last commit of each
workstream is green, run twice.

**5. `PROGRESS.md` in the same commit.** Three lines: last finished item,
next item, suite result and any open question. Keep `Branch`, `Plan`,
`Last updated`, `Tests` and `Next` accurate.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.
Do not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of
the shared branch. A wrong commit is fixed by a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after
every step run
`git bundle create /tmp/opencode/abc-score-writer-0.3.10-<item>.bundle --all`
and say where it is.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The exceptions that belong
are the release binaries in `dist/` and the templates in `docs/templates/`.

**Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0: branch, bug report, `pre-0.3.10`, suite both ways | `pre-0.3.10` |
| C1 clock | W1: room table and brief tempo | `v0.3.10-rc1` |
| C2 box | W2: form plan, `line_bars` and intake | `v0.3.10-rc2` |
| C3 fill | W3: line plan consumed by `author_fill` | `v0.3.10-rc3` |
| C4 mirror | W4: per-line read-back accounting | `v0.3.10-rc4` |
| C5 release | W5: docs, version, changelog, artifacts, E2E | `v0.3.10` after the owner run |

**10. No signature between steps.** The plan is approved once §3 is approved.
Run W0 to W5 without asking between workstreams or commits. Stop only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §3;
3. a push you cannot fix;
4. the release tag.

A question answerable from the plan or the code is answered there, written
into `PROGRESS.md`, and the work continues.

**Stop rule for a session.** If the context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

---

## 6. Execution order

| Step | Work | Done when |
|---|---|---|
| 0 | W0: base, branch, bug report, `pre-0.3.10`, suite both ways | W0 exit criteria |
| 1 | W1: room table owns the clock | no-fit exits 2; 0.975 fixture gives 105 BPM |
| 2 | W2: form plan and intake own the box | 96-bar shape grows to 120; 5 bars per line |
| 3 | W3: line plan consumed by the fill helper | 5-bar line and planned breaths survive to the score |
| 4 | W4: read-back shows per-line accounting | four fields per line; no breath claim |
| 5 | W5: docs sweep and release | docs agree, artifacts build, E2E true, tag after owner run |

W1 can run before W2; W2 needs W1's tempo rule only for the over-ceiling
message. W3 needs W2's per-line skeleton. W4 needs W2's line map and W3's
compiled score. W5 needs all four.

---

## 7. Out of scope

- **Raising the ceiling or changing the default quantile.** The default stays
  0.95; 0.975 stays an explicit option. The charter conflict over using a
  corpus statistic as a wall stays with the owner.
- **The 3-plus-1 answer bar and the answer-bar idea.** An explicit answer-bar
  reservation added on top of the scan budget is a 0.4.0 item; this release
  only stops using a short line to pay for it.
- **The chorus shape** (8 bars after a 32-bar verse, `chorus_2` copying the
  chorus head). Untouched.
- **New taste gates or craft thresholds.** The five ear tests and every
  existing gate stay as they are. Read-back leftover is a mirror, not a gate.
- **A shipped melody generator.** The composer still writes pitch; the tools
  cut, count and check. `author_fill.py` is the shipped helper; a hand-rolled
  helper is allowed only if it reads the skeleton's line bars.
- **Windows support, install scaffolding changes, OpenCode config changes.**
  Untouched in this release.

---

## 8. Definition of done

1. `song_budget.py --scan` with 24 × 5 = 120 bars at quantile 0.95, range
   85–95 and tempo 92 exits 2, prints the widen-range instruction and does
   not suggest cutting bars or recording a density waiver.
2. The same scan at quantile 0.975, range 100–110, names 105 BPM as the
   slowest fitting tempo and 120 bars = 274 s against a 275 s ceiling.
3. `--bars` is gone from the room-table CLI; the table never reports
   `bars_source: "planned"`.
4. `form-plan` on a 96-bar shape for the 120-bar lyric grows it to 120 bars
   with 5 bars per line in `line_bars`; `--keep-bars` cannot write the short
   form; a growth over the ceiling exits 2 and points at the brief tempo or
   `--allow-long`.
5. Intake allocates each line by its `line_bars` (or scan need for an old
   plan), refuses a short line with exit 1, rejects `--allow-dense`, and the
   skeleton carries the same line bar counts.
6. A 5-bar line from the skeleton reaches the fill and compile as 5 bars; a
   4-bar string fails naming the missing bar; the line plan's inner breath
   and `rest:<b>` ending appear in the compiled score when planned.
7. Read-back carries per line `syllables`, `sung_beats`, `box_beats` and
   `leftover_beats`; `read_back.md` shows the table; leftover is not called a
   breath and adds no gate or target.
8. `SKILL.md`, `agents/interpreter.md`, `agents/composer.md`,
   `references/paper.md`, `references/inputs.md` and `references/metrics.md`
   describe the new order and contain none of the removed ceiling-fit
   instructions or flags.
9. The suite is green twice, with and without `abc2midi`; the extracted
   `.zip` tree is green; all four artifacts build.
10. `VERSION` is 0.3.10, the changelog and decision rows are updated,
    `docs/archive/E2E_0.3.10.md` is true, every step is pushed, the plan is
    archived, and `v0.3.10` is tagged only after the owner's live run.

---

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release. The rows marked **supersedes**
replace an earlier accepted row; say so in the row.

| Date | Decision | Why | Status |
|---|---|---|---|
| 2026-12-16 | **The scan's `est_bars` is each line's floor; extra bars are allowed, fewer are not.** `form_plan.line_bars` carries the per-line count into intake and the skeleton | The v0.3.7 run cut every line from 5 bars to 4 before the words were written; the leftover proved the box was set by the clock | proposed |
| 2026-12-16 | **The room table always uses the scan's `bars_needed`**; `--bars` is removed | A table shown a planned form only reports the cost of the already-made cut; it cannot catch the cut | proposed |
| 2026-12-16 | **The clock is paid with tempo, not line length.** Choose the slowest tempo in range that fits the ceiling; no fit widens the range with a recorded assumption | 120 bars fit at 105 BPM with a 275 s ceiling; cutting to 96 bars made the words stop short and sounded hurried | proposed |
| 2026-12-16 | **`form-plan --keep-bars` cannot accept a shortfall** and writes no `keep_bars` block; **`intake --allow-dense` is removed**; density shortfall is a hard error | "To fit the ceiling" is not a reason to under-budget the words; the old pair let the short form through as warnings turned into an allowance | proposed; supersedes the 2026-12-12 `--keep-bars` row and the 0.3.6 keep-bars decision |
| 2026-12-16 | **One box owner: scan → form_plan.line_bars → intake.line_bars → skeleton → `author_fill.py`.** The composer's generator may not hardcode 4 bars | The box lived in the form plan, intake share and `gen2.py`; changing one did not change the others | proposed |
| 2026-12-16 | **`line_plan` is consumed by `author_fill.py`** (inner breaths and `rest:<b>` endings) or not claimed; `compile_abc` reports what is actually present | The score had 0 inner breaths while intake reported a breath on 24 of 24 lines; a plan nobody reads looks like work done | proposed |
| 2026-12-16 | **Read-back reports per line syllables, sung beats, box beats and leftover beats; it is a mirror, not a gate or target, and does not call leftover a breath** | "24 of 24 lines end with a rest" read as breathing when it was leftover from a pre-sized box | proposed |
| 2026-12-16 | **The 3-plus-1 answer-bar recipe is not a 0.3.10 fit path**; an explicit answer-bar reservation is deferred to 0.4.0 | The recipe exists only by taking a bar from the line, which D1 and D7 forbid | proposed |
| 2026-12-16 | **The ceiling default stays 0.95 and its charter conflict waits for the owner** | Raising the ceiling would hide this order bug; a shorter ceiling or longer poem would hit the same order | proposed |
