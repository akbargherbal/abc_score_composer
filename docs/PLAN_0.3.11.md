# Implementation Plan — 0.3.11: the short path and the honest report

**Date:** 2026-12-17
**Status:** proposed; §3 holds the decisions to approve.
**Base:** `release/0.3.11`, branched from `origin/release/0.3.10` at `6cafb2f`
(or the `v0.3.10` tag when it exists). The baseline tag is `pre-0.3.11`.
**Source:** `docs/BUG_REPORTS/REVIEW_0.3.10_WORKFLOW.md` and
`docs/BUG_REPORTS/evidence/v0310_workflow_review/`.
**One sentence:** keep the mechanical tools, shrink the default workflow to
scan → budget → write pitches → compile → report, and make craft tests and
style targets advice instead of gates.

---

## 0. In plain words

The v0.3.10 tools work. The wrapper around them costs too much.

The model read about 99,000 characters of rules before writing a note. It
produced 26 files for one score. It was told the five ear tests were hard
gates. It added ornaments until the melisma count passed, raised the top note
to pass the climax check, and let the score grow past the time ceiling. Its
plan was written after the music, and its "source" lyrics were typed by the
model, so the lyrics check compared the model's copy with the model's copy.

A second run skipped the wrapper. It read no new docs, wrote pitches and
compiled in six tool calls, and the owner called that score good. It still
lost line alignment, skipped the saved lyrics, and left no reproducible
record.

0.3.11 takes the second run's shape and adds the missing safeguards:

- Mechanical checks block a broken file. Craft tests and style targets are
  reported and never block delivery.
- The default path is short: save the words, scan and budget, write one pitch
  per syllable, compile, deliver a small package.
- Shape, formal plan, owner pages, record and read-back become an opt-in
  **full review**.
- A tool saves the owner's words verbatim before the composer edits them.
- Words set the line; tempo pays the clock; a conflict produces one trade
  card, not a silent `allow_long` or a cut line.
- The fill helper owns durations, syllable counts, bar cuts and `@line`
  references. The composer writes pitches and optional rhythm settings. The
  prosody and line plan feed that helper.
- `SKILL.md` becomes a short working sheet. Schemas, package rules and review
  pages move to references opened only when needed.

The compiler, validator, lyric scan, room-table arithmetic, per-line
read-back table and package trace stay.

---

## 1. What the review found

Checked against `origin/release/0.3.10` and the review evidence.

| Finding | What the code does now | Evidence |
|---|---|---|
| Reading tax before the first note | `SKILL.md` is 20,504 chars; all skill docs total about 99,000 chars. Run 1 returned 70,865 chars in six documentation reads before writing a file. | Review §5.1; `SKILL.md`, `references/*.md` at `6cafb2f` |
| Paperwork for a small score | `package_out.py` has 19 required slots and 4 owner pages; Run 1 shipped 26 files for a 4.9 KB score. | `scripts/package_out.py` `SLOTS`; review §5.2 |
| The plan was written after the score | `paper.py plan` writes an empty plan; `setplan.py` filled it from the finished pitches; the plan check then compared the score with itself. | review §5.2; `1_skill_run/setplan.py` |
| Source words were not protected | The model typed `lyrics.txt` and copied it to `lyrics_working.txt`; `check_lyrics.py` compared two model-written files. | review §5.2; `scripts/check_lyrics.py` |
| Fill format mixes four jobs | `author_fill.py` takes `degree:beats`: pitch, duration, syllable groups and bar cuts in one string. Both runs wrote their own generator instead. | review §5.3; `scripts/author_fill.py` |
| No line map on the fast route | Literal syllable tokens in Run 2 gave no line map and 376 syllable slots against 385 scanned. | review §5.6; `2_own_method/report.json` |
| No real words in `w:` | `compile_abc.py` writes placeholder labels `s1`, `s2`, … into `song.validation.abc`; neither score carries the Arabic words under its notes. | `scripts/compile_abc.py`; review §5.3 |
| Craft checks act as gates | `validate_and_inspect.py --strict` sets `hard_fail` on craft rows and targets; `package_out.py` refuses a craft `fail`. | `scripts/validate_and_inspect.py:1340-1361`; `scripts/package_out.py:197-220` |
| Conflicting gate rules | `SKILL.md` §5 calls all five ear tests hard gates; §6 says only four mechanical errors are hard and "everything else is a report"; `references/gates.md` calls craft a gate. | review §5.4 |
| Decoration is rewarded | A melisma minimum of 1.4 sits beside "do not add decoration"; Run 1 added ornaments until 1.52 and raised the peak to F5. | review §5.4; `references/inputs.md` §6 |
| Length conflict has no clean door | `song_budget.py` exits 2 before writing `budget.json`; `check-brief` only checks tempo fit when `budget.json` exists; the model invents `min_seconds` and hand-writes `allow_long`. | review §5.5; `scripts/song_budget.py:297-314`; `scripts/paper.py:790-821` |
| Duration says two things | `compile_abc.py` fails `duration_over`; the inspector prints "reference, not a gate" above the reference window. | `scripts/compile_abc.py:1489-1509`; `scripts/validate_and_inspect.py:936-946` |
| Prosody is computed but unused | `prosody_weight.py` and `line_plan.py` calculate weights, breaths and endings. Run 1 bypassed `author_fill.py`; 17 of 22 inner breaths were missing and 17 of 28 lines had `applied: false`. | review §5.5; `song.report.json` |
| What works | Compiler, validator, lyric scan, room-table arithmetic, per-line read-back and package trace all worked without hand-written notation. | review §4 |

---

## 2. What changes

