# Implementation Plan — 0.3.5: the score must prove it kept the brief

**Date:** 2026-12-12
**Status:** ready to build. The runtime asks the owner nothing; the interpreter
reconciles the style with the words and records the trade. §4 starts at W0.
**Base:** `release/0.3.4` at `1caba9b`, `VERSION` 0.3.4. The plan commit is the
first commit on `release/0.3.5`.
**Source:** `local_workspace/abc-score-writer_review.zip` — the 0.3.4 run, the
owner's 6/10 rating, and the report's defects (A1–A8) and bugs (B1–B7).
**One sentence:** the interpreter makes the owner's style words negotiate with
the fixed lyrics, the survivors become numbers in the brief, the five ear tests
become a report that can block delivery, and the model plans the whole piece
before it writes a note.

---

## 0. In plain words

The 0.3.4 run passed every notation check, shipped, and the owner scored it
6/10. The score is legal. It is not what the owner asked for.

Three examples from the delivered pack:

- The brief kept the word "melismatic". The score is 94% one note per syllable
  (1.08 notes per syllable; 19 short groups in 342 syllables).
- The lead voice never stops for a whole bar in either verse (0 of 64 bars).
- The second instrument answers in two-note pips (16 notes across 32 verse
  bars), so it has no line of its own.

Nothing lied. The tools measured some of this, but the numbers were marked
"info", and the headline said `OK`. A model stops at the first green card.

This release makes the promise checkable:

1. **The interpreter reconciles the style with the words.** The words are
   fixed. Style is negotiable. Each style term ends as kept (with a number),
   adapted (the nearest thing the words can carry), scheduled (given its own
   section) or dropped (with a reason and what took its place). If a style term
   fights the lyric or the mode, the interpreter decides which one goes and
   records the trade. It does not ask.
2. **The composer plans before it writes.** A short `plan.json` commits to the
   height of each section, the cadence of each line, the hook, the climax and
   the second voice's job. After compiling, the tool compares the plan to the
   score.
3. **The five ear tests become a report that can fail.** Phrasing, tessitura,
   variation, counterpoint and climax each print PASS or FAIL with the measured
   number. A fail blocks delivery unless the interpreter waives that test in
   writing.

It also fixes three things that cost the reviewer time:

- The claude.ai upload was not built from this tree. It had no
  `scaffold_fill.py`, its `paper.py` rejected the duration keys the docs
  describe, and it carried a `brief_guide.md` the repo does not have. The
  OpenCode bundle also forgot `scaffold_fill.py`.
- `form-plan` merged the two choruses because both are displayed as "Chorus",
  grew the form to 138 bars (318 s) against a 265 s ceiling, and rewrote
  `shape.json` without saying so.
- The density budget and the length ceiling were computed apart. The only way
  through the reviewed run was four bars per line, which removed the room the
  style needed.

There is no general beauty score in this plan. The fixed words and the five
named ear tests are the closed list. Style words become promises, not commands.
Everything else stays a report.

---

## 1. The report, claim by claim

### 1.1 Which build the review ran

The reviewed package is the **claude.ai upload**
(`dist/abc-score-writer-0.3.4-claude.skill`), not the OpenCode bundle. The two
are not the same code:

| File | Reviewed claude upload | This tree |
|---|---|---|
| `scripts/scaffold_fill.py` | absent | present |
| `paper.py` duration keys | only `min_seconds`, `max_seconds` | also `ceiling_seconds`, `natural_seconds`, `bar_budget`, `allow_long` |
| `references/brief_guide.md` | present | absent; `references/paper.md` is the live schema |
| `SKILL.md` | one-conversation workflow | OpenCode composer loop plus agent cards |

The OpenCode `.skill` also lacks `scaffold_fill.py`, because `install.sh` does
not list it. So B1 is true for both shipped artifacts; B2 is true for the
claude upload and already fixed in the source; B6 is an upload-only path guess.
The delivered brief has no `ceiling_seconds`, and the current `check-brief`
rejects it:

```text
[brief] duration.ceiling_seconds is missing; run scripts/song_budget.py on
the lyric and copy its ceiling
```

That is the proof that the reviewed run could not have used this tree. The fix
is one build path and a content test, not another schema change.

### 1.2 The claims

| # | Report claim | Verdict | Where it lands |
|---|---|---|---|
| A1 | Style words never become checkable targets | **True.** The brief keeps "melismatic"; nothing holds a number. | W2 |
| A2 | No blocking craft check; the glossary's tests are not implemented | **True.** Craft flags exist but are advisory; `meta.targets.craft` is never set. | W3 |
| A3 | Tempo is fixed before the density conflict is visible | **True.** 104 BPM was chosen before the scan; the corrected lyric budget needs 120 bars = 277 s against 265 s. The proposed ceiling multiplier is **not** accepted (see §2.7). | W4 |
| A4 | No plan-before-notes with committed numbers | **True.** The composer wrote lines left to right; 62 bar patterns in 96 bars. | W6 |
| A5 | Read-back is asserted prose, not computed | **True.** The read-back said verse 2 "sits higher"; it is +1.4 st. | W7 |
| A6 | Optional helpers never run | **True.** `line_plan.py`, `novelty_check.py` and `prosody_weight.py` are not in a numbered phase. | W8 |
| A7 | "Respondent, not a bed" pushes the second voice to punctuation | **True.** The guidance and the counterpoint test pull opposite ways. | W8 |
| A8 | No revise step; the final message has no craft section | **True.** "Package once, after the last clean check" stops at the first green card. | W8 |
| B1 | `scaffold_fill.py` is documented but missing | **True for both shipped artifacts; false for the source.** `install.sh` omits it. | W1 |
| B2 | Documented `duration` keys are rejected | **True for the reviewed upload; already fixed in the source.** | W1 |
| B3 | `form-plan` merges same-named sections and rewrites `shape.json` | **True; reproduced on the pack.** `chorus` 8 → 20, `verse_1` 32 → 40, 138 bars total. | W5 |
| B4 | `--strict-density` contradicts the ceiling | **True; reproduced.** The plan's own growth is 138 bars = 318 s. Even the corrected per-section growth is 120 bars = 277 s against 265 s at 104 BPM. | W4, W5 |
| B5 | No way to hear or verify audio | **True; the VM has no `abc2midi`.** The request for a second MIDI writer is deferred (§2.14). | W7, W9 |
| B6 | Documented `SKILL` path differs from the mount | **True for the claude upload; not for OpenCode.** The upload guesses `/mnt/skills/user`. | W1 |
| B7 | The green headline reads as approval | **True.** The default card prints `OK` and no craft line. | W3 |

### 1.3 What the report got right and this plan keeps

- The five tests are the right five: phrasing, tessitura, variation,
  counterpoint, climax.
- The style words are the only honest source of targets. The brief grades; the
  terms describe.
- A plan before the notes is the missing whole-piece decision.
- A computed read-back removes the false claim.
- A rule must not be satisfiable by pasting a formula. "End every line with a
  rest" gave 24 lines the same held note plus the same one-beat rest; the rule
  is now "three distinct cadence types."
- The revision loop is the difference between a checker and a composer.

### 1.4 What this plan does not take from the report

