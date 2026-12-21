# Bug report: lyric bar-budget spiral in 0.3.2

- **Component:** `paper.py`, `intake_lyrics.py`, `SKILL.md`
- **Status:** Fixed on `release/0.3.2`; artifacts rebuilt
- **Severity:** High. The compose stage could loop for half an hour and burn
  more than 100k tokens without producing a score.
- **Date:** 2026-12-11
- **Filed from:** the owner's Antara session in `/content/test_abc_01`

## Summary

The form plan set the bar budget before anything measured the words. When a
plan gave a section fewer bars than its lyrics needed, `intake_lyrics.py`
squeezed the lines into that budget. The skeleton then carried `syl` ranges the
words could not fit. `author_fill.py` reported bar-sum and syllable errors on
every attempt, and the agent patched one bar at a time without ever fixing the
plan. The loop had no exit because the plan could not hold the words.

The fix measures the words first, grows an under-budgeted plan automatically,
and mirrors the correction into `shape.json`. A missing or stale scan can no
longer pass silently.

## What the owner saw

A normal compose run went like this:

1. The composer wrote `shape.json` and `form_plan.json` with plausible bar
   counts.
2. `intake_lyrics.py` accepted the plan and wrote a skeleton.
3. `author_fill.py` reported bar-sum and `syl` mismatches.
4. The agent changed one bar, recompiled, got new mismatches, and repeated.

In the filed session, Verse 1 needed about 40 bars and the plan gave it 24.
The run reached the delivery stage only after the skill was patched by hand.

## Verified reproduction

Using the previous 0.3.2 build, with a six-line verse (14–15 syllables per
line) and a shape that budgets eight bars:

```text
$ python3 paper.py form-plan song
[paper] form plan: 1 sections -> form_plan.json        # exit 0, no warning

$ python3 intake_lyrics.py --in lyrics.txt \
    -o intake.json --skeleton sk.json --form-plan form_plan.json
...
[density] verse_1.L1: 14 syllables in 1 bar(s); budget is 4 bars
...
SECTIONS 1  LINES 6  SYLLABLES 86  EST_BARS 8
SKELETON sk.json
                                                       # exit 0, compressed
```

The scan says each line needs four bars, so the verse needs 24. The released
`form-plan` wrote the plan unchanged, and intake squeezed five lines into one
bar and the sixth into three. The skeleton's `syl` ranges were then
unsatisfiable by any fill.

## Root cause

Two inputs that must agree were never compared:

| Input | Written by | Holds |
|---|---|---|
| `form_plan.vocal_bars` | shape / composer | the bar budget |
| scan `est_bars` | `intake_lyrics.py --scan` | the bars the words need |

`form-plan` copied the shape's bar counts without reading the scan. Intake
could only warn after the fact. Nothing forced the plan and the words to agree
before the skeleton existed.

### Contributing problems

1. **The plan could be under-budgeted.** `form-plan` blessed whatever bar
   count the shape carried.
2. **The scan could be stale or missing.** Nothing re-measured the words at
   plan time, so a scan from an earlier layout could be trusted.
3. **Section matching was fragile.** Shape ids such as `verse1` did not match
   scan keys such as `verse_1`, and creative names such as `Opening` matched
   nothing. A check keyed on the raw id silently did nothing.
4. **A section could own words but budget zero vocal bars.** This was seen on
   an `intro`, and it also led to compression.

### Correction to the filed report

The agent's report says `--strict-density` returned exit code `0` on the
non-JSON path. That is not true of the previous 0.3.2 build. The non-JSON path
already ended with `return 1 if density.get("errors") else 0`, and the
reproduction above confirms exit code `1`.

The strict check was not the missing guard. The real gap was that an
under-budgeted plan was allowed to exist and to produce a skeleton. An agent
could avoid strict mode, or raise the bars but stay under the scan's need, and
the loop would continue. The fix therefore removes the bad plan instead of
relying on a later warning.

## The fix

### `paper.py`

- **New `scan-lyrics` command.** It scans the words and writes
  `lyrics_scan.json`. It reads `lyrics_working.txt` once that file exists,
  because its section tags are the ones the shape uses; before layout it reads
  `lyrics.txt`.
- **`form-plan` re-scans first.** It never reuses an old scan, so a missing or
  stale scan cannot under-budget the plan.
