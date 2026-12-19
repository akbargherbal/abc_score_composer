# Implementation Plan — 0.3.14: repair the v0.3.13 workflow gaps

**Date:** 2026-12-19
**Status:** plan only; no code, skill, gate, test, version or release change has
been made from this plan yet.
**Base:** the v0.3.13 release; branch `release/0.3.14` from `main`, baseline tag
`pre-0.3.14`.
**Release tag:** `v0.3.14`.
**One sentence:** remove the mechanical blockages, misleading reports and
missing cues found in the matching v0.3.13 runs, while keeping words, counts,
bar sums and packaging honest and keeping taste out of code gates.

The facts used here were measured on the matching v0.3.13 redo (reference `y`,
the DeepSeek package and the Nvidia Ultra package, all on the same 28-line
Antara/Kurd words and style), on a complete 18-step trace of the default workflow
and on a fresh replay of every deterministic tool. Key numbers and the defect
register are copied into §1 so this plan stands alone.

---

## 0. In plain words

v0.3.13 produces a valid, complete, cheap score. Both matching models kept all
28 lines and 385 syllables, wrote Maqam Kurd with the flat second, closed on
the tonic, and passed every mechanical gate. The tools run in under a second
and use a few megabytes of memory.

The gap is not notation and it is not the words. It is the shape of the song
and the feedback around it:

- the form tool gives a whole section one bar count, so a 16-syllable line and
  an 11-syllable line get the same four bars; the run left room unused and
  recorded a shorter-line trade when a no-trade fit existed;
- the melody step has explicit rest support, but the default card never shows
  where a breath is possible, so the model wrote rests only at line ends;
- the second-voice schema allows only two cells (`motif` and `answer`) and has
  no way to put an answer inside a real silence in a sung bar; both models
  reused two cells and repeated interludes;
- several reports overstate success: `call_response` counts only fully silent
  bars, there is no interval row to show octave-marker mistakes, the audit
  prints “FEEL 8/8” for mechanical shapes, and `verify` checks only that files
  exist, not that the archive still matches its manifest;
- the examples teach wrong or old formats, and the loop has no revision step
  that reads its own reports before packaging.

This plan fixes those mechanical and feedback problems. It does not add a
taste gate, a numeric beauty target, a reference template, or a rule that an
expert could not break for a better song. It does not render audio. After the
repairs, the tools will measure and report honestly; the model and the owner’s
ear still judge the music.

---

## 1. Facts and defect register

### 1.1 What the matching v0.3.13 run measured

Reference `y` is a SheetSage2 transcription used as a direction, not a template.
Its section labels, mixed 2/4 bars and natural second are probable
transcription noise and are not targets. Both candidates already follow the
requested Kurd flat second and close on tonic.

| Fact | `y` (direction only) | DeepSeek v0.3.13 | Nvidia Ultra v0.3.13 |
|---|---|---|---|
| Bars / tempo / length | 125 bars, 100 BPM, ~295 s | 129 bars, 108 BPM, ~289 s | 125 bars, 105 BPM, ~288 s |
| Words kept | none in file | 28/28 lines, 385/385 syllables | 28/28 lines, 385/385 syllables |
| Vocal notes | 483 | 532 (1.38 per syllable) | 385 (1.00 per syllable) |
| Vocal range | C4–Bb5 (22 st) | Eb3–Eb5 (24 st) | D4–D5 (12 st) |
| Step / leap / repeat | 0.55 / 0.15 / 0.30 | 0.83 / 0.14 / 0.02 | 0.69 / 0.29 / 0.02 |
| Rests in sung bars | 0.191; 37 bars with rest ≥0.5 beat | 0.091; 28 bars, line-end only | 0.0; no rest in a sung bar |
| Longest vocal run | 12.0 s | 8.33 s | 91.43 s |
| Rhythm variety | 0.629 | 0.182 | 0.051 |
| Chorus lift (median) | +5 st | +5 st | +4 st |
| Instrument under voice | 5.6% | 29.1% | 61.2% |
| Instrument notes / range / pitch classes | 293 / 33 st / 8 | 324 / 24 st / 7 | 369 / 8 st / 6 |
| Interludes | 3 varied blocks | 2 blocks, same motif | 2 identical 8-bar blocks |
| Maqam / ending | Dm, natural 2nd (noise) | Kurd flat 2nd, tonic D | Kurd flat 2nd, tonic D |
| Style ledger | — | 22 rows, 4 declared targets met | empty ledger, key/maqam missing, `check-brief` fails |

Tool costs observed in the replay: `arrange.py options` 0.42 s, `apply` 0.72 s,
`write_ins.py` 0.06 s, `compile_abc.py` 0.18 s, `validate_and_inspect.py`
0.44–0.65 s, `audit_score.py` 0.08 s, `package_out.py` 0.32 s,
`song_state.py verify` 0.07 s; about 14–27 MB peak each. All deterministic
outputs reproduced byte-for-byte (only the trace timestamp differed). Cost is
not the problem; there is no session or token log in a delivered package.

### 1.2 Defect register D01–D20

Importance: Critical = shapes most of the score; High = audible defect or a
misleading signal; Medium = weakens control or measurement; Low = audit or
housekeeping. Urgency: P0 = root cause, first; P1 = this release; P2 = policy or
larger design; P3 = cleanup. Workstreams name the fix location.