- **No melisma multiplier on the ceiling.** A melisma adds notes inside a
  syllable's time; it does not need more seconds per letter. The run needed
  *room per syllable*, which the room table shows. Inflating the ceiling would
  let a song outgrow its words.
- **No stdlib MIDI writer in 0.3.5.** A second renderer is a second truth, and
  `abc2midi` is the notation gate. 0.3.5 adds eyes (contour and a repeat
  matrix), not ears.
- **No general beauty score.** The five ear tests and the declared style ledger
  are a closed list. A new taste threshold needs a new decision row.

---

## 2. How the interpreter decides

These are rules, not a menu for the owner. The interpreter applies them in every
run and records the result. Nothing here is a question to the owner.

1. **The words are fixed; the style is negotiable.** Lyrics, their order and
   their meaning do not change. Key, maqam, meter, tempo, texture,
   instrumentation and every style word may change. The interpreter owns that
   trade.
2. **The brief has one spine.** Before it negotiates anything, the interpreter
   writes one sentence that cannot be sacrificed: what the song is about. Every
   other style wish is currency. The spine is the receipt from the negotiation.
3. **Name the conflict before resolving it.** A false contradiction (two wishes
   that only seem opposed) is named as the third thing they combine into; both
   survive. A resource conflict (two wishes wanting the same moment) is
   scheduled: one takes the verse, the other the chorus; both survive unless
   turns are impossible. A real contradiction (two wishes that cannot coexist)
   is priced: the words, theme and mode win, the style term goes, and the brief
   records what was lost, what replaced it and what it cost. A tension the song
   is about is protected: it is named in the brief and stays unresolved.
   Scheduling comes before deleting.
4. **Every style term ends kept, adapted, scheduled or dropped.** Kept: a target
   with a number. Adapted: the nearest deliverable version, with the original,
   the change and the reason. Scheduled: the term survives in a named section,
   with the reason. Dropped: a reason and what took its place. A term cannot
   disappear without a row. The reason states the price, not just the wish.
5. **Targets are the interpreter's promise.** The brief carries them; the
   composer is measured against them; the owner is not asked to set them.
6. **The five ear tests are hard by default, and the interpreter can waive one
   with a reason.** This is the review stage the 0.3.2 plan deferred. It
   reverses the 0.3.2 row for these five tests only, not for bands, p50s or
   corpus averages. The defaults are in `assets/craft_thresholds.json`; the
   waiver is a recorded decision, not a permission slip.
7. **The tempo comes from the room table, before the brief.** The interpreter
   runs the scan, then the table, then writes the tempo with its reason. The
   composer still cannot change the tempo. The requested range is a preference:
   if the words need a tempo outside it, the interpreter may leave the range and
   record why, or keep the range and record a density waiver. The ceiling is not
   inflated for a melismatic style; the table shows beats per syllable instead.
   The scan and the table are reading tools: they count syllables and seconds
   and write no notes. The "no music tools" rule is about notes, and it holds.
8. **The form plan may not grow a score past the ceiling.** If the lyric budget
   needs more bars than the ceiling allows, the plan stays as written and prints
   the conflict. The interpreter chooses: a faster tempo, or a recorded density
   waiver. Compression is never a silent squeeze.
9. **The plan comes before the notes.** `plan.json` carries the section mean
   pitch, the texture, the cadence per line, the hook statements, the climax bar
   and the second voice's role. `validate_and_inspect.py --plan` compares it to
   the score. A plan that promises a lift the score does not deliver fails.
10. **The read-back is computed, not asserted.** The tool writes the five
    numbers and the sentence. The model may add an explanation only where a test
    fails. `paper.py check --craft craft.json` verifies the numbers against the
    craft record.
11. **All shipped artifacts come from one source.** The claude upload is built
    from the repo plus a small reviewed overlay. A content test compares every
    runtime file with the source it came from; a stub that only checks the
    folder name is not enough.
12. **One headline cannot mean two things.** The notation result prints
    `NOTATION OK`; the craft result prints on the next line as
    `CRAFT n pass / n fail / n waived`.
13. **The second voice must have a line.** Every non-final section where the
    instrument has a written line carries at least one phrase of three or more
    distinct pitches. The carpet warning stays; "respondent, not a bed" goes.
14. **Audio is not duplicated in 0.3.5.** W0 installs `abcmidi` where the
    platform allows it. The claude upload keeps its "do not install" rule and
    says when the notation gate did not run. A stdlib renderer waits for 0.4.0.
15. **The reviewed pack becomes a fixture.** The report's numbers must be
    reproducible by a test, not by a throwaway script.

**Decision changes to record.** §2.6 reverses the 0.3.2 row "No musicality or
form-label gate"; the review stage has arrived. §2.7 amends "the interpreter
sets the tempo" with the room table and the negotiable range; the composer's
rule does not change. §2.8 amends "form-plan mirrors the correction into
`shape.json`" with `--apply`. §2.1–§2.4 adopt the negotiation method in
`references/v0223_docs.zip` (`docs/the_interpreter_role.md`): spine first,
name the false contradiction, schedule the resource conflict, price the real
one. They amend one line of that document: a real contradiction is priced by
the interpreter and recorded, not put to the owner, because this pipeline runs
with no owner in the loop. They also amend "its tools: none, prose only": the
interpreter may run the lyric scan and the room table, which count words and
seconds and write no notes. The interpreter is the sole decider of style trades;
the runtime asks the owner nothing. These rows are written in §9 and go into
`docs/DECISIONS.md` at release.

---

## 3. Base state

Measured on this VM on 2026-12-12.

- Branch `release/0.3.4` at `1caba9b`; `VERSION` 0.3.4; the tree is clean.
- `python3 -m pytest -q`: **360 passed, 7 skipped, 40 failed** in 69 s. Every
  failure names `abc2midi: NOT FOUND`. The VM has no `abcmidi`. The red set is
  the same classes as 0.3.3 and 0.3.4.
- The reviewed pack is 200 KB, 24 lyric lines, 342 syllables, 104 bars, 96 sung
  bars. It is the 0.3.4 owner run.

The report's baseline, reproduced from `08_fill.json`:

| Measure | Baseline | Why it matters |
|---|---:|---|
| Vocal notes / syllables | 369 / 342 = **1.08** | Style said "melismatic"; 19 groups, about 94% syllabic |
| Distinct bar patterns / sung bars | 62 / 96 = **0.65** | One kit; the target is 0.75 |
| Mean pitch, verse 1 / verse 2 | 66.2 / 67.6 = **+1.4 st** | The read-back claimed verse 2 "sits higher" |
| Mean pitch, chorus | 71.3 (**+5.1** over verse 1) | The chorus lift is real |
| Full-bar vocal rests, verses | **0 / 64 bars** | The lead voice never stops |
| Second voice, verse 1 | 16 notes in 32 bars; **2-note answers** | No line of its own |
| Distinct cadence types | **2 effective** | Same held note plus one-beat rest on every line |
| Peak | **bar 45, F5** | The peak is real and unique |

Reproduced defects:

