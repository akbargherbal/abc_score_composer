# Implementation Plan — 0.3.0

**Date:** 2026-12-11
**Status:** approved. Implementation starts in a later session and runs
continuously; the owner does not sign between steps (§6, item 10).
**Base:** `main` at `00aac08`, `VERSION` 0.2.23
**Source:** `docs/MIGRATION_NOTES.md` §8 (inventory and the seven questions),
`docs/DELIBERATION_paradigm_shift.md` §5, §6, §7 and the decision log §11.2
**Charter:** `docs/ai_tools_principles.md`

---

## 0. The release in plain words

0.2.x decides the form first and writes the music second. The form arrives as a
skeleton built from lyric headers, with a silent chord loop and a target form
printed in the composer's face. The composer fills it and the checks say yes.

0.3.0 changes the order and the paper. The composer writes a one-page shape
before a note, translates that shape into the form plan, writes three anchor
bars, fills the rest, subtracts once, then answers its own shape in a read-back
and leaves a decision record. The form plan becomes mandatory. The header-only
path and the chord loop are deleted. The statistical view moves to the owner.

The shape is still the first musical act. The word scan before it is a
read-only count, not a decision; it exists so the bar budget follows the words.

The notation engine keeps working as it does. The parser, the compiler, bar
sums, native ABC, `abc2midi`, the syllable scan and `form_plan/1` stay.

**New loop:** `brief → lyrics_working → scan → shape → form plan → anchors →
fill → subtract → inspect → read-back + record → deliver`.

**Not in this release:** the selection machine (E6), a critic role, a manager,
`plan_lint`, any new taste gate.

---

## 1. Decisions that bind this plan

These are already settled. The plan may not reopen them.

**From the deliberation (§11.2):**

- Three levels: valid (gates), decided (shape, anchors, record), beautiful (the ear).
- The shape is the composer's first act, one page, before a note; the owner does
  not sign it.
- The form plan is structural only: order, bars, voice split, metre changes,
  copy/tag. No density, intensity, register, sounding voices, `plan_lint`.
- Anchors are opening, peak and return; frozen during the fill.
- Subtraction is one pass after the fill, clears around the anchors.
- The read-back answers five questions, each with a bar or an admission.
- The record is a trace, not a quota: bar, what, serves, alternative, sorted by bar.
- The only record gate is citation resolution.
- Handoff format copies `suno_ss2.abc`: two voices, melody only, `%` markers,
  stop bar, no `]`.
- The project does not want chords.
- Liked-work statistics never reach the composer.

