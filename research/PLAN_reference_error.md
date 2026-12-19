# Research plan — retract the wrong-reference study and redo it on the same song

**Date:** 2026-12-18
**Status:** W0–W5 done (2026-12-18). The two matched packages were supplied on 2026-12-18 (`DeepSeek low` and `Nvidia Ultra`; owner corrected Super -> Ultra); matching reports, `FINDINGS.md` and the closed-session addendum are published, suite `642 passed, 7 skipped, 33 subtests passed in 155.52 s`. Amended 2026-12-19: the three retracted files were archived at the owner's request under `research/archive/retracted_compare_v0.3.13/`. Next is the owner's choice of discussion item.
**Branch:** `research`
**Baseline tag:** `v0.3.13-rc3` (`8f3077c`); branch head at drafting `e305bb2`
**Release tag:** none. This is a research record; it changes no skill, gate or
release.
**Source:** owner discovery on 2026-12-18 that the reference
`kurd_982e3dca.abc` is for another song; verified against
`/content/arabmaqamrock/datasets/five_stars/{manifest,lyrics}.jsonl`
line 107.
**One sentence:** mark the Baghdad-vs-Kurd comparison as retracted, keep what is
still true about the two Baghdad packages, and redo the v0.3.13 comparison on
the 28-line Antara words and style that the reference actually belongs to.

---

## 0. In plain words

The reference `y` (`kurd_982e3dca.abc`) is a SheetSage2 transcription of track
`982e3dca-3146-43b6-9c73-e2a810c128a6`: the Antara poem
`اقتحام الحرب وشكوى وبكاء الجواد الأدهم`, 28 sung lines, 5 sections, maqam
Kurd, about 294.4 seconds.

