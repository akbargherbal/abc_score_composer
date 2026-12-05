# Implementation plan: abc-score-writer 0.2.17 (install, stop rule, smaller reading)

> **STATUS: READY FOR IMPLEMENTATION. Items 1–5 are accepted; item 6 (line-length range) is blocked on the user's approval and is not part of this release.** This plan is self-contained: the implementing agent needs only it, the repository, and the environment in section 10. The TODO in `docs/TODO_v0.2.17.md` is an outline, not an approved work order; section 11 lists the few choices this plan makes so the user can veto them before work starts.

Audience: the implementing agent. Evidence labels: `[observed]` = read in the 0.2.16 tree (file, line) or measured; `[computed]` = arithmetic, not observed behaviour; `[inferred]` = deduced, with the reason given. Line numbers refer to 0.2.16 and may move: grep before editing. **Terms:** **validator** = `scripts/validate_and_inspect.py`; **compiler** = `scripts/compile_abc.py`; **skill root** = the repository root (the repository root *is* the skill folder); **allowlist** = the explicit list of files `install.sh` copies; **hard gate** = the compiler/validator errors that make a score invalid, never the advisory style flags.

---

## 0. Ground rules

1. **Baseline.** Tag `v0.2.16-rc1` exists (`7fbdbe3`, `origin/release/0.2.16`); `main` is two documentation commits ahead (`ee24e40`). Do not recreate the tag. Install `abcmidi`, then run `python3 -m pytest -q tests -p no:cacheprovider` and `python3 -m pytest -q tests` (twice, to catch order dependence). The expected baseline with `abc2midi` is 209 passed, 2 skipped. This environment currently lacks `abc2midi` (35 failures, 4 errors), so install it before touching code; without it the suite is meaningless. Leave the untracked `artifacts_for_v0213/` alone.
2. **One behaviour change per commit.** 0.2.17 is a maintenance release with five independently testable changes. The duration-floor change (workstream D) is a behaviour change from 0.2.15 and gets its own commit and its own `CHANGELOG.md` subsection. Do not bundle D with the output/prose changes.
3. **What the goldens compare `[observed]`.** `tests/test_defaults_golden.py` regenerates skeletons for `short_bayati.txt` (N = 10, legacy), `assets/example_prompt.txt` (N = 125, legacy) and the form-plan fixture (N = 571, but a form plan is authoritative). It compares only skeleton bytes for intake and uses stored `intake.json` fixtures for compile. Therefore the duration floor changes no golden bytes (verified with a temporary patched copy: the 571-letter auto skeleton changes tempo 64 → 66, but the form-plan golden is unaffected). The only expected values that move are in `tests/test_lyric_duration.py`. If a golden fixture changes, stop and investigate; do not regenerate it.
4. **Info-only checks stay info-only.** `tests/test_must_pass_set.py` requires the 16 liked scores to show no flag. New cards, tags or messages must never enter `ok`, `--strict` or the fix-me list for those fixtures, and must be skipped when the intake or report is absent.
5. **No fix-me flag without a validated target.** Only duration (user-decided) is decisive. Per-maqam chords are a starting point, not a validated target.
6. **Replace, never append.** An edited rule is rewritten once, in one place; no old sentence may remain next to a new one that contradicts it. This is a user requirement, not a style preference.
7. **`SKILL.md` footprint `[observed]`.** `PROGRESS.md` records 32,218 B used against a 32,605 B limit: **387 B of headroom**. `scripts/measure_footprint.py` enforces the limit in `tests/test_integration.py`. Every `SKILL.md` edit must be a replacement; run `python3 scripts/measure_footprint.py` before and after. Do not raise `MANDATORY_GROWTH_LIMIT` in this release. If a clear rule needs more room, delete an older redundant sentence (the `target_profile.json` pointer in workstream R is one) and record the bytes in the final report.
8. **Repo conventions `[observed]`.** One plan file per release in `docs/`, a stage list in `PROGRESS.md`, and a matching `.zip` and `.skill` in `dist/` (byte-identical). Do not tag old commits; `v0.2.16-rc1` is the prerequisite and already exists.
9. **Line-length range is not in scope.** It changes default skeleton bytes, the bayt rule, the craft range and the goldens; it needs the user's answers to the five open questions in `docs/archive/design_line_length_range.md`. See section 8. Do not implement it under cover of 0.2.17.

---

## 1. Evidence re-checked against the code and tests

### 1.1 Install is absent and the README path is wrong `[observed]`

- There is no `install.sh` anywhere in the tree (`find . -maxdepth 2 -iname 'install*'` returns nothing).
- `README.md:83-96` tells the user to run `cp -r abc-score-writer ~/.config/opencode/skills/` and `cp -r abc-score-writer ~/.claude/skills/`, then `zip -r abc-score-writer.zip abc-score-writer`. The repository folder is `abc_score_composer` and the repository root *is* the skill content, so neither `cp` source exists in a normal checkout. Both reported runs failed to load the skill after following this block.
- `README.md:32-51` runs `python3 scripts/intake_lyrics.py` from the repository root. After installation the scripts live elsewhere, so the quick start is not copy-paste correct either.
- The installed global tree in this environment (`~/.config/opencode/skills/abc-score-writer/`) is an old 0.1.x copy and still contains `tests/`, `README.md`, `CHANGELOG.md` and no `VERSION`; it is not evidence for 0.2.16 behaviour, but it shows the old copy recipe shipped development files.

**Directory name is not a guess `[observed, docs]`.** The OpenCode skill documentation (fetched 2026-12-04) says: “The file path determines the skill ID. The frontmatter `name` is only a display label.” A directory `<source>/abc-score-writer/SKILL.md` gets the ID `abc-score-writer`; renaming the directory changes the ID. Claude Code likewise derives the command name from the folder name when frontmatter `name` is absent, and here the frontmatter name already matches. Therefore the install destination must be **`…/skills/abc-score-writer/`** and the README must not rename it.