| ID | Defect or limitation (short) | Importance | Urgency | Fix in |
|---|---|---|---|---|
| D01 | `arrangement.json` gives one `line_bars` per section; 26/28 lines forced to 4 bars (2 intro lines at 3); 1.14 beats/syllable vs natural 1.41; cascade into 7 files | Critical | P0 | W1 |
| D02 | 108 BPM + `shorter_line` chosen while 136 bars at 110 BPM = 296.7 s fits the 300 s limit with no trade; 5 bars left unused at 108 | High | P1 | W1 |
| D03 | Ceilings disagree: budget card 275 s vs brief 300 s; report says 287 s is above 220–275 while under the owner limit; `check-brief` trusts the brief’s number | Medium | P1 | W1 |
| D04 | Melody is mechanical: 123/142 melisma groups are two-note turns; 4 duration values; one repeated cell frame; covers only line-end rests; variation 0.182 (y 0.629) | High | P1 | W3, W5, W8 |
| D05 | 44 octave-marker slips in 13 lines (43 of 10 st, 1 of 11 st; 46 cross-line in 33 bars); `b7 1` meant `b7 1+`; range inflated to Eb3–Eb5; compile freezes them | High | P1 | W5 |
| D06 | Chorus copied literally: L1/L3 share 17/18 pitch tokens, L2/L4 16/19; verse_2.L7 = verse_3.L6; lift is register only | High | P2 | W3, W5, W8 |
| D07 | Second voice is schema-limited: only `motif` and `answer`; `write_ins.py` loops them; answer plays inside the last sung bar; interlude_2 is half of interlude_1; 29.1% under voice; 24 st range from a scale motif | High | P1 | W4, W5 |
| D08 | Wrong/stale examples: `references/arrangement.md` ins snippet is partial and puts `answer` on whole `line_ends`; `vocal_craft.md` gap example is old inline format; `assets/example_craft_*.json` fails HARD maqam and 6/8 FEEL on a fresh audit | High | P1 | W6 |
| D09 | `call_response` is misleading: 19/19 fully silent bars scored 1.0; the 28 answers inside sung bars are invisible | Medium | P1 | W5 |
| D10 | No interval/leap report row: overall `leap_ratio` only; no largest leap or locations; the 44 slips pass `--strict` | Medium | P1 | W5 |
| D11 | Craft BELOW rows have no effect on packaging or revision; phrased as a policy question (reports never gate) | Medium | P2 | W5, W8 |
| D12 | FEEL/audit bands print “8/8 FEEL” on mechanical shapes: 24 st range at the band edge, 96 notes from 2 identical interludes, 29% under voice passes ≤60%, 1.38 melisma from turns | Medium | P2 | W5 |
| D13 | Brief style ledger is mostly prose: 16/22 rows adapted and unenforced; only 2/28 lines anchored; `meter` missing from `assumed` | Medium | P2 | W2 |
| D14 | `check-brief` never reads `style.txt`/`input.txt`, trusts brief ceiling, checks `scheduled.where` as text only; direct loop does not run it; `package_out.py` delivery never calls it, so Nvidia’s incomplete brief shipped | Medium | P2 | W2 |
| D15 | `song_state.py verify` checks presence only: a tampered zip member still verified; no `report.json` ok check, no hash compare with `15_trace.jsonl` | Medium | P2 | W7 |
| D16 | Overwrites hide history: `arrange.py apply` rewrites scan/budget/lyrics tags; `write_ins.py` overwrites `fill.json`; no session/token log; `status.json`/`RUN.md` live outside the zip | Low | P3 | W7 |
| D17 | `input.txt` edited before save: `---` added after style line (2908 vs 2904 B); words unchanged but verbatim promise broken | Low | P3 | W7 |
| D18 | Presentation/environment: runtime ABC collapses section labels (`% verse`×3, `% interlude`×2); no words in runtime file (by design); `abc2midi` missing; stop-bar trim (129 vs 130); `done` needs step-2 `status.json` | Low | P3 | W7 |
| D19 | No selection or feedback loop: one pass, no reference comparison, shortlist or ear feedback; advisory rows do not trigger revision; model default fills the gaps | High | P2 | W8 |
| D20 | No breath mechanism by default: `author_fill.py` inserts nothing (by design), breath/line-plan advice is off by default (`references/metrics.md`), phrasing stays a report | High | P1 | W3, W5 |

### 1.3 What the evidence can and cannot promise

- Fixing D01–D20 fixes mechanical blockages, dishonest measurements, stale
  examples and the absence of a revision path. It raises the floor.
- It does not guarantee a score of `y`’s quality. The remaining distance is the
  model’s musical choice, the revision path (D19 gives a hook, not a taste
  engine), breath-writing behaviour, and unjudged audio (render, pronunciation,
  timbre, mix) plus the noise in the reference transcription.
- No statistic from `y` or any corpus becomes a target, threshold or gate.

---

## 2. What changes at a glance

| Workstream | Main change | Defects |
|---|---|---|
| W1 | Per-line bar map; honest options with a no-trade path; one hard clock ceiling (owner maximum) | D01, D02, D03 |
| W2 | Brief gate checks its own source words, style ledger, assumptions and duration; package always runs it | D13, D14 |
| W3 | Breath/rest advice shown by default; rests remain model-written; no hidden insertion | D20, D04, D06 |
| W4 | `ins/2`: multiple named cells, rules per section, `vocal_gaps` answers aligned to real vocal rest spans | D07 |
| W5 | Leap report; honest `call_response`; observation rows; audit FEEL rows lose the success certificate; craft stays a report | D05, D09, D10, D11, D12 |
| W6 | Every example corrected or removed; docs updated to match tools | D08 |
| W7 | Verbatim input; history snapshots; verify checks hashes and report status; section ids kept in ABC | D15, D16, D17, D18 |
| W8 | One composer review pass reads the reports before packaging; no gate, no target | D19, D11 |
| W9 | Version, docs, deterministic end-to-end acceptance, build and release tag | all |