**From this session (owner's answers, 2026-12-11):**

- **The brief has a parameters block.** Key, maqam, metre and tempo sit in a
  small structured block at the top of the brief. The prose stays free of bars
  and BPM. Intake reads the block, not the raw prompt text.
- **The lyrics are fixed; the layout is free.** Agents may rename tags, add
  tags, and break a line into more lines. They may not reorder, move, copy,
  drop or change a word. The check is the owner's litmus test: strip bracketed
  tags, strip punctuation, strip line breaks, compare the remaining text. It
  must be identical.
- **Tashkeel is text, not decoration.** The vowel marks fix the vowels and the
  syllable count; `syllabify_word` reads them, and unvocalized text is only an
  `estimated` count. The composer copies the marks as given. The word check
  tolerates a re-typed mark so it cannot block delivery, but it names the change
  and the composer restores the source unless the brief records a reason.
- **Style belongs to the interpreter.** Dropping Khaliji, tarab or any other
  style trait is the interpreter's call, recorded in the brief with a reason.
  The composer may not quietly change style; an unrenderable line is a
  translation failure, flagged at its bar.
- **Structured source plus a rendered page.** Every paper artifact has a JSON
  source the tools read and a Markdown page the owner reads. One small tool
  owns the format. Agents never hand-format Markdown.
- **Counts before bars.** The syllable and stress scan runs before the shape,
  so the bar budget follows the words.
- **Roles are additive.** Interpreter and composer ship in 0.3.0. A critic and
  a manager can be added later without touching the composer.
- **Package slots are renumbered** in pipeline order (0.3.0 is a major release).

---

## 2. The base state

Measured today on this machine:

- Suite: **275 passed, 3 skipped, 22 subtests** — with `abc2midi` installed.
- Without `abc2midi`: 40 failed, 4 errors, every failure line mentions
  `abc2midi: NOT FOUND`. Step 0 installs the package and records the baseline.

Where the old loop lives today:

| Carrier | What it says |
|---|---|
| `SKILL.md` (1,163 words) | `intake -> fill -> compile -> inspect -> package`; header-default form |
| `tests/test_skill_md_contract.py` | pins the headings and a 1,180-word cap |
| `docs/templates/abc-debug-template-0.2.23.zip` → `.opencode/agents/composer.md` | the live composer role; follows the old loop |
| `scripts/package_out.py` | fixed 00–07 slots |
| `scripts/intake_lyrics.py` | header form, chord loop, seeds by default |
| `docs/` live set | nine 0.2.x pages plus a 0.2.23 pointer; `feedback.md` and `README.md` also move to `docs/archive/` in W0 |

The composer role is not in the repo's `.opencode/` (it is gitignored). It
ships inside the template zip. That is the file to rewrite, then rezip.

---

## 3. The per-song folder

One folder per song. Every role reads and writes only its folder. This is what
makes a future manager additive: N folders run in parallel with no shared state.

| File | Written by | Read by |
|---|---|---|
| `lyrics.txt` | owner | interpreter, `check_lyrics.py` |
| `lyrics_working.txt` | composer (layout only) | `check_lyrics.py`, intake |
| `brief.json` | interpreter | composer, `paper.py` |
| `brief.md` | `paper.py render` | owner |
| `shape.json` | composer | `paper.py`, form-plan generator |
| `shape.md` | `paper.py render` | owner |
| `form_plan.json` | composer (generated, then completed) | intake |
| `lyrics_scan.json` | intake `--scan` | composer |
| `intake.json` | intake | compiler, packager |
| `blueprint_skeleton.json` | intake | compiler |
| `fill.json` | composer | compiler |
| `song.abc` | compiler | inspector, owner |
| `song.report.json` | compiler | inspector, `paper.py check` |
| `song.validation.abc` | compiler | `abc2midi` |
| `record.json` | composer | `paper.py`, owner, future critic |
| `record.md` | `paper.py render` | owner |
| `read_back.json` | composer | `paper.py`, owner |
| `read_back.md` | `paper.py render` | owner |
| `provenance.json` | `corpus_use.py` | packager |

Nothing else is required. A run that leaves extra scratch files still packages;
the packager reads fixed names only.

---

## 4. The seven questions, answered

| # | Question | Answer |
|---|---|---|
| 1 | Where does the brief live, how numbered? | `brief.json` in the song folder. `paper.py add brief` appends lines B1, B2, … The spine is B1. The parameters block is a field, not a line. |
| 2 | Where do shape relations live, how numbered? | `shape.json`, `relations[]`, numbered R1, R2, … by the tool. The anchors are a separate field (`opening`, `peak`, `return`); the return carries its named change. |
| 3 | Where does the record live, what reads it? | `record.json`, slot 12 in the package. The owner reads `record.md`; `paper.py check` reads the citations; a future critic reads both. |
| 4 | What does the composer role say, in what order, what does it stop reading? | brief → shape → form plan → anchors → fill → subtract → read-back + record. It stops reading the raw prompt as its brief, the skeleton's form, seeds, p50s and target bands. |
| 5 | What leaves the composer's context? | Seeds, p50s, target form, the chord loop. All four are gone from the default card; the owner keeps them behind `--reviewer`. |
| 6 | Smallest citation check, where does it run? | `paper.py check`: every B# exists, every R# exists, every bar is inside `1..bars`, the five read-back rows exist, the anchors sit inside section spans, and the form plan's order and bars match the shape. It runs at packaging and standalone. |
| 7 | What must exist before E1 can fail honestly? | Numbered brief, numbered shape with anchors, mandatory form plan, a record home, the citation check, the rewritten composer role, and the two reference scores as the ear benchmark. All of it is in this plan. |

**One honest limit.** The check resolves syntax, not precedence. It cannot prove
the shape was written before the notes. Independence is parked (deliberation
§5.4). The read-back is answerability, not proof.

---

## 5. Workstreams

### W0 — Clean out the 0.2.x tree

Goal: one story in the live tree. After this commit, no file outside
`docs/archive/` describes the old loop, and no old progress log is read as
current.

**Archive, do not delete.** `git mv` each into `docs/archive/`:

```text
docs/charter_audit.md
docs/CORPUS_REUSE_NOTE.md
docs/DEBUG_SESSION_TEMPLATE.md
docs/P0_CHECKPOINT.md
docs/SESSION_CONTEXT.md
docs/skill_md_rot_audit.md
docs/suno_upload_playbook.md
docs/TEMPLATE_CLEANUP_R2.3.md
docs/TOOL_E2E_TEST_PLAN.md
feedback.md        -> docs/archive/feedback_0.2.x.md
README.md          -> docs/archive/README_0.2.x.md
```

`docs/PLAN_0.2.23.md` is a three-line pointer to the canonical copy already in
`docs/archive/`. `git rm` it; moving it would overwrite the real plan.

**Keep live:** `docs/ai_tools_principles.md`,
`docs/DELIBERATION_paradigm_shift.md`, `docs/MIGRATION_NOTES.md`,
`docs/PLAN_0.3.0.md`, `docs/templates/`, `docs/archive/`. The design record is
the one place allowed to describe the old order, because it explains why the
order was retired. It moves to the archive at release (W8).

**`PROGRESS.md`.** Copy the whole file to `docs/archive/PROGRESS_0.2.x.md`, then
write a new `PROGRESS.md` with only the 0.3.0 checklist and the top block. The
new file never mentions a 0.2.x release.

**`README.md`.** Write a short in-progress page, not a guide:

```markdown
# abc-score-writer 0.3.0 (in progress)

This branch implements 0.3.0. The 0.2.x README is archived at
`docs/archive/README_0.2.x.md`; it describes the old loop and is not a guide.

Loop: brief -> lyrics_working -> scan -> shape -> form plan -> anchors ->
fill -> subtract -> inspect -> read-back + record -> deliver.

Read `PROGRESS.md` and `docs/PLAN_0.3.0.md`. The full README is written from
scratch at release.
```

The real README is written in W8, from scratch, not by editing this page.

**Guard.** `tests/test_live_docs.py` scans `README.md`, `PROGRESS.md` and
`references/*.md` for four retired strings:
`intake -> fill -> compile`, `silent default progression`, `plan_lint`,
`freeze when green`. `SKILL.md` joins the scan in W6, once it is rewritten;
before that it still carries the old loop. `docs/`, `docs/archive/` and
`CHANGELOG.md` are exempt; they are allowed to discuss the old order.

**Done when:** `git ls-files docs/` lists only the four kept docs plus
`templates/` and `archive/`; the new `PROGRESS.md` has no 0.2.x section; the
README is the in-progress page; the guard test passes; the suite is green.

---

### W1 — `scripts/paper.py` (the paper tool)

Five subcommands. Stdlib only.

```text
paper.py init <song-dir>                 # empty brief/shape/record/read_back
paper.py add brief  "text" [--role spine|exclusion|example] [--checkable "..."]
paper.py add shape  --section ...        # one table row
paper.py add shape  --relation "text"    # R#
paper.py add record --bar 96 --what "..." --serves R4 --alternative "..."
paper.py add readback --question stop --text "..." --bar 48
paper.py render <song-dir>               # four .md pages
paper.py check <song-dir>                # citations; exit 1 on the first break
paper.py form-plan <song-dir>            # shape.json -> form_plan.json draft
```

**Schemas.**

```json
{"schema":"brief/1",
 "parameters":{"key":"Dm","maqam":"...","meter":"4/4","tempo":72},
 "lines":[{"id":"B1","role":"spine","text":"..."},
          {"id":"B2","role":"example","text":"...","checkable":"..."}],
 "style_decisions":[{"kept":"...","dropped":"...","why":"..."}]}
```

```json
{"schema":"shape/1","spine":"...",
 "sections":[{"id":"s1","name":"Warning","bars":8,"density":2,"intensity":2,
              "sounds":["voice","oud"],"job":"...","kind":"intro",
              "vocal_bars":8,"instrumental_before":0,"instrumental_after":0,
              "copy_from":null,"tag_from_bar":null,"meter_changes":[]}],
 "relations":[{"id":"R1","text":"..."}],
 "anchors":{"opening":{"bar":1},"peak":{"bar":57},
            "return":{"bar":121,"change":"tail"}},
 "cut":["..."]}
```

```json
{"schema":"record/1","entries":[
 {"bar":96,"what":"tail changed, head kept","serves":"R4",
  "alternative":"copy the chorus"}]}
```

```json
{"schema":"read_back/1","answers":[
 {"question":"stop","text":"voice stops at bar 48","bar":48},
 {"question":"height","text":"median rises 5 semitones","bar":49},
 {"question":"return","text":"chorus returns with a new tail","bar":97},
 {"question":"second_line","text":"ins answers the voice at bar 64","bar":64},
 {"question":"peak","text":"barest bar; only voice and oud","bar":57}]}
```

An answer with `"bar": null` is an **admission**: the shape asked for something
the score did not deliver. The text must still name what happened. `check`
accepts an admission and rejects an empty answer.

**`form-plan` is a generator, not a gate.** It reads the shape's section order,
bars, kinds, voice split, metre changes and `copy`/`tag` fields, and writes
`form_plan.json` in the existing `form_plan/1` schema. It never writes density
or intensity. The composer fixes anything the shape cannot express; `check`
then proves the plan still matches the shape.

**`check` rules.** All are syntax:

1. Every `serves` is `-`, a B# in `brief.json`, or an R# in `shape.json`.
2. Every bar is an integer in `1..bars` from `song.report.json`.
3. Every anchor bar falls inside one section span.
4. The form plan's section order and bar counts equal the shape's.
5. The read-back has exactly the five question keys.

Error style, one line: `[check] record entry 3: R4 is not in shape.json`.
`-` is a valid `serves`; it means nobody specified that bar, and the check
accepts it. An admission is a valid read-back answer; only an empty answer fails.

**Files:** `scripts/paper.py`, `references/paper.md`, `tests/test_paper.py`.

**Done when:** a test builds a 3-line brief, a 2-section shape, a plan, a record
and a read-back; `render` writes four pages; `check` passes; and each broken
case (missing B#, missing R#, bar 999, plan order mismatch, four read-back rows)
exits 1 with one line.

---

### W2 — `scripts/check_lyrics.py` (the words)

Input: `lyrics.txt`, `lyrics_working.txt`. Output: pass, or one line naming the
first break.

Normalization for the gate:

1. Remove bracketed tags `[...]`.
2. Remove punctuation (Arabic and Latin; keep letters and digits).
3. Drop diacritics (ḥarakāt) and tatweel for the comparison only.
4. Normalize Unicode to NFC. Canonical only: no letter is substituted, so
   أ, ا and ى stay distinct.
5. Join all lines, collapse whitespace, compare the two strings.

Why these: tags, punctuation and whitespace are layout, not words. The letters
are the words, so the gate never rewrites one. Normalization item 3 drops the
marks only for the comparison; the working text keeps them.

**Tashkeel is not layout.** The vowel marks are part of the lyric: they fix the
vowels, and `syllabify_word` uses them, so a mark changes the syllable count and
with it the bar budget. The letter comparison is a tolerance for a re-typed
mark, not a statement that the mark is optional. A tashkeel-only difference
therefore prints its own line, naming the word and showing both spellings:

```text
[tashkeel_changed] word 5: source «الرِّمَاحُ» working «الرماح» — restore the marks
```

It does not block delivery. The composer restores the source, or the brief
records why that line is read differently. The working file keeps the marks;
nothing upstream may strip them.

Allowed: tag rename, tag add, line split, whitespace and punctuation changes.
Rejected: reorder, move between sections, copy, drop, added word, changed word.

Error style: `[lyrics_changed] word 17 moved (verse_2 line 3)`.

**Files:** `scripts/check_lyrics.py`, `tests/test_lyrics_fidelity.py`.

**Done when:** the Antara bayt split into four lines passes; the two halves
swapped fails at the first moved word; one hemistich dropped fails; an added
`[Instrumental Bridge]` passes; one changed letter fails; a tashkeel-only change
passes the letter gate but prints `[tashkeel_changed]` naming the word; the
working file keeps the source marks.

---

### W3 — `scripts/intake_lyrics.py` (the re-cut)

This is the largest code change. Four jobs.

**3a. Scan mode.** `--scan lyrics_working.txt -o lyrics_scan.json`. Read-only:
line ids, syllables, bayt roles, estimated seconds, a suggested bar range per
line. No form, no skeleton, no chords, no seeds, no p50s, no target form.

**3b. Form plan mandatory.** `--form-plan` is required for the build step.
Without it: `[no_form_plan] intake needs a form plan; the lyric headers do not
decide the form`, exit 1. The header-derived path is deleted, not hidden behind
a flag.

**3c. Parameters from the brief.** `--brief brief.json` supplies key, maqam,
metre and tempo. Free-text header parsing stops. If the brief has no tempo, the
existing neutral placeholder and its `tempo_placeholder` mark stay: the
composer still chooses.

**3d. Deletions.**

- All `ch` writes: the three sites in `build_plan_sections`, the four in
  `build_skeleton`, the tonic write, `chord_loop`, `resolve_progression`, and
  the `--progression` / `--generic-progression` / `--harmonic-rhythm` flags.
  Delete the writes and the loop together; the bar indexing divides by the loop
  length, so there is no "empty loop" case to guard once the sites are gone.
  Keep a test that a skeleton with no `ch` key compiles, passes the native
  format check and raises no `bad_chord`.
- Seeds: `--seeds` and the `SEED` lines leave the default card; `--reviewer`
  prints them.
- p50s and the target form: default card only, under `--reviewer`.
- `--ins-under-vocal` and `--target-profile` as composer inputs: audit against
  the four tests; if they only feed targets, they move under `--reviewer` or go.

**Done when:** no skeleton contains a `ch` key; a chord-free skeleton compiles,
passes the native format check and raises no `bad_chord`; intake without a plan
fails with `[no_form_plan]`; the default card has no `SEED`, `p50` or target-form
line; `--reviewer` still shows all three; the scan writes no sections.

---

### W4 — the score stage in the tools

**Anchors.** No new compiler field. The shape owns them; the check verifies they
sit inside spans. The fill is told to leave them alone; the report and record
are the only evidence of what happened.

**Inspector split by reader.** `validate_and_inspect.py`:

- default and `--verbose`: technical only — bar count, errors, the card's
  evidence, the section table.
- `--reviewer`: adds bands, p50s, target comparison and `--sources`.
- `--strict` leaves `SKILL.md` and the composer role. The code stays for the
  owner's own declared targets; no composer command uses it.

**Read-back evidence.** Four of the five answers can cite a report number:
`sections[].bars_with_vocal`, `sections[].median` / `low` / `high`,
`variety.verbatim_repeats`, `ins_variety`, `call_response`,
`sections[].ins_notes`. The check resolves only the bar; the numbers are prose
the owner can verify. That is the settled scope (MIGRATION_NOTES §8, item 4).

**Done when:** the default card on the 16 liked fixtures prints no band, no p50
and no target; `--reviewer` prints them; `ok` and the hard gates are unchanged.

---

### W5 — `scripts/package_out.py` (the archive)

`package_out.py --song-dir song -o out.zip`. It reads fixed names, runs
`check_lyrics.py` and `paper.py check`, and refuses to zip on a broken citation
with a one-line reason.

Slots, pipeline order. A pair shares a prefix: `.json` for tools, `.md` for the
owner.

```text
00_lyrics.txt
01_lyrics_working.txt
02_brief.json            02_brief.md
03_shape.json            03_shape.md
04_form_plan.json
05_lyrics_scan.json
06_intake.json
07_blueprint_skeleton.json
08_fill.json
09_song.abc
10_song.report.json
11_song.validation.abc
12_record.json           12_record.md
13_read_back.json        13_read_back.md
14_provenance.json
```

**Done when:** a full run zips in this order; a missing brief fails by name; a
record that cites bar 999 fails at packaging and writes no zip.

---

### W6 — the roles and the skill text

**`SKILL.md`, rewritten, not patched.** Target 1,100 words under the existing
1,180 cap. Sections:

```text
1. Brief        (read it; the parameters block)
2. Shape        (before a note; the page and the anchors)
3. Form plan    (mandatory; generated from the shape)
4. Words        (lyrics_working; the word rule; tashkeel is text)
5. Write        (anchors -> fill -> subtract)
6. Inspect      (compile, hard gates, the technical card)
7. Read-back and record, then deliver
```

Moves out to keep the cap: the form-plan JSON example, the fill grammar and the
error table go to `references/blueprint_schema.md`; the hard-gate list becomes a
short pointer to `references/gates.md`; the corpus paragraph becomes a pointer
to `references/corpus.md`. No rule gains a second home.

**`docs/ROLES.md`** (new): the interpreter contract, the composer contract, the
folder contract, and the two future roles written as additive (critic reads,
manager fans out). No code, no permissions, just input/output per role.

**Template zip** `docs/templates/abc-debug-template-0.3.0.zip`:

- `.opencode/agents/composer.md` — rewritten. Order above; stops reading the
  raw prompt, seeds, p50s and target bands; writes in the song folder; runs the
  paper commands.
- `.opencode/agents/interpreter.md` — new. Prose only, no music tools, writes
  `brief.json` and renders `brief.md`. Carries the four failure modes and the
  two lint tests from `the_interpreter_role.md` in our words.
- The old zip stays for history; the new one is the live template.

**`tests/test_skill_md_contract.py`**: pin the new headings, keep the word cap,
keep the banned-taste list, add `references/paper.md` and `docs/ROLES.md` as
required pointers.

**Done when:** the word count is ≤1,180; the contract test passes; the composer
role contains no `intake -> fill` loop; the interpreter role mentions no script;
`SKILL.md` is added to `tests/test_live_docs.py` and passes.

---

### W7 — tests

**New:** `test_paper.py`, `test_lyrics_fidelity.py`, `test_form_plan_required.py`,
`test_package_v3.py`, `test_roles_contract.py` (the two agent files: order words
present, forbidden words absent), `test_live_docs.py` (created in W0, extended
to `SKILL.md` in W6).

**Changed:** `test_intake_kinds.py`, `test_defaults_golden.py`,
`test_integration.py`, `test_lyric_duration.py`, `test_recompose.py`,
`test_breath.py`, `test_pace.py`, `test_roundtrip.py`, `test_targets.py`,
`test_error_tags.py`, `test_line_plan.py`, `test_form_plan.py`,
`test_package_out.py`, `test_corpus_reuse.py`, `smoke_deployed.py`.

The churn is one cause: intake no longer builds a skeleton from headers. Add one
shared helper, `tests/support/plan_from_headers.py`, that writes an explicit
form plan matching the old header form. Tests keep their expectations; the code
path is still gone.

**Retired:** `test_separation.py` (bands as a gate). Keep the fixture scores;
they remain reviewer evidence. `test_chord_profile.py` retires with the chord
statistics. `test_intra_bar_chords.py` stays: the compiler still accepts an
optional `ch`, and the format must keep tolerating it. Add one test that a
chord-free score is clean.

**Unchanged:** the 16 liked fixtures stay the must-pass set; `test_must_pass_set`
keeps its job with the reviewer split.

---

### W8 — docs and release

**`README.md`, written from scratch.** The archive copy is history; do not edit
it or copy its structure. Sections: what the skill is, the new loop, the song
folder, the commands, the hard gates, the corpus and reuse, install, tests. No
0.2.x version history and no old feature list.

**`docs/CONTEXT.md`** (new) — the one page a fresh session reads after
`PROGRESS.md`: what 0.3.x is, the loop, the four paper artifacts, the folder,
the two live roles and the additive future ones, the gates, the vocabulary, the
non-goals, and where the design record lives. Short enough to read on a phone.
It replaces the archived `SESSION_CONTEXT.md`.

**References audit.** Read each live reference and rewrite the parts that carry
0.2.x doctrine; never append a second version:

| File | What changes |
|---|---|
| `references/blueprint_schema.md` | form plan mandatory; remove the silent default harmony section; `ch` documented as optional and unused |
| `references/metrics.md` | reader split: technical to the composer, statistical to the owner |
| `references/corpus.md` | corpus chosen after the shape; no seeds by default; no chord loops |
| `references/vocal_craft.md` | the new unit (bayt), anchors, subtraction; remove fixed line-end templates |
| `references/paper.md` | new: the four artifacts and the tool |
| `references/gates.md` | new: the hard-gate table, moved out of `SKILL.md` |

- **Final sweep.** `git ls-files docs/` shows no 0.2.x page outside
  `docs/archive/`; every archived pointer resolves; `tests/test_live_docs.py`
  scans the full live set and passes.
- `CHANGELOG.md` — 0.3.0 entry, in the same voice as 0.2.23.
- `docs/DELIBERATION_paradigm_shift.md` — add the decision rows listed in §13,
  then move it and `docs/MIGRATION_NOTES.md` to `docs/archive/`. The live tree
  is 0.3.x only.
- `PROGRESS.md` — mark the 0.3.0 checklist, record the suite, keep the top block
  accurate.
- `VERSION` → `0.3.0`; SKILL frontmatter follows (pinned by test).
- **Dist.** Build `dist/abc-score-writer-0.3.0.zip` and `.skill`, byte-identical.
  Extract both and run the suite once from the extracted tree.
- **Archive.** Move this plan to `docs/archive/PLAN_0.3.0.md` after release and
  leave the pointer in `PROGRESS.md` (the 0.2.23 pattern).
- Tag `v0.3.0`.

---

## 6. Housekeeping: checkpoints, pushes, resume

This release spans many sessions. The VM can drop, and a session can hit its
token limit mid-step. Work is safe only once it is pushed, so a push is part of
finishing a step, not an extra.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass,
and `git remote -v` must show the project. The token is already in the
environment. Never print it, never write it into a file, a commit message,
`PROGRESS.md`, a log, or a remote URL. If the check fails, use item 8.

**1. Branch and baseline first.** `git switch -c release/0.3.0`. Tag the commit
you branched from as `pre-0.3.0` and push the tag; that is the point to return
to. If the tree is dirty, commit it first as `baseline: 0.2.23, suite green`.

**2. One commit per workstream item.** W0, W1, … W8; split a large workstream
into lettered commits (W3a–W3d). Never one commit per session, never one big
commit at the end. Message:
`<item>: <what changed> [suite: green|red:<n> expected]`, for example
`W3b: --form-plan required [suite: red:16 expected, intake tests]`.

**3. Push after every commit.** `git push -u origin release/0.3.0`. A step that
is not pushed is not done.

**4. Green at every checkpoint; red only when named.** An intermediate commit may
be red if the message says what is expected to fail and why (the churn list in
W7). The last commit of each workstream is green, run twice: with and without
`-p no:cacheprovider`.

**5. `PROGRESS.md` in the same commit.** Three lines: last finished item, next
item, suite result and any open question. That file is what a fresh session reads
first. Keep its top block (`Branch`, `Plan`, `Last updated`, `Tests`, `Next`)
accurate.

**6. Resume protocol.** New session or new agent: `git fetch`, read
`git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`. Do
not redo finished items; do not restart from the baseline.

**7. Never rewrite pushed history.** No force-push, no squash of pushed commits,
no rebase of the shared branch. The log is the audit trail. A wrong commit is
fixed by a new commit.

**8. If a push fails** (expired token, no network, wrong remote): say so at once,
keep committing locally, and after every step run
`git bundle create ../abc-score-writer-<item>.bundle --all` and save the bundle
in the shared outputs folder. Do not run many steps without an off-machine copy.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch fills,
`__pycache__`, `local_workspace/`, audio. `.gitignore` stays as it is. The
binaries that do belong in the repo are `docs/templates/*.zip` and `dist/*.zip`.

**Checkpoints.** Tag a green point, never a red one.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch from `main`, tag the base | `pre-0.3.0` |
| C1 clean | W0 | `v0.3.0-rc1` |
| C2 paper | W1 | — |
| C3 words | W2 | — |
| C4 intake | W3a–W3d | `v0.3.0-rc2` |
| C5 inspector | W4 | — |
| C6 package | W5 | `v0.3.0-rc3` |
| C7 roles | W6 | — |
| C8 release | W7, W8 | `v0.3.0` |

**10. No signature between steps.** The plan is approved. Run step 0 to step 8
without asking for approval between workstreams, checkpoints or commits. Stop
only for four things:

1. a decision the plan leaves open that the charter and the code cannot settle;
2. a conflict with a decision locked in §1;
3. a push you cannot fix;
4. the release tag.

A question answerable from the plan, the code or the four tests is answered
there, written into `PROGRESS.md`, and the work continues. If a step's outcome
contradicts the plan's intent, keep the intent, record the deviation in the
commit message and `PROGRESS.md`, and continue. Do not reopen a locked decision
because a step got hard.

**Stop rule for a session.** If the context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

**What a fresh session reads:** `PROGRESS.md`, this plan, and
`docs/DELIBERATION_paradigm_shift.md` §11.2. After the release, the design record
is archived and `docs/CONTEXT.md` takes its place.

---

## 7. Execution order

One commit per workstream item, pushed; the steps below are checkpoints, not
single commits. Green at every checkpoint, run twice.

| Step | Work | Done when |
|---|---|---|
| 0 | Install `abc2midi`; run the suite; tag `pre-0.3.0` | 275 passed, 3 skipped |
| 1 | clean out: archive 0.2.x docs, new `PROGRESS.md`, in-progress README | W0 exit criteria |
| 2 | `paper.py` + schemas + `references/paper.md` | W1 exit criteria |
| 3 | `check_lyrics.py` | W2 exit criteria |
| 4 | intake re-cut (scan, plan mandatory, no chords, reader split) | W3 exit criteria |
| 5 | inspector reader split | W4 exit criteria |
| 6 | packaging | W5 exit criteria |
| 7 | SKILL, roles, template zip | W6 exit criteria |
| 8 | tests, docs, README from scratch, dist, tag | full suite green, zip rebuilt |

Steps 2 and 3 are independent and can run in either order. Step 4 needs step 2
(the brief and the plan generator). Step 6 needs 2–5. Step 7 needs the tool
names and the folder fixed.

**Stop points.** After step 3, and before step 7's role text: take one real lyric
and write the four artifacts by hand, then read them. If the shape is a caption or
the record lists only the obvious, the templates are wrong; fix them before W6.
After step 7, run one real song end to end with the new role and read the pages
again. Revising the text is cheaper than rewriting the role twice.

---

## 8. What leaves the skill

| Removed | Where it is now |
|---|---|
| header-only intake | deleted; `[no_form_plan]` |
| silent chord loop | deleted; `ch` stays optional in the compiler |
| `SEED` lines by default | `--reviewer` |
| p50s and target form in the composer card | `--reviewer` |
| `--strict` in the skill | owner's own targets only, unreferenced |
| five minimums as gates | never were gates; now the read-back's questions |
| `plan_lint`, density/intensity/register plan fields | never imported |
| "freeze when green" | the ear |
| decision count ("3–5") | withdrawn; the record takes what comes |

---

## 9. Out of scope

- **E6 selection** (N candidates, blind structural filter, the owner's ear).
  It is the one real machine and it comes after E1.
- **The critic role.** Additive later; reads score, report, shape, record.
- **The manager.** Additive later; one folder, one interpreter, one composer.
- **A separate fill context.** Parked; the harness does not force it.
- **Any new gate, band or threshold.** The charter test applies.

---

## 10. Reversible choices

Not paradigm decisions. Each made sense; each can change without reopening
anything above.

| Choice | Why | If it hurts |
|---|---|---|
| `paper.py` as the tool name | short, matches "paper on the wall" | rename the file and the pointer |
| JSON source + Markdown render | agents stop formatting; you read prose | render to a different layout |
| Four schemas `brief/1` … `read_back/1` | one shape per artifact, versioned | bump a schema, keep the renderer |
| `form-plan` generates from the shape | kills drift, saves tokens | author the plan by hand |
| Diacritics dropped for the letter comparison | a re-typed mark must not block delivery | compare with marks; a mark change fails |
| Tashkeel change is a warning, not a failure | the composer can restore it without a rerun | make it a hard gate |
| `-` allowed in `serves` | an open bar is an answer | require a citation |
| zip prefixes 00–14, json/md share a prefix | pipeline order in the archive | renumber; nothing reads it |
| anchors live on the shape page, not in the plan | relations are not coordinates | move them; the check follows |
| five read-back rows fixed | the questions are the point | allow free-form rows |

---

## 11. Risks and how this plan handles them

| Risk | Guard in this plan |
|---|---|
| **More paper than music** | four artifacts, one page each; every one replaces an old step |
| **The shape becomes a ritual** | the deletion test: delete it and the form plan is unchanged = caption; the step-2 paper test |
| **The plan becomes the stage** | the plan carries structure only; `form-plan` drops density and intensity; `check` never reads them |
| **The record becomes a quota** | no count; `-` is valid; the check resolves syntax only |
| **The word rule blocks honest work** | tags and line breaks are free; only the text sequence is fixed |
| **The composer starves without statistics** | technical numbers stay; the ear is the target, not the band |
| **Test churn hides a regression** | one helper, one cause, one commit; golden fixtures unchanged |
| **The skill cap forces silence** | detail moves to references; no rule loses its single home |

---

## 12. Definition of done

- [ ] `paper.py` builds and checks all four artifacts; broken citations fail.
- [ ] `check_lyrics.py` passes a split verse and fails a moved word.
- [ ] Intake requires a form plan; no skeleton carries `ch`; the default card
      carries no seeds, p50s or target form.
- [ ] The inspector's default card is technical; `--reviewer` adds statistics.
- [ ] `package_out.py --song-dir` zips the 19 files in order and runs both checks.
- [ ] The live tree is 0.3.x only: no 0.2.x page outside `docs/archive/`;
      `tests/test_live_docs.py` passes.
- [ ] `README.md` and `docs/CONTEXT.md` are written from scratch; `PROGRESS.md`
      is 0.3.x only and the old log is archived.
- [ ] `SKILL.md` is ≤1,180 words with the new loop and headings.
- [ ] `docs/ROLES.md` and both agent files exist; the template zip is rebuilt.
- [ ] Full suite green (`275` grows; `3` skipped stays).
- [ ] One real song run end to end, pages read, record and read-back present.
- [ ] `dist/abc-score-writer-0.3.0.zip` and `.skill`, byte-identical; the
      extracted tree passes the suite.
- [ ] Every step pushed; `PROGRESS.md` names the last step and the next; the
      checkpoint tags from §6 exist.
- [ ] `VERSION` 0.3.0, CHANGELOG entry, tag `v0.3.0`, plan archived.

---

## 13. Decision rows to add

Add to `docs/DELIBERATION_paradigm_shift.md` §11.2 at release (W8), before that
file is archived. `accepted` marks a decision the owner stated; `proposed` marks
a design choice this plan makes, which the owner can flip without reopening
anything.

| Date | Decision | Status |
|---|---|---|
| 2026-12-11 | **The brief carries a parameters block** (key, maqam, metre, tempo); the prose carries no bars or BPM; intake reads the block | accepted |
| 2026-12-11 | **The lyrics are fixed, the layout is free**: tags may be renamed or added and lines split; the word sequence may not change; `check_lyrics.py` enforces it | accepted |
| 2026-12-11 | **The style reading belongs to the interpreter**, recorded with a reason; the composer may not change it quietly | accepted |
| 2026-12-11 | **Tashkeel is text, not decoration**: the marks fix vowels and the syllable count; the composer copies them; the check tolerates a re-typed mark but names it | accepted |
| 2026-12-11 | **Paper artifacts have a JSON source and a rendered page**; `paper.py` owns formatting, rendering and citation resolution | proposed |
| 2026-12-11 | **The form plan is generated from the shape** and checked against it; it carries no density or intensity | proposed |
| 2026-12-11 | **Package slots are renumbered 00–14** in pipeline order; json and md share a prefix | accepted |
| 2026-12-11 | **Roles are additive**: interpreter and composer in 0.3.0; critic and manager later without touching the composer | accepted |
| 2026-12-11 | **The live tree tells one story**: 0.2.x pages move to `docs/archive/`; `README.md` is rewritten from scratch at release; `PROGRESS.md` is 0.3.x only; a guard test keeps retired phrases out | accepted |
| 2026-12-11 | **`docs/CONTEXT.md` replaces the design record** for fresh sessions once the record is archived | proposed |
