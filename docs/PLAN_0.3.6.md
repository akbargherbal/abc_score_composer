# Implementation Plan — 0.3.6: rules that agree, and an example that passes

**Date:** 2026-12-12
**Status:** ready to build. §3 holds the decisions. The owner may change D1 or
D2 before W4a; after that the plan is fixed.
**Base:** `release/0.3.6`, branched from `release/0.3.5` at `2701beb`,
`VERSION` 0.3.5.
**Source:** the v0.3.5 maintainer fix report and the verification in
`docs/REVIEW_0.3.5_FIX_REPORT.md`.
**One sentence:** make the tools tell the truth, give the too-long lyric a
legal door, and replace the variation rule that rewards random rhythms with one
that asks for a returning cell.

---

## 0. In plain words

The last release made the score prove it kept the brief. It also left four
rules that cannot all be true at once.

- A plan check that cannot find a line. Every line reports "no line end".
- A folder that gets its name twice: `16_work/16_work/`.
- A tool the docs call optional but the code treats as a hard failure.
- A read-back that calls every answer an "admission", including a peak that
  names its own bar.

Then the bigger one. The craft card asks for 75 different bar rhythms in every
100 bars. The skill beside it asks for a returning cell with a changed tail. A
returning cell lowers the score. The agent did the rational thing: it wrote a
generator that never repeats a rhythm. That passed the card, produced a plain
song, and burned a large number of tokens.

An agent should not have to choose between the rule and the metric. This
release makes them the same rule:

- The variation floor drops to 0.28, the number already measured from the
  reference takes.
- A new return check asks for one cell that comes back with a changed tail or
  changed pitch. A song of unique bars fails it.
- The shipped example passes all five tests and shows the return, so the model
  has a model.

It also gives a lyric that is too long a legal path: keep the written bars,
record why, and accept the density. That is one command and one reason, not a
hand-written required file.

---

## 1. The run this has to serve

One conversation. A fixed lyric and a pile of style words. `abc2midi` may be
missing. The agent is the interpreter, the composer and the packager.

Success is the report's §9, unchanged:

1. A lyric whose natural length exceeds the ceiling at every tempo in the range
   reaches a packaged score without hand-writing `form_plan.json`.
2. `validate_and_inspect.py --strict` passes with and without `abc2midi`, with
   the documented behaviour in each case.
3. All five craft tests pass while one rhythmic cell returns with a changed
   tail.
4. Every enum and file shape the agent needs is on one reference page.

---

## 2. What changes

| Piece | From | To | Report |
|---|---|---|---|
| `validate_and_inspect.py --plan` | looks up `(section, "L1")` | looks up the full dotted id first | 2.1 |
| `package_out.py` work routing | `16_work/` + `16_work/...` | one prefix, one helper, collision is an error | 2.2 |
| missing `abc2midi` | error, exit 1 | `available: false`, "not checked", no error; hard only when present | 2.3 |
| `SKILL.md` Ground rules | `apt-get install abcmidi` | install hint moves to README; SKILL says optional and names the card | 2.3 |
| `SKILL.md` §1 | "the tempo is the interpreter's" | in one conversation the agent is the interpreter before the brief | 2.4 |
| `paper.py form-plan` | exit 2, no file | `--keep-bars "reason"` writes the written bars; refusal names both flags | 3.1 |
| `SKILL.md` §3, §5 | `--strict-density` only | both forms, with a reason | 3.2 |
| scan card | tempo 80 looks authoritative | says it is a placeholder; `est_bars` is tempo-free | 3.3 |
| `craft_thresholds.json` | `variation_bars: 0.75` | `0.28`, the calibrated band | 4.1 |
| `craft_checks.py` variation | ratio only | ratio, cadence types, and one return pair | 4.3 |
| `assets/example_*` | 1 pass / 4 fail | 5 pass / 0 fail, with a return and a 3+1 line | 4.3 |
| `references/inputs.md` (new) | — | every plan enum, fill envelope, rest bar, key/range note | 5.1–5.5 |
| `paper.py` ledger | one term per row | `terms` group row with one fate | 6.1 |
| `paper.md` record | "no quota" | a stated minimum of three anchor entries | 6.2 |
| `paper.py` read-back | every answer `(admission)` | bar where measured, else `(measured)` | 6.3 |
| `compile_abc.py` breath | reads one bar | looks across the bar line | 6.4 |
| `form-plan` warning | names intro/interlude | only names sections with lyric words | new |