The two packages `ds_out.zip` and `nsuper_out.zip` were written for a different
poem (`Baghdad`, 24 lines), a different maqam (`nahawand`) and a different
style prompt (classical Arabic / Khaliji / electric oud; also different from
the reference's symphonic-rock style).

So the comparison reports and the ceiling summary compare two different songs.
They cannot say what a Baghdad score should be, nor what quality ceiling the
skill has on this reference.

This plan does three things, and nothing else:

1. Marks the bad comparison clearly and keeps its files as history.
2. States exactly which files and claims are affected, and which are not (the
   0.3.12 Antara reference and `assets/benchmark_profile.json` are not part of
   this error).
3. Redoes the experiment with the words and style of the reference's own song,
   using the existing `tests/fixtures/antara_lyrics.txt` (28/28 lyric lines
   match the dataset) and the dataset style prompt, then runs the judge filter
   on the new packages.

No release code, gate, threshold or shared history is changed.

---

## 1. What was wrong

| Item | Facts used | Source |
|---|---|---|
| Reference `y` | Track `982e3dca-3146-43b6-9c73-e2a810c128a6`, poem `اقتحام الحرب وشكوى وبكاء الجواد الأدهم`, 28 lines, 5 sections, maqam Kurd, audio 294.408 s | `arabmaqamrock/datasets/five_stars/manifest.jsonl` line 107; `lyrics.jsonl` line 107; `research/compare_v0.3.13/samples/y/kurd_982e3dca.abc` |
| Fixture match | `tests/fixtures/antara_lyrics.txt` has all 28 lyric lines in the same order (verified; 28/28) | repo fixture and dataset line 107 |
| Candidates `y'` | Poem `Baghdad` (24 lines), `maqam: nahawand`, style terms include Khaliji/electric oud, not the reference song | `ds_out.zip` and `nsuper_out.zip`: `00_lyrics.txt`, `02_brief.json` |
| Fault | The diff reports and `CEILING_v0.3.13.md` treat `y` as a reference for the Baghdad poem/style, so every `y` vs `y'` gap mixes song, words, maqam, style and line count | the reports themselves |

The reference file itself is still a valid SheetSage2 transcription of the
Antara track. The candidate packages themselves are still valid Baghdad
objects. The error is only in the pairing and the conclusions drawn from it.

---

## 2. Damage boundary

### Affected research records (retract or correct)

| File | Damage | Disposition |
|---|---|---|
| `research/archive/retracted_compare_v0.3.13/diff_deepseek.md` | Compares Baghdad DeepSeek package with Antara reference; all "what y does / why the gap exists" claims are invalid | Archived 2026-12-19; RETRACTED banner points to `RETRACTION.md`; kept as history |
| `research/archive/retracted_compare_v0.3.13/diff_nvidia.md` | Same for Nvidia package | Same |
| `research/archive/retracted_compare_v0.3.13/CEILING_v0.3.13.md` | Restates the bad comparison as the v0.3.13 quality ceiling; its causes depend on `y` traits | Archived 2026-12-19; RETRACTED banner; do not cite as evidence |
| `research/compare_v0.3.13/samples/y/kurd_982e3dca.abc` | Valid file, mislabelled as the Baghdad reference | Keep; label as Antara/Kurd reference and reuse in the redo |
| `research/compare_v0.3.13/samples/y-telda/*.zip` | Valid Baghdad packages, wrong comparator used | Keep as standalone Baghdad samples |
| `research/sessions/2026-12-18.md` | Records the comparison, conclusions and next-session reading list as if valid | Add a dated correction section; do not rewrite the old log entry |
| `research/CONTEXT.md` | Lists `CEILING_v0.3.13.md` as a durable qualitative summary and next reading | Correct provenance, table and next-session note |
| `research/OPEN_QUESTIONS.md` | "Next session" tells the reader to read the retracted ceiling first | Redirect to this plan and the retraction |
| `research/PREP_0.3.14.md` | Uses the bad comparison as evidence for the quality areas and workstreams | Add a source warning; mark every conclusion that rests on the bad comparison as unconfirmed pending redo |
| `research/WORKFLOW_0.3.13.md` | Names `CEILING_v0.3.13.md` as the quality-effects reference for the walkthrough | Suspend that column until the redo; step trace remains valid |

### Not damaged by this error

- **Release v0.3.12/0.3.13 and `assets/benchmark_profile.json`:** the reference
  `kurd_982e3dca.abc` was originally the reference for the 0.3.12 Antara fixture
  (`tests/fixtures/antara_lyrics.txt`, same 28 lines, brief maqam `kurd`), as
  recorded in `docs/PLAN_0.3.12.md`, `docs/archive/E2E_0.3.12.md` and
  `tests/test_arrangement.py`. That pairing is not this mix-up and stays
  untouched. Any separate question about turning that reference into a generic
  benchmark band remains the existing charter question, not this retraction.
- `research/REPORT.md` and `research/case_study/MEASUREMENTS.md`: they study
  the v0.3.7 Baghdad run and its own reference bands; no claim here changes
  them.
- Candidate packages: their own measured facts remain true as facts about
  those two Baghdad packages, but they need a standalone judge read, not a
  comparison with `y`.
- The judge compare-mode method itself: still a valid method; it only lacks an
  identity check, which this plan adds as a guard.

---

## 3. The redo experiment

**Question:** when v0.3.13 is given the words and style of the song the
reference came from (Antara, 28 lines, Kurd, symphonic/orchestral rock style),
what does it write, and how does that compare to `y`?

**Inputs to pin:**

- Words: owner file `/content/kurd_982e3dca.txt` (byte-exact copy at
  `research/redo_982e3dca/input.txt`): style line, then `[Lyrics]` and the 28
  lines of `tests/fixtures/antara_lyrics.txt` (all 28 match dataset line 107).
  Preserve diacritics, ellipses and section tags; do not edit.
- Style: the owner chose the one-line Antara brief with `Maqam Kurd (Phrygian
  Mode)` as line 1 of `/content/kurd_982e3dca.txt`; the dataset descriptive
  block prepared earlier is superseded and kept in `source.json` for audit.
  The negative `exclude_styles` list is stored in `source.json` and not passed
  as style words.
- Prompt: owner ran `@kurd_982e3dca.txt` with `BPM 90-110 – max. track
  duration 5 minutes` and `Write the abc score.`.
- Owner prompt kept constant with the 0.3.13 baseline:
  `BPM 90-110 - max. track duration 5 minutes` / `Write the abc score.`
- The reference stays at its existing path
  `research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`; do not move or copy
  it.
- Same two models as the 0.3.13 case: DeepSeek Flash 4.1 low thinking and
  Nvidia Ultra (owner correction: the old study label said Super; the redone
  Nvidia run is Ultra). The owner reruns both sessions; record exact model IDs
  and trace files with the returned packages (if a run is unavailable, record
  that instead of substituting silently).

**Method:**

1. Save the dataset row extract and hashes in `research/redo_982e3dca/source.json`.
2. Build `research/redo_982e3dca/input.txt` in the v0.3.13 paste format:
   style block, `---`, lyric section tags and the 28 lines.
3. The owner runs the v0.3.13 default loop once per model for this input;
   the returned packages are stored under
   `research/redo_982e3dca/samples/<model>/out.zip` (small evidence exception,
   same as the old samples; record sha256). The research agent does not call
   the models.
4. Verify each package carries the unchanged words, a brief, and a valid
   strict report.
5. Judge each package against `y` with `abc-score-judge` compare mode. Keep
   the same limits: `y` is a direction, not a note template; `y` has no lyrics,
   so word-fit cannot be compared; its section labels are transcription guesses;
   its natural-minor spelling despite dataset maqam Kurd is a transcription
   observation, not a target to copy.
6. Write new reports and a replacement findings note. Do not overwrite the
   retracted files.

---

## 4. Workstreams

Each item is one commit and one push.

### W0 — freeze the facts and baseline

**Files:** `research/redo_982e3dca/source.json` (new), `research/PROGRESS.md`
(new).

- Record dataset paths, 1-based line 107, hashes, track ID, maqam, 28 lines,
  5 sections, duration, audio sha256, and the matching check against
  `tests/fixtures/antara_lyrics.txt`.
- Record the exact baseline tags/commits and note that no release file changes.
- Run `python3 -m pytest -q` and write the result in `research/PROGRESS.md`.

**Done when:** source identity is reproducible from the committed extract and
the baseline suite result is recorded.

### W1 — retract the study and add the identity guard

**Files:** `research/compare_v0.3.13/RETRACTION.md` (new); banners in
`diff_deepseek.md`, `diff_nvidia.md`, `CEILING_v0.3.13.md`; `sessions/2026-12-18.md`,
`research/CONTEXT.md`, `research/OPEN_QUESTIONS.md`, `research/PREP_0.3.14.md`,
`research/WORKFLOW_0.3.13.md`; `.opencode/skills/abc-score-judge/SKILL.md` and
`references/compare.md`.

- Add the retraction note and pointers; keep old text below the banner.
- Update the research pointers so no live page cites the retracted ceiling as
  evidence.
- Add one guard to the judge compare mode: before comparing, verify the
  reference belongs to the candidate's words/style (track ID, lyrics match or
  source metadata); if the reference has no lyrics and identity is unverified,
  say so and do not claim same-song causes.