| Check | Command | Result |
|---|---|---|
| Brief schema | `paper.py check-brief <pack>` | exit 1: `duration.ceiling_seconds is missing` |
| Form plan | `paper.py form-plan <pack>` | `chorus` 8 → 20, `verse_1` 32 → 40, `verse_2` 32 → 40, `intro`/`outro` 8 → 10; 138 bars |
| Ceiling | 138 bars × 4 beats × 60 / 104 | **318.5 s** against the 265 s ceiling; the brief asks for a 250 s maximum |
| Artifact truth | `install.sh --list` | no `scripts/scaffold_fill.py` |
| Claude artifact | extract `dist/*-claude.skill` | no `scaffold_fill.py`; `paper.py` has no `ceiling_seconds` |

The form-plan reproduction is the important one: the tool that is supposed to
guard the words produces a form the ceiling cannot hold. That is B4, and it is
why W4 and W5 must land together.

Fixing the identity bug does not clear the conflict. With the two choruses
counted separately, the need is 120 bars = 277 s at 104 BPM, which is still
over the 265 s ceiling. W4's table finds 109 BPM (264 s); W5 refuses the growth
at 104 and permits it at 112 (257 s). Both workstreams are required.

---

## 4. Workstreams

### W0 — baseline, branch, and the environment

**Files:** `PROGRESS.md`, `docs/archive/PROGRESS_0.3.4.md`,
`scripts/measure_footprint.py`.

- `git switch -c release/0.3.5` from `release/0.3.4` at `1caba9b`.
- Tag the base `pre-0.3.5`; push the branch and the tag.
- Try `apt-get update && apt-get install -y abcmidi`, then `abc2midi -ver`.
  If it installs, run the suite and record the count and any remaining failure.
  If it cannot, record the exact error and keep the red set named in every
  commit message.
- On this VM `abcmidi` installs (`abc2midi 4.88`) and the suite drops from 40
  failures to one. The one left is the mandatory-reading guard: `SKILL.md` grew
  by 1,564 B in 0.3.4 for the length card and the ceiling block, and the limit
  was never raised. Raise `MANDATORY_GROWTH_LIMIT` by 2,000 B, following the
  0.2.14 precedent, and name the 0.3.4 additions in the comment. This guard is
  about reading load, not a song ceiling: the asset caps and the other footprint
  rows do not move. 0.3.5 adds pointers to `SKILL.md`, not recipes.
- The plan commit already made `PROGRESS.md` the 0.3.5 page and archived the
  0.3.4 page. Update the suite line and confirm the archive; do not write a
  second copy.
- Do **not** tag `v0.3.4`. That tag is the owner's call and this plan does not
  make it.

**Done when:** the branch and `pre-0.3.5` are pushed; `PROGRESS.md` names 0.3.5;
the suite result is written down, green, or red with the cause named.

---

### W1 — one build, one truth (P0)

**Files:** `install.sh`, `scripts/build_claude_skill.py` (new),
`scripts/build_release.py`, `packaging/claude/environment.md` (new),
`packaging/claude/README.md` (new),
`tests/test_artifact_truth.py` (new), `tests/test_install.py`,
`tests/test_claude_skill.py`, `tests/test_dist_truth.py`,
`tests/test_skill_links.py`, `tests/test_live_docs.py`, `README.md`.

**Change:**

- Add `scripts/scaffold_fill.py` to the install allowlist. `--list`,
  `test_install.py` and the expected file count follow.
- Add `scripts/build_claude_skill.py`. It copies the install allowlist into a
  temp folder, builds the upload `SKILL.md` from the repo `SKILL.md`, swaps the
  OpenCode environment block for `packaging/claude/environment.md`, rewrites
  `<skill>` to `$SKILL`, drops the OpenCode agents, and writes
  `dist/abc-score-writer-<version>-claude.skill`. `--check` builds to a temp
  folder and compares every file's sha256 with the checked-in artifact; exit 1
  on drift. `build_release.py` calls it, so the `.zip`, `.skill` and
  `-claude.skill` are one build.
- The upload's environment block tells the agent to set `SKILL` to the folder
  that contains `scripts/paper.py`; it never guesses a mount path. That is the
  B6 fix: the 0.3.4 upload guessed `/mnt/skills/user`, the reviewer's mount was
  `/mnt/skills/plugins`. The seven phase headings and commands are the repo's,
  not a second copy.
- The claude build carries no `references/brief_guide.md`; the 0.3.4 upload had
  one. The upload points at `references/paper.md` §The brief. One schema, one
  home. This is the real fix for B2: the second schema cannot drift if it does
  not exist.
- `tests/test_artifact_truth.py`:
  - build both artifacts in temp dirs and compare every runtime file's bytes to
    the repo;
  - the claude `SKILL.md` has the same phase headings and script names as the
    repo `SKILL.md`, and only the environment block differs;
  - `scaffold_fill.py` is present in both;
  - no artifact contains a guessed `/mnt/skills/user` path, and each `SKILL.md`
    says how to locate the folder;
  - extract the claude artifact and run `paper.py check-brief` on a brief with
    `ceiling_seconds`, `natural_seconds` and `bar_budget`; it passes;
  - every script named in `SKILL.md` exists in both bundles.
- `tests/test_claude_skill.py` keeps the upload rules (folder name,
  frontmatter, `$SKILL` paths) and adds the phase list check against
  `SKILL.md`.

**Done when:** both artifacts are built from the repo, the content test passes,
the documented duration keys pass `check-brief` in the extracted bundle, and
`build_claude_skill.py --check` is quiet.

**Commit split:** W1a installer truth (`install.sh`, allowlist tests); W1b
claude overlay and content test.

---

### W2 — the interpreter reconciles the style (P0)

**Files:** `scripts/paper.py`, `scripts/intake_lyrics.py`,
`references/paper.md`, `references/style_targets.md` (new),
`agents/interpreter.md`, `agents/song.md`, `tests/test_brief_targets.py` (new),
`tests/test_brief_contract.py`, `tests/test_targets.py`, `tests/test_run_contract.py`,
`tests/test_agents.py`.

**Change:**

- The brief gains a spine, a ledger and the numbers:

  ```json
  "spine": "a warrior cannot cry for his horse, so the song cries for him",
  "style_terms": [
    {"term": "melismatic", "status": "kept", "target": "melisma"},
    {"term": "belting", "status": "kept", "target": "chorus_lift"},
    {"term": "symphonic metal", "status": "scheduled", "where": "verse_2",
     "target": "ins_under_vocal",
     "why": "the band belongs to the battle; the wound stays bare"},
    {"term": "massive choir", "status": "adapted",
     "target": "call_response",
     "why": "a choir needs more voices than two; the answer line carries the size"},
    {"term": "operatic intro", "status": "dropped",
     "why": "the poem opens on a wound, not a stage",
     "replaced_by": "a bare oud bar"}
  ],
  "targets": {"melisma": 1.4, "chorus_lift": 3, "ins_under_vocal": 0.5},
  "waivers": [
    {"kind": "test", "name": "chorus_lift", "why": "a qasida has no chorus"}
  ]
  ```

  Rules: every `style_terms` entry has a `status` of `kept`, `adapted`,
  `scheduled` or `dropped`. `kept` names a target. `adapted` names a target and
  a `why`. `scheduled` names a section and a `why`, and may also name a target.
  `dropped` carries a `why`
  and a `replaced_by`. A target key is from the table and its value is in range.
  `waivers` names one of the five test keys and a reason; a term is never
  "waived", because a term has a row. A term cannot disappear.

  `spine` is one sentence: the thing the negotiation cannot spend. Everything
  else in the style is currency. `style_terms` is the machine ledger.
  `style_decisions` keeps its old meaning: the owner-facing note about what was
  kept and at what price. The ledger is complete on its own; a term needs a row
  in `style_decisions` only when there is a real choice to explain.

