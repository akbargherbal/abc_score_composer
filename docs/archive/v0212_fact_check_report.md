# Fact-check report: `score.abc` and abc-score-writer 0.2.12

Scope: verify claims C1–C22 in `docs/v0212_fact_check.md`. No fixes are proposed here.

## Setup and method

- Pristine source: `/tmp/opencode/fc/pristine/abc-score-writer` (unzipped from `dist/abc-score-writer-0.2.12.zip`, `VERSION` = 0.2.12).
- An experimental patch lives in a separate copy (`/tmp/opencode/fc/patched`, `/tmp/opencode/fc/gating`) and is diffed against pristine.
- Method A = the skill's own scripts. Method B = an independent ABC parser (`/tmp/opencode/fc/audit/abc_independent.py`) plus `abc2midi` 4.88 MIDI and a raw MIDI reader (tempo/tick math; `music21` agrees).
- `abc2midi` was installed for this audit (`abc2midi 4.88 February 22 2024`).
- Run the suite: `python3 -m pytest -q` → `168 passed, 2 skipped` (170 collected) on **both** pristine and patched copies.

Verdict scale: `CONFIRMED`, `PARTIAL`, `REFUTED`, `UNDETERMINED`.

## At a glance

- **Verdicts:** 15 `CONFIRMED`, 5 `PARTIAL` (C5, C7, C10, C13, C17), 1 `UNDETERMINED` (C21), 1 not tested (C22).
- **Safe to build on:** the structural baseline (C1–C4, C6, C14), the calibration numbers (C12, C16, C19), the duration gate and pace (C18, C20), the checker output (C2), and the prototype patch (C8, C9 — checked on pristine **and** patched copies).
- **Numbers hold, wording does not:** C5 (verse-1 shape), C10 ("only" discriminator), C13 ("only median"), C15 (507 is the right count but too high as a cap input), C17 ("vocal-free stretches" are section totals).
- **Only blocking item:** C21 needs the real audio (or exact duration) and confirmation of the 89 BPM match. The C7 hemistich question is optional.
- **Biggest corrections:** see §2. The main ones are the verse-1 bar layout (two full rests, not one), the "170 tests" count (168 passed / 2 skipped), the median-only chorus claim, and the vocal-free durations.

## 1. Verdict table

