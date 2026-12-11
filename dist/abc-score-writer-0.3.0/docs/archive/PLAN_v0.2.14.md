# Plan: bring source to 0.2.14 (`out.zip` delivery)

**Status:** implemented on 2026-12-01. Kept as the record of the fix;
`PROGRESS.md` tracks completion.
**Problem:** `dist/abc-score-writer-0_2_14.skill` was edited and packaged
directly; the repository source is still the 0.2.13 tree.
**Reference artifact:** `dist/abc-score-writer-0_2_14.skill`
(sha256 `aa7c69f5ffd92efab8fd9d31d1ccc841eebfea303234432253187e67a39d5a33`).
**Baseline:** `VERSION` = `0.2.13`, `SKILL.md` frontmatter = `0.2.12`,
suite = 174 tests (3 skipped on a box without `abc2midi`; 2 skipped with it).

The whole fix is one feature: every run ends by writing an ordered `out.zip`
instead of handing over loose files. No compiler, inspector, threshold or
hard-gate behaviour changes.

---

## 1. Measured divergence

The 0.2.14 artifact was extracted and compared with the working tree. Four
existing files changed and two files are new. Nothing was removed.

| File | Change | sha256 of the 0.2.14 content |
|---|---|---|
| `VERSION` | `0.2.13` -> `0.2.14` | `26e6ebd4…21b88` |
| `SKILL.md` | frontmatter `0.2.12` -> `0.2.14`; section 5 wording; new section 6 | `c2103456…08db` |
| `CHANGELOG.md` | new top entry `## 0.2.14` | `38e2a89c…c06a` |
| `scripts/measure_footprint.py` | `MANDATORY_GROWTH_LIMIT` 4400 -> 5400 and a comment | `24aa3ddd…f445` |
| `scripts/package_out.py` | **new** (97 lines) | `d1182f4b…2a02` |
| `tests/test_package_out.py` | **new** (3 tests) | `f3661ffd…a8ac` |

The archive file set grows from 134 to 136 entries: the two new files only.
The artifact contains no `docs/`, `investigation/`, `dist/`, `artifacts_for_v0213/`,
`__pycache__/` or `*.pyc` entries, and no file present in 0.2.13 is missing.

The reference package's own numbers, measured from the extracted tree:

| Metric | Value |
|---|---|
| Test suite | 177 tests, 3 skipped (2 with `abc2midi` installed) |
| Mandatory reading | 31,830 B; cap 26,605 + 5,400 = **32,005 B** |
| Card words (OK / fail) | 89 / 66 |
| `package_zip_B` | 890,432 B; allowed 600 KiB – 2 MiB |

**Important:** mandatory reading has only **175 B of headroom**. Section 6 was
sized to fit. Copy it verbatim; do not add prose to `SKILL.md` or
`references/` without re-running `measure_footprint.py`.

---

## 2. Facts, unknowns, decisions

**Measured facts**

- The source tree already drifted in 0.2.13: `VERSION` was `0.2.13` but
  `SKILL.md` frontmatter still said `0.2.12`. The 0.2.14 artifact corrects
  this to `0.2.14`.
- `docs/PLAN_v0.2.13.md` and `PROGRESS.md` reserved `0.2.14` for the deferred
  S3B line-length range work. The artifact uses `0.2.14` for `out.zip`
  instead. This collision must be resolved explicitly now.
- The current working tree also has two unrelated local changes:
  an uncommitted `.gitignore` edit (`*Zone.Identifier`) and an untracked
  `artifacts_for_v0213/`. Leave both out of the commits below.

**Unknowns**

- Why the 0.2.14 artifact was built outside the release flow (directly from a
  working copy) is not recorded. The plan treats the artifact as the
  behavioural specification, not as the final release file.
- The owner has not confirmed that the deferred line-length work should move
  to 0.2.15.

**Recommended decisions (confirm before Stage 3)**