- `check-brief`:
  - validates the spine, the ledger, the target keys, values, directions and
    reasons;
  - fails a term with no status, or a `kept`/`adapted` term with no target;
  - fails an `adapted` or `dropped` term with no `why`, a `dropped` term with no
    `replaced_by`, and a `scheduled` term with no `where`;
  - fails a `waivers` entry that is not one of the five test keys, or has no
    reason;
  - `--require-style` makes the spine and the ledger mandatory for a live run.
    The song agent step 4 passes it; an older brief still loads without the
    flag.
- `intake_lyrics.py` copies `brief.targets` into `meta.targets` **and**
  `meta.intake_targets`, and `brief.waivers` into `meta.waivers` and
  `meta.intake_waivers`. The copy is not an edit. A composer edit is still
  caught: `targets_edited` names target changes, and a new
  `waivers_edited` names waiver changes.
- Every target key carries a direction (`min` or `max`) in the code table. A
  target with no direction is a schema error; "0.5" alone does not say whether
  the score is too high or too low.
- `references/style_targets.md` is the one table:

  | Style word | Target key | Default | Direction | What it measures |
  |---|---|---:|---|---|
  | melismatic | `melisma` | 1.4 | min | vocal notes per syllable over the whole song |
  | belting / soaring chorus | `chorus_lift` | 3 st | min | chorus mean minus verse mean |
  | call and response | `call_response` | 0.5 | min | share of vocal gaps the instrument answers |
  | tender / sparse | `ins_under_vocal` | 0.5 | max | share of sung bars where the instrument also plays |
  | backing vocals / choir | — | — | — | two voices cannot carry it; schedule, adapt or drop it and say why |
  | microtonal | — | — | — | the score is 12-tone; adapt or drop it and say why |

  The code table is the source; a test compares the doc's keys, defaults and
  directions to it.

- `agents/interpreter.md`: read `style.txt` and `lyrics.txt`. First write the
  spine: the one sentence the negotiation cannot spend. Derive the theme and
  the mode from the words, even when the style line disagrees. Then sort each
  conflict:
  - two wishes that only seem opposed: name the third thing they combine into
    and keep both;
  - two wishes that want the same moment: give them their own sections; delete
    only when turns are impossible;
  - two wishes that cannot coexist: the words, theme and mode win; record what
    was lost, what replaced it and what it cost.
  A tension the song is about is left unresolved on purpose, and the brief says
  so. Then write the ledger. The words are fixed; the style is negotiable. Do
  not ask the owner which one to sacrifice; the price goes in the brief, not in
  a question.
- The brief's own two tests go in the interpreter prompt, because a vague brief
  hides behind good prose: swap the subject and see if the brief breaks; ask
  "and therefore?" of every sentence and delete the ones with no consequence.
  Keep it to one page. `render_brief` prints the spine first.
- `render_brief` renders the ledger under the style section, so the reader sees
  what stayed, what changed and what went.

**Tests:**

- The reviewed `style.txt` produces a spine sentence and a ledger with every
  term kept, adapted, scheduled or dropped.
- A brief that keeps "melismatic" with no `melisma` target or reason fails
  `check-brief`.
- A brief with `melisma: 1.4` and a `kept` entry passes.
- An unknown target key fails; an `adapted` term with no reason fails; a
  `scheduled` term with no section fails; a `dropped` term with no
  `replaced_by` fails; a test waiver with an empty reason fails; a target with
  no direction fails.
- A live brief with no `spine` fails `--require-style`.
- Intake copies the targets and test waivers; `targets_edited` and
  `waivers_edited` are empty on an unedited run; a composer edit is named.
- The interpreter prompt contains "the words are fixed; the style is
  negotiable", the three conflict kinds, "schedule before delete", and a
  resolve-don't-ask rule.

**Done when:** every style term in a live brief is kept, adapted, scheduled or
dropped with a reason, the brief has a spine, and the interpreter's decision
never waits for the owner.

---

### W3 — the craft report and the card (P0)

**Files:** `scripts/craft_checks.py`, `scripts/validate_and_inspect.py`,
`scripts/compile_abc.py`, `scripts/package_out.py`, `assets/craft_thresholds.json`,
`references/gates.md`, `references/metrics.md`, `tests/test_craft_report.py`
(new), `tests/fixtures/craft_good/` (new),
`tests/fixtures/review_0_3_4/` (new), `tests/test_check.py`,
`tests/test_must_pass_set.py`, `tests/test_defaults_golden.py`,
`tests/test_package_out.py`, `tests/test_skill_md_contract.py`.

**Change:**

- Add the reviewed pack as a fixture now, not at release: `input.txt`,
  `style.txt`, `lyrics.txt`, `lyrics_working.txt`, `brief.json`, `shape.json`,
  `form_plan.json`, `lyrics_scan.json`, `fill.json`, `song.report.json` and
  `read_back.json`. It is test input, not generated output; the fixture README
  says so. W9 uses the same fixture for the full report test.
- Add `glossary_tests(...)` to `craft_checks.py`. It returns five test rows plus
  one row per declared target. Each row has `test`, `status`
  (`pass`/`fail`/`waived`), `value`, `target`, `detail` and `bars` where useful:

  | Test | Measurement | Default | Pass rule |
  |---|---|---:|---|
  | phrasing | full-bar vocal rests per sung section | 1 | every verse/chorus with ≥8 sung bars has at least one |
  | tessitura | chorus mean − verse mean; last section mean − first section mean | 3 st; 2 st, either direction | one of the two moves meets its number, and the plan's declared direction matches |
  | variation | distinct (type, duration) bar patterns / sung bars; distinct (end degree, end rhythm) pairs | 0.75; 3 | both met |
  | counterpoint | non-final sections with ≥8 sung bars and an instrument line; phrase of ≥3 distinct pitches | 1 per section | every such section has one |
  | climax | peak bar, margin over the next-highest bar, thinning before it | 2 st or 2 bars | the plan's climax bar is the peak and it is prepared |

  The reviewed pack passes tessitura twice over: the chorus is +5.1 st and the
  outro is 4.3 st below verse 1. The test asks for one clear height move, not a
  climb at the end.

- `validate_and_inspect.py` computes the rows on every run and prints them on
  the default card:

  ```text
  NOTATION OK 104 bars 4/4 Dm 104 BPM
  CRAFT phrasing     FAIL 0 full-bar rests in verse_1, verse_2 (target 1)
  CRAFT tessitura    PASS chorus +5 st (target +3)
  CRAFT variation    FAIL 0.65 distinct bars (target 0.75); 2 cadence types (target 3)
  CRAFT counterpoint FAIL no non-final section has a 3-pitch phrase
  CRAFT climax       PASS bar 45, F5, +2 st over bar 43
  CRAFT melisma      FAIL 1.08 notes per syllable (target 1.4)
  CRAFT 2 pass / 4 fail / 0 waived
  ```

