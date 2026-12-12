# Review — the 0.3.6 feedback report

**Date:** 2026-12-12
**Reviewed:** `/content/abc-score-writer 0.3.6 Feedback Report and Proposed Fixes.md`
**Package checked:** `dist/abc-score-writer-0.3.6.skill` and the live tree at
`0de0cac`.
**Method:** every finding was matched to the code or the reference page that
owns the behaviour. Three findings were reproduced: F1 and F7 with the shipped
fixtures, F12 with the suite. Where a claim rests on one run and cannot be
reproduced, it is marked.

The report is sound. Every finding points at a real mismatch or a real gap.
Five things needed correction or a sharper answer, and they are listed first.

## 1. What the review changed

1. **F1 is worse than reported.** `docs/archive/E2E_0.3.6.md` §3 says intake
   "laid out as 3 sung bars and 1 answer bar per line". Intake does not do
   that. The run in that log must have hand-set the skeleton, but the sentence
   reads as tool output. The 0.3.7 plan corrects the log with a dated note.
2. **F3's fallback alone is not enough.** `lyrics_working.txt` is a required
   package slot (`package_out.py` slot 01). A fallback in `check_lyrics.py`
   would only move the failure to packaging. The fix must create the file.
3. **F5's counterpoint puzzle is solved.** The card counts *eligible* sections:
   non-final, at least eight sung bars, with instrument notes. The read-back
   counts *every* section with an instrument line. `2 section(s)` and
   `6 of 6` can both be true. It is a wording problem, not a data bug.
4. **F7 is verified, not inferred.** The shipped `example_craft` has answer
   bars after `chorus.L2` and `outro.L2`. Both have `end_rest: 0.0`; the
   read-back says 4 of 6 lines end with a rest while the phrasing gate passes.
   The mechanism is confirmed.
5. **A new finding: the suite needs `abc2midi` (F12).** On this VM, without
   the binary, 17 tests fail: 16 in `test_must_pass_set` because the soft
   `NOTATION not checked` line is not allowed, and one fail-card word count in
   `test_integration`. A missing binary is supposed to be soft, so the suite
   contradicts the product. 0.3.7 fixes the tests.

## 2. Finding-by-finding verdict

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| F1 | The 3+1 line is documented but intake does not build it | **Verified, reproduced** | Reproduced on `tests/fixtures/review_0_3_4`: a 32-bar section with 24 vocal bars and 8 lines gets 4 bars per line. No answer bar. `intake_lyrics.py` splits by syllable share; no option reserves one. |
| F2 | §4 and §5 give conflicting intake commands | **Verified** | `SKILL.md` §5 ends `--strict-density`; §4 says a compressed run needs `--allow-dense`. The same conflict is in `agents/composer.md` step 5. |
| F3 | `lyrics_working.txt` is never created by the loop | **Verified, with correction** | `check_lyrics.py` requires it; `paper.py` falls back to `lyrics.txt`; no step creates it. But `package_out.py` requires it as slot 01, so a fallback alone is not a fix. |
| F4 | The hook "changed tail" rule exists only in code | **Verified** | `validate_and_inspect.py` builds the hook tail from `_bar_rhythm`, which is event type and duration only. `paper.md` and `gates.md` use "changed tail or pitch" for a different check. |
| F5 | Plan measures are under-specified | **Verified, counterpoint explained** | `_mean_pitch` is an unweighted note mean, tolerance ±2 semitones. The read-back prints the count of returning cells as "return(s)". The counterpoint card and read-back use different denominators (see §3). |
| F6 | `song_budget.py` is silent on a compressed song | **Verified** | `tempo_table` uses `scan_bars(scan)` only. There is no `--bars`. The card cannot answer "what does 96 bars give?". |
| F7 | Read-back says no line ends with a rest while phrasing passes | **Verified, reproduced** | `end_rest` is measured inside the line's last sung bar. The answer bar has no line id. In `example_craft`, `chorus.L2` and `outro.L2` have a full-bar answer bar but `end_rest: 0.0`, so they are not counted. |
| F8 | The melisma target can be hit by decoration | **Verified** | `melisma_rate` is total vocal notes ÷ total syllables. `prosody_weight.py` heavy marks are not used by the metric. `references/inputs.md` §6 even says ornamenting a few line ends can reach the target. |
| F9 | The ledger cannot record terms carried by parameters | **Verified** | `adapted` needs a `target`, and only four target keys exist. A term carried by the maqam or the language has no honest row. |
| F10 | The compose, patch, fill, merge chain ran twice | **Verified** | `author_fill.py --merge` exists and keeps `ins`/`ch`/`syl`/meta. `SKILL.md` §5 never mentions it. |
| F11 | Environment wording is loose | **Verified** | `packaging/claude/environment.md` says "the folder the environment provides" and only `present_files`. It does not name `/mnt/user-data/outputs`, does not mention `SendUserFile`, and does not say where `song.abc` is delivered. |
| F12 | The suite fails when `abc2midi` is missing | **Verified, new** | Without the binary: 484 passed, 17 failed, 7 skipped. 16 failures are `test_must_pass_set` refusing the soft `NOTATION not checked` line; one is the fail-card word count in `test_integration`. The 0.3.6 `PROGRESS.md` records 488 passed and 4 skipped with the binary. |