| Piece | From (0.3.10) | To (0.3.11) |
|---|---|---|
| Gate policy | Craft tests and declared targets block `--strict` and packaging; rules appear in three pages with different lists | Mechanical validity is the only gate. Craft rows and style targets are measurements with status `pass` / `below`; never a gate and never a reason to block a zip. One policy lives in `references/gates.md`. |
| Default mode | 19 required files and 4 owner pages | Default delivery requires source words, scan, budget, compact brief, auto form plan, intake/skeleton, melody source, fill, score, validation, one compact `report.json` and provenance. No owner pages, shape, formal plan, record or read-back. |
| Full review | The only path | Opt-in with `brief.mode: "full_review"` or `package_out.py --full-review`; requires `brief.md`, `shape.json/.md`, `plan.json`, `record.json/.md`, `read_back.json/.md`, `craft.json` and `song.report.json`, and runs `paper.py check`. |
| Source words | Model types `lyrics.txt`; check compares copy with copy | `save_lyrics.py` saves the owner's lyric text verbatim (section tags and cues kept) into `lyrics.txt`, writes `source.json` with sha256, and copies it to `lyrics_working.txt`. `check_lyrics.py` verifies the saved source hash and compares the working layout with that source. |
| Length order | Words set bar floor; tempo chosen; failure before `budget.json`; model invents bounds or `allow_long` | `song_budget.py` always writes `budget.json` and prints one trade card: widen tempo, longer ceiling, or explicitly accepted shorter line. `check-brief` recomputes fit from scan + tempo + ceiling without needing `budget.json`. Owner bounds are optional and never invented. A chosen trade is recorded with its reason and price. |
| Composer input | One `degree:beats` string per line | Default `melody.json`: one pitch per scanned syllable, an optional list for a melisma on one syllable, and an optional rhythm setting (`A`/`B`/`C`) per line. `author_fill.py` supplies durations, syllable counts, bar cuts, breaths/endings and `@line` ranges. Legacy `degree:beats` stays as an explicit override. |
| Line mapping | Literal syllables silently bypass the line map | Default path requires `@line` references. Missing lines, wrong syllable totals or literal syllables fail before packaging. |
| Words under notes | `w:` in validation ABC has `s1`, `s2`, … | `w:` lines use the real Arabic syllables from intake (and literal syllables only in legacy override). The compact report carries a bar/syllable/word table. |
| Prosody | Weights and line plan are optional and skipped | Scan reports syllable weights, a named metre match when a line scans, foot cuts, and a free-verse fallback when it does not. `line_plan` offers 2-3 rhythm settings per line from the weights and foot cuts; `author_fill.py` consumes the chosen setting. Report only, never a gate. |
| Reading load | `SKILL.md` plus six references before the first note | Default working sheet is `SKILL.md` alone, capped at 12,000 chars. It holds the short loop, the `melody.json` contract, one worked half-line, prosody advice and the gate policy pointer. Schemas, package slots, full-review pages and metrics move out of the mandatory path. |
| Version and artifacts | 0.3.10 | 0.3.11, changelog, dist artifacts, extracted-tree suite, owner run, tag `v0.3.11` after the run. |

---

## 3. Decisions

These are the decisions to approve. The rest follows from them.

**D1. Truth is mechanical. Taste is reported.** Mechanical gates are:
notation and compile (`bar_sum`, `syl_mismatch` / `no_syl`, `grid`, `range`,
`bad_chord`, `bad_motif`, `bad_repeat`, `bad_group`, `bad_tie`, `bad_meter`,
`bad_section`, `bad_fill`, `bad_meta`, `bad_syl`, `bad_duration`,
`empty_section` / `empty_song`, `voice` / `bar_count`, `native_format`,
`abc2midi` errors/warnings, `DURATION unrepresentable`), word fidelity, line
map / syllable coverage, `duration_over` and empty provenance. Craft rows,
style targets and corpus bands are reports. `validate_and_inspect.py --strict`
gates only the mechanical list. Its craft rows use `status: "pass"` or
`"below"`; a `below` row never changes `ok` and never blocks packaging.
`package_out.py` stops reading craft `fail` as a refusal; `--allow-craft` and
`--require-craft` become accepted no-ops with a one-line deprecation notice.
This supersedes the rows that made the five ear tests and variation hard
gates.

**D2. `brief.json` stays; the paper trail becomes full review.** The compact
brief is needed by scan, budget and compile: it owns parameters, duration,
owner bounds and the style note. What leaves the default path is the paperwork:
`brief.md`, `shape.json/.md`, formal `plan.json`, `record.json/.md`,
`read_back.json/.md`, `craft.json` and the full `song.report.json`. Default
mode writes one compact `report.json`. Full review is opt-in through
`brief.mode: "full_review"` or `--full-review` and runs the paper checks.

**D3. One policy page.** `references/gates.md` is the only home of the gate
list and the difference between mechanical gates and reports. `SKILL.md` keeps
three plain lines and a pointer. `references/inputs.md`, `references/metrics.md`,
`references/style_targets.md` and `references/paper.md` describe measurements
and formats, not a second gate list. The inspector's "reference, not a gate"
message is fixed: the window is a reference; `duration.ceiling_seconds` is
checked by `compile_abc.py` as `duration_over`; an explicit recorded trade is
the only way past it.

**D4. Save the source before anyone edits it.** `save_lyrics.py` is the first
tool in every run. It splits the owner's paste on the style/lyrics separator
when present; if the split is unclear it stops and requires `--lyrics-file`
or `--text`, never guessing. It copies the lyric bytes verbatim, including
`[section | performance cues]`, writes `source.json` with the sha256 and byte
count, and writes a byte-identical `lyrics_working.txt`. `check_lyrics.py`
verifies `lyrics.txt` against `source.json` and compares the working layout's
word sequence with `lyrics.txt`. Packaging requires `source.json`. The
composer never writes `lyrics.txt`.

**D5. Words set the line, tempo pays the clock, the owner sees one trade.**
The order is fixed and tested:

1. Scan words; each line's `est_bars` is its bar floor.
2. Choose a tempo inside the owner's range; the room table uses the scan's
   `bars_needed`.
3. Compare the resulting seconds with the ceiling.
4. If it does not fit, `song_budget.py` still writes `budget.json`, prints one
   `TRADE` card with the numbers for each choice, and exits 2.