- `--strict` exits 1 on any FAIL that is not waived. The old
  `STYLE_TARGET_KEYS` exemption goes: a declared style target is hard too.
  `meta.targets.craft` is no longer an opt-in; the five tests gate by default
  whenever a report is present. `targets_edited` and `waivers_edited` are hard
  failures.
- A bare ABC with no `song.report.json` (the 16 owner-rated good scores) prints
  `CRAFT not checked (no report)` and does not gate. The tests need a section
  map and voice labels; guessing them from a filename would invent a result.
- `--craft-out craft.json` writes the rows, the read-back numbers (W7), the
  summary and the edit checks. The package carries it as `10_craft.json`, beside
  `10_song.report.json`, in the same way `04_form_plan.json` and `04_plan.json`
  share the 04 slot.
- `package_out.py` reads `craft.json` and refuses to write `out.zip` when a row
  is FAIL and no waiver names it; one line says which row. `--allow-craft
  "reason"` records the exception. `--require-craft` makes a missing file a
  failure; the composer passes it. An old song without the flag is not gated.
- `compile_abc.py`: `OK` becomes `NOTATION OK`; `CHECK OK` becomes
  `NOTATION CHECK OK`. The inspector headline follows.
- `references/gates.md` gains a **Craft** section: a declared target or a
  default test that the score does not meet is a hard gate under `--strict`; a
  interpreter waiver in the brief lifts it; an edited target or waiver is a hard
  gate.
- `references/metrics.md` defines each test, its measurement, its default and
  its gate status. `assets/craft_thresholds.json` holds the numbers.

**Tests:**

- The reviewed pack fixture produces the baseline in §3: phrasing FAIL,
  variation FAIL, counterpoint FAIL, tessitura PASS, climax PASS, melisma FAIL.
  That is four fails, not a vague score.
- A full-pipeline fixture (`tests/fixtures/craft_good/`) passes all five tests
  and its declared targets.
- The 16 owner-rated scores print `CRAFT not checked (no report)` and still pass
  `--strict`.
- An interpreter waiver makes a fail pass with the reason printed.
- An edited target or waiver fails `--strict`.
- The default card contains `NOTATION OK` and a `CRAFT` line; it never contains
  a bare `OK` headline.
- The golden cards in `test_defaults_golden.py`, `test_check.py` and
  `test_must_pass_set.py` are updated for the new headline and the not-checked
  line.
- `10_craft.json` is written by `package_out.py` and listed in the trace.
- `package_out.py --require-craft` refuses a failing row and writes the zip when
  the interpreter waives it in the brief.

**Done when:** the reviewed pack fails on the faults the owner heard, a
corrected fixture passes, and the default card cannot be read as approval.

---

### W4 — the room table (P0)

**Files:** `scripts/song_budget.py`, `agents/interpreter.md`, `SKILL.md` §1,
`references/metrics.md`, `references/paper.md`,
`tests/test_song_budget.py`, `tests/test_brief_contract.py`,
`tests/test_agents.py`, `tests/test_install_agents.py`.

**Change:**

- `song_budget.py` gains `--scan lyrics_scan.json`, `--tempo-min`, `--tempo-max`
  and `--step`. It sums the scan's `est_bars` to `bars_needed`, then prints one
  row per tempo:

  ```text
  tempo  bars  seconds  fits  syl/bar  beats/syl
   104    120    277     no     2.85      1.40
   109    120    264    yes     2.85      1.40
   112    120    257    yes     2.85      1.40
   115    120    250    yes     2.85      1.40
  ```

  `fits` compares seconds with `ceiling_seconds`. `beats/syl` is the room a
  syllable has; it is the number the melisma target needs. The first fitting
  tempo is marked. The table is written to `budget.json` as `tempo_table`.
- The interpreter runs the scan first:

  ```bash
  python3 <skill>/scripts/intake_lyrics.py --scan <song-dir>/lyrics.txt \
    -o <song-dir>/lyrics_scan.json
  ```

  then the table, then chooses a tempo. The choice and its reason go into
  `assumptions`. The composer still cannot change it. The interpreter's shell
  allowlist gains exactly `intake_lyrics.py --scan` and `song_budget.py`; every
  other shell action stays denied. Both count words and seconds; neither writes
  a note.
- `SKILL.md` §1: "Run the scan, then the room table, then write the brief. The
  tempo is the interpreter's; a faster tempo is chosen before the brief, never
  after." The composer's §5 line stays: "The tempo is the brief's, and it
  stays."
- No ceiling multiplier. The table's `beats/syl` column is the honest answer to
  "is there room for melisma?"
- If no tempo in the requested range fits, the table prints the cost of each
  choice: keep the range and record a density waiver, or leave the range and
  record why. The interpreter chooses. It does not ask the owner. The words
  stay fixed either way.

**Tests:**

- On the reviewed lyric and scan, 120 bars need 277 s at 104 and 250 s at 115;
  the first fitting tempo is 109.
- At 109 BPM the same scan fits the 265 s ceiling; the median pitch, meter and
  ceiling do not change.
- A short lyric fits at every tempo in the range.
- A missing scan gives one clear error, not a silent single-tempo card.
- The interpreter's permissions allow exactly the scan and the budget, and no
  note tool.

- A lyric that needs more room than the requested range allows prints both
  choices: keep the range with a density waiver, or leave the range with a
  reason. The interpreter picks one; no owner input is read.

**Done when:** the tempo can be chosen with the room in view, the reviewed case
has a fitting tempo inside 90–115, and an outside-range choice is recorded with
its reason.

---

### W5 — form-plan identity, the ceiling, and `--apply` (P0)

**Files:** `scripts/paper.py`, `tests/test_form_plan.py`,
`tests/test_form_plan_required.py`, `tests/test_density.py`,
`SKILL.md` §3, `agents/composer.md`, `references/blueprint_schema.md`.

**Change:**

- `_scan_section_bars` builds two maps: `by_id` keyed by the scan's `section`,
  and `by_name` keyed by `section_name` with a list of ids. `_match_scan_key`
  tries `source` and `id` in `by_id` first; a display name matches only when it
  points to exactly one id; `kind` matches only when exactly one id exists. The
  two choruses are budgeted separately.
- `form-plan` defaults to a dry run: it prints the proposed changes and the
  resulting total bars and seconds, and writes nothing. `--apply` writes
  `form_plan.json` and mirrors the changes into `shape.json`, printing one line
  per section. A hand correction is no longer silently overwritten.
- Before applying, it reads the brief's tempo and ceiling and computes
  `seconds = total_bars × beats × 60 / tempo`. If the growth would exceed the
  ceiling, it writes nothing, exits 2, and prints:

  ```text
  [form-plan] the lyric budget needs 120 bars = 277 s; the ceiling is 265 s.
  [form-plan] no section was grown. Return the brief for a faster tempo, or
              keep the written bars and record the density waiver at intake.
  ```

  The density warnings then fire at intake as they already do. The composer may
  run intake with `--allow-dense "reason"`; that is the recorded compression. A
  form plan can no longer be the cause of a silent overrun.