### 1.2 The default inspector output has an info card and a “matches” suffix `[observed]`

- `validate_and_inspect.py:1170-1173` appends `| TARGET matches profile` to the `OK` line.
- `validate_and_inspect.py:1185` calls `print_line_shape(m)` in the compact **success** path, printing the five-line `LINE SHAPE` card. It also prints in `--verbose` at `:1332`.
- Tests pin this behaviour: `tests/test_must_pass_set.py:74` and `tests/test_target_compare.py:41` assert `TARGET matches profile`; `tests/test_line_plan.py:262` asserts one `LINE SHAPE` on the default card; `tests/test_integration.py:242-244` sets `card_ok_words` to 120 and `card_fail_words` to 67. `references/blueprint_schema.md:195` documents the suffix. The TODO asks for neither on the default card, so these tests and the doc must move with the code.

### 1.3 The runtime scripts still make the agent read too much `[observed]`

- `intake_lyrics.py:1502-1507` prints each line inside a section, but **truncates the text to 60 characters** (`r['text'][:60]`) and does not show the syllables as a split line with a global line number. Section headers are printed, but there is no single table of all lines.
- `line_plan.py:173-204` already prints a `LINE PLAN` card for every line in plan mode, with grouped words, heavy marks and start/breath/end, but no line number, role, bayt, syllable count, or section boundary marker. Plan mode is the default, so the two lists overlap.
- Errors are inconsistent: `compile_abc.py:1340-1350` prints `CHECK FAILED` then `  {code}{where}: {msg}`; `compile_abc.py:1442-1452` prints JSON `{code, msg}`; `validate_and_inspect.py:1193-1196` prints bare strings; `author_fill.py:306-318` prints `{line_id}: {exc}`; `package_out.py:66` raises a bare `SystemExit`. No failure line starts with a bracketed tag. `tests/test_check.py:64-65` asserts the old `bar_sum in intro bar 1` shape; `tests/test_representable.py:191-194` asserts errors start with `DURATION`.
- `bad_fill` row-shape errors already list the accepted row forms (`compile_abc.py:629-633`), but the top-level, unknown-section, missing-section and unknown-key errors do not list what is accepted. `bad_chord` (`compile_abc.py:115-116, 137-143`) says only “unsupported chord symbol”; it does not name the accepted roots or qualities.
- `SKILL.md:209-211` still points at `assets/target_profile.json`; the TODO asks to replace that text. `grep` finds no other `target_profile.json` mention in `SKILL.md`.

### 1.4 Only Kurd has a measured chord progression `[observed]`

- `assets/target_profile.json:67-81` has exactly one `progression_by_maqam` entry, `kurd` (Dm, Eb, Gm, C, Bb, F).
- `intake_lyrics.py:741-789` (`resolve_progression`) uses a maqam entry when present, otherwise `defaults.progression` transposed to the song key. Every non-Kurd maqam therefore gets the same Dm-first generic order.
- `MAQAM_TONIC` (`intake_lyrics.py:56-60`) maps `ajam` to Bb major. The TODO gives the Ajam run's final chord set: `Bb Eb F Gm Cm Dm Bb/F F7`. A `Bb` entry transposes by zero for Ajam, so the run's chords survive intact.
- `tests/test_chord_profile.py:62-79` currently asserts that a non-Kurd maqam (Bayati) keeps the generic order and has no `Eb`. That test must be renamed and split when Ajam gets an entry; it should not be deleted, because it still protects the “no measured entry → generic” fallback.

### 1.5 The duration floor is one constant, and only one test fixture is in the window `[observed, computed]`

- `lyric_duration.py:45` is `WINDOW_FLOOR_FRACTION = 0.10`; `window()` at `:65-90` computes `min_s = floor(0.85 × cap / 10) × 10` after this change. N = 553: raw 283.97, cap 280, max 275, **min 230** (was 250). N = 571 (`tests/fixtures/target/lyrics_only.txt`): cap 290, max 285, **min 240** (was 260).
- The N = 571 auto skeleton changes tempo **64 → 66** and predicted seconds **270.0 → 261.8**; skeleton bars stay 144. Goldens are unaffected (section 0.3). `tests/test_lyric_duration.py:217-225, 277` and `:295-307` must be updated.
- The user accepted that 230 s is below the liked 4:10–4:40 audio; this is a deliberate floor change, not a regression.

### 1.6 Line-length range is unresolved `[observed]`

`docs/archive/design_line_length_range.md` proposes `meta.line_bars = [3, 6]`, a new `bad_line_bars` gate, and a change to the bayt rule. It has five open questions (range by meter, pair total, short-line floor, per-line override, section scope) and it changes default skeleton bytes. `PROGRESS.md:24, 29` still says S3B waits for approval. Do not implement it here.

---

## 2. Workstream I: install (most important)

### I1. `install.sh` with an allowlist

Add an executable `install.sh` at the skill root. **It copies an explicit allowlist, never a repository-wide exclude list.** Resolve every source path relative to the script's own directory, not the caller's cwd, so `./install.sh` works from any directory. Usage:

```text
./install.sh --project DIR [--claude] [--force] [--smoke]
./install.sh --global  [--claude] [--force] [--smoke]
./install.sh --list
```

- `--project DIR` requires `DIR` to exist and writes
  `DIR/.opencode/skills/abc-score-writer/` (OpenCode native project path).
- `--project DIR --claude` writes `DIR/.claude/skills/abc-score-writer/`
  (Claude Code; OpenCode also discovers `.claude/skills` for compatibility).
- `--global` writes `~/.config/opencode/skills/abc-score-writer/`;
  `--global --claude` writes `~/.claude/skills/abc-score-writer/`.
- The destination basename is always `abc-score-writer`: it is the skill ID.
- If the destination exists and is non-empty, stop with an error unless
  `--force`; `--force` removes only that destination directory.