**Done when:** every affected file names the error and points to the redo; the
judge guard is present; grep shows no current pointer presenting the old study
as valid.

### W2 — rebuild the matching paste input

**Files:** `research/redo_982e3dca/input.txt` (new),
`research/redo_982e3dca/README.md` (new), `source.json`.

- Write the exact paste, the prompt, model settings and the transform choices.
- Verify the 28 lyric lines byte-match the fixture/dataset and the style line
  is the owner's one-line Antara/Kurd brief.
- The owner chose the one-line Kurd brief in `/content/kurd_982e3dca.txt`
  instead of the dataset descriptive block; that change is recorded in
  `source.json`.

**Done when:** a fresh reader can reconstruct `input.txt` from `source.json`
and the prompt without guessing.

### W3 — owner runs the two matching candidate packages

**Files:** `research/redo_982e3dca/samples/` (new zips and hashes).

- The owner runs the two models on `input.txt` with the same 90–110 BPM / 300 s
  prompt; the research agent prepares the input and records what returns.
- Store packages and trace/provenance hashes; record any unavailable model or
  run failure plainly; never edit the skill or the input to force a result.
- Verify words are unchanged and packages are strict-valid before judging.

**Done when:** two matching packages exist (or the gap is recorded) and each
has a verified lyrics hash.

### W4 — judge the matching packages and publish findings

**Files:** `research/redo_982e3dca/diff_deepseek.md`, `diff_nvidia.md`,
`FINDINGS.md`; updates to `research/CONTEXT.md`, `OPEN_QUESTIONS.md`,
`PREP_0.3.14.md`, `WORKFLOW_0.3.13.md`.

- Run compare mode on each matching package against `y` with guarded identity.
- Separate score facts, likely ear, needs ear, transcription artifacts; no
  overall score, no gates, no composer note.
- Replace the retracted ceiling in pointers with `FINDINGS.md`; keep the old
  files marked retracted.

**Done when:** new reports cite bars/lines from the matching packages and list
causes with confidence, and no research pointer relies on the old comparison.

### W5 — close the session and hand off

**Files:** `research/sessions/2026-12-18.md` (dated addendum), `research/PROGRESS.md`,
`research/CONTEXT.md` session line.

- Record what changed, what remains unknown, and the next owner decision.
- Run the suite (`python3 -m pytest -q`); record the result even if unchanged.
- Keep the walkthrough and the 0.3.14 discussion paused until the new findings
  exist, unless the owner chooses otherwise.

**Done when:** branch is pushed, `research/PROGRESS.md` names the next item,
and the owner has a short Arabic summary of the result.

---