- `paper.py check` still compares the plan to the shape after `--apply`.
- `SKILL.md` §3: read the dry run, then `--apply`; a ceiling conflict goes back
  to the interpreter, not to a raised tempo in the composer.

**Tests:**

- The reviewed pack at 104 BPM: `chorus` stays 10, `chorus_2` stays 10; the
  corrected need is 120 bars = 277 s, over the 265 s ceiling, so no section
  grows, neither file changes, and the warning names 120 and 277.
- The same pack with a 112 BPM brief: 120 bars = 257 s, the growth applies, and
  `shape.json` changes by the printed delta.
- The default dry run writes neither file.
- `--apply` writes both and `paper.py check` passes.
- Same-named display sections never share a budget.

**Done when:** two choruses are separate, a growth that breaks the ceiling is
refused with the numbers, and `shape.json` changes only on `--apply`.

---

### W6 — plan before notes (P0)

**Files:** `scripts/paper.py` (plan template and schema check),
`scripts/validate_and_inspect.py` (`--plan`), `references/paper.md`,
`SKILL.md` §3 and §4, `agents/composer.md`, `docs/ROLES.md`,
`tests/test_plan.py` (new), `tests/test_paper.py`.

**Change:**

- New `plan.json`:

  ```json
  {"schema": "plan/1",
   "form": "mazhab",
   "sections": [
     {"id": "verse_1", "mean_pitch": 66, "texture": "medium",
      "voices": ["voc", "oud"], "second_voice": "answer"}],
   "lines": [{"id": "verse_1.L1", "cadence": "open", "end_degree": "5"}],
   "hook": {"bars": [11, 12, 13, 14],
            "statements": [{"bar": 11, "change": "none"},
                           {"bar": 51, "change": "tail"}]},
   "climax": {"bar": 45, "prepared_by": "verse_2"}}
  ```

- `paper.py plan <song-dir>` writes the template from `shape.json` and
  `lyrics_scan.json`: every section and line is present, and `mean_pitch` is an
  empty MIDI note number to fill. The composer fills it before the fill.
  `paper.py check --require-plan` validates the schema, the section and line ids,
  the bar ranges and the required fields.