| Claim | Verdict | One-line evidence | Where it differs from what you said |
|---|---|---|---|
| **C1** | `CONFIRMED` | `validate_and_inspect.py score.abc --strict` exits 0; abc2midi `0 errors, 0 warnings`; `ok: true`. | None. |
| **C2** | `CONFIRMED` | Exactly 3 craft flags (verse 41, verse 49, line lengths `[1, 3]`); target delta `chords 4.00 < 4.50`; exactly the two diagnostics. | None. |
| **C3** | `CONFIRMED` | Vocal 164 bars / 324 quarter beats; 1/4 bars at 1-based 20, 51, 71, 129, each 1.0 beat; Ins identical; `start_bar` = `sb["start"] + 1` (`validate_and_inspect.py:343`). | None. |
| **C4** | `CONFIRMED` | Sections `intro 9@1, verse 12@10, intro 8@22, verse 41@30, chorus 14@71, verse 49@85, interlude 31@134`; first chorus bar 71 is a 1/4 bar; `%` comments at physical lines 9, 22, 47, 56, 109, 134, 191. | None. |
| **C5** | `PARTIAL` | `11, 40, 48` 2/4 verse bars are correct. | The verse-1 breakdown is wrong. Verse 1 (bars 10–21) has **9** 2/4 bars with notes, a 1/4 break bar at 20 (1 beat, 2 notes), and **two** full 2-beat rest bars at **15 and 21** (bar 10 also opens with a 1-beat rest), not "4+4+2 sung bars, one 1-beat break, one 2-beat rest". |
| **C6** | `CONFIRMED` | 1-bar groups: `line_30→bar20 (1/4)`, `line_71→bar50 (2/4, 4 notes)`, `line_76→bar51 (1/4)`, `line_105→bar71 (1/4)`, `line_174→bar129 (1/4)`; 3-bar group `line_99→bars 68–70` (6 beats, 11 notes). | None, but parser `line_N` = physical file line **−8** (physical 38, 79, 84, 113, 182; 3-bar line physical 107). |
| **C7** | `PARTIAL` | `derive_line_map` groups by `(section, line)`; comment calls source-line breaks a "transcription artefact" (`craft_checks.py:229`); 33 verse/chorus groups vs 24 Arabic lyric lines. | Whether any break coincides with a hemistich boundary is `UNDETERMINED`: there are no `w:` lines or timing map. "33" is the verse+chorus group count; total groups = 38 (all with notes). "Probably deliberate" cannot be checked. |
| **C14** | `CONFIRMED` | `derive_line_map` sets `"role": None`; `role_entries = [r for r in lyric_lines if r.get("role")]` (`craft_checks.py:239`) is empty; JSON `breath_misses=0`, `cadence_misses=0` are vacuous. | None. |
| **C8** | `CONFIRMED` | Patched inspector on `score.abc` leaves exactly `verse has 11 bars…` + `line lengths [1, 3]…`; verses 2/3 flags gone. Suite `168 passed, 2 skipped` on pristine **and** patched. | "170 tests with 2 skipped" is loose: 170 **collected**, 168 **passed**, 2 skipped. Patch result is exactly as claimed. |
| **C9** | `CONFIRMED` | `craft.flags` before = after for all four fixtures: `excellent` unchanged (only long-note advisory), `07/11/16` still flagged. The patch is a no-op on the 4/4 fixtures (no odd-meter bars). | None. |
| **C10** | `PARTIAL` | Ablation (structural = all checks except long-note): baseline `07={verse-bar}`, `11={verse-bar,line-length}`, `16={verse-bar,line-length}`, `excellent={}`. Disabling verse-bar clears 07 but leaves 11 and 16 flagged by line-length. | "Verse-bar is the **only** structural discriminator" is false. It is the only one for `07-score`; `line-length` independently discriminates `11-score` and `16-score`. |
| **C11** | `CONFIRMED` | Gating patch (`flag()` returns when `compiler_report is None`) makes `test_craft_separates_good_from_bad_fixtures` fail: `AssertionError: [] is not true : 07-score.txt`. | None (reproduced on a separate copy). |
| **C12** | `CONFIRMED` | `excellent.txt` has `chord_distinct=0` → `chords 0.00 < 4.50`; profile `chord_distinct_min.min=4.5` with values `8,6,7,7` (min 6 × 0.75 = 4.5); `why` says "Four-file minimum lowered 25%"; `PROVENANCE.md` says four LoRA transcriptions of the same 28-line poem. | None. |
| **C13** | `PARTIAL` | Verse/chorus median 74/69 and peak 82/74 agree in Method A and Method B; rule text (`vocal_craft.md:164`, `SKILL.md:174`) allows median, peak, tessitura or density. | "The inspector only demands the median" is inaccurate: the **active** diagnostic accepts **peak OR density** (not tessitura; `validate_and_inspect.py:873–882`). Only the dormant target path (`:826`, needs a compile report) is median-only. |
| **C15** | `CONFIRMED` | `arabic_letters` = **507**; own Unicode rule (Arabic block, category `Lo`, excluding tatweel) = **507** (`L*`/range-with-tatweel gives 508). | The count is right, but as a cap input **507 is too high**: intro (2 lines, 46 letters) and outro (2 lines, 42 letters) = 88 letters (~17%) fall in vocal-free regions (intro bars 1–9 fully, second intro 8-bar block has 1 note; outro in the 3-bar tail 162–164). |
| **C16** | `CONFIRMED` | N=507: cap **188.10 s**, +10% **206.91 s**, p90 **260.19 s**, p95 **269.59 s**, p97.5 **279.11 s** (`lyric_duration.py`). | None. |
| **C17** | `PARTIAL` | Length 218.43 s: Method A `324×60/89`; Method B MIDI division 480, max tick 155546 = 324.054 QL = 218.46 s; one tempo meta at tick 0 (674157 µs = 89.0 BPM); `M:1/4` did not change tempo. Sung span 201.91 s. | "22.9 s of intro and 41.8 s of interlude" are **section totals**, not vocal-free stretches. Fully vocal-free runs: bars 1–9 (12.13 s), 21–28 (10.79 s), 134–145 (16.18 s), 162–164 (4.04 s). The interlude has vocal notes in 15 of 31 bars. |
| **C18** | `CONFIRMED` | Gate at `validate_and_inspect.py:573` (`if comp_report and comp_report.get("duration")`); `actual_s = total_beats*60/Q`; `ok = deviation <= 0.10`; p95 printed only, at `:1127`. | None. |
| **C19** | `CONFIRMED` | Docstring: "This is the pace of the control take" (`lyric_duration.py:10–12`); `arabmaqamrock` report shows a single control take `abc_cfg15`, 557 letters, 206.6 s sung, 0.371 s/letter, a different song. | None. Sample size is n=1 control take. |
| **C20** | `CONFIRMED` | Inspector pace 1.69 syl/s (est. 341 syllables / 201.91 s), inside 1.51–2.51; lyric-based count 342 (skill) or 353 (own rule) → 1.69–1.75, still inside the band. | Inspector source is `estimated` (443 notes / 1.301 notes-per-syllable = 341), not the lyric text; the exact count is ~342–353, a ≤3.5% pace difference. |
| **C21** | `UNDETERMINED` | Cannot be checked without the real audio. | Needs user input; see §3. |
| **C22** | not tested | Explicit instruction not to test the user's judgment claim. | — |

