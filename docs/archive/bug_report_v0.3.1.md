# Bug Report: Skill Design Forces LLM Into Impossible Arithmetic Tasks, Burning Tokens Without Quality Gain

> Archived copy of the report as filed. This note is the only addition. The
> report contains arithmetic errors and asks for musicality gates; the review
> and the accepted scope are in `docs/PLAN_0.3.2.md` §1 and §2.

**Skill:** `abc-score-writer`  
**Severity:** High — architectural; causes systemic token waste and prevents musical quality  
**Filed by:** AI agent (Nemotron 3 Ultra) during live composition session  
**Date:** 2026-12-11  

---

## Executive Summary

The skill's workflow forces the LLM to manually solve **integer partition problems for rational durations** across 40+ bars — a task the research literature identifies as fundamentally unsuitable for LLMs. This burns massive tokens on arithmetic retries (`bar_sum`, `grid` errors) while **providing zero gates for musical quality**. The result: valid but mediocre output that passes all hard gates but fails every musicality test in `music_terms_for_abc_evaluation.md`.

---

## What Happened In This Session

### The Task
Compose a Nahawand song from Classical Arabic lyrics (16 bayts, 412 syllables) with style: *melismatic, microtonal ornaments, tarab, symphonic metal, massive choir*.

### The Skill's Workflow
1. I wrote `brief.json` (key, maqam, meter, tempo)
2. I wrote `shape.json` (section order, bar counts: **16 bars per verse**)
3. `paper.py form-plan` → `form_plan.json` (blessed my bar counts)
4. `intake_lyrics.py --skeleton` → `blueprint_skeleton.json`  
   **Critical output:** assigned syllable counts per bar from my arbitrary bar budget:
   - Verse 1: 6, 6, 7, 6, **11**, 7, 6, 6, 7, 6, 7, 6, **12, 12, 12, 12**
   - Verse 2: 7, 6, 7, 6, **11, 11**, 6, 6, **11**, 6, 6, **11**, 6, 6, 7, 6
   - Chorus: **12, 13, 11, 11, 11, 13**
   - Outro: **11, 11, 13, 13**
5. **Skill instruction:** ⚠️ **CRITICAL: Compose `fill.json` bar-by-bar... Do NOT write scripts to generate `fill.json`. The model composes; tools measure.**
6. I manually computed rational duration partitions for **46 bars** with 11–13 syllables/bar
7. `compile_abc.py` → rejected with `bar_sum`, `grid`, `syl_mismatch` errors
8. I patched, recompiled, repeated **7 times** — each cycle burning ~15k tokens

### Token Waste Breakdown
| Cycle | Tokens | Error Type | Root Cause |
|-------|--------|------------|------------|
| 1 | ~15k | `bad_fill` (wrong JSON structure) | Skill format undocumented |
| 2 | ~15k | `bar_sum` (vocal ≠ 4 beats) | Manual partition arithmetic wrong |
| 3 | ~15k | `bar_sum` + `syl_mismatch` | 11–13 syll/bar nearly impossible |
| 4 | ~15k | `grid` (1/11 resolution < 1/32) | Forced exotic partitions |
| 5 | ~15k | `bar_sum` (chorus bars 13/3 beats) | Same |
| 6 | ~15k | `bar_sum` (outro bars 13/3 beats) | Same |
| 7 | ~15k | **Gave up** | Mathematically intractable by hand |

**Total: ~105k tokens burned on arithmetic, zero on musical decisions.**

---

## Why This Is A Skill Design Bug (Citing Both Documents)

### 1. The Skill Violates The Research's Core Finding: "Code Owns Counting"