---

## 3. Decisions

**D1. `variation_bars` becomes 0.28, and it is a gate.** That is the
`rhythm_variety_min` band already in `craft_thresholds.json` and
`target_profile.json`. The four reference takes score 0.454, 0.325, 0.525 and
0.471, so 0.75 was above every real song. This reverses the 0.3.5 row that kept
0.28 as information only; the return check is why the old cheat — random short
notes that never repeat — no longer passes. One number, one meaning.

**D2. The return check ships in 0.3.6, inside the `variation` row.** Lowering
the ratio alone would weaken the only guard against one bar everywhere. The
return check is the positive half of the same rule. Both must pass; no waiver
is added for it.

**D3. `abc2midi` absent is soft; present is hard.** Absent: `available: false`,
one `NOTATION not checked (abc2midi missing)` line, exit 0 on a clean score.
Present and reporting a problem: hard, as today. Install commands leave
`SKILL.md`; `README.md` keeps them for a local host.

**D4. In one conversation the agent is also the interpreter.** It may choose or
change the tempo before the brief, inside the owner's range, and records the
reason in `assumptions`. After the brief is written the tempo is fixed. A later
`form-plan` refusal is answered by `--keep-bars`, not by rewriting the brief.

**D5. `form-plan --keep-bars "reason"` writes with `--apply`.** It skips growth
and writes `form_plan.json` from the shape as written. It still checks the
written shape against the ceiling; if the written bars are already too long,
the only way past is `paper.py check-brief --allow-long "reason"`. The reason
is stored in `form_plan.keep_bars.reason`. It is not put in `brief.waivers`,
which names craft tests only.

**D6. The read-back says what it measured.** `measure-readback` writes a bar
where the measurement has one (`stop`, `peak`, a return pair). `render_read_back`
prints `bar N` when a bar exists, `measured` when the answer came from
`craft.json` but has no single bar, and `admission` only for a hand-written
answer with no measurement and no bar.

**D7. The record has a minimum, not a quota.** One entry at each anchor the
shape names (opening, peak, return), each with a bar, `what`, `alternative` and
a `serves` id or `-`. More detail is optional. No new gate.

**D8. The plan still comes before the fill.** A "derived plan" mode that fills
`mean_pitch` after compiling defeats the check. Single-pass runs write the plan
first like every other run; the reference page explains why.

**D9. No new taste gate.** The five tests stay five rows. The return check is a
third condition inside `variation`, not a sixth row.

**D10. One authoring page.** `references/inputs.md` is the page an agent opens
to write a valid plan or fill. `paper.md` and `blueprint_schema.md` keep their
structural examples and link to it for accepted values.

---

## 4. Workstreams

### W0 — baseline

- Branch `release/0.3.6` from `release/0.3.5` at `2701beb`.
- Tag the base `pre-0.3.6`; push branch and tag.
- Install `abcmidi`; record the suite twice: 452 passed, 4 skipped, 0 failed.
- The plan commit already holds this plan, the verification note, the 0.3.6
  `PROGRESS.md` page and the 0.3.5 progress archive.

**Done when:** branch and tag are pushed and the suite is recorded.

### W1a — the plan line lookup (2.1)

`scripts/validate_and_inspect.py`, the line-end loop:

```python
target = (by_line.get(lid)
          or by_line.get((sec, line))
          or by_line.get(line))
```

- Keep the two fallbacks for old reports with short ids.
- Test in `tests/test_plan.py`: compile `assets/example_blueprint_skeleton.json`
  with `example_fill.json` and `example_intake.json`; build the plan from the
  compiled `line_map.line` values (`verse_1.L1`); assert no `PLAN line:` rows.
- A deliberately wrong `end_degree` must produce exactly one `PLAN line:` row
  naming that line.