## 2. Statements that were wrong or unsupported

1. **C5, verse-1 shape.** "4 + 4 + 2 sung bars, one 1-beat break bar and one 2-beat rest bar" is wrong. Measured (bars 10–21): 9 2/4 bars carry notes; bar 20 is the single 1/4 break bar (1 beat, 2 notes); bars 15 and 21 are **both** full 2-beat rest bars; bar 10 opens with a 1-beat rest. Correction: 9 sung 2/4 bars + one 1/4 break + two full-beat rest bars.
2. **C8, suite count.** "170 tests with 2 skipped" should be "170 collected: 168 passed, 2 skipped." The patched copy gives the identical result.
3. **C13, "only the median".** The active chorus diagnostic accepts a **peak or density** lift (`validate_and_inspect.py:873–882`). Only the compile-report target check (`:826`) is median-only, and that path does not run on a bare ABC (`targets` is empty).
4. **C17, "vocal-free stretches".** The 22.9 s and 41.8 s figures are whole-section durations. The score's real vocal-free runs are 12.13 s (bars 1–9), 10.79 s (bars 21–28), 16.18 s (bars 134–145) and 4.04 s (bars 162–164); the interlude contains 48 vocal notes in 15 bars.
5. **C10, "only structural discriminator".** True for `07-score` only. `line-length` independently flags `11-score` and `16-score`, so the verse-bar check is not the sole structural discriminator.
6. **C15, 507 as the cap input.** 507 is the correct letter count, but it is **too high** for the duration cap as used: 88 of those letters (intro 46 + outro 42) belong to lines with no sung notes in the ABC.
7. **C7, "33 vocal source lines".** 33 is the verse+chorus line-group count. The full `derive_line_map` has 38 groups (all with notes), and none of the source-line breaks can be tied to a hemistich because the ABC has no lyric alignment.

## 3. Items that still need the user

- **C21 (only blocking item).** Please provide either:
  1. the real audio file, or
  2. its exact total duration in seconds, plus
  3. confirmation that the recording is at 89 BPM / matches the SheetSage tempo, and
  4. which quantity to compare: total score length 218.43 s, or sung span 201.91 s.
  Without this, the "89 BPM matches the real audio" claim stays `UNDETERMINED`.
- **C7 (optional).** To settle whether the 3-bar source-line group (`line_99`, bars 68–70) is deliberate, provide the intended hemistich/line alignment (a `w:` line, a timing map, or an explicit 2/4-bar-per-hemistich statement).

