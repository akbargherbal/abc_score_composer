# ABC Score Writer v0.2.7 — Friction Report

**Scope.** Three sessions, one brief: Arabic *bayt* lyrics, Maqam Kurd on D, 2/4 at 74 BPM, vocal-forward symphonic metal. Two Claude sessions (`ABC_SCORE_V027_01`, `ABC_SCORE_V027_02`) and one OpenCode session (`ses_dd708ea70ffe4CnY62SQfETnIh`, `deepseek-v4.1-flash-free`, variant `low`). Ground truth is the unzipped skill source (v0.2.7, 67 files), not the agents' self-reports.

## 1. Executive summary

1. **`rhythm_variety` is the biggest recomposition driver, and it is undocumented and pitch-blind.** The metric is distinct `(event-type, duration)` tuples ÷ sung bars (`craft_checks.py:306–322`); pitch is ignored, and the craft table in `vocal_craft.md:140–155` omits it. It caused three melody sets in OpenCode (initial plus two rebuilds) and a six-seed search in Claude 1. **Evidence: strong for the documentation gap; medium for the causal claim (the agents' "fixed group counts cap it at ~0.2" is not generally true).**
2. **The breath rule contradicts itself, and `breath_space` has no legal fix when a bar is packed.** `vocal_craft.md:70` says sadr `r:1.5`, bayt `r:2`; `SKILL.md:150` and the compiler say half a bar (`r:1` in 2/4). The compiler caps the breath at half a bar (`min(1.5, beats*0.5)` for sadr, `min(2.0, beats*0.5)` for ajuz), and `ensure_breath()` raises when every note is already at the 1/4-beat minimum. All three sessions hit it. **Evidence: strong.**
3. **`TARGET edited` is a guaranteed false positive.** Intake writes `ins_under_vocal: 0.12` for a vocal-forward brief (`intake_lyrics.py:725–728`), but `DEFAULT_TARGETS` (`abc_common.py:244–250`) lacks the key, so `targets_edited()` reports `TARGET edited: ins_under_vocal none -> 0.12` in 3/3 sessions. It is advisory, yet `SKILL.md:139–140` says not to release with it. **Evidence: strong.**
4. **The default form cannot pass `PACE`.** Four bars/shatr at 2/4, 74 BPM is 8 beats × 60/74 ≈ 6.49 s/line before the rendered span trims it to the observed 6.46; the profile minimum is 6.52 (`target_profile.json`). Both default-form sessions got `PACE 6.46 s/line is outside 6.52-8.57`; no melody edit can fix it. **Evidence: strong (arithmetic + 2/2).**
5. **The final-chorus `same_as` path is a workflow dead end.** A `same_as` section has `syl` but no `bars`, must not appear in `fill`, and fill rows accept only `voc/ins/ch/syl`; the inspector's own advice — "vary it with a bar-level from/take override" — cannot be expressed in `fill.json`. All three sessions either left an exact copy or edited the generated skeleton. **Evidence: strong.**
6. **Also verified, lower impact:** `ins_under_vocal` has four different numbers and a name that reads as "register"; `rest 0.23 < 0.23` is a display-rounding artifact; the cadence rule recommends degree `2` in a maqam that has `b2`; the "two rounds" limit is unenforceable because "authoring fixes are exempt."

The deterministic compiler is sound: every session produced valid ABC, and OpenCode passed every gate. The friction is defaults that fail their own bands, docs that disagree, and diagnostics that name a metric but not the fix.

## 2. Evidence inventory and limits

| Source | What it is | Used for | Limits |
|---|---|---|---|
| Skill source v0.2.7 | 67 files, 1.32 MB including `tests/` and `investigation/` | Root-cause claims, exact strings, line numbers | Static read; not executed or patched |
| `ABC_SCORE_V027_01.txt` | Claude session 1, 2026-11-29 20:43:47–20:58:46Z | Errors, flags, follow-up answers | No token metadata; 15.0 min wall |
| `ABC_SCORE_V027_02.txt` | Claude session 2, 20:51:13–20:59:10Z | Errors, flags, follow-up answers | No token metadata; 7.9 min wall; ran concurrently with session 1 |
| `oc_chat.json` | OpenCode session, exact `info.tokens` and `info.time` | Token/time totals, 64-call trace, both follow-up answers | Different model and harness |
| `lyrics_and_style.txt` | Same brief in all three sessions | Controls the task | — |

**Read for ground truth:** `SKILL.md`, `references/blueprint_schema.md`, `references/vocal_craft.md`, `references/maqam.md`, `assets/target_profile.json`, `assets/craft_thresholds.json`, and the five core scripts: `compile_abc.py`, `intake_lyrics.py`, `validate_and_inspect.py`, `craft_checks.py`, `abc_common.py`. We did not read `tests/`, `investigation/`, `phrase_bank.json`, `feedback.md`, or `CHANGELOG.md`.

**Limits.**
- The Claude transcripts carry no usage data. Their token numbers below are character-based estimates, not billed tokens.
- This is not a controlled experiment: three models/harnesses, two Claude sessions running concurrently, and different form plans (104 bars in both Claude sessions, 118 in OpenCode).
- We did not listen to any MIDI. "Quality" here means metric behaviour, not musical judgment.
- We did not diff the installed Claude skill tree against the zip; the version string matches v0.2.7, but a build difference is possible.
- Some agent claims are self-reported (seed count, "three throwaway checkers"); we verified only where the transcript shows the command and output.
- "Root cause" is static source reading plus observed output. We did not apply each proposed patch and re-run.

## 3. Skill "read tax"

The skill asks the model to read prose, then reconcile it with code. The prose is ~50 KB; the five scripts that define the numbers are ~197 KB, four times larger.

| Path | Bytes | Lines | ~Tokens (B/4) | Read by |
|---|---:|---:|---:|---|
| `SKILL.md` | 8,125 | 170 | 2.0k | all |
| `references/blueprint_schema.md` | 9,130 | 189 | 2.3k | all |
| `references/vocal_craft.md` | 9,560 | 182 | 2.4k | all |
| `references/maqam.md` | 2,251 | 58 | 0.6k | all |
| `assets/target_profile.json` | 20,492 | 765 | 5.1k | OpenCode direct; Claude via intake/greps |
| **Required path** | **49,558** | **1,364** | **12.4k** | |
| `scripts/compile_abc.py` | 52,804 | 1,316 | 13.2k | OpenCode greps; Claude via errors |
| `scripts/intake_lyrics.py` | 49,492 | 1,190 | 12.4k | OpenCode greps |
| `scripts/validate_and_inspect.py` | 46,573 | 1,057 | 11.6k | OpenCode greps |
| `scripts/abc_common.py` | 25,133 | 721 | 6.3k | OpenCode greps |
| `scripts/craft_checks.py` | 23,270 | 535 | 5.8k | OpenCode greps |
| **Core scripts** | **197,272** | **4,819** | **49.3k** | |
| `assets/phrase_bank.json` | 34,788 | 1,948 | 8.7k | none ("never opened", Claude 1) |
| `feedback.md` | 23,198 | 540 | 5.8k | none |
| `CHANGELOG.md` | 19,572 | 357 | 4.9k | none |

The volume is only half the cost. The other half is contradiction resolution: five documents give four values for `ins_under_vocal` (0.12 target, 0.186 observed max, 0.23 band max, "at most a quarter" prose), two breath rules (`r:1.5`/`r:2` vs `r:1` in 2/4), and two cadence rules (`2` vs `b2`). Every agent responded by grepping the implementation: OpenCode made 51 shell calls, many of them `grep -n`/`sed -n` into these five files (messages 11–14, 41–45).

## 4. Cross-session issue matrix

| Issue | V027_01 | V027_02 | OpenCode | Source-verified |
|---|---|---|---|---|
| `TARGET edited` false positive | yes | yes | yes | yes |
| `PACE` below 6.52 | yes (6.46) | yes (6.46) | no (6.95) | yes |
| `breath_space` | yes (`verse_2` b19) | yes (`chorus_2` b3/b7, `outro` b3/b7) | yes (`outro` b7) | yes |
| `rhythm_variety` fight | 0.07→0.28 via 6 seeds | 0.18 left open | 0.15→0.51 via 3 builds | yes |
| `ins_under_vocal` fight | 0.37→0.15 | 1.00→0.25 | 0.05 after target popped | yes |
| `same_as` final chorus | `bad_fill`, skeleton edit | skeleton edit, exact copy | `KeyError: 'bars'` ×3 | yes |
| Cadence `2` vs `b2` | yes | no | no | yes (doc) |
| `rest 0.23 < 0.23` | no | no | yes | yes |
| `abc2midi` needs `apt-get update` | yes | yes | no | medium |
| Two-round limit exceeded | self-admitted | self-admitted | 3 builds | yes |
| Cross-bar interval counting | no | no | self-reported | yes (code) |
| "Melisma band 1.17–1.30" | no | no | claimed | **refuted** |

## 5. Issue deep-dives

### 5.1 `rhythm_variety`: undocumented, pitch-blind, and easy to game

**Symptom.** `VARIETY FLAGS verse rhythm variety 0.07 < 0.28` (Claude 1), `whole-song rhythm variety 0.15 < 0.28` (OpenCode), `rhythm_variety 0.18 < 0.28` (Claude 2). Claude 1 then probed six seeds (`a`–`f`); `a` and `b` cleared, `c` printed the float edge `0.28 < 0.28`, and `d`–`f` fell to 0.26–0.27.

**Evidence.** The agent's own summary: "For rhythm variety I tried six random seeds and kept the first that cleared 0.28. That is fitting to the metric, not composing better." OpenCode: "I burned one full recomposition before realising I had to vary syllable counts per bar, not durations." The OpenCode step trace lists three melody sets, the third explicitly for variety.

**Root cause.** `craft_checks.py:306–308` defines `_rhythm(bar)` as `tuple((ev["type"][0], float(ev["dur"])) for ev in bar["events"])`; `rhythm_variety_ratio()` (`:311–322`) returns distinct such tuples ÷ sung bars. Pitch is absent, so two bars with the same rhythm but different melodies count as one. The 0.28 threshold lives in `craft_checks.py:33` and `target_profile.json`; `vocal_craft.md:140–155` lists line length, breath, cadence, long notes, register, chorus lift, Ins density, melody motion, contour, and chords — no rhythm variety.

**Verification.** The formula is confirmed. The agents' stronger claim — "with fixed group counts the ceiling is ~0.2" — is **not** generally true. On a 1/4 grid, four positive durations summing to 2 beats have C(7,3)=35 compositions, so 35/72 ≈ 0.49 is reachable for 72 bars; OpenCode reached 0.51 by varying splits. The real cap is reusing a small template set, which is exactly what the metric punishes. The six-seed search is verified in the transcript and is a genuine metric-gaming loop.

**Impact.** The largest single source of recomposition. It rewards duration-tuple diversity, not melodic development, and the docs do not say so.

### 5.2 `PACE`: the default form sits below its own band

**Symptom.** `PACE 6.46 s/line is outside 6.52-8.57 (report lyric lines)` in both Claude sessions; both left it unresolved because `SKILL.md:118–120` says to patch the form, not the tempo.

**Evidence.** V027_01 final card; V027_02 final card. The intake itself prints `PACE meter=2/4 tempo=74 ~6.5 s/line` (`intake_lyrics.py:1156`), so the value is known before composition.

**Root cause.** `target_profile.json` sets `seconds_per_lyric_line.min = 6.52`. The default form is four bars per shatr, 2/4 at 74 BPM: 8 beats × 60/74 = 6.486 s/line, and the rendered span (which excludes trailing silence) measured 6.46. `validate_and_inspect.py:469–476` flags anything below the minimum. The default skeleton is therefore structurally below the band by roughly 0.03–0.06 s; no melody edit can change it, only adding bars or slowing the tempo. OpenCode passed only because its form plan produced 118 bars (6.95 s/line).

**Verification.** Arithmetic confirmed; both self-reports are accurate. This is a calibration defect, not an agent error.

**Impact.** An unfixable flag at the end of every default-form session. It pushes agents to pad the form, which conflicts with the lyric duration cap.

### 5.3 Breath: `r:1.5`/`r:2` vs a compiler that caps at half a bar

**Symptom.** `breath_space` with `cannot fit r:1.0 breath without deleting notes; shorten an earlier note in this bar` — Claude 1 `verse_2` bar 19; Claude 2 `chorus_2` bars 3 and 7, `outro` bars 3 and 7; OpenCode `outro` bar 7. Claude 1 also reports the compiler "wanted `r:1` and quietly shortened my notes to fit it."

**Evidence.** V027_01 lines 45/50; V027_02 line 25; OpenCode message 53. Claude 2's diagnosis: "the real cause was that the skeleton put 4–5 syllables in the last bar of each line. That left no room for the required one-beat rest."

**Root cause.** `vocal_craft.md:70` says "End the sadr with at least `r:1.5`; end the bayt with `r:2`." `SKILL.md:150` correctly says "half a bar (`r:1` in 2/4; `r:1.5`/`r:2` in 4/4)." The compiler implements the half-bar rule: `compile_abc.py:709–730` sets `breath = max(breath, min(1.5, beats*0.5))` for sadr and `min(2.0, beats*0.5)` for ajuz; in 2/4 both are 1.0. `ensure_breath()` (`:283–311`) shortens notes down to a 1/4-beat minimum, then raises. The intake's balancer makes this worse: `bar_syllable_ranges()` (`intake_lyrics.py:584–599`) puts the remainder on both ends, so 18 syllables over four bars becomes `5/4/4/5` — the last bar gets 5 groups, exactly the bar that failed in Claude 1. A breath-aware split would be `5/5/4/4` or `4/5/5/4`.

**Verification.** Both Claude reports are accurate; the doc conflict is real. The error text "shorten an earlier note" is misleading when every note is already 1/4: no note can be shortened, and the only fixes are fewer groups or a different split.

**Impact.** Recomposition and manual re-splitting. The auto-breath also silently changes note durations (`auto_breath`), so the delivered melody is not the one the agent wrote.

### 5.4 `TARGET edited`: a false positive on the skill's own default

**Symptom.** `TARGET edited: ins_under_vocal none -> 0.12` in 3/3 sessions. Claude 1: "It appeared even though I never touched the targets." Claude 2: "The skeleton generated that value itself." OpenCode eventually deleted the key from the skeleton (`message 48`) to clear it.

**Evidence.** V027_01 lines 55/87/140; V027_02 lines 40/50/55/115; OpenCode messages 28/34/40.

**Root cause.** `intake_lyrics.py:716` starts from `dict(DEFAULT_TARGETS)`; `:725–728` adds `targets["ins_under_vocal"] = round(bands["ins_under_vocal_max"]["max"] * 0.5, 2)` = 0.12 when `style.vocal_forward`. `DEFAULT_TARGETS` (`abc_common.py:244–250`) has only `chorus_lift`, `call_response`, `vocal_span`, `max_phrase_seconds`, `maqam_fit`. `targets_edited()` (`:253–266`) treats any unknown key as `default: None`, so the intake-written value is indistinguishable from tampering. `validate_and_inspect.py:698–702` prints it.

**Verification.** Fully confirmed. The flag is advisory: `target_fail` (`validate_and_inspect.py:805–812`) only inspects `*_ok` keys, and `ins_under_vocal` is in `STYLE_TARGET_KEYS`, so it never hard-fails. But `SKILL.md:139–140` says "No `TARGET edited` unless the owner asked," so agents treat it as a release blocker. OpenCode's workaround removed the vocal-forward cap entirely; its final 0.05 would have passed 0.12 anyway, so the deletion was cosmetic but lossy.

**Impact.** Wasted diagnosis in every session, plus a perverse incentive to delete a legitimate target.

### 5.5 `ins_under_vocal`: one name, four numbers

**Symptom.** Claude 2: "I first assumed it meant the instrument should sit in a lower register than the voice, so I put it in a low octave." Then `ins_under_vocal 1.00 > 0.12`, later `0.25 > 0.12`.

**Evidence.** V027_02 lines 114 and 40/50/55; Claude 1 `0.37 > 0.12` then `0.16`, `0.15`.

**Root cause.** `validate_and_inspect.py:256–258` defines `under_ratio = (bars with both vocal and ins) / bars with vocal`. The name suggests register. The docs give four numbers: `intake_lyrics.py:727–728` sets 0.12; `blueprint_schema.md:35` says "target band 0.23"; `target_profile.json` observed max is 0.186 and widened band max 0.23; `vocal_craft.md:154` says "under the vocal in at most a quarter" (0.25). No document states the formula.

**Verification.** The code definition is unambiguous; the documentation is not. The agent's first guess was wrong because the name is wrong, not because the agent was careless.

**Impact.** A wrong first implementation (low-octave instrument) and then a chase after 0.12, which is stricter than any observed file.

### 5.6 `same_as` and the final chorus: no legal path in the fill workflow

**Symptom.** Claude 1: `bad_fill: missing section 'chorus_2' in fill`; "when I tried that, it demanded a fill row for chorus_2 anyway." Claude 2: "I had to edit the skeleton file directly, which is outside the skill's 'patch the Blueprint only' workflow"; chorus 2 left an exact copy. OpenCode: `KeyError: 'bars'` three times when iterating sections, because `chorus_2` has `syl` but no `bars`.

**Evidence.** V027_01 line 72/136–140; V027_02 line 118; OpenCode messages 7–9. The inspector's own INFO says `chorus is bar-for-bar identical to chorus (8 bars); vary it with a bar-level from/take override and explicit voc` (`validate_and_inspect.py:870–873`).

**Root cause.** `blueprint_schema.md:105–111` says a repeated section gets `same_as` with a new `syl` list; `compile_abc.py:580–591` skips `same_as` sections in fill and raises if one appears; `:603–620` allows only `voc/ins/ch/syl` in a fill row, so a `from`/`take` override is impossible there. The inspector's suggested fix is a full-Blueprint feature. Worse, the compiler emits section markers by *kind* (`compile_abc.py:1050`: `% chorus`), and the parser stores that as the section label, so the repeat message cannot distinguish `chorus` from `chorus_2` — hence "chorus is identical to chorus."

**Verification.** The workflow gap is real. Claude 1's specific "demanded a fill row anyway" is **partly self-inflicted**: the compiler skips a true `same_as` section, so the `missing section` error only appeared after they replaced `same_as` with an explicit section that had no rows. The underlying problem — to recompose the final chorus you must edit the generated skeleton, then supply rows — is confirmed.

**Impact.** The final chorus is either an exact copy (Claude 2) or produced by hand-editing the generated skeleton and adding explicit fill rows (Claude 1). Neither is the documented "patch the Blueprint" path.

### 5.7 Cadence: sadr on `2` in a maqam that has `b2`

**Symptom.** Claude 1: "The cadence rule says 'sadr on `2`, `4`, `5`', but degree `2` isn't in Kurd, so I had to decide it meant `b2`."

**Evidence.** V027_01 line 138.

**Root cause.** `vocal_craft.md:174` and `SKILL.md:148` say sadr on `2`, `4`, `5`. `maqam.md:11` defines Kurd as `1 b2 b3 4 5 b6 b7`; there is no `2`. The code (`craft_checks.py:238–249`) only forbids sadr on pc 0 and ajuz outside (0, 7); it does not reject `2`, but using `2` lowers `maqam_fit` (`validate_and_inspect.py:520–527`). The rule is therefore self-defeating in the very maqam the sample prompt uses.

**Verification.** Confirmed; the agent's `b2` workaround is correct.

**Impact.** One decision, but it signals that the prose rules were not checked against the maqam table.

### 5.8 `rest 0.23 < 0.23`: a display artifact

**Symptom.** OpenCode: `TARGET rest 0.23 < 0.23`.

**Evidence.** OpenCode message 40. The flagged pass's exact float is not printed, but a value just below 0.23 — e.g. 0.229x — is enough to produce the string; the later, different fill measured 0.1238, so this was an earlier pass.

**Root cause.** `validate_and_inspect.py:648–658` formats both value and edge with `:.2f` but compares the full floats. A value such as 0.2296 prints "0.23" and fails `< 0.23`. The stored `value` is also rounded to 0.23, so the JSON report loses the evidence.

**Verification.** Confirmed by code reading; one session. Low impact, but it makes the inspector look broken.

### 5.9 The "two rounds" limit is unenforceable

**Symptom.** Claude 1: "I regenerated the whole fill several times, which went past the intended two-round limit." Claude 2: "I ran out of rounds with rhythm variety, vocal rests and pace still flagged." OpenCode wrote three generator scripts (`build_fill.py`, `build_fill2.py`, `build_fill3.py`).

**Evidence.** All three follow-ups; OpenCode messages 18–54.

**Root cause.** `SKILL.md:21–23` says "After the first clean compile, fix every variety and `TARGET edited`/`DURATION` flag by editing only the flagged lines or bars: at most 2 rounds. Authoring fixes are exempt." The exemption swallows the rule: none of the sessions had a clean first compile, so every rebuild was an "authoring fix." The metrics are global (whole-song step/repeat/rest/variety), so "only the flagged lines or bars" is often impossible. Nothing counts rounds.

**Verification.** The behaviour is confirmed; whether the letter of the rule was violated is ambiguous. The agents *felt* they violated it, which is itself a friction cost.

**Impact.** Guilt without guidance. Raising the budget would not help; making the flags local and the defaults pass would.

### 5.10 Minor but real

- **Cross-bar interval counting.** `validate_and_inspect.py:231–240` flattens all vocal pitches across the song, so moves at line and section boundaries count. OpenCode's per-bar check said step 0.76/repeat 0.16; the inspector said 0.67/0.17. Correct, but undocumented.
- **ABC surface syntax.** Whole-bar rests appear as `Z4|`/`Z2|`, and a 1.25-beat note as a tie (`_e4-_e`). Both are correct output but read like corruption; one line of "what the compiler emits for X" would help.
- **`abc2midi` install.** Claude 1's first `apt-get install` failed ("unable to locate package"); `apt-get update` first fixed it. `SKILL.md:161` says only `apt-get install abcmidi`. OpenCode's install worked directly, so this is environment-dependent.
- **No chord-tone/consonance check.** `craft_checks.py` validates chord vocabulary and change rate but never whether the sung note fits the chord on the downbeat. OpenCode flagged this; it is a genuine quality gap, not friction.
- **No Arabic prosody layer.** `intake_lyrics.py` counts syllables but does not annotate vowel length or stress, so holds and melismas land by beat arithmetic, not by the poem. This is the biggest *quality* gap, but out of scope for a friction fix.

## 6. Token and time analysis (estimates)

| Session | Wall | Tool calls | Compile | Inspect | Input | Output | Reasoning | Cache read | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Claude V027_01 | 15.0 min | 17 | 8 | 8 | n/a | n/a | n/a | n/a | ~34.4k est. |
| Claude V027_02 | 7.9 min | 12 | 5 | 3 | n/a | n/a | n/a | n/a | ~25.5k est. |
| OpenCode | 42.6 min | 64 | 8 | 13 | 76,877 | 26,830 | 48,097 | 4,998,144 | 151.8k fresh / 5.15M cache-inclusive |

**Method.**
- OpenCode figures are exact, from `oc_chat.json.info.tokens` and `info.time` (`created` 1795983611307 → `updated` 1795986170076 = 2,558,769 ms). "Fresh" = input + output + reasoning = 151,804; cache read is context re-read, not new output.
- Claude figures are **estimates**: the serialized conversation dumps are 137,417 and 102,085 characters; dividing by 4 gives 34.4k and 25.5k tokens. This is one pass over the transcript and excludes repeated system/skill context, so it is a lower bound, not a bill.
- Wall time is from `created_at`/`updated_at`. The two Claude sessions overlap (20:51–20:58), so their wall times are not additive; the pair spans ~15 minutes, not ~23.

**What the numbers say.**
- The comparable metric is compile/inspect cycles, not wall time: 8/8 (Claude 1), 5/3 (Claude 2), 8/13 (OpenCode). OpenCode's 13 inspections are the clearest sign of "compile, discover, rewrite."
- OpenCode's 42.6 minutes is inflated by the harness (5.0M cache reads) and a slower model; it is not evidence that the skill is intrinsically 3× slower than Claude.
- **Counterfactual (estimate, not measured):** if a `--check-fill` dry run and flag→location had cut OpenCode's three melody sets to one, it would have saved roughly two-thirds of authoring time (~20–25 min) and two-thirds of output/reasoning (~50k tokens). If Claude 1's six-seed search had been one or two local patches, it would have saved ~4–5 compile/inspect cycles. These are assumptions, not measurements.

## 7. Prioritized recommendations

### P0 — fix before the next release

1. **Fix `TARGET edited` provenance.** Either add intake-written keys to `DEFAULT_TARGETS`, or record `origin: "intake"` and skip those in `targets_edited()`. Never print a tamper flag for a value the skeleton wrote. This is a small change with 3/3 impact.
2. **Recalibrate `PACE` or the default form.** Set `seconds_per_lyric_line.min` to ≤6.48, or make the default form 106+ bars / 72 BPM. Document the arithmetic: 4 bars at 74 BPM in 2/4 = 6.49 s/line. A band that the default form cannot reach is a bug.
3. **Unify the breath rule and make the split breath-aware.** Change `vocal_craft.md:70` to "half a bar: `r:1` in 2/4, `r:1.5`/`r:2` in 4/4." In `bar_syllable_ranges()`, put the remainder in the middle, not on both ends (18 → `5/5/4/4`, not `5/4/4/5`). Improve `breath_space` to say "this bar has N groups at the 1/4 minimum; reduce groups or split the line."
4. **Document `rhythm_variety` and decide what it measures.** Add it to the `vocal_craft.md` table with the formula, denominator, and the fact that it is pitch-blind. If it is meant to reward melodic rhythm, include pitch in the tuple or rename it `duration_variety`. If it is a gate, say so; if a proxy, say that too.
5. **Rename or define `ins_under_vocal`.** "Share of vocal bars where the instrument also sounds" is the definition; put it in the flag text. Align the four numbers: target 0.12, observed max 0.186, band max 0.23, prose 0.25. One number, one explanation.
6. **Give the final chorus a legal path.** Allow `from`/`take` in fill rows, or document a "recompose the final chorus" recipe that edits the skeleton deliberately. Fix the repeat INFO to name the section id, not the kind, so it does not say "chorus is identical to chorus."

### P1 — high value, small to medium effort

7. **Add `--check-fill`.** Return the inspector's hard-gate and style metrics (bar sums, group/syllable alignment, per-line cadence, long-note share, rest ratio, interval mix, rhythm-tuple diversity, range) before compiling ABC. This is the single highest-ROI tool: every agent wrote a throwaway version.
8. **Flag → location.** For rhythm variety, step/repeat/rest, and long-note share, name the bars and lines. The report already has `line_map` and bar data; the card does not use it.
9. **Fix `rest 0.23 < 0.23`.** Compare on the rounded value, or print three decimals. Do not let a formatting choice look like a musical failure.
10. **Fix the cadence docs.** Say "sadr on `b2`, `4`, or `5` in Kurd" (or "on `2` or `b2`, whichever the maqam contains"). The current rule recommends a degree outside the mode.
11. **Add flag-priority guidance.** When Ins density, rest ratio, and rhythm variety conflict, say which to fix first and which are acceptable style traits. Claude 2 explicitly asked for this.
12. **Fix the two-round wording.** Define what a "round" is, or drop the limit and rely on the tool. "Authoring fixes are exempt" currently exempts everything.

### P2 — quality and ergonomics

13. **Line-level composer / per-line table DSL.** Worth doing, but a bigger change: `(line_id, [(group_count, durations, degrees), ...])` with auto-generated `syl` refs would remove the hand-built JSON and the intro/chorus index bookkeeping. It would not, by itself, fix the metric problems.
14. **Chord-to-degree table for Kurd.** Am and A on Kurd degrees are a real mismatch; a small table of chord-to-degree fit would prevent root-only instrument notes.
15. **Ornament templates and a full-length example.** `phrase_bank.json` and `example_blueprint.json` already contain material; the docs do not point to them. A complete passing score in this style would show the distribution better than prose bands.
16. **Text phrase view before audio.** A per-line degree/interval/syllable view is cheaper than a MIDI render and addresses the "composing blind" complaint. Audio is explicitly out of scope for this skill (`SKILL.md:4`).
17. **Do not simply raise the fix budget.** The limit is already unenforced, and a larger budget would invite more seed-hunting. Fix the defaults and the diagnostics first.

### Evaluation of the agents' suggestions

| Suggestion | Verdict | Reason |
|---|---|---|
| Line-level composer / per-line table | Worth doing (P2) | Removes JSON/index bookkeeping; larger change |
| Early dry-run checks | Worth doing (P0/P1) | Highest ROI; catches bar sum, syl, breath, cadence before compile |
| Breath-aware skeleton | Worth doing (P0) | `5/4/4/5` puts 5 groups in the last bar; reserve 2–3 |
| Metric definitions in output | Worth doing (P0) | Cheap; `rhythm_variety` missing, `ins_under_vocal` ambiguous |
| Chord-to-degree table | Worth doing (P2) | Am/A on Kurd is real; style-specific |
| Ornament templates | Nice-to-have (P2) | Existing assets already have turns; point to them |
| Flag-priority guidance | Worth doing (P1) | Conflicts are real (Ins density vs rest ratio) |
| Bigger fix budget | Do not do | Limit is unenforced; would encourage metric-gaming |

## 8. Open questions and data needed

1. **Which skill build did the Claude environment load?** The version string is v0.2.7, but we did not diff `/mnt/skills/plugins/abc-score-writer` against the zip. A build difference could explain some doc/code mismatches.
2. **Are the bands stable?** `target_profile.json` is n=4, with some section values n=1. The `PACE` minimum of 6.52 is the clearest artifact: it is 0.03 s above the default form. Recompute the band from the four files and check whether 6.52 is a rounding error.
3. **Is `rhythm_variety` a proxy or a gate?** If it is a proxy for rhythmic interest, 0.28 may be too strict for 2/4 and should include pitch. If it is a gate, the docs must say so and the composer needs a local checker.
4. **Why 0.12 for `ins_under_vocal`?** Half the band max is stricter than any observed file (max 0.186). Is that intentional for vocal-forward, or a copy-paste of the 0.5 factor?
5. **How many "rounds" actually occurred?** The transcripts show compiles, not conceptual rounds. A counter in the tool would settle whether the limit is being violated or is simply undefined.
6. **Would a line-level composer improve musical quality, or only speed?** No listening test was run. The metric outcomes suggest speed; the "composing blind" complaint suggests quality.
7. **Do the `same_as` problems affect other copy sections?** The same dead end would apply to a copied bridge or tag. A single fixture with a recomposed final chorus would test the recipe.
8. **Claude token usage is missing.** Provider logs are needed to compare cost with OpenCode's exact 151.8k fresh / 5.15M cache-inclusive figures. Without them, the Claude estimates are lower bounds.

---

*Prepared 2026-11-30. All source line numbers refer to the unzipped v0.2.7 tree. Token and time figures marked "est." are estimates; the method is stated in §6.*