- Do not use the two fixture reports for this test: they store short ids and
  hid the bug.

**Done when:** the example plan has zero `no line end` rows and the wrong-degree
case produces one mismatch.

### W1b — one work prefix (2.2)

`scripts/package_out.py`:

- Add one helper, `work_arc(rel)`: return `rel` unchanged when it already starts
  with `WORK_PREFIX`; otherwise return `WORK_PREFIX + rel`.
- Use it in `write_trace()` and in the zip write loop.
- If two different files map to one archive name, raise a clear error naming
  both paths. Do not silently drop one.
- `SKILL.md` §6 keeps "save each pass under `16_work/`"; the packager accepts
  files elsewhere in the song folder too.

**Done when:** a song with `16_work/compose.py` has one `16_work/compose.py`
member and one trace row, and no doubled path appears.

### W1c — the read-back label (6.3)

`scripts/paper.py`:

- `cmd_measure_readback` adds `bar` to the answer when the measured block has
  one: `stop.first_full_rest`, `peak.bar`, and the return bar when W4a supplies
  it.
- `render_read_back`: `bar N` if `bar` is an int; `measured` if the row has
  `measured: true`; `admission` otherwise.
- `craft_checks.py` return entries gain `source_bar` and `bar` now, so the
  read-back can cite a return pair as soon as W4a adds one.

Test in `tests/test_readback.py`: the good fixture renders five answers with no
`(admission)`; the stop answer names bar 12 and the peak names bar 30. A
hand-written answer with no bar still says `(admission)`.

**Done when:** no measured answer renders `(admission)`.

### W2a — `abc2midi` absence is soft (2.3)

`scripts/validate_and_inspect.py`:

- Absent binary: `metrics["abc2midi"] = {"available": False}`, no error, no
  warning. `ok` stays true when everything else passes.
- The compact card prints exactly `NOTATION not checked (abc2midi missing)` as
  a second line under `NOTATION OK`.
- Present and reporting: unchanged hard gate.
- Add `--abc2midi none` as an explicit "treat it as absent" switch, so the
  behaviour can be tested on a host that has the binary. `--help` says it is
  for tests and diagnosis. The card still says `not checked`, so it cannot be
  mistaken for a pass.
- `references/gates.md`: the `abc2midi` row says "when the binary is present".
- Add a row to `docs/DECISIONS.md`: the binary absent is not a hard failure.

Test in `tests/test_abc2midi_absent.py`: run the CLI with `--abc2midi none`;
inspect the good fixture with `--strict`; assert exit 0, `available` false, the
exact line, and no `[abc2midi]` error.

**Done when:** a clean score exits 0 without the binary and the card says
`not checked`.

### W2b — one install rule (2.3)

- `SKILL.md` Ground rules: remove `apt-get`/`brew`. Replace with: "`abc2midi` is
  optional. When present it gates notation; when absent the card says
  `NOTATION not checked (abc2midi missing)`."
- `README.md`: keep the package-manager hint under Requirements.
- `packaging/claude/environment.md` already says "Do not install packages";
  leave it.
- Add a contract test that `SKILL.md` contains neither `apt-get` nor `brew`.

**Done when:** SKILL and the claude environment agree and no doc tells a
claude.ai agent to install.

### W3a — `form-plan --keep-bars` (3.1)

`scripts/paper.py`:

- Add `--keep-bars REASON` to the `form-plan` parser.
- With the flag: do not grow. Use `shape_to_plan(shape)` as written.
- Print `[form-plan] keep-bars: <reason>` and the total bars and seconds.
- If the written shape already exceeds `ceiling_seconds`, exit 2 and name the
  bars to cut; `--allow-long` on the brief is the only way past.
- With `--apply`: write `form_plan.json` with
  `"keep_bars": {"reason": "..."}`; leave `shape.json` unchanged.
- Without `--apply`: print the plan and write nothing.
- Default behaviour stays exit 2 with no file.
- Rewrite the refusal message to name both commands:

```
python3 <skill>/scripts/paper.py form-plan <song-dir> --keep-bars "why" --apply
python3 <skill>/scripts/intake_lyrics.py ... --allow-dense "why"
```