## 4. Claims safe to build a fix plan on

Safe (either directly measured by both methods, or code behaviour reproduced exactly):

- **Structure:** C1, C3, C4, C6, C14.
- **Calibration:** C12, C16, C19.
- **Duration gate and pace:** C18, C20.
- **Checker output as reported:** C2 (both the inspector text and the independent counts agree).
- **Prototype patch:** C8 and C9, each checked on pristine **and** patched copies.

Use with caution (the core number holds, the wording does not):

- **C5** — counts hold; verse-1 narration is wrong.
- **C13** — medians/peaks hold; "only the median" is wrong.
- **C15** — 507 holds as a letter count; it is too high as a cap input.
- **C17** — 218.4 s and tempo hold; the "vocal-free stretches" are mislabeled.
- **C10** — ablation behaviour holds; the "only discriminator" conclusion does not.

Not safe:

- **C7** (`UNDETERMINED` on hemistich alignment), **C21** (needs audio). C22 was not tested.

---

## Appendix: key commands and raw output

```text
$ cd /tmp/opencode/fc/pristine/abc-score-writer
$ python3 scripts/validate_and_inspect.py /tmp/opencode/fc/pristine/score.abc --strict
strict exit=0
OK 164 bars 2/4 Gm 89 BPM | abc2midi OK | CRAFT OK
TARGET chords 4.00 < 4.50
CRAFT (info) verse has 41 bars…; verse has 49 bars…; lyric line lengths [1, 3]…
```

Baseline JSON (`score_base.json`):

```json
"craft": {"flags": ["verse has 41 bars…", "verse has 49 bars…", "lyric line lengths [1, 3]…"]}
"target_deltas": ["chords 4.00 < 4.50"]
"diagnostics": ["longest vocal run 12.98s; add r: at a hemistich",
                "chorus is not above the verse; lift the chorus register by peak, tessitura or density"]
"pace": {"syllables": 341, "source": "estimated", "sung_seconds": 201.91, "syllables_per_second": 1.69}
"chord_distinct": 4
```

Structure (independent parser):

```text
Vocal bars 164 beats 324.0 non2/4 [(20,(1,4),1.0),(51,(1,4),1.0),(71,(1,4),1.0),(129,(1,4),1.0)]
Ins   bars 164 beats 324.0 non2/4 [(20,(1,4),1.0),(51,(1,4),1.0),(71,(1,4),1.0),(129,(1,4),1.0)]
sections [('intro',1,9),('verse',10,12),('intro',22,8),('verse',30,41),('chorus',71,14),('verse',85,49),('interlude',134,31)]
```

Line map:

```text
1-bar groups: line_30→bar20 (1/4), line_71→bar50 (2/4, 4 notes), line_76→bar51 (1/4),
              line_105→bar71 (1/4), line_174→bar129 (1/4)
3-bar group:   line_99→bars 68–70 (6 beats, 11 notes)
```

Duration / MIDI:

```text
Method A: 324 * 60 / 89 = 218.426966… s
Method B: division 480, max tick 155546 -> 324.054 QL -> 218.463 s
tempo meta: tick 0, 674157 us/quarter = 89.0 BPM; inline M:1/4 leaves tempo unchanged
sung span (first onset beat 18.5 -> last offset beat 318.0) = 299.5 beats = 201.910 s
sounded note time = 194 beats = 130.787 s
```

Duration cap, N=507:

```text
cap 188.097 s   (+10% 206.907 s)
p90 260.191 s   p95 269.588 s   p97.5 279.107 s
```

Ablation (structural checks only):

```text
baseline:  07={verse-bar}  11={verse-bar,line-length}  16={verse-bar,line-length}  excellent={}
no verse-bar: 07={}  11={line-length}  16={line-length}
no line-length: 07={verse-bar}  11={verse-bar}  16={verse-bar}
```

Gating patch:

```text
FAIL tests/test_roundtrip.py::CraftTests::test_craft_separates_good_from_bad_fixtures
AssertionError: [] is not true : 07-score.txt
```