## 3. Notes on the verdicts

### F1 — the 3+1 gap

The reproduction command and result:

```text
section 32 bars, 24 vocal bars, 8 lines of 14 syllables
intake -> 4 bars per line, every bar carries a syl range
```

The code comment in `intake_lyrics.py` says it plainly: "Split the vocal bars
across the lyric lines by syllable share." `--allow-dense` records a reason; it
does not change the layout.

The report's recommendation is right: the real option is 0.4.0 work, and 0.3.7
can only tell the truth and show the hand step.

### F3 — why the file must exist

The report says "either add the copy or give the fallback". The copy is the
correct half. `package_out.py` refuses to build without slot 01, so a fallback
would let the run reach the last step and fail there instead of at the words
step. The plan adds the copy and makes the error name it. It does not add the
fallback.

### F5 — the counterpoint numbers

`craft_checks.py` counts a section for the counterpoint gate only when it is
not the last section, has at least eight sung bars, and has an instrument note.
The card prints that eligible count. The read-back (`paper.py`
`_readback_text`, "second_line") counts every section with an instrument note.
So the two numbers answer different questions. Both can be true. The fix is to
name the denominator in each place, not to change the gate.

### F7 — what the example proves

`assets/example_craft_blueprint_skeleton.json` has an empty `syl` bar after
each line. Compiled and measured:

```text
verse_1.L1 end_bar 8  end_rest 0.75
verse_1.L2 end_bar 12 end_rest 1.00
chorus.L1  end_bar 19 end_rest 0.75
chorus.L2  end_bar 23 end_rest 0.00   <- answer bar at 24
outro.L1   end_bar 28 end_rest 0.75
outro.L2   end_bar 31 end_rest 0.00   <- answer bar at 32
read_back stop: 4 of 6 lines end with a rest
phrasing: PASS, 2 full-bar rests in 2 sung sections
```

The owner-facing sentence and the gate disagree. Counting the answer bar fixes
the sentence without touching the gate.

### F8 — the page invites the workaround

The metric is as reported. One extra fact: `references/inputs.md` §6 says
"Ornamenting a few line ends can reach the target; you do not need a note on
every syllable." That sentence is the workaround in writing. 0.3.7 should
remove it. The target-adaptation guidance stays in 0.4.0, as the report says.

### F12 — the suite makes a soft rule hard

The product rule from 0.3.6 is: `abc2midi` absent is soft; present and
reporting a problem is hard. The test suite does not agree. In
`tests/test_must_pass_set.py`, the card-lines check allows only `VOCAL range`,
`DURATION` and `CRAFT not checked`; the new `NOTATION not checked (abc2midi
missing)` line is rejected. In `tests/test_integration.py`, the fail-card word
count expects a card that can only exist when the binary is present.

This is a test bug, not a skill bug. 0.3.7 allows the soft line and skips the
fail-card count when no binary is found. The suite then proves the soft rule
instead of contradicting it.

### Quality observations

- **Nahawand.** `references/maqam.md` documents Nahawand as
  `1 2 b3 4 5 b6 b7` — natural minor, with no raised seventh. Huzam is the
  raised-seventh row. The agent's setting matched the page. There is no gap to
  fix here.
- **Heavy syllables and uniform rhythm.** These are real single-run
  impressions, but they are design work. They stay out of 0.3.7.
- **The second melismatic example.** The report calls it the highest-leverage
  quality change. It is a 0.4.0 item, because it should be written beside the
  adapted-target guidance.

## 4. What is still not proved

- The exact `0 of 24` count in F7 is one run. The mechanism is reproduced; the
  number is not.
- The report is one run by one agent. The documentation mismatches are
  reproducible by reading or by the fixtures. The quality observations are
  single-run impressions.
- The warning threshold (one beat per syllable) is a starting point, not a
  measured band. The plan keeps it as a printed warning, never a gate.

## 5. Release mapping

| Release | Findings |
|---|---|
| 0.3.7 | F1 stopgap, F2, F3, F4, F5 docs and wording, F6, F7, F10, F11, F12, the decoration sentence from F8 |
| 0.4.0 | F1 intake option, F9 `carried_by`, F8 target adaptation, a second melismatic example |
| Later | Report-only multi-note and heavy-syllable lines; any melisma metric redesign |

See `docs/PLAN_0.3.7.md`.