The three choices are: widen the tempo range with a reason; accept a longer
ceiling (`allow_long`) with a reason; or accept shorter lines
(`duration.trade.kind: "shorter_line"`) with the exact line bars and the price
in beats per syllable. The last is never automatic. In an interactive session
the interpreter asks the owner once using that card. In an unattended run the
interpreter may choose and records `accepted_by: "assumption"` and the reason
in `duration.trade`; it may not silently shorten a line. `form-plan` still
refuses a shortfall unless `duration.trade.kind == "shorter_line"` matches it.
`check-brief` always recomputes fit from `lyrics_scan.json`, tempo, meter and
ceiling, even when `budget.json` is absent. `min_seconds` and `max_seconds` are
optional and written only when the owner gave a length; the derived
`ceiling_seconds` stays separate and is not called an owner range.

**D6. The composer writes pitches; the tool owns counting and bar cuts.**
Default input is `melody.json` (`schema: "melody/1"`): one entry per scanned
syllable; an entry is a degree string (`"1"`, `"b3+"`) or a list of degrees
for a melisma on that syllable; an optional line-level `rhythm` names one of
the settings the prosody card offers. `author_fill.py` validates the pitch
count against `intake.json`, uses the skeleton's per-line bars, consumes
`line_plan` breaths/endings and prosody rhythm, writes `fill.json` v1, and
always writes `@line:a-b` syllables. A count mismatch, a missing line, or a
literal syllable in the default path is an error before a fill is written.
Legacy `degree:beats` stays available through `--legacy-lines` for a manual
override or full review.

**D7. Line alignment is checked, not hoped for.** When `--intake` is passed,
default compile requires every intake line to be referenced and the total
syllable slots to equal the scan's total. A literal-syllable bar fails with
the bar and line named. Legacy override mode may still use literal syllables
under `--allow-literal-syl`, and its report says `line_map: false`. The
compiler writes the real syllable text into the validation `w:` lines; the
compact report includes a word-by-note table.

**D8. Prosody feeds the music.** `intake_lyrics.py --scan` adds a `prosody`
block per line: the syllable tokens unchanged, H/L weights, a metre match when
the weight pattern matches a named classical metre in
`assets/prosody_meters.json`, the foot cuts, and `scans: true/false`. A line
that does not match a known metre is marked and gets the free-verse fallback:
no forced feet, no failure. `line_plan.py` uses the weights and foot cuts to
offer 2-3 rhythm settings per line (for example balanced, reciting, lifted)
with heavy syllables held at least as long as light ones. `author_fill.py`
uses the chosen setting; the composer may vary settings by section. Unknown
metres and irregular lines are flags for the composer and owner, never gates.

**D9. The default path is one readable sheet.** `SKILL.md` is capped at 12,000
characters by a test and contains only: the default loop, `melody.json`
contract with one worked half-line, how to read the prosody card, a short
text-setting note, the mechanical/report split in three lines, and links.
Package slots and schemas live in references (`references/package.md`,
`references/inputs.md`, `references/blueprint_schema.md`,
`references/paper.md`). The old heading "Natural length" is replaced by
"Build the skeleton". A reading-load test measures `SKILL.md` alone; no
reference is mandatory before the first note.

**D10. Keep the tools that earned their place.** No rewrite of the compiler,
validator, lyric scan, room-table arithmetic, per-line read-back table or
package trace. They gain the checks and outputs named above. `fill.json` v1
stays the compiler input; `melody.json` is the writer's input and
`author_fill.py` emits v1.

**D11. No new taste gate.** No new craft threshold, corpus band or style
minimum blocks anything. Target minima stay in the report so the owner can
see them; the path to delivery no longer asks the composer to decorate or
raise a note to turn a row green.

**D12. Version and packaging.** `VERSION` is 0.3.11. Default and full-review
packages keep fixed slot names and `trace.jsonl`; default removes the owner
pages and formal papers from required slots, full review keeps them.

---

## 4. Workstreams

### W0 — baseline and branch

**Files:** none in the skill code; git, `PROGRESS.md`, this plan.

- Branch `release/0.3.11` from `origin/release/0.3.10` at `6cafb2f` (or from
  `v0.3.10` when tagged). Tag the base `pre-0.3.11` and push branch and tag.
- Bring the review commit `8bcf734` onto the branch with the review and its
  evidence. Existing 0.3.10 line-box evidence stays.
- Run `python3 -m pytest -q` twice: with `abc2midi` present and absent. Record
  both results.
- Archive `PROGRESS.md` to `docs/archive/PROGRESS_0.3.10.md` and write a
  0.3.11 progress page with the workstreams below.
- Commit the plan and progress page (`plan: 0.3.11 ...`) after the base tag.

**Done when:** branch and base tag are pushed; suite result is written both
ways; `PROGRESS.md` names 0.3.11 and the next item.

---

### W1 — one gate policy: mechanical blocks, craft reports (D1, D3, D11)

**Files:** `scripts/validate_and_inspect.py`, `scripts/package_out.py`,
`scripts/craft_checks.py`, `references/gates.md`, `references/style_targets.md`,
`references/metrics.md`, `references/inputs.md`, `tests/test_craft_report.py`,
`tests/test_package_out.py`, `tests/test_duration_gate.py`, new
`tests/test_gate_policy.py`.

**Change:**

- In `validate_and_inspect.py`, remove craft rows and declared style targets
  from `hard_fail`. Mechanical errors remain as listed in D1. Change craft row
  status to `pass` / `below` and target status to `met` / `below`; keep the
  measured values and details. `--strict` affects only mechanical checks.
  Existing `waivers` in the brief are accepted and shown as notes; no waiver
  is required to deliver, and a missing waiver never fails.
- In `package_out.py`, remove the craft refusal and the craft check in
  `craft_reason`. `--allow-craft` and `--require-craft` parse as no-ops and
  print one deprecation line. Packaging still gates words fidelity, compile
  mechanical status, line map/coverage, duration trade, source record and
  provenance.
- Fix the duration wording: the inspector describes the lyric window as a
  reference, while `compile_abc.py` owns `duration_over`. The inspector must
  not call the ceiling a gate or non-gate in a way that contradicts the
  compiler. The final trade-record message lands with W3; W1 keeps the
  existing `allow_long` door and removes the contradiction.
- Rewrite `references/gates.md` as the single gate policy. Remove the second
  gate lists from `SKILL.md`, `references/inputs.md`, `references/metrics.md`
  and `references/style_targets.md`; leave pointers to `gates.md`.