- **Auto-fit and sync-back.** If a section's `vocal_bars` fall below the
  scanned need (with a 10% tolerance), `form-plan` grows them to fit, adds the
  difference to `bars`, writes the same correction into `shape.json`, and
  prints each change. `paper.py check` stays consistent because both files
  move together.
- **More robust section matching.** It tries `source`, `id`, then `name`,
  normalizing punctuation and underscores (`verse1` matches `verse_1` and
  `Verse 1`). It falls back to the section `kind` when exactly one scan
  section names that kind, which covers creative names.
- **Warnings for the two remaining traps.** It warns when a section matches
  lyric words but budgets `vocal_bars: 0` (unless it is a `copy_from` repeat),
  and when a vocal section matches no scan section at all.

### `intake_lyrics.py`

- The strict-density exit code is read once into `has_errors` and used by
  every output path, so the JSON and text paths cannot drift apart. This is a
  clarity change; the previous build already returned `1` in both paths.

### `SKILL.md`

- The pipeline order is now **scan → shape → form-plan → words → write**.
- The shape section tells the composer to scan first and trust `est_bars`
  over a guessed bar count.
- The form-plan section documents the re-scan, the auto-fit, the sync-back
  and the printed changes.

### Tests

`tests/test_lyric_budget.py` adds nine regression tests:

- `scan-lyrics` writes a real per-line budget;
- an eight-bar verse grows to 24 and both JSON files carry the correction;
- a second `form-plan` run is quiet and idempotent;
- matching by `name` when `id` differs;
- matching by `kind` for a creative name;
- `lyrics_working.txt` is preferred over `lyrics.txt`;
- a section that owns words but budgets zero vocal bars warns;
- an unmatched vocal section warns;
- shrinking the fitted plan by hand makes strict intake exit `1`.

## New pipeline

```bash
python3 <skill>/scripts/paper.py scan-lyrics <song-dir>   # measure words
# ... write shape.json using the scan's est_bars ...
python3 <skill>/scripts/paper.py form-plan <song-dir>     # re-scans + fits bars
python3 <skill>/scripts/intake_lyrics.py --in lyrics_working.txt \
  -o intake.json --skeleton blueprint_skeleton.json \
  --form-plan form_plan.json --brief brief.json --strict-density
```

If the shape is short, `form-plan` prints the correction:

```text
[form-plan] verse1: vocal_bars 8 -> 24 (+16 bars) to fit lyrics
```

If a hand-shrunk plan survives, strict intake exits `1` and names every
compressed line.

## Evidence from the fixed Antara run

The run in `/content/test_abc_01/songs/antara-20261211-200033` finished with
state `done`. Its 28 lyric lines and 385 syllables produced these scan needs:

| Section | Scan need | Plan |
|---|---|---|
| Intro | 10 | 10 |
| Verse 1 | 40 | 40 |
| Verse 2 | 40 | 41 |
| Verse 3 | 38 | 39 |
| Outro | 8 | 8 |

Intake reported no density warnings or errors, the score is 147 bars, and
`status.json` shows the run took about 11 minutes.

## Merge notes

- **Behavior change:** `form-plan` now rewrites `shape.json` when it grows a
  section. This is intentional so `paper.py check` stays consistent. Expect a
  previously under-budgeted `shape.json` to gain bars.
- **New artifact:** `lyrics_scan.json` is written or refreshed by both
  `scan-lyrics` and `form-plan`. It already has package slot `05`.
- **Schema:** form-plan sections may now carry a `name` field used for
  matching. It is additive; existing readers ignore it.
- **No corpus or music-theory change.** This is a workflow and validation fix.

## Not addressed

The skill's five upstream quality tests (phrasing stop, tessitura change,
return-changed, counterpoint, identifiable climax) live at the brief and shape
level and were not changed. This report covers only the bar-budget bug that
caused the token spiral.

## Rollback

The 0.3.2 artifacts are rebuilt from this branch. To roll back to the buggy
behavior, restore `paper.py`, `intake_lyrics.py` and `SKILL.md` from the
previous 0.3.2 build. Doing so reintroduces silent compression. Also delete any
`lyrics_scan.json` files, because the older `paper.py` did not read them.