---

## 3. Decisions

**D1. Bars are per line, not per section.** `arrangement.json` must map every
line id to its own bar count in `line_bars`. A section-wide integer is refused
with a named fix. `arrange.py options` shows real per-line floors and at least
one no-trade option when the owner’s ceiling allows one; it never chooses
tempo or trade. A line below its scan floor is accepted only with an explicit
`shorter_line` trade naming the line and its beats-per-syllable cost.
Instrumental bars count in the total. The model still chooses the form, tempo
and any deliberate trade.

**D2. One hard clock ceiling.** The owner’s maximum (for example 5 minutes =
300 s) is the only hard ceiling. It is stored once in `budget.json` and copied
to `brief.json`; `check-brief`, `arrange.py`, `compile_abc.py` and
`validate_and_inspect.py` compare against that number. The lyric-derived
natural window (for example 275 s) remains an informational reference stamped
as such, never a second ceiling. The song may be shorter; the maximum is not a
target. The old “longer ceiling” trade remains explicit and recorded.

**D3. Style and brief checks are mechanical memory checks, not style gates.**
`check-brief` checks the interpreter’s own source text against the ledger it
wrote: required parameters exist, `style_terms` is non-empty when `style.txt`
has text, every comma-separated style phrase from the source is named by a
ledger row, `scheduled` sections exist in the form plan, anchored lines exist
in the scan, adapted rows have a `where` or `why`, and every assumption in
`assumed` has a matching reason and parameter. It does not judge whether the
style is achieved. `package_out.py` delivery runs this gate so an incomplete
brief cannot ship. The direct loop and the package use the same gate.

**D4. Breath advice is visible; the model writes the rests.** The melody
options card shows, for each line, the word boundaries where an inner breath is
possible and how many beats fit in that bar box. `author_fill.py` continues to
insert no rest, breath or ending of its own; only explicit `r:<beats>` in the
model’s rhythm cells become rests. Rest and repeated-line counts become report
observations, never thresholds. The line-plan profile stays provisional advice.

**D5. Reports stay reports; false success wording is removed.** Mechanical
notation, word, bar, duration, maqam-spelling and packaging checks still gate.
Craft rows, style targets, reference bands, leaps and call-response ratios
remain observations. `audit_score.py` stops printing “FEEL rows passed” as a
success score; it prints reference-band observations with a plain warning that
a match is not a quality verdict. No threshold from `y` or the corpus is added
to the composer, audit, inspector or package.

**D6. A second voice can have its own cells and answer a real gap.** `ins/2`
replaces `ins/1`. `cells` is a map of at least two named cells; a cell is one
or two bar strings, and a short cell may be less than a full bar when used for
a gap. Each section has a rule or list of rules with `cell`, `on`, `density`
and optional `rest_bars`. Existing `on` modes stay (`all`, `instrumental`,
`line_ends`, `line_heads`, `none`); `line_ends` means the whole last sung bar,
documented plainly. New `on: "vocal_gaps"` reads the vocal column in
`fill.json`, finds explicit rest spans inside sung bars, and places a short
cell only inside one span; if the cell is longer than the gap the tool stops
and names the section, line, bar, gap beats and cell beats. It inserts no
instrument note over a sung syllable. Old `ins/1` files are refused with a
named migration message.

**D7. Examples are correct or removed.** Per the owner rule, no wrong example
is kept. Every kept example in docs or assets is generated from a clean current
run and is tested with the same commands the model is told to run. If an
example cannot be made correct, delete it and its references.

**D8. Delivery integrity is mechanical.** `verify` re-hashes every zip member
against the manifest in `15_trace.jsonl` and checks the packed `09_song.abc`
and `12_report.json` against the folder files and the report’s `ok`/errors.
Tampering or drift fails with the member named. Craft results remain reports
and never fail verify. `package_out.py` writes the gate outcomes into the trace
record.

**D9. Input is verbatim and overwritten files leave a history copy.**
`input.txt` is never edited by a tool; `save_lyrics.py` handles a raw paste
without a `---` separator by splitting at a recognized section header, and
stops without writing if the split is ambiguous. Before `arrange.py apply` and
`write_ins.py` overwrite files, they save the previous versions under
`16_work/history/`; those files travel under `16_work/` with no new required
slot. Host session/token logs and `status.json`/`RUN.md` stay outside the zip
by the existing contract; that limit is stated in the docs.

**D10. One review pass, no gate.** After compile, validate and audit, the
composer reads the compact report and audit observations, writes a short plain
note in `16_work/revision.md` saying what it sees, what it changed in
`melody.json` or `ins.json`, and what it left alone and why. It may revise and
rerun the affected steps up to the existing three-pass limit. The note is
optional, never blocks packaging and never requires a number to rise.

**D11. Presentation changes stay small.** Runtime ABC keeps exact section ids
in comments (`% verse_1`, `% interlude_1`), so the file names its own sections.
Stop-bar trimming, optional `abc2midi`, no audio render and the step-2
`status.json` requirement stay documented behaviour, not errors.