1. **Version collision:** keep `0.2.14` for the `out.zip` delivery (the
   artifact and changelog already use it) and move the deferred line-length
   implementation to **0.2.15**. Update the three documents that say `0.2.14`
   for that work.
2. **Rebuild the archive properly:** the interim file has underscores
   (`0_2_14`), no byte-identical `.zip`, and a stale `PROGRESS.md`. Build a
   fresh `abc-score-writer-0.2.14.{skill,zip}` and retire the interim file
   after the new one passes.
3. **Add a small guard (recommended, optional):** one test that asserts
   `SKILL.md` frontmatter equals `VERSION`, so the 0.2.12-style drift cannot
   recur. This is not part of the reference artifact (suite would be 178).
4. **Retire `docs/verify_plan.py`:** its Stage 5 hard-codes `0.2.13` and will
   fail after the bump. Move it to `docs/archive/verify_plan_v0.2.13.py` or
   label it historical; do not use it as 0.2.14 acceptance.

---

## 3. Stage 0: freeze the baseline

| Task | Action |
|---|---|
| S0.1 | From the repo root, record `git rev-parse HEAD`, `cat VERSION`, and run `python3 -m unittest discover -s tests`. Expected: 174 tests, 0 failures. Record the skip count for this box. |
| S0.2 | Extract the reference: `rm -rf /tmp/abc214 && mkdir -p /tmp/abc214 && cd /tmp/abc214 && unzip -q <repo>/dist/abc-score-writer-0_2_14.skill`. |
| S0.3 | Confirm the hash: `sha256sum <repo>/dist/abc-score-writer-0_2_14.skill` must equal the value at the top of this plan. |
| S0.4 | Run the filtered diff and confirm it prints only the six files in §1: `diff -rq --exclude=.git --exclude=dist --exclude=docs --exclude=investigation --exclude=artifacts_for_v0213 --exclude=__pycache__ /tmp/abc214/abc-score-writer <repo>`. If anything else differs, stop and report it. |

**Gate:** S0.4 shows exactly the expected delta; no unexplained file.

---

## 4. Stage 1: code and tests

### S1.1 `scripts/package_out.py` (new)

Copy the file verbatim from `/tmp/abc214/abc-score-writer/scripts/package_out.py`.
Do not retype it. Keep mode `0644` (it is run as `python3 scripts/package_out.py`,
not executed directly).

Contract to preserve:

- Fixed slots, in this order:
  `00_form_plan.json` (optional), `01_intake.json`,
  `02_blueprint_skeleton.json`, `03_fill.json`, `04_song.abc`,
  `05_song.report.json`, `06_song.validation.abc`.
- A skipped optional slot leaves a gap; later slots never renumber.
- `intake`, `skeleton`, `fill`, `abc`, `report`, `validation` are required.
- It writes to a temporary name and `os.replace`s to the destination only
  after all required files passed. On a missing or empty required file it
  exits non-zero and leaves no archive.
- Stdlib only (`argparse`, `os`, `sys`, `zipfile`).

### S1.2 `tests/test_package_out.py` (new)

Copy the file verbatim from
`/tmp/abc214/abc-score-writer/tests/test_package_out.py`. It covers:

1. the six ordered names,
2. `00_form_plan.json` first when `--form-plan` is given,
3. a missing required file exits non-zero and writes no archive.

### S1.3 Run the new tests

```bash
python3 -m unittest tests.test_package_out -v
```

Expected: 3 tests, all pass.

**Gate:** S1.3 passes; `package_out.py --help` lists all seven options.

---

## 5. Stage 2: agent-facing docs and budget

### S2.1 `SKILL.md`

Three edits, all visible in the artifact:

1. Frontmatter: `version: "0.2.12"` -> `version: "0.2.14"`.
   This also repairs the 0.2.13 drift.
2. Section 5, first line:
   - before: `Deliver when every hard gate above is clean and \`syl\` covers the vocal bars.`
   - after: `Deliver (section 6) when every hard gate above is clean and \`syl\` covers the vocal bars.`
3. Insert the new section 6 **verbatim**, between section 5 and `## Five rules`:

````markdown
## 6. Deliver `out.zip`

Last step of every run: zip the final artifacts as `out.zip` and present that
file, not the loose files. Fixed order prefixes (a skipped optional file leaves
a gap, never a renumbering):

`00_form_plan.json` (only if used), `01_intake.json`,
`02_blueprint_skeleton.json`, `03_fill.json`, `04_song.abc`,
`05_song.report.json`, `06_song.validation.abc`.

```bash
python3 <skill>/scripts/package_out.py --intake intake.json \
  --skeleton blueprint_skeleton.json --fill fill.json --abc song.abc \
  --report song.report.json --validation song.validation.abc \
  [--form-plan plan.json] -o out.zip
```

Run it after the last recompile; it refuses to write if a required file is
missing. Save `out.zip` in the shared outputs folder, present it, and add one
short note on remaining style flags.
````

Do not shorten or embellish it: the 175 B headroom in §1 is the budget.

### S2.2 `VERSION`

`0.2.13` -> `0.2.14`.

### S2.3 `CHANGELOG.md`

Insert this entry immediately after `# Changelog` (copy from the artifact; it
may get one extra `### Test changes` line, see below):

```markdown
## 0.2.14

### Added

- **`out.zip` delivery.** New final step (SKILL.md section 6) and
  `scripts/package_out.py`: the run's artifacts are zipped into `out.zip` with
  order prefixes (`01_intake.json`, `02_blueprint_skeleton.json`,
  `03_fill.json`, `04_song.abc`, `05_song.report.json`,
  `06_song.validation.abc`, and optional `00_form_plan.json`). Slots are fixed;
  the script refuses to write the archive if a required file is missing.
  No compiler, inspector or hard-gate behaviour changed.
```

