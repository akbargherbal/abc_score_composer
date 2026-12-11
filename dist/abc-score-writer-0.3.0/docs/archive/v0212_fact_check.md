# Fact-check plan: claims about `score.abc` and the abc-score-writer 0.2.12 checker

## Role and rules

You are an auditor. Your job is to confirm or refute claims, not to fix anything.

1. **Use two independent methods** for every numeric claim. Method A is the skill's own scripts, which can share the bug under test. Method B is your own code, or a different tool such as `mido` or `music21` on the `abc2midi` output.
2. **Work on a pristine copy.** Unzip `abc-score-writer-0_2_12.zip` fresh. Keep any experimental patch in a separate copy and diff it against the pristine one.
3. **Try to refute each claim.** Write down what result would prove it wrong before you run the check.
4. **Record evidence.** For each claim give the exact command, the raw output, and the file and line of any code you relied on.
5. **Give each claim one verdict:** `CONFIRMED` (both methods agree), `REFUTED`, `PARTIAL` (say what holds), or `UNDETERMINED` (say what is missing).
6. **Keep three things apart:** what was measured, what the code does, and what is interpretation (how it sounds, what the rule is meant to do). Interpretation can be `UNDETERMINED` at best.
7. **Do not write a fix plan.** Stop at the report.

## Claims to verify

**A. Reproduction of the baseline**

- **C1.** On the pristine skill, `validate_and_inspect.py score.abc` reports 0 errors and 0 warnings from abc2midi, and `--strict` exits 0.
- **C2.** The craft flags are exactly these: verse "41 bars" and "49 bars" not whole bayts, and "line lengths [1, 3] outside [2, 4]". The target delta is "chords 4.00 < 4.50". The diagnostics are the 12.98 s longest run and "chorus is not above the verse".

**B. Structure of the score**

- **C3.** The Vocal voice has 164 bars totalling 324 quarter-note beats, and exactly four bars (1-based 20, 51, 71 and 129) are in 1/4. Each holds one beat. The Ins voice has matching bars. Confirm that `start_bar` and any bar number I quoted is 1-based and not 0-based.
- **C4.** The sections are intro 9, verse 12, intro 8, verse 41, chorus 14, verse 49, interlude 31 bars, with the `start_bar` values 1, 10, 22, 30, 71, 85 and 134. Check them against the `% verse`, `% chorus` and `% intro` comments in the file. Check whether the first chorus bar is the 1/4 bar at 71.
- **C5.** Excluding bars whose meter differs from 2/4, the verses count 11, 40 and 48 bars. Verse 1 consists of 4 + 4 + 2 sung bars, one 1-beat break bar and one 2-beat rest bar.

**C. Line lengths and checker behaviour**

- **C6.** The 1-bar "lines" are at source lines 30, 71, 76, 105 and 174. Four of them are the 1/4 bars. Line 71 is a single 2-beat bar with 4 notes. The one 3-bar line is source line 99 (1-based bars 68–70, 6 beats, 11 notes).
- **C7.** `derive_line_map` groups bars by _source line number_, and the code comments say source line breaks in external ABC are a "transcription artefact". Check how many vocal source lines the file has (I counted 33) against the 24 Arabic lyric lines, and whether any source-line break coincides with a hemistich boundary. This decides whether a "3-bar line" means anything. I called it "probably deliberate", and that is `UNDETERMINED` until you check.
- **C14.** The "cadence misses 0" and "breath misses 0" results are vacuous on a bare ABC. In `craft_checks.py`, `role_entries` keeps only lines with a `role`, and `derive_line_map` sets `role = None`. If so, those checks never ran on this file, and my earlier listing of them as passes was wrong.

**D. The prototype patch**