- Print the absolute destination, the file count, and the skill ID. Never print
  a token or a user path that is not the destination.
- `--smoke` runs the deployed-folder check in I3 after copying. Add the flag
  in I3, when `tests/smoke_deployed.py` exists; do not make I1 depend on a
  helper that is not committed yet.
- `--list` prints the allowlist one path per line and copies nothing; the
  install test uses it so the shell list and the test cannot drift.

The allowlist:

| Source | Why it ships |
|---|---|
| `SKILL.md` | the workflow |
| `references/blueprint_schema.md`, `metrics.md`, `vocal_craft.md`, `maqam.md`, `corpus.md` | the references the skill points at |
| `assets/craft_thresholds.json`, `target_profile.json`, `line_plan_profile.json`, `corpus_profile.json` | runtime defaults and bands |
| `assets/corpus_fingerprints.bin` | the validator's optional novelty check |
| `assets/phrase_bank.json` | `intake --seeds` |
| `assets/example_prompt.txt`, `example_intake.json`, `example_blueprint_skeleton.json`, `example_fill.json`, `example_blueprint.json`, `example_song.abc` | mandatory reading and worked examples |
| `scripts/abc_common.py`, `author_fill.py`, `compile_abc.py`, `craft_checks.py`, `intake_lyrics.py`, `line_plan.py`, `lyric_duration.py`, `novelty_check.py`, `package_out.py`, `prosody_weight.py`, `validate_and_inspect.py` | runtime scripts, including the import of `novelty_check` by the validator |

Explicitly **not** copied: `tests/`, `docs/`, `CHANGELOG.md`, `PROGRESS.md`, `README.md`, `VERSION`, `feedback.md`, `investigation/`, `dist/`, `artifacts_for_v0213/`, `.git/`, `__pycache__/`, `assets/corpus_profile.dedup.candidate.json` (inspection only), `assets/PROVENANCE.md` (provenance docs), and the dev-only scripts `scripts/measure_footprint.py`, `scripts/measure_targets.py`, `scripts/mine_corpus.py`.

`VERSION` is deliberately not copied: the agent needs the version in `SKILL.md` frontmatter, not a file it never reads. The install test can read the repository `VERSION` to verify the deployed frontmatter.

The release `dist/*.zip` and `dist/*.skill` keep the existing full-archive recipe. `install.sh` is the only allowlist gate for a user's project; do not silently make the release archive lean in this release. If a lean dist is wanted later, that is a separate packaging change with its own test of the archive contents.

`references/corpus.md` is kept as context, so its maintainer command (`measure_targets.py`) is not runnable in the deployed folder. That is deliberate: the agent composes, it does not regenerate the profile.

### I2. README path fix

Replace `README.md:83-99` with the working install block:

```bash
# from the repository root (the root is the skill folder)
./install.sh --project /path/to/your/project
# OpenCode:  /path/to/your/project/.opencode/skills/abc-score-writer
./install.sh --project /path/to/your/project --claude
# Claude Code: /path/to/your/project/.claude/skills/abc-score-writer
./install.sh --global              # ~/.config/opencode/skills/abc-score-writer
./install.sh --global --claude     # ~/.claude/skills/abc-score-writer
```

State that the directory name **is** the skill ID and must not be renamed. Replace the wrong `cp -r abc-score-writer …` and `zip -r abc-score-writer.zip abc-score-writer` commands. Also fix the Quick start block (`README.md:32-51`) to use

```bash
SKILL=/path/to/project/.opencode/skills/abc-score-writer
python3 "$SKILL/scripts/intake_lyrics.py" …
```

or to say “run from the installed skill folder”. Do not ship the README in the project install.

### I3. Smoke test from the deployed folder

Add `tests/smoke_deployed.py` (stdlib only; **not** in the install allowlist). It takes the deployed skill directory and runs:

1. `<dest>/scripts/intake_lyrics.py --in <dest>/assets/example_prompt.txt -o <tmp>/intake.json --skeleton <tmp>/skeleton.json`;
2. a small fill generator that reads the generated skeleton and intake and writes one `degree:beats` group per syllable on the 1/16 grid, filling each bar's remaining beats with a rest (the example prompt's bars fit; if a bar cannot be filled on the grid, fail loudly rather than skipping; skip sections with `same_as`, which are filled through their source);
3. `<dest>/scripts/compile_abc.py --skeleton … --fill … -o <tmp>/song.abc --intake … --report … --validation-out … --strict`;
4. `<dest>/scripts/validate_and_inspect.py <tmp>/song.abc --report … --validation …`;
5. `<dest>/scripts/package_out.py … -o <tmp>/out.zip` and check the fixed slots (`01`–`06`, plus `00` only if a form plan is passed).

All commands run from `<dest>` with `sys.executable`; nothing may import repository modules. The smoke asserts exit 0 and an `OK` card. If `abc2midi` is missing, print the `[abc2midi]` message and exit non-zero; `tests/test_install.py` may skip the smoke subtest when `abc2midi` is absent, but the release acceptance must run it with `abc2midi` installed.

Add `tests/test_install.py`:

- run `install.sh --project <tmp>` and `--claude`;
- assert the destination basename is `abc-score-writer`, `SKILL.md` exists, and its frontmatter `name` is `abc-score-writer` and `version` equals repository `VERSION`;
- run `install.sh --list`, assert every listed path exists under the destination, and assert every forbidden path above is absent (walk the deployed tree, no `tests/`, `docs/`, `README.md`, `CHANGELOG.md`, `PROGRESS.md`, `investigation/`, `__pycache__`, dev scripts);
- run the smoke helper (or skip only that part without `abc2midi`);
- assert a second install without `--force` fails and with `--force` succeeds;
- test `--global` only with `HOME=<temporary dir>`; never touch the real home.

### Regression map for I