Optional but recommended addition (keeps the repo's usual changelog shape):

```markdown
### Fixed

- **SKILL.md frontmatter version.** It said `0.2.12` in the 0.2.13 release;
  it now follows `VERSION`.

### Test changes

- `tests/test_package_out.py` (new): ordered slots, the optional form-plan
  slot, and the no-archive-on-missing-required rule.
```

### S2.4 `scripts/measure_footprint.py`

One line:

```python
# before
MANDATORY_GROWTH_LIMIT = 4400  # 0.2.8: PACE, recompose, cadence/rhythm docs, metrics pointer, --check, locations
# after
MANDATORY_GROWTH_LIMIT = 5400  # 0.2.8: PACE, recompose, cadence/rhythm docs, metrics pointer, --check, locations; 0.2.14: +out.zip delivery step
```

**Gate:** `python3 scripts/measure_footprint.py --label 0.2.14` reports
`mand_B` <= 32,005, `zip_B` in 600 KiB – 2 MiB, and `ok_W/fail_W` = 89/66.

---

## 6. Stage 3: release bookkeeping and the version collision

### S3.1 `PROGRESS.md`

Replace the header with a 0.2.14 header and add this section above the 0.2.13
history. Tick each box only when the matching task is actually done.

```markdown
# abc-score-writer 0.2.14: progress

Branch: main (source synchronized to dist/abc-score-writer-0.2.14)
Plan: docs/PLAN_v0.2.14.md
Last updated: <date>   Tests: 177, 2 skipped (abc2midi present)

## 0.2.14 (out.zip delivery)

- [ ] S0 baseline recorded; reference artifact diff is the expected six files
- [ ] S1 scripts/package_out.py + tests/test_package_out.py
- [ ] S2 SKILL.md section 6, VERSION/frontmatter, CHANGELOG, footprint budget
- [ ] S3 progress, version collision, verifier retirement
- [ ] S4 suite, footprint, manual packaging checks
- [ ] S5 package 0.2.14 (.zip and .skill, byte-identical); retire interim artifact
- [ ] S3B line-length range implementation (moved to 0.2.15); awaits approval
```

### S3.2 Move the deferred line-length work to 0.2.15

Three measured text edits (this is the collision fix):

| File | Before | After |
|---|---|---|
| `PROGRESS.md` old line | `- [ ] S3B implementation (0.2.14); awaits the second approval` | `- [ ] S3B implementation (0.2.15); awaits the second approval` |
| `docs/PLAN_v0.2.13.md` §3 | `Stage 3 ships later as 0.2.14.` | `Stage 3 ships later as 0.2.15.` |
| `docs/design_line_length_range.md` status line | `proposal for 0.2.14` | `proposal for 0.2.15` |

Do not move actual line-length code; there is none.

### S3.3 Retire the 0.2.13 verifier

Either:

- `git mv docs/verify_plan.py docs/archive/verify_plan_v0.2.13.py` and update the
  verifier line in `docs/PLAN_v0.2.13.md`; or
- leave it in place with a one-line header saying it checks 0.2.13 only.

Do not run `--stage 5` as 0.2.14 acceptance: it asserts `VERSION == 0.2.13`
and the old dist names.

### S3.4 Optional drift guard (recommended)

Add `tests/test_release_versions.py`:

```python
import os
import re
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class ReleaseVersionTest(unittest.TestCase):
    def test_frontmatter_matches_VERSION(self):
        version = open(os.path.join(BASE, "VERSION"), encoding="utf-8").read().strip()
        text = open(os.path.join(BASE, "SKILL.md"), encoding="utf-8").read()
        front = re.match(r"---\n(.*?)\n---", text, re.S).group(1)
        got = re.search(r'^version:\s*"?([^"\n]+)"?\s*$', front, re.M).group(1).strip()
        self.assertEqual(got, version)
```

If added, the expected suite is 178 tests. Mark it clearly as an addition, not
a reconstruction of the artifact.

**Gate:** `VERSION`, `SKILL.md` frontmatter and the top changelog entry all
say `0.2.14`; no doc still reserves `0.2.14` for line-length work.

---

## 7. Stage 4: verification

| Task | Command | Expected |
|---|---|---|
| S4.1 | `python3 -m unittest discover -s tests` | 177 tests (178 with S3.4), 0 failures, 2 skipped with `abc2midi` |
| S4.2 | `python3 scripts/measure_footprint.py --label 0.2.14` | `mand_B` 31,830 (<= 32,005), `zip_B` in 600 KiB – 2 MiB (948,796 with the guard test), card 89/66 |
| S4.3 | Manual `package_out.py` on `tests/fixtures/golden_0_2_8/form/*` (see below) | member order `01_…` to `06_…` |
| S4.4 | Same run with `--form-plan` | `00_form_plan.json` first |
| S4.5 | Same run with `--report` removed | non-zero exit; no `out.zip` |
| S4.6 | `python3 -m py_compile scripts/package_out.py tests/test_package_out.py` | silent |
| S4.7 | Filtered `diff -rq` between the repo and `/tmp/abc214/abc-score-writer` | only `PROGRESS.md` differs, plus `CHANGELOG.md` if the optional S2.3 text was added and `tests/test_release_versions.py` if S3.4 was done |

Manual run:

```bash
tmp=$(mktemp -d)
python3 scripts/package_out.py \
  --intake tests/fixtures/golden_0_2_8/form/intake.json \
  --skeleton tests/fixtures/golden_0_2_8/form/skeleton.json \
  --fill tests/fixtures/golden_0_2_8/form/fill.json \
  --abc tests/fixtures/golden_0_2_8/form/song.abc \
  --report tests/fixtures/golden_0_2_8/form/song.report.json \
  --validation tests/fixtures/golden_0_2_8/form/song.validation.abc \
  -o "$tmp/out.zip"
unzip -Z1 "$tmp/out.zip"
```

**Gate:** every row in the table matches. If mandatory reading exceeds 32,005 B,
do not raise the limit silently; report the byte count and the text that caused
it.

---

## 8. Stage 5: package and clean up

The interim file must not be the release. Build from a clean staging copy,
never from the live tree with `__pycache__` present.

```bash
repo=<repo root>
rm -rf /tmp/pkg214
mkdir -p /tmp/pkg214
rsync -a \
  --exclude='.git' --exclude='dist' --exclude='docs' \
  --exclude='investigation' --exclude='artifacts_for_v0213' \
  --exclude='__pycache__' --exclude='*.pyc' --exclude='.pytest_cache' \
  "$repo"/ /tmp/pkg214/abc-score-writer/
cd /tmp/pkg214
zip -qr abc-score-writer.zip abc-score-writer
cp abc-score-writer.zip "$repo/dist/abc-score-writer-0.2.14.skill"
cp abc-score-writer.zip "$repo/dist/abc-score-writer-0.2.14.zip"
```

Then:

1. `sha256sum dist/abc-score-writer-0.2.14.skill dist/abc-score-writer-0.2.14.zip`
   must match.
2. `unzip -Z1` must contain exactly the 0.2.13 set plus
   `scripts/package_out.py` and `tests/test_package_out.py` (and
   `tests/test_release_versions.py` only if S3.4 was done).
3. No archive member may match `__pycache__`, `*.pyc`, `docs/`, `investigation/`,
   `dist/` or `artifacts_for_v0213/`.
4. Extract the new package to `/tmp/pkgcheck` and run the suite there:
   it must be green (this is the check 0.2.13 used).
5. Only after 1–4 pass, `git rm dist/abc-score-writer-0_2_14.skill`.
   History keeps the interim file; `dist/` must not carry two 0.2.14 names.

**Note:** the rebuilt package will differ from the interim artifact because
`PROGRESS.md` (and possibly `CHANGELOG.md`) now describe the release. That is
expected. The behavioural delta is still exactly §1.

---

## 9. Commit plan

Keep one logical unit per commit, following the repository style:

1. `S1: add out.zip packaging script and tests`
   — `scripts/package_out.py`, `tests/test_package_out.py`
2. `S2: deliver out.zip from SKILL.md; 0.2.14 version and budget`
   — `SKILL.md`, `VERSION`, `CHANGELOG.md`, `scripts/measure_footprint.py`
3. `S3: record 0.2.14 progress; move line-length work to 0.2.15`
   — `PROGRESS.md`, the two doc edits, verifier retirement, optional S3.4 test
4. `S5: package 0.2.14 (.zip and .skill, byte-identical); retire interim artifact`
   — the two new dist files and the removal of `dist/abc-score-writer-0_2_14.skill`

Do not include the pre-existing `.gitignore` edit or `artifacts_for_v0213/`.

---

## 10. Acceptance checklist

- [ ] Source `VERSION` = `SKILL.md` frontmatter = top changelog entry = `0.2.14`.
- [ ] `scripts/package_out.py` and `tests/test_package_out.py` are byte-identical
      to the reference files (hashes in §1).
- [ ] Full suite green; 177 tests (178 with S3.4); 2 skipped with `abc2midi`.
- [ ] `measure_footprint.py`: `mand_B` <= 32,005; card words 89/66; zip in range.
- [ ] Manual packaging checks S4.3–S4.5 pass.
- [ ] `dist/abc-score-writer-0.2.14.skill` and `.zip` are byte-identical.
- [ ] Archive has the 0.2.13 file set + the two new files, no junk directories.
- [ ] Extracted release archive passes the suite.
- [ ] Interim `dist/abc-score-writer-0_2_14.skill` is removed from `dist/`.
- [ ] No document still reserves `0.2.14` for the line-length work.
- [ ] `docs/verify_plan.py` is archived or clearly marked historical.
- [ ] Working tree has no unrelated changes in the release commits.

---

## 11. Not changed by this plan

- Compiler, inspector, craft checks, thresholds, bands, hard gates, report JSON,
  exit codes, ABC notation, fixtures and assets.
- The deferred S3B line-length range work; it moves to 0.2.15 but is not
  implemented here.
- Corpus, phrase bank, `target_profile.json` and `craft_thresholds.json`.