- **C8.** With bars of a different meter excluded from the verse-bar count and the line-length count, the verse flags disappear for verses 2 and 3, and two flags remain (verse 1 at 11 bars, line lengths [1, 3]). On the pristine copy the full test suite gives 170 tests with 2 skipped. Run it again on the patched copy and compare the exact counts.
- **C9.** The patch still flags `07-score`, `11-score` and `16-score`, and leaves `excellent` unchanged. Run each fixture through the inspector with `--json` before and after, and diff the `craft.flags` lists.
- **C10.** In the fixtures, the verse-bar check is the _only_ structural discriminator between the bad scores and `excellent`. Test this by ablation: disable each craft check in turn and record which fixtures stop being flagged.
- **C11.** My account of last session's gating patch (flags only when a compiler report exists) is that it breaks `test_roundtrip.py::test_craft_separates_good_from_bad_fixtures`. This comes only from the transcript. Reproduce it on a separate copy or mark it `UNDETERMINED`.

**E. Calibration claims**

- **C12.** The 4.5 chord floor flags `excellent.txt`, which has 0 chord symbols and prints "chords 0.00 < 4.50". Read `assets/target_profile.json` and `assets/PROVENANCE.md` for what the 4.5 is derived from. I claimed it comes from "four files of one poem" and that it is a four-file minimum lowered 25%. Check both statements against the files, not the transcript.
- **C13.** The chorus-lift rule allows a lift by median, peak or density, while the inspector only demands the median. Find the rule text in `SKILL.md`, `references/` and the code. Independently compute the verse and chorus vocal median (I got 74 and 69 MIDI) and the peaks.

**F. Duration and pace**

- **C15.** Count the Arabic letters in the lyrics the same way as `lyric_duration.arabic_letters`, and again with your own Unicode rule. I got 507 from the 24 Arabic lines, including the intro and outro lines. Note which lyric lines have no sung notes in the ABC: the intro lyrics fall in 17 vocal-free bars, and the outro lines fall in a 3-bar vocal-free tail. State whether that makes 507 too high, too low or neither as the input to the cap.
- **C16.** Cap = 0.371 × N = 188.1 s, +10% = 206.9 s, and the p90, p95 and p97.5 bounds are 260.2, 269.6 and 279.1 s. Check against `lyric_duration.py`.
- **C17.** The score's length is 218.4 s. Method A is 324 beats × 60 / 89. Method B is `abc2midi` to a MIDI file, then read its total length and tempo events. Confirm that the inline `M:1/4` bars do not change the quarter-note tempo. Also measure the vocal-free stretches (I got 22.9 s of intro and 41.8 s of interlude), and the sung time alone.
- **C18.** `DURATION` runs only when a compile report exists (`validate_and_inspect.py`, around lines 568–590). It compares total beats at the written tempo with the cap and flags more than 10% over. Confirm this from the code, and confirm that the p95 bound is printed but never used to flag anything.
- **C19.** The 0.371 s/letter figure is described in the code as the pace of a single control take. Check the docstring and docs for what they say about sample size. Anything that needs the external arabmaqamrock repository is `UNDETERMINED` unless it's reachable.
- **C20.** Pace is 1.69 syl/s, inside 1.51–2.51, but the inspector says the syllable counts are "from estimated". Count syllables independently from the vowelled lines (the skill says counts are exact only for fully vocalised lines), and recompute the pace.

**G. Needs the user, not the sandbox**

- **C21.** The ABC's tempo (89 BPM, from SheetSage) matches the real audio. This can't be checked without the audio's actual length. Report it as `UNDETERMINED: needs user input`, and list exactly what to ask for.
- **C22.** "The song isn't long and doesn't feel slow" is the user's judgment. Don't test it.

## Deliverable

A single report with:

1. A table with these columns: claim ID, verdict, one-line evidence, and where it differs from what I said.
2. A list of every statement of mine that turned out wrong or unsupported, with the correction.
3. A list of items that still need the user.
4. Which claims are safe to build a fix plan on. The bar is `CONFIRMED` by both methods, and for C8–C10 on a pristine copy and a patched copy.

Do not propose or apply fixes.

---