| Test | Expected | Action |
|---|---|---|
| `tests/test_install.py` (new) | green | allowlist, forbidden paths, IDs, smoke |
| `tests/test_integration.py::test_card_words` | green after S2 | only if the card changes; not an install test |
| `tests/test_package_out.py` | green | packaging unchanged |
| `tests/test_release_versions.py` | green | deployed frontmatter matches `VERSION` |

### Acceptance for I

- `./install.sh --project /tmp/proj` creates `/tmp/proj/.opencode/skills/abc-score-writer/` with only the allowlist; the forbidden names are absent.
- `--claude` writes the same content under `.claude/skills/`.
- The smoke from the deployed folder runs intake → compile → validate → package and prints `OK`.
- The README block works verbatim from the repository root; the skill ID is the folder name.
- No private data, no `GH_TOKEN`, no `.git` copied.

---

## 3. Workstream S: stop rule and delivery

### S1. Stop after the hard gates

Rewrite `SKILL.md:22-31` once (replace, do not append):

```text
**Loop:** `intake -> Blueprint -> compile -> inspect -> package`.
Fix hard-gate errors and the lyric `DURATION` window until they pass. Then
package once and deliver; style flags and target deltas are information, not
repair orders. Do not chase a metric with random variants. A persistent hard
gate is reported, not hidden. A target the owner edited is reported, not
reverted.
```

The TODO's phrase “hard gates” is read here as **hard gates plus the lyric `DURATION` window**. `DURATION` is not a compiler hard gate, but it is the one user-decided form target (0.2.15 A6, kept in 0.2.17), so it stays a repair order; otherwise workstream D would change a number the agent is told to ignore. What disappears is the two-round chase of style flags and `TARGET (info)` deltas.

`TARGET edited` stays in `print_compact`'s `fixme` list: do not change the code there. It is a report, not a revert order. A score with an edited target will stay on the failure branch of the card; the agent packages anyway and names the edited target in the final note. Removing `TARGET edited` from `fixme` would be a separate output change with its own test.

The stop condition is therefore `ok == true` and an empty `duration_flags` in the validator JSON (or, in the default card, no hard error and no `DURATION` line), **not** the presence of the literal `OK` line. That distinction lets a `TARGET edited` report coexist with delivery.

### S2. Default output: no info card, no “matches” suffix

- `validate_and_inspect.py:1170-1173`: remove the `| TARGET matches profile` suffix. Leave `target_loaded` and the `TARGET (info)` delta line in the JSON and in the conditional card.
- `validate_and_inspect.py:1185`: remove `print_line_shape(m)` from the compact success path. Keep the call at `:1332` in `--verbose`; the JSON `line_shape` data stays.
- `SKILL.md:146-147`: replace the `TARGET (info)` sentence so it no longer promises `TARGET matches profile`; say the top three deltas print only when the target is loaded and differs.
- `references/blueprint_schema.md:195`: remove `TARGET matches profile` from the list of card labels.
- Update tests:
  - `tests/test_must_pass_set.py:74`: delete the `TARGET matches profile` assertion; keep the `OK`/`CRAFT OK` and “no later style line” checks, and assert `data["target_loaded"]` in the JSON so the target is still exercised.
  - `tests/test_target_compare.py:41`: assert the gold card does **not** contain `TARGET matches profile`; keep the `target_deltas == []` JSON check.
  - `tests/test_line_plan.py:258-278`: move the card assertion to `--verbose`; add a check that the default success card has no `LINE SHAPE`; change the “no report → no card” check to `--verbose` too, so the absence is caused by the missing report rather than by the new default.
  - `tests/test_integration.py:237-245`: run `scripts/measure_footprint.py --json` with `abc2midi` and replace the hard-coded 120/67 with the measured new values; update the comment (0.2.17 removes the five-line card and the suffix from the OK card). Do not guess the numbers.

### Acceptance for S

- A clean, inside-window `validate_and_inspect.py song.abc --report … --validation …` prints a single `OK` line without `TARGET matches profile`, and no `LINE SHAPE` block.
- A score outside the lyric window still prints the `DURATION` fix-me line and is not delivered until it is inside; `DURATION` is not demoted by this release.
- `--verbose` still prints `LINE SHAPE` once (when a report exists) and the full target comparison.
- `--json` still contains `line_shape`, `target_deltas`, `target_loaded`; no metric is removed.
- The 16 liked fixtures still show no style line and no flag.
- `SKILL.md` says package once, state the absolute output path, and stop after the hard gates.

### Delivery wording (section 6)

Replace `SKILL.md:184-186` with:

```text
Package once after the last clean inspect. Save `out.zip` in the outputs
folder and print the **absolute path of the folder and the file** in the final
message, for example `Delivered /home/me/out/out.zip`. Use the folder the
session named for deliverables; if none was named, use the folder where the
run files were written and state that path. Do not rezip after a style note.
```

The final message template:

```text
Delivered: /absolute/path/out.zip
Remaining style flags: <one short line, or "none">
```

This addresses the reported three-turn hunt for the outputs folder.

---

## 4. Workstream R: less reading

### R1. One table of all lines (plan mode)

Extend `line_plan.py::card_lines` (and the call at `intake_lyrics.py:1508`) so plan mode prints one table for **all** lines, in order, with section boundaries. Keep the `LINE PLAN` header so the existing recognition and `tests/test_line_plan.py:303-306` continue to work. Suggested format:

```text
LINE PLAN  (all lines; | word, * heavy; beats)
[Intro | intro | 2 lines | 28 syl | 4 bars]
  1  intro.L1          sadr  bayt 1   14 syl  ~4 bars  غَ دَا | طَ اوِ يًا …  start on_beat | breath none | end run
  2  intro.L2          ajuz  bayt 1   14 syl  ~4 bars  …                    start on_beat | breath none | end run
[Verse 1 | verse | 8 lines | 112 syl | 16 bars]
  3  verse_1.L1        sadr  bayt 1   16 syl  ~4 bars  …                    start pickup .5 | breath after 9 (1.0) | end hold
```