- Keep the style ledger in the brief and report every kept/adapted/scheduled/
  dropped term with its measurement. A target `below` prints a number and
  reason, never a repair order.

**Tests:**

- A score with a craft `below` row and an unmet declared target packages
  cleanly and prints the rows as reports.
- A mechanical error (`bar_sum`, `syl_mismatch`, `duration_over`, `voice`)
  still fails `--strict` and blocks packaging.
- `--strict` with a failing craft row exits 0 when mechanical checks pass.
- `--allow-craft` / `--require-craft` are accepted with the deprecation line
  and do not change the result.
- `test_gate_policy.py` checks that `references/gates.md` is the only page
  carrying a gate list and that no page says a craft row blocks delivery.
- A `duration_over` failure still names the ceiling and the recorded
  exception; no message says the reference window is a gate. The exact
  trade-record wording is tested in W3.

**Done when:** a finished score with an unmet style target can be delivered
without a waiver and the report states the target as advice; every mechanical
break still blocks.

---

### W2 — save the owner's words and check against them (D4)

**Files:** `scripts/save_lyrics.py` (new), `scripts/check_lyrics.py`,
`scripts/package_out.py`, `scripts/build_release.py` / install allowlist,
`tests/test_lyrics_fidelity.py`, new `tests/test_save_lyrics.py`,
`agents/interpreter.md`.

**Change:**

- Add `save_lyrics.py`:

  ```bash
  python3 <skill>/scripts/save_lyrics.py <song-dir> --from input.txt
  ```

  It finds the lyrics after the `---` separator when present. If there is no
  separator or the lyric part is unclear, it exits 2 and asks for
  `--lyrics-file PATH` or `--text TEXT`; it never guesses or paraphrases. It
  writes `lyrics.txt` byte-for-byte with section tags and performance cues
  kept, writes `lyrics_working.txt` as a byte copy, and writes `source.json`:

  ```json
  {"schema": "lyrics_source/1", "sha256": "...", "bytes": 1234,
   "source": "input.txt"}
  ```

- `check_lyrics.py` reads `source.json` when it exists: a hash mismatch for
  `lyrics.txt` fails with `[source_changed]`; a missing `source.json` fails
  in song mode with a message naming `save_lyrics.py`. It then compares
  working words against the saved source as today (tags, cues, punctuation,
  line breaks and whitespace free; tashkeel named, not blocking). The legacy
  `--source/--working` paths keep working without `source.json`.
- Packaging requires `source.json` and runs the source check before the word
  check.
- `agents/interpreter.md` says: run `save_lyrics.py` before splitting style,
  never type or retype `lyrics.txt`. The composer only edits
  `lyrics_working.txt`.

**Tests:**

- `input.txt` with `[Verse 1 | voice]` and a cue line saves both tags and
  words byte-identically; `source.json` sha256 matches.
- Retyping or dropping a cue in `lyrics.txt` fails `check_lyrics.py` with
  `[source_changed]`.
- Working layout that moves/changes/drops a word fails; punctuation and line
  splits pass; tashkeel-only change is named and exits 0.
- No separator and no `--lyrics-file` exits 2 and writes no `lyrics.txt`.
- Packaging without `source.json` fails by name.

**Done when:** the source words can only enter through `save_lyrics.py`, and
every later edit is checked against that saved text.

---

### W3 — resolve length before writing; always write the room table (D5)

**Files:** `scripts/song_budget.py`, `scripts/paper.py` (`check-brief`,
`form-plan`), `scripts/intake_lyrics.py`, `references/paper.md`,
`references/inputs.md`, `tests/test_lyric_budget.py`,
`tests/test_brief_contract.py`, `tests/test_duration_gate.py`, new
`tests/test_trade_card.py`.

**Change:**

- `song_budget.py` always writes `--out` (default `budget.json`) before any
  exit, including no-fit. Keep the full tempo table. On failure, print one
  `TRADE` card with: the slowest fitting tempo or the widened range needed;
  the ceiling needed in seconds/minutes; the bars-per-line cut and the
  resulting beats per syllable. Exit 2. Never suggest only a density waiver
  or only a cut line.
- Brief duration schema: `min_seconds` and `max_seconds` become optional when
  the owner gave no length; do not invent them. `ceiling_seconds`,
  `natural_seconds` and `bar_budget` still come from the budget card. Add
  `duration.trade`:

  ```json
  {"kind": "widen_tempo|longer_ceiling|shorter_line",
   "reason": "...", "old": "...", "new": "...",
   "accepted_by": "owner|assumption",
   "line_bars": {"verse_1.L1": 4},
   "cost": {"beats_per_syllable": 0.55}}
  ```

  `line_bars` and `cost` are required for `shorter_line`. `check-brief
  --allow-long "why"` records `kind: "longer_ceiling"` plus the reason.