- `paper.py check` accepts a plan with `keep_bars` whose sections still match
  the shape.
- Add a row to `docs/DECISIONS.md`: the written bars may be kept with a reason.

Tests in `tests/test_form_plan.py`:

- The over-ceiling shape: default exits 2, writes nothing; `--keep-bars "..."` 
  dry run writes nothing; `--apply` writes a plan and leaves `shape.json`
  unchanged.
- Intake with `--allow-dense` on that plan passes; `--strict-density` fails.
- A written shape already over the ceiling still exits 2.

**Done when:** a too-long lyric reaches a written `form_plan.json` and a
skeleton with the documented commands only.

### W3b — the scan tells the truth (3.3, 3.2)

- `intake_lyrics.py --scan` adds `"tempo_placeholder": true` when no brief
  supplied the tempo, and a `seconds_note` that says the seconds are at the
  placeholder, not the brief. Keep `parameters.tempo = 80` for compatibility.
- `SKILL.md` §1: the scan supplies `est_bars` and syllable counts; those do not
  depend on tempo. Seconds come from the room table. Delete any wording that
  implies the first scan sets the budget.
- `SKILL.md` §3 and §5: show both intake forms:

```bash
# default
... --strict-density
# when the written bars are intentionally under the lyric budget
... --allow-dense "3 sung bars + 1 answer bar per line to fit the ceiling"
```

- Add a test that scans the same lyric at 80 and 104 BPM and asserts identical
  `est_bars` for every line. This keeps the doc claim from rotting.
- Add a row to `docs/DECISIONS.md`: in one conversation the agent may set the
  tempo before the brief, then it is fixed.

**Done when:** the scan card cannot be read as a tempo decision and the two
intake forms are in the docs.

### W3c — the 3-plus-1 line, and the false warnings (3.4, 6.4)

`scripts/compile_abc.py`:

- After the bars are built, drop a `breath_space` warning when the next bar in
  the same section has no vocal notes (a full-bar vocal rest) and the wanted
  breath fits in it. A line that runs into a vocal bar still warns.
- Add a test: a 3-sung-plus-1-answer line has no `breath_space`; a line that
  ends short into a vocal bar still has one.

`scripts/paper.py form-plan`:

- Do not put `intro`, `interlude` or any section with no lyric words in the
  `unmatched` warning. They have nothing to match.
- Test with the shipped example: no `no scan section matches intro, interlude`.

`SKILL.md` §3, next to the over-ceiling instructions:

- Add the recipe: "3 sung bars plus 1 answer bar per line". The last skeleton
  bar of each line has `syl: ""`; the fill row for that bar has `voc: "rest"`.
  The words fit the first three bars. Intake then needs `--allow-dense` with
  the reason. Show the two fill rows.

**Done when:** the recipe is on the page and the example build prints neither
warning.

### W4a — the variation gate and the return check (4.1, 4.3)

`assets/craft_thresholds.json`: `variation_bars` 0.28.

`scripts/craft_checks.py`:

- Change both defaults (`GLOSSARY_DEFAULTS` and the second table) to 0.28.
- Keep `rhythm_variety_min` at 0.28; the two numbers now mean the same thing.
- Add the return test to the `variation` row:
  - A **cell** is two consecutive sung bars in one section.
  - A **return** is a later cell in a different section whose first bar has the
    same rhythm pattern (`type`, `duration`; pitch ignored) and whose second bar
    either keeps that rhythm except for its last event (changed tail), or
    repeats it with a different pitch sequence (changed pitch).
  - Both bars in the repeated cell must have at least two events, so a single
    note cannot be the cell. The two cells must start at least four bars apart.
  - The row passes only when the ratio, the cadence count and at least one
    return pass.
  - The detail names the pair: `return verse_1 bar 12 -> chorus bar 20 (tail
    changed)`.
  - A song with fewer than two sung sections of eight bars reports `n/a` for the
    return and does not fail on it.
- `read_back.return.returns` uses the `source_bar` and `bar` added in W1c.

Update `tests/fixtures/craft_good`:

- Give it one return: make one chorus bar share an earlier verse bar's rhythm
  with a changed tail or changed pitches. Keep the note and syllable counts so
  the hand-written report stays valid; update the report if a count changes.

Tests in `tests/test_craft_report.py`:

- The good fixture passes 5/5 and reports one return.
- A copy of the good fixture with the return removed fails `variation` with
  `no returning cell`.
- The reviewed fixture still fails: 2 cadence types and no return, even though
  0.65 is now above the ratio floor.

**Done when:** the suite is green, the good fixture reports a return, and the
reviewed fixture still fails the faults the owner heard.

### W4b — the docs match the gate (4.3)

- `references/metrics.md`: `variation_bars` value 0.28; describe the return
  condition; remove "it never asks the composer to avoid reuse" and replace it
  with the rule the tool now checks.
- `references/gates.md`: the variation row says "at least 0.28 distinct bar
  patterns, 3 cadence types, and one returning cell with a changed tail or
  pitch".
- `SKILL.md` §5 rule 3: add one sentence that the craft card verifies the
  return, so the rule and the gate are the same rule.
- `references/vocal_craft.md`: if it repeats the old threshold, update it.
- Add a row to `docs/DECISIONS.md`: variation is a hard gate at 0.28 with a
  return check. It supersedes the 0.3.5 row that kept 0.28 as information only.

**Done when:** no doc states 0.75, and no doc says the metric ignores reuse.

### W4c — an example that passes (4.3)

Fix `assets/example_blueprint.json`, `assets/example_fill.json` and
`assets/example_blueprint_skeleton.json` together:

- One full-bar vocal rest in `verse_1` and in `chorus`.
- A three-pitch instrument phrase in every non-final sung section.
- A climax at least 2 st above the next bar (today bar 9 is +1).
- One returning cell with a changed tail or changed pitch.
- Use the 3-plus-1 line as the teaching shape for at least one line.
- Keep the ratio at or above 0.28 after the return is added.

Add `tests/test_example_craft.py`:

- Compile the example with `--strict`.
- Assert `CRAFT 5 pass / 0 fail / 0 waived`.
- Assert the variation row names a return pair.
- Assert the fill has at least one empty-`syl` rest bar.

Fallback: if the skeleton and the full blueprint cannot both be fixed without
breaking the golden or round-trip tests, add `assets/example_craft_*` as the
model and point `SKILL.md` at it. Never ship two examples that disagree, and
never ship one that fails.

**Done when:** the example is 5/5 and the new test is the regression guard.

### W5 — one authoring page (5.1–5.5)

New `references/inputs.md`:

1. **Plan enums.** A table generated from the validation code:
   - `texture`: free text, not empty.
   - `voices`: non-empty list of strings (`["voc", "oud"]`).
   - `second_voice`: `answer`, `silent`, `pedal`.
   - `cadence`: free text, not empty.
   - `end_degree`: a degree 1–7 with optional accidentals (`b`, `#`) and
     octave marks (`+`, `-`); examples `5`, `b2`, `1+`.
   - `prepared_by`: a plan section id.
   - `mean_pitch`: MIDI 0–127, required for a section with vocal bars.
2. **The fill envelope.** `{"meta": {}, "motifs": {}, "fill": {section: [row
   per bar]}}`, with a three-line example and the row forms
   (`dict` with `voc`/`ins`/`ch`/`syl`, or the list form).
3. **Rest bars.** A full-bar rest is `"voc": "rest"` with `"syl": ""`; an
   in-bar rest is `r:<beats>`. Show the 3-plus-1 layout.
4. **Key, octave and range.** A worked note: `1` is tonic in octave 4, the
   degree spelling, and how a low degree in a candidate key can fall below
   `vocal_range` `[51, 91]`.
5. **Command names.** `compile_abc.py --check-fill` checks the fill only;
   `--check` compiles the score in memory. Both are real; use `--check-fill`
   while writing and `--check` before the full build.
6. **Melisma.** 1.4 is total vocal notes ÷ total syllables, so ornamenting a
   few line ends can reach it.