Rules:

- Global line number `1..N` (all `out["lines"]`, not only one section).
- `id`, `role`, `bayt`, syllable count, the current `~N bars` budget, the `estimated` marker when the line is unvocalized, and the full tokens split into syllables (`·` or spaces; keep `|` for word boundaries) with `*` on heavy syllables.
- One section row before the first line of each section, taken from `sections`, with the section name, kind, line count, bayt count, syllable count and bar total; pass `sections` into `card_lines` and use the same `_section_total_bars` helper the old header used. Keep the old `(+N inst)` pad when non-zero, and print `cues` on an indented line under the section row when present. No line is dropped or truncated at 60 characters.
- **Do not print both the old per-section header/line loop and the table.** In plan mode, skip the whole old loop (`intake_lyrics.py:1497-1507`) and let the table's section row carry the summary; otherwise the section names and totals print twice. In `--line-plan legacy`, keep the old loop and do not print the table. This is the one place where the table replaces old stdout, not `intake.json`.
- `intake.json` stays the source. The table is an addition to the data file, not a replacement; the SKILL wording says to open the JSON when a field is not in the table. Do not claim the table is complete until the test in this section proves the fields the agents used are present.

Tests:

- New `tests/test_line_plan.py::test_line_table_has_every_line_in_order`: run intake on `tests/fixtures/target/lyrics_only.txt`; parse the table; assert line numbers are `1..N`, ids match `data["lines"]` order, role/bayt/count/`est_bars`/`estimated` match, each line's tokens appear in the row, and the section rows appear in `data["sections"]` order with `line_count` and `syllables` totals. Assert `N == data["totals"]["lines"]`. Assert no section name appears twice as a standalone header (the old loop is gone in plan mode).
- Assert a legacy run has no `LINE PLAN` table, keeps the old per-section lines, and the existing byte test against `v0.2.15-rc1` stays green.
- Keep `tests/test_line_plan.py:296-306` green; update the header assertion only if the header text changes. Update the direct `card_lines(plan, records)` call at `tests/test_line_plan.py:114` for the new `sections` argument.

### R2. `bad_fill` and `bad_chord` tell the agent what is accepted

On failure only, add the accepted forms (no success output changes):

| Error | Message must name |
|---|---|
| `bad_fill` top level | `accepted top-level keys: meta, motifs, fill` |
| `bad_fill` unknown section | `known sections: …` (from the skeleton) |
| `bad_fill` missing section | `accepted: add every skeleton section; same_as sections are filled through their source` |
| `bad_fill` row count | `accepted rows: [voc, ins], [voc, ins, ch, syl], or {voc, ins, ch, syl}` |
| `bad_fill` unknown key | `accepted keys: voc, ins, ch, syl` |
| `bad_fill` author fill literal `syl` | `accepted: @line references from intake, not literal syllables` |
| `bad_fill` note crossing a bar | `accepted: shorten it or split it with ~` |
| `bad_chord` symbol | `accepted roots A-G with optional #/b; qualities: '', m, maj7, m7, 7, 6, m6, m7b5, dim, aug, sus2, sus4, 7sus4, 9, m9, dim7, maj9, 5; optional /bass` |
| `bad_chord` entry/beat | `accepted: {'beat': 0, 'symbol': 'Dm'} or [0, 'Dm']; beat inside the bar` |

Keep the messages one line where possible; they are printed only on failure, so the token cost is paid once. Add tests:

- `tests/test_roundtrip.py` or a new `tests/test_errors.py`: a fill row that is an integer fails with `[bad_fill]` and the three row forms; an unknown key lists the four keys; a bad chord `Hm` fails with `[bad_chord]` and `m7b5`/`accepted`.
- `tests/test_author_fill.py`: the literal-syl and note-crossing errors name the accepted form.
- `tests/test_chord_profile.py::test_bad_progression_is_rejected`: print `[bad_chord] bad progression: …` so the old `bad progression` substring and the new tag both hold; assert the accepted qualities are listed.

### R3. Bracketed tags on every runtime failure

Add a fixed tag as the **first token** of every runtime error message: `[<code>]`. Tags appear on failure only; normal `OK`, `CRAFT`, `TARGET (info)`, `PACE` and warnings get no marker. The tag is the existing error code where one exists, so session analysis can count `^\[[a-z_]+\]`.

| Script | Tag source | Where |
|---|---|---|
| `compile_abc.py` | `CompileError.code` (`[bad_fill]`, `[bad_chord]`, `[bar_sum]`, `[bad_verse_bars]`, `[breath_space]`, …) | JSON `errors[].msg` starts with the tag; `--check` prints `  [code] in section bar N: msg`; caught `missing_file`/`internal` use `[missing_file]`/`[internal]` |
| `validate_and_inspect.py` | literal tags: `[voice]`, `[bar_count]`, `[bar_sum]`, `[duration]`, `[abc2midi]`, `[parse]` | append the tag when the string is created; compact and verbose print the string unchanged; JSON has the tagged string |
| `author_fill.py` | `[bad_fill]` for every `FillError` and every hand-written stderr error | tag first, then `line_id:` |
| `intake_lyrics.py` | `[bad_form_plan]`, `[bad_chord]`, `[bad_option]` | the custom `stderr` paths; argparse usage errors keep their standard `error:` prefix |
| `package_out.py` | `[missing_file]` | the `SystemExit` message |
| `novelty_check.py` | `[novelty]` | the `SystemExit` message |

Implementation detail: keep `CompileError.msg` raw internally; add a small `tagged_error(err)` helper used when dumping JSON or printing `--check`, so the tag is added exactly once. `tests/test_breath.py:126-127` inspects the internal `msg` and must keep `r:1`; it does not require a tag there. Update:

- `tests/test_check.py:64-65`: expect `[bar_sum] in intro bar 1` and `[bar_sum] in intro bar 2`.
- `tests/test_representable.py:191-196`: check `"[duration]"` and the `DURATION unrepresentable` substring; the clean check must look for the substring, not `startswith("DURATION")`.
- `tests/test_form_plan.py:121`, `tests/test_roundtrip.py:142,307`, `tests/test_intra_bar_chords.py:68`: the old substrings still occur inside the tagged message; add an assertion for the tag to prove the contract.
- New `tests/test_error_tags.py`: one representative failure per script; every **error-message line** matches `^\s*\[[a-z_]+\]` (strip the `  ` indent, the `CHECK FAILED` header and the `ERRORS`/`WARNINGS` labels); a successful compile/inspect/package output contains no `[bad_`/`[missing_`/`[internal]` marker.
- Keep `tests/test_author_fill.py:143` (`--derive-syl needs --intake`) working; argparse is not a runtime data error.

### R4. Remove the `target_profile.json` pointer from SKILL

Replace `SKILL.md:209-211` once with a shorter sentence, for example:

```text
(`references/maqam.md`). `assets/corpus_profile.json` is verbose-only context;
the bands are documented in `references/metrics.md`.
```

This removes the `assets/target_profile.json` pointer, keeps the maqam and corpus pointers, and frees bytes for R1/S1. Do not add a replacement pointer elsewhere in `SKILL.md`.

### Regression map for R

| Test | Expected | Action |
|---|---|---|
| `tests/test_line_plan.py` | green | add the all-lines table test; keep the plan card/legacy tests |
| `tests/test_defaults_golden.py` | green | table is stdout only; intake JSON/skeleton bytes unchanged |
| `tests/test_check.py`, `tests/test_representable.py` | green after R3 | update the two old message assertions |
| `tests/test_roundtrip.py`, `tests/test_intra_bar_chords.py`, `tests/test_form_plan.py`, `tests/test_author_fill.py` | green | add tag/forms assertions; do not change the underlying error codes |
| `tests/test_must_pass_set.py` | green | tags only on failure; liked fixtures are clean |
| `tests/test_integration.py` | green | footprint and card words re-measured |

### Acceptance for R

- The `LINE PLAN` table lists every line once, in order, with section boundaries, and the total equals `totals.lines`.
- Legacy mode keeps the 0.2.15/0.2.16 output and files.
- A `bad_fill` and a `bad_chord` failure each name the accepted forms; a representative failure from every runtime script starts with a bracketed tag; success output has none.
- `grep -n "target_profile.json" SKILL.md` is empty.
- Footprint stays ≤ the 32,605 B limit.

---

## 5. Workstream M: per-maqam default chords (low priority)

### M1. The table

Add one measured entry to `assets/target_profile.json:67`:

```json
"ajam": {
  "harmonic_rhythm_bars": 2,
  "key": "Bb",
  "progression": ["Bb", "Eb", "F", "Gm", "Cm", "Dm", "Bb/F", "F7"],
  "source": "one Ajam run (session 14), final chord set; n=1",
  "why": "A starting order, not a loop. The run settled here after rejecting the transposed generic default; override when the melody calls."
}
```

Keep `kurd` as it is. **Do not invent entries for the other maqams.** There is no measured run for them; the generic default already applies and the principle says not to add a tool for what is not known to err. The table is open for future evidence. This is a plan decision the user may veto (section 11); if the user wants all nine, they must supply the chord sets, and the test/goldens must be planned separately.

### M2. Early notice

- When a maqam-specific entry is used, `intake` already prints
  `CHORDS <n> target chords, <r>-bar rhythm (from <source>)`; the Ajam source
  names the run and `n=1`.
- When a maqam has no entry, change the returned source in
  `resolve_progression` (`intake_lyrics.py:780-789`) from the generic profile
  source to `default (no <maqam> entry)` while keeping the
  `target:` prefix. The existing line then reads
  `CHORDS … (from default (no bayati entry))`, an early notice that the
  progression is not maqam-specific.
- `--progression` still wins and prints `from --progression`; `--generic-progression` still restores the old order. The Ajam entry must not become a template: keep the existing `SKILL.md:44-45` “`ch` is a starting progression, not a fixed loop” sentence (replace it only if it is already there).

### Tests

- New `tests/test_chord_profile.py::test_ajam_uses_its_measured_progression`: build a prompt using the example lyrics with `Maqam Ajam` (a temporary copy of `assets/example_prompt.txt` with the maqam tag replaced); run intake; assert the skeleton's chords are a subset of the Ajam entry, include `Bb`, `Eb`, `F`, `Gm`, `Cm`, `Dm`, `F7`, and the output contains `from` and `n=1` (or the source string). If the example is too short to reach all eight, assert the first four and the subset rather than forcing all eight.
- Rename `test_non_kurd_maqam_keeps_the_generic_order` to `test_maqam_without_an_entry_keeps_the_generic_order`; keep Bayati and add `assertIn("no bayati entry", p.stdout)`.
- `test_kurd_default_uses_the_maqam_progression` stays green; no golden changes. If a golden changes, the Ajam entry leaked into another maqam's lookup; stop.

### Acceptance for M

- An Ajam prompt with the given lyrics gets the Bb-major Ajam set, not the transposed Dm default.
- A maqam with no entry prints the generic-default notice and keeps the generic order.
- Kurd and all goldens are byte-identical.
- No new hard gate or fix-me flag.

---

## 6. Workstream D: duration window floor (user decision; separate CHANGELOG entry)

### D1. The change