- `paper.py check-brief` recomputes fit from `lyrics_scan.json`'s
  `bars_needed` (or the trade's `line_bars` when `kind == "shorter_line"`),
  the brief's meter, tempo and `ceiling_seconds`. It does not depend on
  `budget.json` existing. It requires `allow_long` to have a matching
  `longer_ceiling` trade (`check-brief --allow-long` writes both); rejects
  invented owner bounds; prints `ok` with the chosen trade and its cost.
  `compile_abc.py`'s `duration_over` message names the same trade record.
- `paper.py form-plan` still refuses a short line unless the brief carries a
  matching `shorter_line` trade, and writes the trade's line bars into
  `form_plan.line_bars` and (when present) `shape.json`. No automatic cut.
- `intake_lyrics.py --default-form` (new, used by default path) builds
  `form_plan.json` from lyric section tags and the scan's `est_bars` (or the
  accepted trade's `line_bars`), writes the skeleton and refuses any short
  line that lacks the trade. It does not require `shape.json`.
- Interactive mode asks the owner one question with the three trade choices.
  Unattended mode may pick one and must record `accepted_by: "assumption"`,
  reason and cost; it never invents a `min_seconds` / `max_seconds`.

**Tests:**

- Review case: 24 lines × 5 = 120 bars (or 136 total including the 4 wide
  lines) in 90-110 BPM with 275 s ceiling exits 2, writes `budget.json`,
  prints all tempo rows and a `TRADE` card, and names a fitting tempo if one
  exists in range.
- `check-brief` fails the same case when `budget.json` is absent, using the
  scan directly.
- A brief with no owner length omits `min_seconds` / `max_seconds`; adding
  invented bounds is rejected or not required.
- Quick check: default path stops before writing a fill when no trade is
  recorded.
- `longer_ceiling` trade with reason passes `check-brief` and compile;
  `shorter_line` trade with wrong/missing `line_bars` or cost fails; matching
  trade lets `form-plan` and default intake write those bars and reports the
  cost.
- `check-brief` does not pass fit just because `budget.json` is missing.

**Done when:** a length conflict produces one card with numbers and no silent
choice; the budget file always exists; fit is checked from the scan.

---

### W4 — composer writes pitches; tool owns bars and counting (D6, D7, D10)

**Files:** `scripts/author_fill.py`, `scripts/compile_abc.py`,
`scripts/scaffold_fill.py`, `references/blueprint_schema.md`,
`references/inputs.md`, `scripts/build_release.py`/allowlist,
`tests/test_author_fill.py`, `tests/test_lines_pitch_input.py` (new),
`tests/test_lyrics_fidelity.py`, `tests/test_inspect_matrix.py`.

**Change:**

- Define `melody.json` (`melody/1`):

  ```json
  {
    "schema": "melody/1",
    "lines": {
      "verse_1.L1": {
        "rhythm": "A",
        "pitches": ["1", "2", "b3", "2", "1", "5-", "1", "5"]
      },
      "verse_1.L2": {
        "pitches": ["5", ["4", "3"], "2", "1"]
      }
    }
  }
  ```

  One entry per syllable; a nested list is one syllable sung with a melisma.
  `rhythm` is optional and names a setting from the prosody card. The tool
  never takes bar cuts or note lengths from the model in this format.

- Upgrade `author_fill.py`:
  - `--melody melody.json --skeleton ... --intake ... --out fill.json` is the
    default path. Check each line's pitch entry count against the intake
    syllable count; error before writing on mismatch, naming line, expected
    and got.
  - Use the skeleton's per-line bars as the only box. Convert pitches plus the
    chosen rhythm setting into `degree:beats` cells filling every bar exactly;
    apply `line_plan` inner breaths and `rest:<b>` endings; write `@line:a-b`
    for every bar. No literal syllables.
  - `--legacy-lines lines.json` keeps the old `degree:beats` input for
    explicit overrides. Hand-written bars are an override; a helper that
    hardcodes bar counts is not allowed.
  - `scaffold_fill.py` and `--check-fill` keep their current roles; scaffold
    still writes legal rest rows.
- `compile_abc.py`:
  - With `--intake`, default strict mode requires all intake lines referenced
    and total used syllables equal to scan totals. Literal syllables fail with
    the bar and line, unless `--allow-literal-syl` is passed for legacy
    override; that mode's report carries `line_map: false`.
  - Emit actual syllable text in validation `w:` lines (from intake, or from
    literal tokens in override mode). Keep the validation ABC's `w:` alignment.
  - In the compile report add `word_table` rows: bar, line, syllable index,
    syllable text, note count. Keep `line_map` and `syllables_used` honest.

**Tests:**

- An 8-syllable line over its scan bars from a pitch list produces exact bar
  sums, `@line:1-…`, and `fill.json` v1 accepted by `--check-fill` and
  `compile_abc.py`.
- Wrong pitch count (7 or 9 for 8 syllables) fails before `fill.json` is
  written and names the line and count.
- A nested pitch list makes one syllable with two notes and still keeps the
  scan syllable total.
- Literal syllables fail default compile with `--intake` and pass only with
  `--allow-literal-syl`; the report then says `line_map: false`.
- Missing line or partial line fails default compile; all lines present
  passes and reports total syllables equal to scan.
- Validation ABC `w:` lines contain the Arabic syllable tokens, not `s1`.
- Legacy `--legacy-lines` still accepts the old degree string.

**Done when:** the composer can write one pitch per word syllable, and the
tool emits bars, counts, alignment and a real word table without hand-kept
counts.

---

### W5 — prosody, metre and rhythm settings feed the writer (D8)

**Files:** `scripts/prosody.py` (new), `scripts/prosody_weight.py`,
`scripts/line_plan.py`, `scripts/intake_lyrics.py`, `scripts/rhythm_menu.py`,
`assets/prosody_meters.json` (new), `references/vocal_craft.md`,
`references/metrics.md`, `tests/test_prosody_weight.py`,
`tests/test_line_plan.py`, `tests/test_prosody.py` (new),
`scripts/build_release.py`/allowlist.

**Change:**

- Add `assets/prosody_meters.json`: named classical metres with canonical foot
  patterns in H/L notation and foot boundaries. Include at least al-Kāmil,
  al-Wāfir, al-Ṭawīl, al-Basīṭ, al-Ramal, al-Khafīf, al-Sarīʿ and
  al-Mutaqārib. Each entry names its source/definition; this is a small
  matching table, not an arud treatise.
- Add `scripts/prosody.py`:
  - Input one line's tokens and H/L weights (from `prosody_weight.weights`).
  - Match the pattern against canonical foot patterns, allowing the documented
    classical licences (for example final foot cut, isolated ziḥāf) and
    reporting the matched foot cuts and irregular positions.
  - Return `{meter, feet, scans, irregular, fallback}`. No match is
    `scans: false, fallback: "free"`; it is a report, not a gate.
  - Offer 2-3 rhythm settings per line (`A` balanced, `B` reciting, `C`
    lifted) from the syllable weights and foot cuts, with the heavy/light beat
    values shown; heavy syllables are never shorter than light ones. Use
    existing rhythm vocabulary/corpus counts where a bar count is available.
- `intake_lyrics.py --scan` includes a `prosody` block per line and summary:
  meter guess, scans flag, weight string, foot cuts, rhythm settings, and
  lines flagged. `line_plan.py` consumes the same scan block so breath
  placement and ending choice agree with the foot cuts. Keep `line_plan`
  report-only and consume its breaths/endings in `author_fill.py`.
- `rhythm_menu.py` may read the same offerings; its optional role stays
  optional. No new gate.
- Update `references/vocal_craft.md` with a short plain section: use the
  prosody card to see foot cuts and heavy syllables, choose settings per
  section, do not add notes to raise a melisma number. Put the same short
  advice in `SKILL.md`.

**Tests:**

- A known al-Kāmil line from a fixture matches, gets foot cuts and
  `scans: true`.
- An irregular or altered line is flagged with the irregular syllable
  position; it still scans as a report and writes no error/gate.
- A free-verse line returns `fallback: "free"`, no made-up feet, no failure.
- Every rhythm setting generated for a line fills the line's bars exactly;
  each heavy syllable's assigned duration is >= a light neighbour's where
  the rule applies.
- Two settings differ (pattern or note distribution) on a sample line;
  section variation is reported.
- `author_fill.py` pitch input with `rhythm: "B"` uses B's durations;
  omitting `rhythm` uses the default and still fills bars.
- Scan and intake output remains deterministic for the same lyric.

**Done when:** the weights, line plan, meter card and rhythm settings all
appear in the writing input and change the generated fill; none is a gate.

---

### W6 — short default path, compact report and opt-in full review (D2, D9)

**Files:** `SKILL.md`, `references/package.md` (new),
`references/inputs.md`, `references/blueprint_schema.md`,
`references/paper.md`, `references/gates.md`, `references/metrics.md`,
`agents/composer.md`, `agents/interpreter.md`, `agents/song.md`,
`scripts/package_out.py`, `scripts/validate_and_inspect.py`,
`scripts/intake_lyrics.py`, `scripts/paper.py`,
`tests/test_skill_md_contract.py`, `tests/test_live_docs.py`,
`tests/test_package_out.py`, `tests/test_package_v3.py`,
`tests/test_artifact_truth.py`, new `tests/test_default_mode.py`,
new `tests/test_reading_load.py`.

**Change:**

- Default loop in `SKILL.md`:
  1. `save_lyrics.py` saves source and working copy.
  2. `intake_lyrics.py --scan`; `song_budget.py`; write compact `brief.json`.
  3. `intake_lyrics.py --default-form` writes auto `form_plan.json`,
     `intake.json` and `blueprint_skeleton.json`.
  4. Write `melody.json` (one pitch per syllable; optional melisma list and
     rhythm setting).
  5. `author_fill.py --melody ... --intake ... --out fill.json`; compile with
     `--strict`; run `validate_and_inspect.py` to write `report.json`.
  6. `package_out.py` delivers the default zip and names `out.zip`.
  Include one worked half-line showing `melody.json`, the prosody line and the
  generated bar; link `references/vocal_craft.md` and `references/gates.md`.
- Default package slots in `references/package.md` and `package_out.py`:
  required `lyrics.txt`, `source.json`, `lyrics_working.txt`, `brief.json`,
  `budget.json`, `lyrics_scan.json`, `form_plan.json`, `intake.json`,
  `blueprint_skeleton.json`, `melody.json`, `fill.json`, `song.abc`,
  `song.validation.abc`, `report.json`, `provenance.json`, plus `15_trace.jsonl`
  and `16_work/`. Optional in default: `song.report.json`, `craft.json`,
  `lines.json`, helper files. No `brief.md`, `shape.json/.md`, `plan.json`,
  `record.*`, `read_back.*` required or generated by default.
- Compact `report.json` from `validate_and_inspect.py --compact-out` (and
  default call): skill version, source hash, mechanical `ok`/errors, duration
  and tempo, bar count, line/syllable total vs scan, word-table summary,
  craft five rows as `pass/below`, style targets `met/below`, prosody summary,
  waivers/notes (informational), package slots. Keep `song.report.json` and
  `craft.json` for full review/verbose.
- `brief.json` optional `"mode": "delivery" | "full_review"` (default
  delivery). `package_out.py --full-review` overrides. Full review requires
  the old paper slots: `brief.md`, `shape.json/.md`, `plan.json`,
  `record.json/.md`, `read_back.json/.md`, `craft.json`, `song.report.json`,
  and runs `paper.py check`. `paper.py` commands remain available and are
  only run in full review. Owner pages are rendered only in full review.
- `paper.py plan` / full review: if used, the plan is generated before
  `melody.json`; `paper.py check` still verifies form/record/read-back, but no
  page calls plan agreement "proof of forethought".
- Rewrite `SKILL.md` to <= 12,000 chars: default loop, `melody.json` example
  and one worked half-line, prosody note, three-line gate policy and links.
  Remove package slot lists, full schema tables, craft thresholds and paper
  schema from `SKILL.md`; move package rules to `references/package.md`.
  Replace "Natural length" with "Build the skeleton".
- Update `agents/composer.md`, `agents/interpreter.md` and `agents/song.md`
  for the default loop and full review option; remove "shape first" from the
  default path, keep it under full review.
- Reading-load test: `len(SKILL.md) <= 12_000`; check no reference is named
  mandatory before first note; measure and record default bytes; update
  `measure_footprint.py` baseline if needed without relaxing the cap.

**Tests:**

- A default run on a small fixture produces only the default required slots
  and one compact `report.json`; it contains no owner pages or formal plan.
- The same folder with `mode: "full_review"` or `--full-review` requires the
  paper slots; missing one fails by name; `paper.py check` runs.
- `report.json` contains mechanical status, line/syllable totals, real word
  table, craft rows (including `below`), targets and prosody summary.
- `package_out.py` default still refuses missing mechanical/word/source/
  provenance files; craft `below` does not block.
- `SKILL.md` length test passes; contract test checks one selected loop,
  default `melody.json`, `save_lyrics.py`, `author_fill.py`, `--default-form`
  and single gate pointer; no `3, 4, or 2`, `255/64`, old shape-first loop or
  duplicate threshold lists.
- Old live-doc phrase tests updated to the new contract; no pointer to a
  missing file.

**Done when:** a new song can go from saved lyrics to `out.zip` using only
`SKILL.md`, one pitch list and one compact report; full review still works
when requested.

---

### W7 — regression pack, documentation truth read and suite (D1-D12)

**Files:** `tests/e2e_unattended.py` (test fixture path, no LLM),
new `tests/test_workflow_short.py`, `docs/DECISIONS.md`, changed docs/tests.

**Change:**

- Add a deterministic fixture test that runs the default workflow end to end
  without an LLM: save lyrics with cues, scan, hit the review-style length
  conflict and record a trade, build default skeleton, write a pitch melody,
  generate fill, compile/validate, write compact report, package. Assert:
  source hash, `@line` refs, real Arabic `w:` words, syllable total equals
  scan, craft below rows still package, no paper files in default zip.
- Add a full-review fixture test with papers and `--full-review`; assert
  required paper slots and paper check.
- Add a legacy test: old `degree:beats` fill still compiles with
  `--allow-literal-syl` where needed and is clearly marked legacy.
- Read every changed `.md` page top to bottom for rot, contradiction and
  confusion. Fix before push. Remove old gate lists, old ceiling recipes,
  old claim that plan check proves forethought. Add decision rows to
  `docs/DECISIONS.md` (supersede the craft hard-gate and target-waiver rows,
  and note the explicit shorter-line trade exception to the 0.3.10 floor).
- Run the suite twice with and without `abc2midi`; run `scripts/measure_footprint.py`
  and record the new reading bytes.
- No generated song folders or scratch files committed.

**Done when:** default and full-review fixture tests pass; docs pass the
rot/contradiction/confusion read; suite is green both ways; reading-load
measurement meets D9.

---

### W8 — release 0.3.11

**Files:** `VERSION`, `SKILL.md` frontmatter, `CHANGELOG.md`, `dist/`,
`docs/templates/`, `PROGRESS.md`, `docs/archive/`.

- `VERSION` → 0.3.11; SKILL frontmatter follows (pinned by test).
- CHANGELOG entry in plain voice: default path now short, gates split,
  source saved, length conflict shown, pitches not bookkeeping, full review
  opt-in.
- Build `dist/abc-score-writer-0.3.11.zip`, `.skill`, `-claude.skill` and
  template; extract and run the suite from the extracted tree.
- Owner runs one real session from the extracted skill; record the run in
  `docs/archive/E2E_0.3.11.md`. The tag waits for that run.
- Tag `v0.3.11` after the owner's run passes. Archive this plan to
  `docs/archive/PLAN_0.3.11.md` and leave the pointer in `PROGRESS.md`.

**Done when:** artifacts build, extracted tree is green, owner session is
recorded, tag is pushed and plan/changelog/decision rows are true.

---

## 5. Housekeeping: checkpoints, pushes, resume

This release changes the default path and touches docs and scripts. The VM
can still drop. A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** Branch `release/0.3.11` from
`origin/release/0.3.10` at `6cafb2f` (or `v0.3.10` when tagged). Tag the base
`pre-0.3.11`; push branch and tag. Bring the review commit `8bcf734` onto the
branch before coding. If the tree is dirty, commit it first as
`baseline: 0.3.11 pre-work` and inspect it; do not fold unrelated work in.

**2. One commit per workstream item.** Message examples:
`W1: mechanical gates only, craft reports [suite: green]`,
`W2: save source lyrics and check against them [suite: green]`.
Split only if a change genuinely spans two ideas. Never one big commit at the
end.

**3. Push after every commit.** `git push -u origin release/0.3.11`. A step
that is not pushed is not done.

**4. Green at every checkpoint.** Intermediate commits may be red only when the
message names the expected failures and why. The last commit of each workstream
is green, run twice.

**5. `PROGRESS.md` in the same commit.** Three lines: last finished item, next
item, suite result and any open question. Keep `Branch`, `Plan`, `Last updated`,
`Tests` and `Next` accurate.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.
Do not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of the
shared branch. A wrong commit is fixed by a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after every
step run
`git bundle create ../abc-score-writer-<item>.bundle --all` and save it in the
shared outputs folder.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The binaries that belong are
`docs/templates/*.zip` and `dist/*.zip`.

**Checkpoints.**

| Checkpoint | Workstream | Items | Tag |
|---|---|---|---|
| C0 baseline | W0 | branch, review docs, `pre-0.3.11`, plan/progress, suite both ways | `pre-0.3.11` |
| C1 gates | W1 | mechanical gates only, craft reports, docs single policy | `v0.3.11-rc1` |
| C2 source words | W2 | `save_lyrics.py`, source hash, working check | — |
| C3 length order | W3 | always-write budget, trade card, check-brief from scan | `v0.3.11-rc2` |
| C4 pitch input | W4 | `melody.json`, tool-owned bars/counts, `w:` words | — |
| C5 prosody | W5 | metre card, weights, rhythm settings, line plan used | — |
| C6 short path | W6 | compact default package/report, full review opt-in, short `SKILL.md` | `v0.3.11-rc3` |
| C7 regression | W7 | E2E fixtures, docs truth read, suite both ways, decision rows | `v0.3.11-rc4` |
| C8 release | W8 | build, changelog, artifacts, owner run | `v0.3.11` after owner run |

**10. No signature between steps.** The plan is approved once §3 is approved.
Run W0 to W8 without asking between workstreams or commits. Stop only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §3;
3. a push you cannot fix;
4. the release tag.

A question answerable from the plan or the code is answered there, written into
`PROGRESS.md`, and the work continues.

**Stop rule for a session.** If the context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

---

## 6. Execution order

| Step | Work | Done when |
|---|---|---|
| 0 | W0 baseline, review docs, plan/progress | C0 exit criteria |
| 1 | W1 gate policy and docs | C1 exit criteria |
| 2 | W2 source lyrics save/check | C2 exit criteria |
| 3 | W3 budget trade and check-brief | C3 exit criteria |
| 4 | W4 pitch input and line map | C4 exit criteria |
| 5 | W5 prosody and rhythm settings | C5 exit criteria |
| 6 | W6 default path, compact report, full review | C6 exit criteria |
| 7 | W7 regression, docs truth, suite both ways | C7 exit criteria |
| 8 | W8 build, owner run, tag | C8 exit criteria |

W1 can run before W2. W2 has no dependency on W3. W3 needs W2's source saved
for tests. W4 needs W3's accepted line bars for the default skeleton. W5
needs W4's pitch input. W6 needs all of them. W8 needs W7 green.

---

## 7. Out of scope

- **A blind listening test or new musical threshold.** This plan removes
  blockers; it does not prove which score sounds better. The owner's listening
  run remains the acceptance test.
- **Raising the default ceiling quantile.** The p95 ceiling stays the default.
  Conflicts show a trade card; the charter question about corpus statistics as
  a wall stays with the owner.
- **A full Arabic prosody engine.** The metre table covers named classical
  patterns with a documented fallback. A line that does not scan is flagged,
  not forced into a metre.
- **The 3-plus-1 answer bar and chorus shape.** An explicit answer-bar
  reservation and chorus form changes remain 0.4.0 work.
- **New audio rendering, Windows support, install or OpenCode changes.**
  Only the skill scripts, references, agents, tests and artifacts named above
  move.
- **An LLM end-to-end test in CI.** Fixtures are deterministic; the owner runs
  the real session.
- **Keeping old owner pages in the default zip.** Consumers that need them use
  `full_review`; default mode intentionally carries one compact report.

---

## 8. Definition of done

- [ ] Craft `below` rows and unmet style targets print numbers and never block
      `--strict` or packaging; mechanical errors still block.
- [ ] One gate policy lives in `references/gates.md`; no page says craft tests
      are hard gates or that `duration` is only a reference.
- [ ] `save_lyrics.py` saves source tags/cues verbatim with `source.json`;
      `check_lyrics.py` rejects an edited source and checks working against
      it; packaging requires `source.json`.
- [ ] A length conflict always writes `budget.json`, prints one trade card with
      tempo/ceiling/line numbers, and exits 2; `check-brief` recomputes fit
      from scan without `budget.json`; owner bounds are optional and never
      invented; a shorter line needs a recorded trade with cost.
- [ ] `melody.json` takes one pitch per scanned syllable and optional rhythm
      setting; `author_fill.py` produces exact bars, counts, breaths/endings
      and `@line` ranges; wrong counts fail before fill; literal syllables
      fail default compile; validation `w:` carries real Arabic words.
- [ ] The scan reports prosody weights, named metre/foot cuts or free-verse
      fallback, and 2-3 rhythm settings; `author_fill.py` consumes them; no
      prosody result is a gate.
- [ ] Default package contains the compact slots and one `report.json` with no
      owner pages; `--full-review` / `mode: full_review` requires and checks
      the paper trail.
- [ ] `SKILL.md` is 12,000 characters or less, holds the default loop,
      `melody.json` example, one worked half-line and single gate pointer; no
      reference is mandatory before the first note.
- [ ] Deterministic default and full-review fixture tests pass; old legacy
      fill path still compiles; suite is green twice with and without
      `abc2midi`; extracted `.zip` tree is green.
- [ ] Changed docs pass the rot / contradiction / confusion read; decision
      rows are added, including supersessions.
- [ ] `VERSION` is 0.3.11, CHANGELOG and artifacts are built, owner run is
      recorded, plan archived, every step pushed, and `v0.3.11` tagged only
      after the owner's run.

---

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release. Rows marked **supersedes** replace
earlier rules as noted.

| Date | Decision | Why | Status |
|---|---|---|---|
| 2026-12-17 | **Mechanical checks gate; craft tests and style targets report.** `status` is `pass/below`; no waiver is needed to package | Run 1 added ornaments and raised its peak to turn counters green; the gates were acting as composer | proposed; supersedes the five-ear-tests-hard and variation-hard rows |
| 2026-12-17 | **`brief.json` stays compact; shape, formal plan, owner pages, record and read-back are opt-in full review** | Run 1 shipped 26 files for a small score and wrote the plan after the music; the default output should be source, music, score and one compact report | proposed; supersedes the mandatory-paper row |
| 2026-12-17 | **`references/gates.md` is the single gate policy page** | Three pages stated different gate lists; the composer could not tell what blocked delivery | proposed |
| 2026-12-17 | **The owner's words are saved verbatim by `save_lyrics.py` with a hash in `source.json`; `check_lyrics.py` checks working against that source** | Run 1 retyped the source and dropped cues; checking copy against copy could not protect the owner's text | proposed |
| 2026-12-17 | **Length order: scan bars → owner tempo → ceiling → one trade card (widen tempo / longer ceiling / explicitly shorter line); always write `budget.json`; `check-brief` recomputes from scan** | `song_budget.py` failed before writing the file and `check-brief` skipped the fit; the model invented bounds and `allow_long` | proposed; supersedes the 0.3.10 no-short-line row only when a recorded trade accepts a shorter line with cost |
| 2026-12-17 | **A shorter line requires a recorded `shorter_line` trade with the line bars and beats-per-syllable cost** | A line cut for time must be explicit and priced; it may not be silent or automatic | proposed |
| 2026-12-17 | **The composer writes `melody.json`: one pitch per scanned syllable, optional melisma list and rhythm setting; `author_fill.py` owns duration, counts, bar cuts and `@line`** | The old `degree:beats` string made the model hold pitches, durations, counts and bars; both runs bypassed it | proposed; replaces 0.3.2's "one degree string per line" as the default |
| 2026-12-17 | **Default compile requires complete `@line` coverage and real words in `w:` lines; literal syllables are legacy override only** | Run 2 had no line map and 376 slots for 385 syllables; the compiler could not tell joins from slips | proposed |
| 2026-12-17 | **Prosody weights, metre/foot cuts and 2-3 rhythm settings are computed in the scan and consumed by the fill helper; unknown or irregular lines are flagged, not gated** | Run 1 skipped the prosody page; the line plan was computed and ignored; Run 2 found quality in the poem's metre | proposed |
| 2026-12-17 | **The default reading path is `SKILL.md` alone, capped at 12,000 chars; schemas and package rules move to references** | Run 1 read 70,865 chars before a note and skipped the craft page; the short sheet is the default working path | proposed |
| 2026-12-17 | **Keep the compiler, validator, lyric scan, room-table arithmetic, per-line read-back and package trace** | Both runs produced valid two-voice ABC through them; the cost was the wrapper, not the tools | accepted |