## 5. Open decisions for the owner

1. **Style input for the redo (settled):** the owner chose the one-line brief in
   `/content/kurd_982e3dca.txt` (Maqam Kurd, Phrygian Mode, heroic/tragic/
   defiant mood); both runs used that file. The dataset descriptive block is
   kept in `source.json` for audit only.
2. **Judge identity guard:** add it to the research-only
   `.opencode/skills/abc-score-judge` now — recommended; it is not in the
   release skill.
3. **Old files (settled 2026-12-18; amended 2026-12-19):** keep them as
   history with RETRACTED banners, do not delete, do not rewrite history. At
   the owner's request on 2026-12-19 the three retracted files were moved to
   `research/archive/retracted_compare_v0.3.13/`; the valid reference `y` and
   Baghdad samples stay in `research/compare_v0.3.13/samples/`.

---

## 6. Housekeeping: checkpoints, pushes, resume

**0. Push access.** Check `git ls-remote origin` before starting. Never print a
token or put one in a file.

**1. Branch and baseline.** Work on `research`. Baseline tag is
`v0.3.13-rc3` (`8f3077c`); branch head at start is `e305bb2`. Do not create a
release branch or tag.

**2. One commit per workstream item.** Messages:
`research: W0 freeze 982e3dca identity and baseline [suite: ...]`; then W1–W5.
Never one big commit at the end.

**3. Push after every commit.** `git push origin research`. A step that is not
pushed is not done. No force-push, squash or rebase.

**4. Progress page.** Research progress lives in `research/PROGRESS.md` (last
finished item, next item, suite result, open question) in the same commit.
Root `PROGRESS.md` is the 0.3.13 release page from `main` and stays untouched.
If the owner wants root `PROGRESS.md` used instead, say so before W0.

**5. Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | plan commit + W0 | `research-982e3dca-w0` |
| C1 retraction | W1 | `research-982e3dca-w1` |
| C2 input | W2 | `research-982e3dca-w2` |
| C3 runs | W3 | `research-982e3dca-w3` |
| C4 findings | W4 | `research-982e3dca-w4` |
| C5 handoff | W5 | `research-982e3dca-w5` |
| Release tag | none | — |

**6. Green at every checkpoint.** Each workstream commit is pushed and the
suite result is recorded; any expected model-run failure is named in the commit
message, not hidden.

**7. Resume protocol.** `git fetch`; read `git log --oneline -20` and
`research/PROGRESS.md`; run the suite; continue at `Next`. Do not redo finished
items.

**8. If a push fails.** Say so, keep committing locally, and after every step
run `git bundle create ../abc-score-writer-982e3dca-<item>.bundle --all`.

**9. Do not commit generated output.** The only committed run artifacts are the
two small new package zips under `research/redo_982e3dca/samples/` (and hashes),
matching the existing evidence exception; no song folders, scratch files,
`__pycache__` or audio.

**10. Stop rules.** Run W0–W5 without asking between workstreams, except for:
a real decision the plan leaves open; a conflict with a decision here; a push
that cannot be fixed; or a model run the owner must perform in W3. A question
answerable from files is answered there and written to `research/PROGRESS.md`.

**11. Low context.** Finish the current commit, run the suite, push, write the
next item in `research/PROGRESS.md`.

---

## 7. Out of scope

- No change to `abc-score-writer` skill, scripts, gates, schemas, thresholds, or
  the release skill; only the research-only judge skill guard is touched.
- No change to `assets/benchmark_profile.json`, tests, `dist/`, templates or
  release docs; the 0.3.12 Antara reference is valid and stays.
- No rewrite of old research reports or git history; retraction is additive and
  explicit.
- No numeric taste target, no new band, no overall score, no ear claim without
  the owner; no audio render claims.
- No new musical engine work until the redo gives valid evidence; the 0.3.14
  plan remains paused material.

---

## 8. Definition of done

- [x] `research/compare_v0.3.13/RETRACTION.md` exists and old reports carry
      banners; every live research pointer is corrected.
- [x] Judge compare mode checks reference identity or states it unverified.
- [x] `research/redo_982e3dca/source.json`, `input.txt`, `README.md` pin the
      28-line Antara words and the owner's one-line Kurd style with hashes.
- [x] Two matching v0.3.13 packages (or recorded runs) exist and are strict
      valid with unchanged words.
- [x] New diff reports and `FINDINGS.md` compare them with `y` under the
      judge limits; old ceiling is not cited as valid evidence.
- [x] `research/PROGRESS.md` and session addendum close the loop; suite result
      recorded; all workstream commits pushed to `research`; no release tag.