- `scripts/lyric_duration.py:45`: `WINDOW_FLOOR_FRACTION = 0.15` (was `0.10`).
- `window()` docstring and the module docstring: replace “90% of the cap” with “85% of the cap”; N = 553 gives `283.97 → 280 / 275 / 230`.
- `SKILL.md:49-50`: replace the formula with
  `floor(0.85 × cap / 10) × 10` and the example `(N=553 → 280/275/230 s)`.
  This is a replace, not an addition.
- `README.md:64-71`: change “accepted window is 250–275 s” to `230–275 s`.
- `references/metrics.md:25-32`: change “min is 90% of the cap” to 85% and
  `N = 553 gives … min 230 s`.
- `references/metrics.md:46`: change `min_floor_frac` from `value 0.10` to
  `value 0.15` (the source is `target_profile.duration_window.min_floor_frac`).
- `assets/target_profile.json` `duration_window.min_floor_frac`: `0.1` →
  `0.15`; update the `why` sentence to 85%.
- `scripts/measure_targets.py` already writes the constant; no code change,
  but rerun it only if the profile is regenerated (it is not needed here).
- Add a **separate** `CHANGELOG.md` subsection under 0.2.17, headed
  “Duration window floor (behaviour change from 0.2.15)”, stating the 15%
  floor, the 230 s minimum at N = 553, and that the user accepted it. Keep it
  separate from the install/stop/table/chord entries.

### D2. Tests and goldens

- `tests/test_lyric_duration.py:65-70`: `window(553)["min_s"] == 230`.
- `:90-110` (`test_share_table_at_112_sung_bars`): the old “15% is rejected”
  assertions are tied to the old 250 s floor. With 230 s, 15% returns
  `16` instrumental bars at 66, 64, 62, 61 and 60, not `None`; the 20% column
  is unchanged (66 → 28). Rewrite this block for the new floor (assert `16`)
  or remove the 15% demonstration and keep the 20% cap test; do not leave a
  false “15% cannot hold” claim in the suite.
- `:120-131` (`test_brief_tempo_wins_and_warns_when_share_is_exceeded`): at
  70 BPM the lower floor now lets the score fit, so the warning disappears.
  Use a tempo that still needs more than 20% non-vocal bars (74 returns a
  warning) or split the test into “70 fits” and “74 warns”.
- `:217-225`: the N = 571 auto-fit now prints `WINDOW 240-285 s`, `min_seconds`
  240, `tempo` 66, predicted seconds 261.8 (verify by running; the exact
  `predicted_seconds` is computed from the grown bars). Keep the `skeleton_bars`
  and `bars_delta` assertions only after checking the actual output; the cap
  bars change from 156 to 160, so `bars_delta` becomes -16.
- `:277`: `vs lyric window 240-285 s`.
- `:295-307`: the over-end synthetic value `max_seconds = 269` no longer flags
  because the new actual is 261.8; set it below the actual (for example 255).
  The under-end case can keep a min above the actual.
- `tests/test_metrics_doc.py` follows the JSON change automatically; keep the
  row and the asset in the same commit.
- **Goldens do not move** (section 0.3). Run `tests/test_defaults_golden.py`
  and require byte-identical output. If it fails, the change leaked outside
  the window path; fix the leak, do not regenerate.
- Run the suite twice; record the new count.

### Acceptance for D

- `window(553)` = 280/275/230; `window(571)` = 290/285/240.
- The N = 571 auto skeleton is inside 240–285 and the inspector prints no
  `DURATION` flag; a synthetic 230 s and 286 s are both flagged.
- All goldens byte-identical; `SKILL.md`, README, metrics and the profile agree.
- The CHANGELOG entry is separate from the other 0.2.17 entries.

---

## 7. Consolidated regression map

| Area | Test | Expected | Action |
|---|---|---|---|
| Install | `tests/test_install.py` (new), `tests/smoke_deployed.py` (new) | green with `abc2midi` | allowlist, forbidden paths, smoke |
| Install | `tests/test_package_out.py`, `tests/test_release_versions.py` | green | unchanged |
| Stop/delivery | `tests/test_must_pass_set.py`, `tests/test_target_compare.py`, `tests/test_line_plan.py`, `tests/test_integration.py` | green after updates | remove suffix/card, re-measure words |
| Line table | `tests/test_line_plan.py` (new all-lines test), `tests/test_defaults_golden.py` | green | table is stdout only; legacy bytes unchanged |
| Errors | `tests/test_check.py`, `tests/test_representable.py`, `tests/test_roundtrip.py`, `tests/test_intra_bar_chords.py`, `tests/test_form_plan.py`, `tests/test_author_fill.py` | green after tag/form assertions | keep codes, add tags |
| Chords | `tests/test_chord_profile.py` | green after Ajam + rename | no golden change |
| Duration | `tests/test_lyric_duration.py`, `tests/test_metrics_doc.py` | fail by design until D1 rewrites them | update expected values; goldens stay |
| Docs | `tests/test_release_versions.py`, `measure_footprint.py` guard | green | version and footprint move together |

Run the full suite twice: `python3 -m pytest -q tests -p no:cacheprovider` and `python3 -m pytest -q tests`. The last commit of each workstream must be green; intermediate commits may be red only for the expected rows above, and the commit message must name them.

---

## 8. Blocked: line-length range (design doc, 0.2.17 item 6)

**Do not implement in 0.2.17.** `docs/archive/design_line_length_range.md` proposes a `meta.line_bars = [3, 6]` range, a new `bad_line_bars` hard gate, and a bayt rule change. It would change default skeleton bytes, the goldens, `craft_checks.py` line-length thresholds and the `bad_verse_bars` behaviour. The five open questions still need the user:

1. Does the upper bound shrink with the meter (6 bars at 2/4, 4 at 4/4) or stay one 3–6 range?
2. Pair total: Option A (variable sadr+ajuz total) or Option B (fixed 8-bar bayt, 3–5 effective)?
3. Short lines: keep a 2-bar exception or make 3 the true floor?
4. Is one global range enough, or is a per-line override needed (and where)?
5. Does the range apply to choruses and form-plan sections with explicit `vocal_bars`, or only verses?