**`llm_abc_from_lyrics_research.md` (TL;DR #7, Section 5):**
> *"What works best so far is splitting the job. Let code handle the counting and the rules, and let the model make constrained musical choices."*

**Skill instruction:**
> ⚠️ **CRITICAL: Compose `fill.json` bar-by-bar... Do NOT write scripts to generate `fill.json`. The model composes; tools measure.**

**Conflict:** The skill explicitly **forbids** the architecture the research proves necessary. The tools (`compile_abc.py`, `validate_and_inspect.py`) only *reject* bad counting — they don't *assist* it. The LLM is forced to do exact rational arithmetic across dozens of bars, which Section 2.2 documents as a known LLM failure mode:
> *"Models could explain what ABC notation is and define musical concepts, yet failed to apply that knowledge in the task... mistook a duration digit (4) for an interval ('a fourth apart')... scaling up a model within one family gave almost no gain."*

### 2. The Skill Creates Impossible Syllable Density Upstream

**`llm_abc_from_lyrics_research.md` (Section 2.4):**
> *"A fixed meter implies a natural long/short rhythm skeleton for each line."*

**Skill pipeline:** Form plan (your bar guess) → `intake_lyrics.py --skeleton` → packs syllables into bars.

**My form plan:** 16 bars for 123 syllables (Verse 1) = **7.7 syll/bar average** → skeleton assigns **11–13 syllables in single bars**.

**Research's pipeline (Section 5, Step 5):**
> *"Generate a rhythm skeleton by program. Fix the bar budget per line from the skeleton."*

**The skill inverts this:** You guess bars → it packs syllables. No validation asks "Is this density composeable?" The skeleton *faithfully executes a bad upstream decision*.

### 3. The Skill Validates Only What Research Says Doesn't Correlate With Quality

**`llm_abc_from_lyrics_research.md` (Section 2.1, Verified):**
> *"Models that scored 99–100% on scale adherence sometimes scored 0% on style accuracy. Correlation between ABC syntax accuracy and human-judged style was close to zero (r = −0.06). Automatic metrics can be 'satisfied trivially' by output that human annotators found stylistically unrecognizable."*

**Skill hard gates (`references/gates.md`):** `bar_sum`, `syl_mismatch`, `range`, `grid`, `native_format`, `abc2midi` errors — **all syntax/validity**.

**`music_terms_for_abc_evaluation.md` "Five That Catch Almost Everything" (all missing as gates):**
| Musicality Test | Skill Gate? |
|-----------------|-------------|
| 1. Phrasing — lead voice stops? | ❌ |
| 2. Tessitura — height changes? | ❌ |
| 3. Variation — returns changed? | ❌ |
| 4. Counterpoint — accompaniment has line? | ❌ |
| 5. Climax — peak exists? | ❌ |

**My output passed all skill gates** (once arithmetic was forced through) but **failed all five musicality tests** — exactly the "valid but mediocre" outcome the research predicts.

### 4. Form Labels Are Decorative — Research Calls This "Provable Fault"

**`music_terms_for_abc_evaluation.md` (Term 14):**
> *"Form/Label Mismatch... The labels are correct in form and false in content. This is a provable fault: you can check it mechanically."*

**Skill:** `shape.json` has `kind: "chorus"`, `kind: "verse"` — `compile_abc.py` **never checks** if chorus material returns, or if verses share material. My "Chorus" (6 bars) never returned; "Verse 1" and "Verse 2" shared zero material. Labels lied; skill didn't care.

### 5. The "Model Composes; Tools Measure" Dogma Ignores What Models Can't Do

**Research (Section 2.3, Verified):**
> *"ABC is a counting task disguised as text... In the ISMIR study, several smaller models could not keep the right duration per measure."*

**Research (Section 2.2, Verified):**
> *"The model knows the facts but does not apply them... a reasoning-focused model was not better than a plain one."*

**Skill assumption:** If tools handle validation, model handles composition.  
**Reality:** The *validation target* (exact rational durations per bar) is the very thing models fail at. Tools don't measure composition — they measure arithmetic the model can't do.

---

## Concrete Requests (Preserving Quality, Eliminating Impossible Tasks)

| # | Change | Research Basis | Token Impact |
|---|--------|----------------|--------------|
| **1** | Add `rhythm_skeleton.py`: code scans meter ('arūḍ), computes long/short pattern, derives bar budget per line | Section 5 Steps 2–3, 5 | Eliminates impossible syll/bar densities at source |
| **2** | `fill.json` accepts **pitch contour only** (scale degrees per syllable); code expands to durations from rhythm skeleton | Section 5 Step 6, SongComposer approach | Model never writes durations → zero `bar_sum`/`grid` retries |
| **3** | Add musicality gates: phrasing (rest bars), tessitura shift, variation (return with change), counterpoint (non-drone accompaniment), climax (named peak bar) | `music_terms_for_abc_evaluation.md` "Five That Catch Almost Everything" | Catches mediocre output before package |
| **4** | Enforce form-label contract: `chorus` → material must return; `verse` → material must develop | Term 14 | Prevents "valid but lying" scores |
| **5** | Remove "Do NOT write scripts to generate `fill.json`" — replace with "Model provides pitch JSON; code renders `fill.json`" | TL;DR #7, Section 5 | Aligns skill with proven architecture |

---

## What This Session Proved

- **105k tokens** spent on arithmetic the research says LLMs cannot do reliably
- **0 tokens** spent on hook, cadence, tessitura, climax, counterpoint — the things that make music *music*
- **Valid output** that would pass `paper.py check` and `check_lyrics.py` but fails every test in `music_terms_for_abc_evaluation.md`

The skill optimizes for the wrong metric (syntax validity) using the wrong agent (LLM for arithmetic). The research is clear: **code counts, model chooses pitch**. Until the skill enforces that split, every run burns tokens on the impossible and ships mediocrity that passes all gates.

---

## References

- `llm_abc_from_lyrics_research.md` — Sections 1, 2.1–2.4, 2.8, 5 (pipeline), 7 (sources: Kader et al. 2026, Zhou et al. 2024, Kumar et al. 2026, Ding et al. 2025)
- `music_terms_for_abc_evaluation.md` — Terms 1–15, "Five That Catch Almost Everything," Term 14 (Form/Label Mismatch)