**D12. Release.** The repair ships as `0.3.14`; `v0.3.14` is the release tag.
No release gate uses craft, style, FEEL or reference comparison.

---

## 4. Workstreams

Each workstream is one commit (or a small sequence of commits where named),
pushed, with `PROGRESS.md` in the same commit. Every last commit of a
workstream has the full suite green, run twice without `abc2midi`.

### W0 — baseline and plan

**Files:** `PROGRESS.md`, `docs/archive/PROGRESS_0.3.13.md` (new archive of the
0.3.13 page), `docs/PLAN_0.3.14.md`.

- Branch `release/0.3.14` from `main` at the v0.3.13 release commit; tag the
  base `pre-0.3.14`; push branch and tag.
- Archive the 0.3.13 progress page; write the 0.3.14 progress page (branch,
  plan, last item, next item, suite result).
- Run the suite at baseline and record the actual count in `PROGRESS.md`
  (reference baseline: 642 passed, 7 skipped, 33 subtests passed without
  `abc2midi`).
- Commit the plan and progress page after the baseline tag.

**Done when:** branch and `pre-0.3.14` are pushed; `PROGRESS.md` names 0.3.14
and `Next: W1`. **Checkpoint:** C0 `pre-0.3.14`.

### W1 — lines set the room; one clock

**Files:** `scripts/arrange.py`, `scripts/song_budget.py`, `scripts/paper.py`
(duration validation only), `scripts/intake_lyrics.py` if the line map is read
there, `scripts/compile_abc.py` only if a second ceiling read exists,
`tests/test_arrangement.py`, `tests/test_song_budget.py`,
`tests/test_duration_gate.py`, `tests/test_paper.py`,
`tests/test_form_plan.py`, `tests/test_default_mode.py`,
`tests/test_workflow_short.py`, and fixtures that write `arrangement.json`.

**Change:**

- `arrangement.json` sections use a per-line `line_bars` map keyed by line id.
  `arrange.py apply` checks exact coverage: every line in the section once,
  positive integers, no unknown line ids, no overlap.
- `arrange.py options` writes `arrangement_options.json` with per-line bar
  maps. It shows the real line floors, total bars including instrumental bars,
  actual seconds at each tempo, `shorter_line` cost per line, and at least one
  no-trade option whenever one fits the hard ceiling. It picks no default.
- Below a line’s scan floor is refused unless a `shorter_line` trade names that
  line and its exact cost. Instrumental bars count in the total; no silent cut
  is allowed. `apply` writes the same map into every downstream file (retagged
  `lyrics_working.txt`, scan, budget, form plan, intake, skeleton).
- `song_budget.py` takes the owner maximum as the one hard ceiling; the lyric
  natural window is informational and never called a ceiling in cards or JSON.
  Tempo table uses the hard ceiling. `brief.duration.max_seconds` and
  `ceiling_seconds` must match the budget ceiling; `check-brief` compares with
  `budget.json` and refuses a higher number. `compile_abc` and the inspector
  read the same number.
- Update the default-loop guidance in the tool messages and examples to use the
  per-line map and the no-trade option; no automatic tempo or trade choice.

**Tests:**

- A section with a 5-bar long line and 4-bar short lines applies with one map;
  every downstream file carries the same map and words stay byte-identical.
- A section-wide integer `line_bars`, a missing line, an unknown line and a
  below-floor line without a trade each fail naming the field/line; a real
  trade is accepted and records exact cost.
- `options` includes a no-trade fit when the ceiling allows one, prices
  instrumental bars in the total, and writes no `arrangement.json`.
- A brief ceiling above the budget ceiling fails `check-brief`; the budget
  natural window is labelled informational; validator/compiler agree on one
  duration ceiling.
- Existing fixture pipelines still pass after fixtures write per-line maps.

**Done when:** tests green twice; no stale integer-`line_bars` example remains
in docs touched later by W6. **Checkpoint:** C1 `v0.3.14-rc1`.

### W2 — brief integrity and style reach

**Files:** `scripts/paper.py`, `scripts/package_out.py` (delivery call only),
`tests/test_paper.py`, `tests/test_brief_contract.py`,
`tests/test_brief_targets.py`, `tests/test_package_out.py`,
`tests/test_package_v3.py`, `tests/test_roles_contract.py`.

**Change:**

- Extend `paper.py check-brief` (and its required flags) with the mechanical
  checks in decision D3:
  - required parameters `key`, `maqam`, `meter`, `tempo` must be present and
    valid;
  - when `style.txt` contains text, `style_terms` must be a non-empty list and
    every comma-separated style phrase in the source must be named by at least
    one ledger row (`kept`, `adapted`, `scheduled` or `dropped`), by a
    normalised text match; unmatched phrases fail with the phrase named;
  - every `scheduled` row’s `where` must name an existing section in
    `form_plan.json` (or in the brief’s form map before the form is applied);
  - every anchored line id in `lines`/`spine` must exist in `lyrics_scan.json`;
  - every ledger row has a non-empty `where` or `why`; `assumed` fields must be
    parameters and each has a matching `assumptions` reason (including
    `meter` when it was assumed);
  - duration numbers must match the budget ceiling and be internally ordered
    (`min_seconds < max_seconds <= ceiling_seconds`).
- `package_out.py` delivery runs `paper.py check-brief <song-dir>
  --require-parameters --require-duration --require-style` before writing a
  zip; a failure prints one line and writes no zip. `15_trace.jsonl` records
  the gate result (`check_lyrics`, `check_brief`, `report`) in the run line.