Write a separate plan/release when the user answers. In this release, `PROGRESS.md` may say “S3B still awaits approval”; do not edit the design document's proposal into code.

---

## 9. Order of work and checkpoints

1. **Branch and baseline.** `git fetch`, `git switch -c release/0.2.17` from `main`; install `abcmidi`; run the suite twice; record 209 passed/2 skipped. Put this plan in the first commit as `docs/PLAN_v0.2.17.md`.
2. **I1** install.sh + allowlist + `--list`; **I2** README; **I3** smoke helper, `--smoke` wiring and tests.
3. **S1** stop rule; **S2** default output/tests/docs.
4. **R1** line table; **R2** accepted forms; **R3** tags; **R4** target-profile pointer.
5. **M1** Ajam entry + notice.
6. **D1** duration floor (last code workstream; separate commit and CHANGELOG subsection).
7. **Release:** `VERSION` 0.2.17, `SKILL.md` frontmatter, `CHANGELOG.md` top section, `PROGRESS.md` stage list, `dist/abc-score-writer-0.2.17.zip` and `.skill` byte-identical, tag `v0.2.17-rc1`, push.

**Commit discipline `[observed, from the 0.2.16 plan]`.** One commit per numbered step, message `<step>: <what changed> [suite: green|red:<n> expected, <test>]`; push after every commit. A step that is not pushed is not done. Write a three-line checkpoint into `PROGRESS.md` in the same commit: last finished step, next step, suite result, open questions. A fresh session reads `git log --oneline -20` and `PROGRESS.md`, runs the suite, and continues from the next step; never redo finished steps or start from the baseline.

**If push fails** (no network, expired credential, wrong remote): tell the user immediately, keep committing locally, and after every step create `../abc-score-writer-<step>.bundle` with `git bundle create` (or a working-tree zip) in the shared outputs folder. Never print a token, never write one into a file, a commit message, `PROGRESS.md`, a log or `.git/config`. Never force-push or rewrite pushed history.

**Do not commit** generated run output (`out.zip`, scratch fills, `__pycache__`); keep `.gitignore` as it is. Leave `artifacts_for_v0213/` untracked.

---

## 10. Inputs and environment

| Input | Why | Notes |
|---|---|---|
| This plan | the work order | add it as `docs/PLAN_v0.2.17.md` in the first commit |
| The repository (`https://github.com/akbargherbal/abc_score_composer.git`, `main` = 0.2.16 + docs) | the code and tests | work on `release/0.2.17`; the repository root is the skill folder |
| `docs/TODO_v0.2.17.md` | the outline this plan implements | item 6 stays blocked |
| `docs/archive/PLAN_v0.2.16.md` | the evidence labels and checkpoint pattern | do not reopen its decisions |
| `docs/archive/design_line_length_range.md` | the blocked item's open questions | read, do not implement |
| `abcmidi` (`abc2midi`), `pytest`, `git`, `zip` | suite and packages | `apt-get install abcmidi` or `ABC2MIDI=/path/to/abc2midi`; without it ~34 tests fail and the smoke cannot validate |
| User approval for item 6 only | line-length range | not needed for items 1–5 |

You do **not** need private song packages, the 670-file corpus, `plan_input/`, or an agent log. The Ajam chords and the duration numbers are in this plan/TODO; no private file is required.

---

## 11. Decisions this plan makes (veto before implementation)

1. **Install destination.** `--project` defaults to `.opencode/skills`; `--claude` selects `.claude/skills`; `--global` fixes the old README global commands. The folder name is always `abc-score-writer` because it is the skill ID.
2. **Per-maqam table.** Add only the measured Ajam entry (plus existing Kurd); other maqams keep the generic default and print the no-entry notice. Do not invent nine chord sets.
3. **Stop rule.** Hard gates plus the lyric `DURATION` window; style flags and target deltas are reported, not chased, and `TARGET edited` is reported, not reverted. The two-round style chase is removed. If the user wants `DURATION` demoted to info-only, say so before implementation; that is a separate code change in `print_compact`.
4. **Default output.** Remove the `LINE SHAPE` card and the `TARGET matches profile` suffix from the default success card; keep both under `--verbose` and in JSON.
5. **Duration floor.** 15% under the cap (min 230 at N = 553), accepted by the user; separate CHANGELOG subsection.
6. **Line-length range.** Blocked; no code in 0.2.17.

If the user vetoes 1–5, adjust the plan before the first code commit. Item 6 is the only item that still needs an explicit approval.

---

## 12. Out of scope / will not do

- Script the chasing of advisory numbers; no evidence it improves the sound.
- Add a tool or a table for what an average model already knows.
- Isolate a part of the song from its context; the table shows all lines in order.
- Print the tool or script name in every output for tracing; the command is already in the session, and the marker would cost context on every call and miss agent-written scripts. Only failure tags are printed.
- Per-maqam chord sets without a measured run.
- The line-length range (S3B) and any change to `bar_syllable_ranges`, the bayt rule, or `line_bars_allowed`.
- Changing the legacy `0.371 s/letter` path or the default tempo 74 outside the window.
- Editing `assets/example_fill.json`, `assets/example_blueprint_skeleton.json`, `assets/example_song.abc` or any golden fixture.
- Committing private songs, run output, `out.zip`, `__pycache__`, `artifacts_for_v0213/`.

---

## 13. What this plan does not promise

- That the listener rating rises. No measured gap is proven to cause the rating; the user will not run listening tests.
- That a live agent discovers the installed skill. The install test proves the files, the ID and the deployed scripts; one manual README run is the discovery check.
- That the line table replaces `intake.json` for every future need. The table is additive until a run proves the fields are sufficient; the JSON stays the source.
- That the Ajam chords are a validated target. They are one run's final set (`n=1`) and a starting order, not a template.