- `validate_and_inspect.py --plan plan.json` compares the plan to the score:
  - section mean pitch within ±2 st; if the plan says a section is higher, the
    sign must match;
  - each line's end degree matches `line_map.end_pitch`;
  - the climax bar is the highest vocal bar (±1) and its `prepared_by` section
    exists;
  - hook statements are distinct bars and at least one has a different tail
    (the last two bars' rhythm differs);
  - `second_voice` `answer` requires a contour phrase (three or more distinct
    pitches), `silent` requires no instrument notes, `pedal` requires a held
    note.
  A mismatch exits 1 under `--strict` and prints the measured delta.
- `package_out.py` adds `04_plan.json` beside `04_form_plan.json`; no slot is
  renumbered. `ROLES.md`, `SKILL.md` and `references/paper.md` list it.
- `test_plan.py` covers: a template has every section and line; a plan that says
  verse 2 is +3 st fails on the reviewed fixture (+1.4); a corrected plan
  passes; a missing climax fails; a hook with two identical statements fails.

**Done when:** a plan with committed numbers exists before the fill, and a plan
that promises something the score does not deliver fails with the measured
delta.

**Commit split:** W6a template and schema check; W6b the score diff.

---

### W7 — the read-back is measured, and the eyes (P1)

**Files:** `scripts/paper.py` (`measure-readback` and `check`),
`scripts/validate_and_inspect.py` (`--contour`, `--matrix`),
`references/paper.md`, `SKILL.md` §7, `tests/test_readback.py` (new),
`tests/test_paper.py`, `tests/test_inspect_matrix.py` (new).

**Change:**

- `craft.json` carries the five read-back numbers: the first full-bar rest and
  the line-end rests (stop), the section means and lifts (height), the copied
  sections and changed tails (return), the instrument's active bars and contour
  phrases (second line), and the peak bar with its margin (peak).
- `paper.py measure-readback <song-dir> --craft craft.json` writes
  `read_back.json`: each answer has `measured` (the numbers) and `text` (a
  generated sentence). The model may add `explain` only when a measured result
  is a fail. `paper.py check --craft craft.json` recomputes the numbers and fails
  if the `measured` block differs. A false claim like "verse 2 sits higher" is
  now impossible; the number is +1.4 st and the text says so. The old
  `paper.py add readback` stays for a song with no report; the live loop uses
  the measured command.
- `validate_and_inspect.py --contour` prints a per-section pitch sparkline, one
  character per bar (low/mid/high). `--matrix` prints a compact self-similarity
  block per section: `=` for the same rhythm and contour, `.` for different.
  Both are reviewer views, never gates. The reviewed pack's repeated cells show
  as blocks.
- The claude upload keeps "do not install packages"; if `abc2midi` is missing,
  the card and `RUN.md` say the notation gate did not run. The text views are
  the fallback. The stdlib MIDI writer waits for 0.4.0.

**Tests:**

- The reviewed read-back's height answer becomes `+1.4 st`, and a hand-edited
  `measured` block fails `paper.py check --craft craft.json`.
- The five answers are complete and their bars resolve.
- The matrix on a fixture with a copied section shows the block; the reviewed
  pack shows its repeated cells.
- A missing `abc2midi` is reported as "not checked", not as a pass.

**Done when:** the read-back is generated, a false claim cannot pass, and the
contour and matrix views exist and are tested.

---

### W8 — the loop, the second voice, and the helpers (P1)

**Files:** `SKILL.md`, `references/vocal_craft.md`, `references/corpus.md`,
`agents/composer.md`, `agents/song.md`, `scripts/song_state.py`,
`tests/test_skill_md_contract.py`, `tests/test_roles_contract.py`,
`tests/test_run_contract.py`.

**Change:**

- `vocal_craft.md` replaces "The instrument is a respondent, not a bed" with:
  - the second voice carries at least one phrase of three or more distinct
    pitches in every non-final section where it has a written line (an answer, a
    counter-melody or an interlude line);
  - no continuous accompaniment under every syllable; a pad is a named choice;
  - a held note over one bar is a pedal, marked in the plan;
  - "subtract notes that only decorate" now applies to the phrase, not to every
    note.
- `SKILL.md` §2 adds `line_plan.py` after the scan (start, breath, ending;
  information, never a gate). §5 adds `corpus_use.py list/show/import` when a
  phrase-bank shape is used; `provenance.json` lists it. `prosody_weight.py` is
  part of `line_plan.py`, not a separate step.
- §6 adds `validate_and_inspect.py --craft-out craft.json` and `--plan
  plan.json`, and `novelty_check.py` as a receipt (never a gate). Each pass is
  saved under `16_work/`.
- §7 replaces "Package once, after the last clean check" with a numbered loop:

  ```text
  compile -> craft report + plan check -> revise the named unit -> recompile
  (up to 3 passes) -> package
  ```

  Do not package after a FAIL unless the interpreter waives it in the brief.
  The final message and `RUN.md` include the craft summary, each fail or
  waiver, and every style term with its status and its price.
- `agents/song.md`: the song agent re-runs the inspector after the composer
  returns with `--craft-out 10_craft.json --plan 04_plan.json --strict`, and
  fails the delivery if the craft report has an unwaived fail. The gate is
  outside the composer. `song_state.py verify` checks `out.zip`, `04_plan.json`,
  `10_craft.json` and the craft summary.
- `agents/interpreter.md`: the style ledger and the scan permission from W2/W4.
- The tests assert the helper names (`line_plan`, `corpus_use`,
  `novelty_check`) are in numbered phases and `prosody_weight` is called from
  `line_plan`, the second-voice paragraph contains the three-pitch rule and not
  "respondent, not a bed", and the revision loop and final-message section
  exist.

**Done when:** no helper is "optional" in prose, the second-voice rule matches
the counterpoint test, the composer has a numbered revision loop, and the song
agent re-checks craft before delivery.

---

### W9 — docs, fixture, tests, release

**Files:** `VERSION`, `SKILL.md` frontmatter, `CHANGELOG.md`, `README.md`,
`docs/CONTEXT.md`, `docs/ROLES.md`, `docs/DECISIONS.md`, `PROGRESS.md`,
`docs/archive/review_0.3.4/` (new), `dist/*`,
`tests/fixtures/review_0_3_4/*` (from W3), `tests/test_report_fixture.py` (new).

**Change:**

- The reviewed fixture exists from W3. Add the full report and evidence to
  `docs/archive/review_0.3.4/`; the fixture stays input, not generated output.
- `tests/test_report_fixture.py` runs the craft report and the plan check on
  the fixture and asserts the §3 baseline: 1.08 notes/syllable, 0.65 distinct
  bars, +1.4 st verse lift, 0 full-bar verse rests, 2-note answers, tessitura
  PASS, and the five tests at `2 pass / 4 fail`. The declared `chorus_lift`
  target also passes, so the full row summary is `3 pass / 4 fail / 0 waived`.
- Update the golden cards (`test_must_pass_set`, `test_check`,
  `test_defaults_golden`) for `NOTATION OK`, the `CRAFT` line and the
  `not checked` line on a bare ABC.
- Add the package slot test: `04_plan.json` and `10_craft.json` appear in
  `out.zip` and in `15_trace.jsonl` without renumbering an existing slot.
- Update `test_skill_md_contract.py`: remove the blanket "no taste thresholds"
  ban and assert the new rule instead: `SKILL.md` names the five tests and the
  style-target flow, and holds no numeric threshold (numbers live in
  `references/style_targets.md` and `assets/craft_thresholds.json`).
- `VERSION` 0.3.5; SKILL frontmatter; CHANGELOG entry in the 0.3.x voice (what
  changed for the composer, not a file list); README's three artifacts;
  CONTEXT, ROLES, DECISIONS.
- Build `dist/abc-score-writer-0.3.5.zip`, `.skill` and `-claude.skill`;
  extract both skills and run the suite from each; run
  `build_claude_skill.py --check`.
- The owner runs one real session on the same lyric and style. That run is the
  release test. Tag `v0.3.5` only after it passes; archive this plan to
  `docs/archive/PLAN_0.3.5.md` and leave the pointer in `PROGRESS.md`.

**Done when:** the fixture reproduces the report's numbers, the suite is green
(or the same `abc2midi` red set, named), both artifacts are built and checked,
the owner's run passes, and the tag is the owner's call.

---

## 5. Housekeeping

This release is large. The VM can drop. A step is done only when it is pushed.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** `git switch -c release/0.3.5` from
`release/0.3.4` at `1caba9b`; tag the base `pre-0.3.5`; push the branch and tag.
The plan commit (`plan: 0.3.5`) is the first commit on the branch, and it holds
this plan, the 0.3.5 `PROGRESS.md` page and the 0.3.4 archive copy. If any other
tracked file is dirty, stop and inspect it: do not fold it into the plan commit
and do not discard it.

**2. One commit per workstream item.** Message:
`W2: style terms and targets [suite: no new red]`. W1 and W6 split into
W1a/W1b and W6a/W6b because each spans two ideas. Never one big commit at the
end.

**3. Push after every commit.** `git push -u origin release/0.3.5`. A step that
is not pushed is not done.

**4. No new red at a checkpoint.** Intermediate commits may be red only when the
message names the expected failures and why. The last commit of each workstream
adds no failure beyond the named `abc2midi` set, run twice.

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
`git bundle create /tmp/opencode/abc-score-writer-<item>.bundle --all` and say
where it is.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The exceptions that belong are
the release binaries in `dist/`, the templates in `docs/templates/`, and the
reviewed fixture named in W3.

**Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0: branch, `pre-0.3.5`, suite, `abcmidi` if possible | `pre-0.3.5` |
| C1 build truth | W1a, W1b | — |
| C2 words | W2 | `v0.3.5-rc1` |
| C3 craft | W3 | — |
| C4 room and form | W4, W5 | `v0.3.5-rc2` |
| C5 plan | W6a, W6b | — |
| C6 read-back and eyes | W7 | `v0.3.5-rc3` |
| C7 loop | W8 | — |
| C8 release | W9 build; owner run | `v0.3.5` after the run |

**10. No signature between steps.** §2 needs no owner signature; it is the
interpreter's rule set. Run W0 to W9 without asking between workstreams or
commits. Stop only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §2;
3. a push you cannot fix;
4. the release tag.

A question answerable from the plan or the code is answered there, written into
`PROGRESS.md`, and the work continues.

**11. Read the docs before each push.** Read the changed pages top to bottom for
three things: **rot** (old text left beside the new text), **contradiction**
(two sentences that cannot both be true) and **confusion** (a sentence the owner
would have to ask about). Replace the old text; never add a second version. If a
fix changes a decision, say so in the reply and add a row to `docs/DECISIONS.md`.

**12. Stop rule for a session.** If the context is nearly used, finish the
current commit, run the suite, push, and write the next item into
`PROGRESS.md`. Never stop with a half-edited file and no commit.

---

## 6. Execution order

| Step | Work | Depends on | Done when |
|---|---|---|---|
| 0 | W0 baseline | — | branch, tag, suite recorded |
| 1 | W1a installer truth | W0 | `scaffold_fill.py` in the bundle |
| 2 | W1b claude overlay | W1a | content test passes |
| 3 | W2 style terms and targets | W1 | a silent drop fails |
| 4 | W3 craft report | W2 | the reviewed pack shows its faults |
| 5 | W4 room table | W0 | a fitting tempo is printed |
| 6 | W5 form-plan identity and ceiling | W4 | two choruses, no overrun |
| 7 | W6a plan template | W3, W5 | every section and line present |
| 8 | W6b plan check | W6a | a false promise fails |
| 9 | W7 read-back and eyes | W3, W6 | a false claim fails |
| 10 | W8 loop and guidance | W3, W6, W7 | the loop is numbered |
| 11 | W9 docs, fixture, release | all | suite twice, owner run |

W1 comes first because W2's tests run inside the built artifact. W2 then gives
W3 its declared targets. W4 can run beside W1–W3 because it touches only the
budget and the interpreter. W5 needs W4's ceiling read. W6 needs W3's craft
numbers and W5's stable form. W7 needs W3 and W6. W8 needs W3, W6 and W7. W9
needs all of them.

---

## 7. Out of scope

- **A general beauty score.** No critic agent, no candidate selection, no
  "quality" number. The five tests and the owner's words are the closed list.
- **A second MIDI or audio renderer.** `abc2midi` stays the notation truth.
  0.3.5 adds the contour and repeat views; a stdlib renderer is 0.4.0 at the
  earliest.
- **A melisma multiplier on the ceiling.** The words set the maximum. The room
  table shows the space; it does not invent time.
- **A bar-level fill or ABC layout change.** The fill gains only
  `meta.waivers` for the targets copy. The package additions are `04_plan.json`
  and `10_craft.json`, which share the existing 04 and 10 slots; no file is
  renumbered.
- **Re-tuning `est_bars` from corpus data.** It is a budget, not a target. The
  room table uses the scan as written.
- **Auto-fixing a failed test.** The model revises the named bar, line or
  section. A tool that rewrites the melody is a new composer.
- **Threshold tuning across genres.** The reviewed song sets the first
  defaults. The owner's next two or three songs tune them; a qasida or a
  syllabic pop lyric may waive a test.
- **An LLM end-to-end test in CI.** The owner runs one real session; that is
  the release test.
- **Tagging `v0.3.4`.** That is the owner's call and this plan does not make it.

---

## 8. Definition of done

- [ ] Both shipped artifacts are built from the repo; the content test passes;
      `scaffold_fill.py` is present; no artifact guesses `/mnt/skills/user`.
- [ ] A live brief has a spine and lists every style term as kept, adapted,
      scheduled or dropped with a reason; a silent "melismatic" fails
      `check-brief`.
- [ ] The reviewed pack fails the craft report on the faults the owner heard;
      a corrected fixture passes; a brief waiver passes with the reason shown.
- [ ] The default card prints `NOTATION OK` and
      `CRAFT n pass / n fail / n waived`; a bare `OK` headline is gone. A bare
      ABC with no report prints `CRAFT not checked (no report)` and the 16
      owner-rated good scores still pass `--strict`.
- [ ] The room table shows a fitting tempo inside the owner's 90–115 range for
      the reviewed lyric; the ceiling is unchanged.
- [ ] `form-plan` keeps `chorus` and `chorus_2` separate; the corrected 120-bar
      need still breaks 265 s at 104 BPM and applies at 112; `shape.json`
      changes only on `--apply`.
- [ ] `plan.json` exists before the fill; a plan that promises a lift the score
      does not deliver fails with the measured delta.
- [ ] The read-back numbers are generated; a hand-edited claim fails
      `paper.py check --craft craft.json`.
- [ ] `04_plan.json` and `10_craft.json` are in the package and the trace.
- [ ] The second voice has a line; the helper tools are in numbered phases; the
      revision loop and the final-message craft section are documented.
- [ ] The reviewed pack is a fixture and `tests/test_report_fixture.py`
      reproduces the §3 baseline.
- [ ] The suite adds no new failure beyond the named `abc2midi` set; it is run
      twice; both extracted bundles are clean of new failures.
- [ ] `VERSION` 0.3.5, CHANGELOG, README, CONTEXT, ROLES and DECISIONS are
      updated; the plan is archived after the release.
- [ ] The owner's real run passes; `v0.3.5` is tagged on the owner's word.
- [ ] Every step is pushed; `PROGRESS.md` names the last step and the next.
- [ ] The changed docs pass the rot / contradiction / confusion read.

---

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release. `accepted` marks a decision the
owner stated or this plan treats as settled; `proposed` marks a design choice
this plan makes.

| Date | Decision | Why | Status |
|---|---|---|---|
| 2026-12-12 | **The style words become `spine` + `style_terms` + `targets` + `waivers`**; every term is kept, adapted, scheduled or dropped, and each row carries its price | The 0.3.4 brief kept "melismatic" and delivered 1.08 notes per syllable; no number, no check | proposed |
| 2026-12-12 | **The interpreter reconciles style with fixed words** using the method in `the_interpreter_role.md`: spine first, name the false contradiction, schedule the resource conflict, price the real one | Eight strong style words went unscheduled and the composer averaged them into mush | proposed |
| 2026-12-12 | **A real contradiction is priced by the interpreter, not put to the owner, and the run has no owner approval gate** | The owner runs the pipeline and does not want to be the person who chooses between style and words | accepted |
| 2026-12-12 | **The five ear tests are hard by default, each waivable**; this is the review stage deferred by 0.3.2 | The owner heard phrasing and counterpoint fail while every notation gate passed | proposed |
| 2026-12-12 | **A bare ABC with no report prints `CRAFT not checked` and does not gate** | The 16 owner-rated good scores have no section map; guessing one would invent a result | proposed |
| 2026-12-12 | **No general taste score**; only declared targets and the five tests can block | The glossary says terms describe and the brief grades; a universal beauty number has no evidence | accepted |
| 2026-12-12 | **The tempo is chosen from the room table before the brief**; the composer cannot change it; the ceiling is not inflated for melisma | 104 BPM was fixed before the scan; 120 bars need 277 s against 265 s; 109 BPM fits | proposed |
| 2026-12-12 | **A form plan may not grow a score past the ceiling**; compression is a recorded density waiver; `form-plan` is a dry run and writes only with `--apply` | The bug produced 138 bars = 318 s; the corrected need is 120 bars = 277 s, still over 265 at 104 BPM | proposed |
| 2026-12-12 | **`plan.json` precedes the fill**; the score is compared to its committed numbers | 62 bar patterns in 96 bars is what left-to-right writing produces | proposed |
| 2026-12-12 | **The read-back is computed**; the model writes only the explanation of a fail | The 0.3.4 read-back claimed verse 2 was higher; it was +1.4 st | proposed |
| 2026-12-12 | **All shipped artifacts come from one source**; the claude upload is a checked overlay | The reviewed run used an artifact with a different `paper.py` and no `scaffold_fill.py` | proposed |
| 2026-12-12 | **The mandatory-reading limit rises by 2,000 B, once, to cover 0.3.4's length card and ceiling block** | The 0.3.4 additions were real and the limit was never raised, so a real suite failure hid behind the missing `abc2midi` | accepted |
| 2026-12-12 | **The second voice carries a 3+ pitch phrase in every non-final section where it has a line** | "Respondent, not a bed" produced 2-note answers and failed the counterpoint test | proposed |
| 2026-12-12 | **Audio is not duplicated in 0.3.5**; `abc2midi` where allowed, text views as the fallback | A second renderer is a second truth; the validator is `abc2midi` | proposed |
| 2026-12-12 | **The 0.3.4 review pack is a fixture** | The report's numbers must be reproducible by a test, not a throwaway script | proposed |
| 2026-12-12 | **The mandatory-reading limit rises a further 2,700 B to 10,700 B for 0.3.5** | The style ledger, room table, form-plan dry run, plan.json, helpers and revision loop added 4,700 B of mandatory text against 1,196 B of headroom; the words are rules, not recipes | accepted |