**Tests:**

- Missing `key`/`maqam`/`meter`/`tempo`, empty `style_terms` with non-empty
  style input, an unmatched source style phrase, unknown scheduled section,
  unknown anchored line, missing assumption reason and mismatched duration
  ceiling each fail with the field named.
- A brief that passes check-brief packages; a direct-loop brief that would
  previously ship incomplete fails at `package_out.py`; full review still runs
  its own paper check.
- Trace records gate results; existing good fixtures stay green.

**Done when:** tests green twice; no delivery can skip `check-brief`.
**Checkpoint:** C2 `v0.3.14-rc2`.

### W3 — breath and melody guidance

**Files:** `scripts/sketch_melody.py`, `scripts/line_plan.py`,
`scripts/author_fill.py` only if its message needs clarity,
`tests/test_line_plan.py`, `tests/test_melody_rhythm.py`,
`tests/test_author_fill.py`, `tests/test_breath.py`,
`tests/test_default_mode.py`.

**Change:**

- Make `sketch_melody.py` show, by default, a compact line card: each line id,
  syllable count, bar box from the per-line map, and the words/positions where
  an inner breath could fit (from the existing line-plan advice), with the
  available beats in that bar. Show one current `melody/2` cell example with
  explicit `r:<beats>`; write no `melody.json`.
- Keep the decision boundary: `author_fill.py` inserts no rest, breath or
  ending. Written rests are expanded exactly; a rest with no room fails naming
  line and bar. Update messages so `--breath` and line-plan application are
  clearly legacy for `--legacy-lines` only.
- Update the default composer guidance (tool text now; full docs in W6) to look
  at the breath suggestions and write explicit rests where the words need them;
  never force a rest count or a breath threshold.
- Chorus/returned-line development stays guidance only: the card and docs tell
  the model to vary a repeated lyric line’s register, rhythm, ending or answer
  when the form returns it; the report rows in W5 show repeated pairs.

**Tests:**

- The card contains breath opportunities for a long line, box lengths and the
  current cell example; it writes no `melody.json` and changes no score.
- A cell with no rest stays rest-free after fill; a cell with `r:1` keeps it;
  an impossible rest fails naming line/bar and leaves `fill.json` untouched.
- Two different rhythm cells for the same pitches produce different fills and
  both compile; no numeric target is added to the card or thresholds.

**Done when:** tests green twice. **Checkpoint:** C3 `v0.3.14-rc3`.

### W4 — second voice `ins/2`

**Files:** `scripts/write_ins.py`, `tests/test_second_voice.py`,
`tests/test_default_mode.py`, fixtures under `tests/fixtures/` that write
`ins.json`.

**Change:**

- Implement `ins/2`:
  - `schema: "ins/2"`;
  - `cells`: object of named cells, at least two; each cell is a string or list
    of bar strings; full-bar placement requires each bar to sum to the metre,
    while a short cell may be shorter than one bar only for `vocal_gaps`;
  - `sections`: rule object or non-empty list of rule objects; keys `cell`,
    `on`, `density`, optional `rest_bars`; free choice of existing `on` modes
    plus `vocal_gaps`;
  - `line_ends` documented and checked as the whole last sung bar (not the
    rest only); `vocal_gaps` reads the vocal rhythm in `fill.json`, finds
    explicit rest spans inside sung bars, and places the cell within a span;
    pads rests so the instrument bar sums; refuses a cell longer than the gap
    naming section/line/bar/cell beats; refuses if the section has no sung-bar
    rest spans and names the remedy.
- Keep expansion purely mechanical: no built-in patterns, no automatic motif
  or answer. Preserve the final outro rest rule and section coverage checks.
  Old `ins/1` fails with one clear migration message naming `cells`/`ins/2`.
- Before overwriting `fill.json`, write the previous fill to
  `16_work/history/fill.before_ins.json` (W7 tests history too).

**Tests:**

- An `ins/2` with three or more cells and different section rules produces
  different interlude blocks and varied voices; deterministic on rerun.
- A `vocal_gaps` answer lands only inside the vocal rest span, never over a
  sung syllable; its instrument bar sums exactly; too-long cell, missing gap
  and missing section each fail with names and no partial write.
- `ins/1`, unknown cell, unknown key, out-of-maqam degree, wrong full-bar sum,
  missing outro rest fail cleanly; a valid pipeline compiles, validates, audits
  and packages with `16_work/ins.json`.

**Done when:** tests green twice. **Checkpoint:** C4 `v0.3.14-rc4`.

### W5 — honest measurement and audit

**Files:** `scripts/validate_and_inspect.py`, `scripts/compile_abc.py`,
`scripts/craft_checks.py`, `scripts/measure_targets.py`,
`scripts/audit_score.py`, `assets/benchmark_profile.json` (notes/schema only if
needed), `tests/test_inspect_matrix.py`, `tests/test_craft_report.py`,
`tests/test_metrics_doc.py`, `tests/test_target_fixtures.py`,
`tests/test_target_compare.py`, `tests/test_flag_locations.py`,
`tests/test_example_craft.py`, `tests/test_variety.py`.

**Change:**