7. **Merged verses.** The phrasing test runs per compiled section. Two verses
   merged into one section need one full-bar rest between them, not one each.
8. **Why the plan comes first.** One paragraph: the plan is a commitment
   device; filling it after compiling checks nothing.

Links: `SKILL.md` §1/§3/§5, `references/paper.md` and
`references/blueprint_schema.md` point to the page for values.

Tests:

- `tests/test_inputs_page.py` reads the page and asserts the `second_voice`
  values match `SECOND_VOICES` and the degree examples match `DEGREE_RE`.
- `tests/test_author_fill.py`: a line whose last skeleton bar has `syl: ""`
  and `voc: "rest"` cuts and compiles with `--derive-syl`. If the tool cannot
  cut the line, fix it and document the supported form.

`SKILL.md` fast path (small):

- Add a short box under the environment block listing the seven steps: scan,
  budget, brief, form plan, fill, inspect, package.
- Raise `MANDATORY_GROWTH_LIMIT` by the measured bytes in the same commit.

**Done when:** every value an agent must type is on one page, the page is
tested against the code, and `--derive-syl` handles a trailing rest bar or the
page says it does not.

### W6 — the ledger and the record (6.1, 6.2)

`scripts/paper.py`:

- `check-brief` accepts either `term: "..."` or `terms: ["...", "..."]`:
  non-empty, all strings, no duplicate across all rows.
- `render_brief` lists a group as `a, b, c`.
- A group row has one status and one `where`/`why`, as a single row does.

`references/paper.md`:

- Show the group row.
- Define the four statuses in one sentence each, with an example.
- Say when `scheduled` is a real commitment (a named section where the thing
  happens) and when it is not (a quality word applied to the whole song; that
  is `kept` or `adapted`).
- State the record minimum: one entry at each anchor the shape names, `serves`
  may be `-`, more is optional.

Tests:

- A group row passes `check-brief`; a duplicate across a `term` and a `terms`
  row fails; an empty group fails.
- A three-entry record passes `paper.py check` and packages.

`SKILL.md` §1 ledger sentence and §7 record sentence point at the new wording.

**Done when:** a 23-word style list can be recorded in a handful of honest rows
and a three-entry record is plainly acceptable.

### W7 — release

- `VERSION` 0.3.6; `SKILL.md` frontmatter version 0.3.6; `CHANGELOG.md` entry.
- Raise `MANDATORY_GROWTH_LIMIT` by the measured bytes.
- Build `dist/abc-score-writer-0.3.6*` and the claude upload; run
  `build_claude_skill.py --check`; run `install.sh` sync.
- Suite twice with `abcmidi`: every test passes, 4 skipped, 0 failed.
- Extract `dist/` and run the suite there.
- End-to-end test on `tests/fixtures/review_0_3_4/lyrics.txt` (24 lines, 504
  letters, 265 s ceiling) with a style text, using only the commands in
  `SKILL.md`:
  - with `abc2midi`;
  - without `abc2midi` (simulated or removed).
  - Record every command and every card in `docs/archive/E2E_0.3.6.md`.
  - Pass: no undocumented flag, no hand-written required file, 5/5 craft, one
    package.
- Owner live run on the same lyric and style. The tag waits for it.
- Tag `v0.3.6`.

**Done when:** the artifacts match the tree, both suites are green, the E2E log
shows a clean run with and without the binary, and the owner has run it.

---

## 5. Housekeeping

This release touches code, docs and a musical example. The VM can drop. A step
is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** `git switch -c release/0.3.6` from
`release/0.3.5` at `2701beb`; tag the base `pre-0.3.6`; push the branch and tag.
The plan commit (`plan: 0.3.6`) is the first commit on the branch and holds this
plan, the verification note, the 0.3.6 `PROGRESS.md` page and the 0.3.5 progress
archive. If any other tracked file is dirty, stop and inspect it: do not fold it
into the plan commit and do not discard it.