- **Leap / octave report (D05, D10).** Compute vocal intervals across the whole
  line and across line changes; write `largest_leap_semitones`,
  `leaps_ge_8_count` and locations (line, bar, from/to pitch, interval,
  suspected missing/extra octave marker when the pattern is `b7↔1` or `b2-→1`).
  Expose in verbose and compact report, and as a non-blocking warning object in
  `compile_abc` report. It never changes `ok`/`--strict`; the revision pass in
  W8 reads it and fixes typos.
- **Honest call-response (D09).** Define `vocal_gaps` from real vocal rest spans
  in sung bars, answered when the instrument has an onset overlapping the span.
  Report `call_response` on those spans and keep `silent_bar_answer_ratio` as a
  separate number; update `craft_checks`, `measure_targets` and target checks
  to use the same helper. No vocal-silent-bar-only 1.0 can hide missing gap
  answers; if a score has no spans the metric is absent, not 1.0.
- **Observation rows (D04, D06, D07, D20).** Add report-only fields for inner
  rest beats/share, full-bar vocal rest count, distinct rhythm cells/bar
  rhythms, repeated lyric-line pitch-pair similarity, second-voice cells used,
  distinct interlude blocks and under-vocal share. Put them in `report.json`
  and verbose output; no craft threshold, no gate.
- **Audit wording (D12).** `audit_score.py` prints HARD rows as before and
  labels FEEL rows `REFERENCE BANDS (observation, not target)`; remove the
  “FEEL rows passed: N/N” success certificate and print which reference bands
  are matched/unmatched with the note that bands are provisional reference
  observations, not laws. Keep `assets/benchmark_profile.json` values as
  reference; update its `notes` accordingly. No new band from `y`.
- **Craft policy (D11).** Add/keep tests proving craft `below` never changes
  `ok`, `--strict`, `verify` or packaging; docs mention the composer may read
  it in W8 but it is not a repair order.

**Tests:**

- A score with a known 10-semitone octave slip reports it with exact line/bar;
  a stepwise score reports zero; `--strict` still passes both.
- A score with silent bars answered and no gap answers gets honest
  `call_response` below 1.0 and separate silent ratio; a score with instrument
  in every vocal rest span gets 1.0; no spans gives `null`/absent.
- Observation rows appear in JSON; a mechanical score no longer prints a FEEL
  pass certificate; craft below still packages.
- Existing golden report tests updated with exact expected fields.

**Done when:** tests green twice; no new gate on leaps, rests, craft or FEEL.
**Checkpoint:** C5 `v0.3.14-rc5`.

### W6 — examples and documentation

**Files:** `SKILL.md`, `agents/composer.md`, `agents/interpreter.md`,
`agents/song.md` if a role sentence changes, `references/arrangement.md`,
`references/vocal_craft.md`, `references/metrics.md`, `references/gates.md`,
`references/package.md`, `references/inputs.md`, `references/style_targets.md`,
`references/paper.md`, `README.md`, `assets/example_craft_fill.json`,
`assets/example_craft_blueprint_skeleton.json`,
`assets/example_craft_intake.json` (only if part of kept model),
`tests/test_example_craft.py`, `tests/test_live_docs.py`,
`tests/test_metrics_doc.py`, `tests/test_inputs_page.py`,
`tests/test_skill_md_contract.py`, and a new `tests/test_examples.py`.

**Change:**

- Apply the owner rule “an example is either correct or removed”:
  - `references/arrangement.md`: replace the partial `ins.json` snippet with a
    complete, current `ins/2` example generated from a tested fixture, or
    remove the snippet and point to a verified asset; state in plain words that
    `line_ends` is the whole last sung bar and `vocal_gaps` answers inside a
    real rest.
  - `references/vocal_craft.md`: replace the old inline gap example with a
    current `ins/2` `vocal_gaps` + explicit-rest example; delete the old text.
  - `assets/example_craft_*`: regenerate from a clean current run so it passes
    `compile_abc --strict`, `validate_and_inspect --strict`, `audit_score` HARD
    rows and the advertised craft rows; if it cannot, delete the files and all
    references and tests.
- Update docs for every change in W1–W5, W7 and W8. One home per fact:
  - `references/gates.md` remains the single gate policy page; says brief gate
    and delivery checks are mechanical, craft/FEEL/leap/call-response remain
    reports.
  - `references/metrics.md` updates definitions for per-line boxes, one
    ceiling/natural window, leap row, honest call-response, observation rows
    and audit labels; keeps the rule that JSON and docs change together.
  - `references/arrangement.md`, `references/inputs.md`,
    `references/vocal_craft.md`, `references/style_targets.md`,
    `references/package.md`, `references/paper.md`, `agents/composer.md`,
    `agents/interpreter.md`, `agents/song.md`, `SKILL.md` and `README.md`
    match the new commands, schemas, loops and limits.
  - `docs/CONTEXT.md`, `docs/DECISIONS.md` add rows for: per-line `line_bars`;
    one owner ceiling; `ins/2` named cells and `vocal_gaps`; breath advice
    without hidden insertion; audit FEEL wording; verify hash check; verbatim
    input; one review pass; and state that no taste/similarity/corpus gate was
    added.
- Add `tests/test_examples.py`: for every kept example, run the same commands
  the model is told to run and fail on a missing asset, stale schema (for
  example `ins/1`, old inline gap format, integer section `line_bars`),
  `--strict` failure, HARD fail, or an advertised craft result that is false.
- Read every changed `.md` top to bottom for rot, contradiction and confusion;
  replace old text, never keep two versions.

**Done when:** tests green twice; no wrong example remains.
**Checkpoint:** C6 `v0.3.14-rc6`.

### W7 — delivery integrity, verbatim input, history, labels

**Files:** `scripts/save_lyrics.py`, `scripts/song_state.py`,
`scripts/package_out.py`, `scripts/arrange.py` (history copy only),
`scripts/write_ins.py` (history copy if not landed in W4),
`scripts/compile_abc.py` (section labels), `agents/song.md` if the start rule
changes, `tests/test_save_lyrics.py`, `tests/test_lyrics_fidelity.py`,
`tests/test_package_out.py`, `tests/test_package_v3.py`,
`tests/test_run_contract.py`, `tests/test_native_format.py`,
`tests/test_workflow_short.py`, new `tests/test_verify_integrity.py`.

**Change:**

- **Verbatim paste (D17).** `input.txt` is written once from the owner’s paste
  and never edited by any tool. `save_lyrics.py --from input.txt` handles a
  raw paste with or without a `---` line: with exactly one `---`, split there;
  without one, split at a recognised section header line (`[Lyrics]`, `[Verse`,
  `[Intro`, `[Chorus`, etc.) after the style lines; if there is no clear
  header, exit 2 with a named hint to use `--lyrics-file`/`--text` and write
  nothing. The source hash in `source.json` is computed on the saved lyric
  bytes; `style.txt` receives only the style part. No tool rewrites
  `input.txt`.
- **History copies (D16).** Before `arrange.py apply` overwrites existing
  generated files, copy the pre-apply versions into
  `16_work/history/before_arrange/` (only files that exist; keep relative
  names). Before `write_ins.py` rewrites `fill.json`, copy the previous fill to
  `16_work/history/fill.before_ins.json`. These files are picked up by the
  existing `16_work/` rule; no new slot. Document that host session/token logs
  and `status.json`/`RUN.md` remain outside the package.
- **Verify integrity (D15).** `song_state.py verify` and `done`:
  - open `out.zip`, read `15_trace.jsonl`; every member must match its trace
    entry in bytes and sha256; missing manifest or mismatch fails naming the
    member;
  - compare `09_song.abc` with folder `song.abc` and `12_report.json` with
    folder `report.json`; reject missing/different copies;
  - read `report.json` and fail if `ok` is false or `errors` is non-empty;
  - keep presence and full-review slot checks; craft remains report-only.
- **Section labels (D18).** `compile_abc.py` writes the exact section id in the
  ABC comment for every section (`% verse_1`, `% interlude_1`, etc.) instead of
  collapsing by kind. Tests assert every section id appears. Keep the stop-bar
  trim rule and `file_bars`/measured `bars` documented; `abc2midi` stays
  optional with the existing missing-binary message; `done` keeps its clear
  “run start first” message when `status.json` is absent; no audio render.

**Tests:**

- Raw paste without `---` saves the exact same lyric bytes and style, leaves
  `input.txt` hash unchanged; ambiguous paste fails without writing; existing
  `---` paste still passes.
- History copies exist after `arrange.py apply` and `write_ins.py` and package
  under `16_work/history/`; current outputs unchanged.
- A copy with a tampered zip member, mismatched folder file, missing trace
  manifest or `report.json` `ok:false` fails `verify` and `done`; an untampered
  package passes; craft below still passes.
- Every section id appears in runtime ABC comments; stop-bar/file-bar tests and
  missing-abc2midi tests stay green.

**Done when:** tests green twice. **Checkpoint:** C7 `v0.3.14-rc7`.

### W8 — one review pass before packaging

**Files:** `SKILL.md`, `agents/composer.md`, `references/gates.md`,
`references/vocal_craft.md`, `tests/test_skill_md_contract.py`,
`tests/test_live_docs.py`, `tests/test_roles_contract.py`,
`tests/test_default_mode.py`.

**Change:**

- In the default loop, after `validate_and_inspect` and `audit_score` and
  before `package_out.py`, add one explicit review step:
  - read the compact report and audit observations (leap locations, rest
    observations, repeated-line pairs, second-voice cells/interludes/overlap,
    honest `call_response`, craft/style rows);
  - write a short plain-language `16_work/revision.md`: what the report shows,
    what was changed in `melody.json` or `ins.json` (if anything), what was
    left alone and why;
  - if changed, rerun the affected tools and validation, within the existing
    three-pass limit; never add notes just to raise a number; never treat a
    report row as a gate.
- Keep `16_work/revision.md` optional and non-gating; packaging succeeds with
  or without it. No code chooser, no numeric target, no reference comparison.
  The purpose is to close the “no step chooses a better candidate” gap with a
  human-like read of the score’s own evidence, not to turn taste into a rule.

**Tests:**

- Docs contract checks that default loop names review before package and that
  no report row is called a required repair; package works with and without
  `16_work/revision.md`; a craft-below/leap-present score can still package.
- No new gate or target appears in code or threshold assets.

**Done when:** tests green twice. **Checkpoint:** C8 `v0.3.14-rc8`.

### W9 — release build, acceptance and tag

**Files:** `VERSION`, `SKILL.md` frontmatter, `CHANGELOG.md`, `README.md`,
`docs/CONTEXT.md`, `docs/DECISIONS.md`, `PROGRESS.md`,
`scripts/build_release.py`, `docs/archive/E2E_0.3.14.md` (new),
`docs/templates/abc-song-template-0.3.14.zip`, generated `dist/*`,
`tests/test_release_versions.py`, `tests/test_dist_truth.py`,
`tests/test_artifact_truth.py`, `tests/test_template_workspace.py`,
`tests/test_claude_skill.py`.