**2. One commit per workstream item.** Message:
`W1a: the plan line lookup [suite: green]`. W1, W2, W3, W4, W5 and W6 split into
the lettered items above because each spans more than one idea. Never one big
commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.6`. A step that
is not pushed is not done.

**4. No new red at a checkpoint.** Intermediate commits may be red only when
the message names the expected failures and why. The last commit of each
workstream runs green, twice.

**5. `PROGRESS.md` in the same commit.** Three lines: last finished item, next
item, suite result and any open question. Keep `Branch`, `Plan`, `Last
updated`, `Tests` and `Next` accurate.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`.
Do not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of the
shared branch. A wrong commit is fixed by a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after every
step run
`git bundle create /tmp/opencode/abc-score-writer-<item>.bundle --all` and say
where it is.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The exceptions that belong are
the release binaries in `dist/`, the templates in `docs/templates/`, and the
fixtures named in W4.

**Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0: branch, `pre-0.3.6`, suite, `abcmidi` | `pre-0.3.6` |
| C1 bugs | W1a, W1b, W1c | — |
| C2 honesty | W2a, W2b | — |
| C3 length | W3a, W3b, W3c | `v0.3.6-rc1` |
| C4 craft | W4a, W4b | — |
| C5 example | W4c | — |
| C6 paperwork | W5, W6 | `v0.3.6-rc2` |
| C7 release | W7 build; owner run | `v0.3.6` after the run |

**10. No signature between steps.** The plan is approved once §3 is approved.
Run W0 to W7 without asking between workstreams or commits. Stop only for:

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

## 6. Out of scope

- Audio rendering, MIDI audition, or a phrase library for each maqam. The
  report lists them as leads; they need their own design.
- A "derived plan" mode that fills `plan.json` after compiling.
- Re-tuning `est_bars` from corpus data. It is a structural budget, not a
  target.
- Pitch-only authoring (`author_fill.py --rhythm/--pitch`).
- New fill keys beyond the documented empty-`syl` rest bar.
- Automatic style-ledger matching. The interpreter still writes the rows; the
  release only lets one row cover a group.
- Re-running the agent's prosody, singability and maqam claims. They stay
  leads.

---

## 7. Definition of done

- [ ] A plan built from the compiled `line_map` passes with no `no line end`
      rows; a wrong degree produces one mismatch.
- [ ] A file at `16_work/compose.py` appears once, at `16_work/compose.py`, in
      the zip and the trace.
- [ ] `validate_and_inspect.py --strict` exits 0 on a clean score without
      `abc2midi`, says `NOTATION not checked (abc2midi missing)`, and still
      gates when the binary is present.
- [ ] `SKILL.md` contains no install command; `README.md` does.
- [ ] The single-conversation tempo paragraph is in `SKILL.md` §1, and no rule
      sends the agent to an interpreter that is not there.
- [ ] `form-plan --keep-bars "reason" --apply` writes `form_plan.json` for a
      shape whose growth exceeds the ceiling; `intake --allow-dense` accepts
      the compressed lines; the default refusal names both flags.
- [ ] The scan's `est_bars` is identical at two tempos, and the card says the
      scan tempo is a placeholder.
- [ ] `variation_bars` is 0.28 in the code, the JSON and the docs.
- [ ] The `variation` row requires a returning cell; a song of unique bars
      fails it; the good fixture passes; the reviewed fixture still fails.
- [ ] `assets/example_*` compiles to `CRAFT 5 pass / 0 fail`, with a 3+1 line
      and a return pair; a test guards it.
- [ ] `references/inputs.md` lists every accepted enum and the fill envelope;
      a test compares its values to the code.
- [ ] A group `terms` row passes `check-brief`; a duplicate or empty group
      fails.
- [ ] A three-entry record passes `paper.py check` and packages.
- [ ] No measured read-back answer renders `(admission)`.
- [ ] A 3+1 line produces no `breath_space` warning; a line that runs into a
      vocal bar still does.
- [ ] The end-to-end run on the 24-line lyric packages with documented commands
      only, with and without `abc2midi`; the log is archived.
- [ ] Suite green twice with `abcmidi`; extracted `dist/` green.
- [ ] Changed docs pass the rot / contradiction / confusion read.
- [ ] The owner has run it; tag `v0.3.6` only after that.