**Change:**

- Bump `VERSION` and `SKILL.md` frontmatter to `0.3.14`; write the changelog
  entry naming the repairs, the unchanged report-only policy and the no-new-gate
  rule. Update `docs/CONTEXT.md` and decision log rows.
- Build release artifacts with `python3 scripts/build_release.py`; verify the
  four artifacts and template match source.
- Run deterministic end-to-end acceptance on a maintained fixture that keeps
  the matching shape: 28 lines / 385 syllables, Dm/Kurd, 4/4, owner maximum
  300 s, five-minute ceiling. The fixture must exercise: per-line `line_bars`
  including a 5-bar long line, a no-trade option at a fitting tempo, inner
  rests in `melody/2`, `ins/2` with three cells and `vocal_gaps`, all mechanical
  gates, honest report rows, `revision.md`, `package_out.py` and
  `song_state.py verify`. Record the results in
  `docs/archive/E2E_0.3.14.md`: bars, duration, 28/28 lines and 385/385
  syllables intact, strict pass, leap report present, zero or named octave
  slips, verify pass and tampered-package failure. No numeric quality gate and
  no comparison score.
- If the host has a live model harness, run the same default loop once on the
  same input and record it separately as an observation; it is not a gate and
  failure to run does not stop the deterministic release.
- Run the full suite twice without `abc2midi`; read every changed doc top to
  bottom; update `PROGRESS.md` to complete; push; tag and push `v0.3.14`.

**Done when:** artifacts match source; suite green twice; docs clean;
acceptance recorded; `PROGRESS.md` says complete; `v0.3.14` pushed.

---

## 5. Housekeeping: checkpoints, pushes, resume

A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** Branch `release/0.3.14` from `main` at the
v0.3.13 release commit; tag the base `pre-0.3.14`; push branch and tag. If the
tree is dirty, commit it first as `baseline: 0.3.13`.

**2. One commit per workstream item.** Message:
`W1: per-line bars and one clock [suite: green]`. Split only when a change
genuinely spans two ideas. Never one big commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.14`. A step that
is not pushed is not done.

**4. Green at every checkpoint.** Intermediate commits may be red only when the
message names the expected failures and why. The last commit of each workstream
is green, run twice.

**5. `PROGRESS.md` in the same commit.** Three lines: last finished item, next
item, suite result and any open question. Keep `Branch`, `Plan`,
`Last updated`, `Tests` and `Next` accurate.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.
Do not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of the
shared branch. A wrong commit is fixed by a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after
every step run `git bundle create ../abc-score-writer-<item>.bundle --all` and
save it in the shared outputs folder.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The binaries that belong are
`docs/templates/*.zip` and `dist/*.zip`.

**10. Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch + plan/progress | `pre-0.3.14` |
| C1 lines and clock | W1 | `v0.3.14-rc1` |
| C2 brief integrity | W2 | `v0.3.14-rc2` |
| C3 breath guidance | W3 | `v0.3.14-rc3` |
| C4 second voice | W4 | `v0.3.14-rc4` |
| C5 honest measurement | W5 | `v0.3.14-rc5` |
| C6 examples and docs | W6 | `v0.3.14-rc6` |
| C7 delivery integrity | W7 | `v0.3.14-rc7` |
| C8 review pass | W8 | `v0.3.14-rc8` |
| C9 release | W9 | `v0.3.14` |

**11. No question between steps.** The plan is approved once this document is
approved. Run W0 to W9 without asking between workstreams or commits. Stop
only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §3;
3. a push you cannot fix;
4. the release tag.

A question answerable from this plan or the code is answered there, written
into `PROGRESS.md`, and the work continues.

**Stop rule for a session.** If context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

---

## 6. Execution order

W0 baseline → W1 lines/clock → W2 brief gate → W3 breath guidance → W4 second
voice → W5 measurement → W6 examples/docs → W7 integrity/history → W8 review
pass → W9 release build and acceptance → `v0.3.14`.

---

## 7. Out of scope

- Audio/MIDI rendering, timbre, pronunciation, mix or any ear judgement.
- Changing `docs/ai_tools_principles.md` or turning craft, style, FEEL,
  similarity, reference bands or leaps into gates.
- Passing `y` or corpus statistics to the composer as targets.
- Moving `status.json`/`RUN.md` into the zip or adding host session/token logs;
  history copies under `16_work/history/` are the in-package record.
- Requiring `abc2midi`, changing the stop-bar trim, or adding a mandatory audio
  preview.

---

## 8. Charter check for the whole plan

1. **Costly error test.** The new code owns counting, bar maps, one clock,
   per-line boxes, gap alignment, leap locations, hashes and verbatim input.
   It does not ask the model to count or remember these.
2. **Coverage test.** Every hard gate checks a closed mechanical rule (bar sum,
   syllable count, file/hash existence, source-text ledger, duration
   arithmetic). Open aesthetic questions (breath amount, melodic memory,
   second-voice style, development) remain advice or reports.
3. **Human expert test.** An expert can choose an unusual form, a shorter line
   with a recorded cost, a different tempo, a specific rest pattern, a
   three-cell second voice, or leave a craft/FEEL row below; code does not
   forbid it.
4. **Separation test.** All statistics from `y` and the corpus stay in §1 and
   in owner-facing reference pages; no new number from them enters the
   composer, thresholds, audit bands or package gates.
