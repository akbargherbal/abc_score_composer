# Charter audit — abc-score-writer v0.2.20

**Date:** 2026-12-07. **Scope:** every agent-facing constraint in `SKILL.md`,
`scripts/`, `references/`, `assets/target_profile.json`.
**Charter:** `docs/ai_tools_principles.md` (the four tests, lines 52-58).
**Status:** audit only. No file under the skill was edited.

## How to read this

Each row is one constraint or default. The four tests are the charter's:

- **T1 (costly error):** if the tool is absent, does the agent make an
  expensive arithmetic/notation/hallucination error? (yes -> a tool is needed)
- **T2 (exhaustive):** is the reference closed and exhaustive, with no
  exceptions? (yes -> a hard gate is allowed)
- **T3 (expert):** can a human expert break the number/rule and still produce a
  better or correct result? (yes -> the code must not forbid it)
- **T4 (reference separation):** is this a statistic taken from liked works and
  handed to the agent as a target? (yes -> human reviewer only)

Classes:

- **KEEP-HARD** — technical, closed, syntax/arithmetic.
- **KEEP-REPORT** — compute it, show it, do not judge with it.
- **DEMOTE** — gate -> warning/info, or target -> context.
- **REMOVE** — taste gate or rigid default that seizes the choice.
- **HUMAN** — belongs in reviewer documentation, not in the agent's loop.

✅ = yes, ❌ = no.

---

## P0 — the frame: what forced 66 BPM and 20%

These are the constraints that produced the v0.2.20 frame. They are the direct
subject of the debugging session (F5).

| # | constraint | file:line | T1 | T2 | T3 | T4 | class | action |
|---|---|---|---|---|---|---|---|---|
| 1 | `SHARE_MAX = 0.20` (non-vocal bars) | `scripts/lyric_duration.py:63`; used in `intake_lyrics.py:480-483, 511-512` | ❌ | ❌ y is 30.5% | ✅ | ❌ | **REMOVE** | report the share; do not reject or force a tempo for it |
| 2 | `TEMPO_DEFAULTS = {2/4: 66, 4/4: 110}` | `lyric_duration.py:66`; `intake_lyrics.py:501-502` | ❌ | ❌ | ✅ y is 89 | ❌ | **REMOVE** | the composer sets `meta.tempo`; no automatic default that overrides it |
| 3 | `TEMPO_FLOORS` + down-only walk | `lyric_duration.py:67`; `intake_lyrics.py:504-508` | ❌ | ❌ | ✅ | ❌ | **REMOVE** | no walk; no floor; report feasibility for the chosen tempo |
| 4 | Duration window 210-265 s as a hard flag | `lyric_duration.py:31-36, 82-106`; `validate_and_inspect.py:633-678, 1189-1191` | ❌ | ❌ p95 of a small corpus | ✅ | ❌ | **DEMOTE** | report it; fail only if the owner declares a target |
| 5 | `NATURAL_SECONDS_PER_LETTER = 0.371`, `CAP_COEFFS` | `lyric_duration.py:28-35` | ❌ | ❌ | ✅ | ✅ | **HUMAN** | keep for the review; do not use as the agent's goal |
| 6 | `target_profile.json` tempo 74, range, bands | `assets/target_profile.json:112,193,250,309,368`; `intake_lyrics.py:241-249, 970-974` | ❌ | ❌ | ✅ | ✅ | **HUMAN** | reviewer context only; stop writing them as defaults/targets |
| 7 | `DEFAULT_TARGETS.max_phrase_seconds = 12` | `scripts/abc_common.py:251-253`; `intake_lyrics.py:968` | ❌ | ❌ | ✅ y is 13.0 s | ✅ | **REMOVE** | not a default target; if the owner wants it, declare it explicitly |
| 8 | `VOCAL_FORWARD_INS_UNDER_VOCAL = 0.167` | `abc_common.py:249`; `intake_lyrics.py:975-978` | ❌ | ❌ | ✅ B is 0.0 | ✅ | **REMOVE** | a mix choice, not a target |

**The concrete consequence, measured:** at 2/4, 120 sung bars, window
210-265 s, share <=20%, the feasible range is about 55-84; the code's floor is
60 and its start is 66, so it picks 66. The target profile says 74, and 74 is
feasible (12 instrumental bars, 214 s, 9.1%), but `choose_window_tempo` is
called with `tempo_hint` only (`intake_lyrics.py:1324`), so 74 is discarded.
At 89 the share is 23.1%, which the cap forbids. **None of these values is a
musical law; they are a constant, a direction and a cap.**

*Edge case found during the audit:* `instrumental_bars_for`
(`intake_lyrics.py:460-486`) returns 0 when the sung bars alone already exceed
`max_total`, instead of `None`. At 50 BPM, 120 sung bars are 288 s, over the
265 s max, but the function reports "0 instrumental bars" as feasible. The
inspector would then flag the duration, but the intake's own feasibility test
is incomplete. This is a technical bug, separate from the charter issue.

---

## P1 — line grid, form furniture, singability

| # | constraint | file:line | T1 | T2 | T3 | T4 | class | action |
|---|---|---|---|---|---|---|---|---|
| 9 | `WIDE_LINE_BARS=5`, `WIDE_LINE_SYLLABLES=13` | `lyric_duration.py:47-48` | ❌ | ❌ | ✅ | ❌ | **DEMOTE** | suggestion; a form plan or the composer may choose 4 or 6 |
| 10 | `SHORT_LINE_BARS=2`, `SHORT_LINE_SYLLABLES=8` | `lyric_duration.py:45-46` | ❌ | ❌ | ✅ | ❌ | **DEMOTE** | suggestion |
| 11 | `BARS_PER_PHRASE=4` | `lyric_duration.py:37,143-149` | ✅ rounding | ✅ arithmetic | ❌ | ❌ | **KEEP-COMPUTE** | convert seconds to bars; not a rule on the form |
| 12 | `MIN_INTRO_BARS=4`, `MIN_OUTRO_BARS=4` | `lyric_duration.py:53-54` | ❌ | ❌ | ✅ | ❌ | **DEMOTE** | default furniture, overridable |
| 13 | `CAP_ROUND_SECONDS`, `WINDOW_MARGIN_SECONDS`, `WINDOW_FLOOR_FRACTION` | `lyric_duration.py:60-62` | ❌ | ❌ | ✅ | ❌ | **REPORT** | part of the window calculation, not a gate |
| 14 | `vocal_range = [51,91]` as a hard gate | `target_profile.json:112-115`; `intake_lyrics.py:970-974`; `compile_abc.py:662,787-799` | ✅ singability | ❌ corpus margin | ✅ another singer | ✅ | **DEMOTE** | make it owner-configurable; default is a reference, not a law |
| 15 | `vocal_span <= 24` target | `validate_and_inspect.py:931-935` | ❌ | ❌ | ✅ | ✅ | **DEMOTE** | report; the owner may accept a wider span |

---

## P2 — inspector targets and nudges

| # | constraint | file:line | T1 | T2 | T3 | T4 | class | action |
|---|---|---|---|---|---|---|---|---|
| 16 | `meta.targets` checks: melisma, chorus_lift, call_response, ins_under_vocal, vocal_span, max_phrase_seconds, dominant_duration, maqam_fit | `validate_and_inspect.py:907-950` | ❌ | ❌ | ✅ | ✅ | **DEMOTE** | only owner-declared targets may fail; everything else is a report |
| 17 | "longest vocal run > 12 s" diagnostic | `validate_and_inspect.py:954-955` | ❌ | ❌ | ✅ | ✅ | **HUMAN** | information, not an order |
| 18 | "Ins answers only <50% ... add gap riffs" | `validate_and_inspect.py:956-957` | ❌ | ❌ | ✅ | ✅ | **HUMAN** | a mix suggestion, not a gate |
| 19 | "Ins never sounds under the vocal ... add a root" | `validate_and_inspect.py:958-959` | ❌ | ❌ | ✅ | ✅ | **HUMAN** | same |
| 20 | "chorus is not above the verse; lift the chorus" | `validate_and_inspect.py:960-969` | ❌ | ❌ | ✅ y is -5 | ✅ | **HUMAN** | y itself breaks the rule |
| 21 | "maqam fit <80%" diagnostic | `validate_and_inspect.py:970-972` | ❌ | ❌ | ✅ ornaments | ❌ | **REPORT** | a question for the reviewer |
| 22 | `band_flags` (corpus p10-p90) | `validate_and_inspect.py:772-804` | ❌ | ❌ | ✅ | ✅ | **KEEP-REPORT** | already `BAND (info)`; keep it off the agent card |
| 23 | `targets_edited` tamper check | `validate_and_inspect.py:898-905`; `abc_common.py:272-300` | ✅ integrity | ✅ for declared targets | ❌ | ❌ | **KEEP** | narrow it to owner-declared targets; no default targets |
| 24 | `duration_flags` make the card fail | `validate_and_inspect.py:633-678, 1191` | ❌ | ❌ | ✅ | ❌ | **DEMOTE** | warning + report; the form-plan route already exposes a bug here: it compares 221 s to the legacy 188 s cap because `max_seconds` is not carried (see `round1/MAP.md`) |

---

## P3 — craft checks

`scripts/craft_checks.py:19-32` defines twelve provisional thresholds:
`long_note_seconds 1.0`, `long_note_share_max 0.10`, `line_bars_allowed
[2,4,5]`, `bayt_bars [8,10]`, `breath_rest_min 0.5`, `phrase_break_beats 1.5`,
`min_phrase_notes 2`, `verse_register_range_min 12`, `rhythm_variety_min 0.28`,
`contour_overlap_max 0.80`, `very_short_note_seconds 0.15`.

| # | item | T1 | T2 | T3 | T4 | class | action |
|---|---|---|---|---|---|---|---|
| 25 | the twelve craft thresholds | ❌ | ❌ | ✅ | partly | **HUMAN** | keep the measurements; remove pass/fail flags from the agent's card |
| 26 | line-plan card (pickup, breath, start) | ❌ | ❌ | ✅ | ❌ | **KEEP-INFO** | optional, already `--line-plan` |
| 27 | prosody weight / syllable count | ✅ counting | ✅ | ❌ | ❌ | **KEEP-COMPUTE** | arithmetic, not taste |

The charter's test 4 is explicit: statistics from liked works are for the human
reviewer, not for the agent to chase (`ai_tools_principles.md:58`). The craft
thresholds are heuristics rather than corpus statistics, but they are still
numeric taste; they belong in the review, not in the loop.

---

## P4 — documentation that teaches the constraints

| # | text | file:line | class | action |
|---|---|---|---|---|
| 28 | "non-vocal bars stay <=20%"; "A tempo in the brief wins"; "A form plan wins" | `SKILL.md:47-49` | **REWRITE** | after P0: the tool reports the share/window; the composer chooses the tempo |
| 29 | Hard-gate list | `SKILL.md:120-125` | **KEEP** | keep only the closed technical gates; make `range` owner-configurable |
| 30 | "4 or 5 bars per shatr / 8 or 10 per bayt is the default" | `SKILL.md:180-181` | **KEEP-SOFT** | already says "default, not a law"; keep |
| 31 | "1-1.3 notes per syllable" | `SKILL.md:189-190` | **SOFTEN** | information; y is 1.30, A/B are 1.0 |
| 32 | "chorus can lift by median, peak or density" | `SKILL.md:189` | **KEEP** | a possibility, not an order |
| 33 | "Do not loop one template" | `SKILL.md:191` | **KEEP** | craft guidance, no number |
| 34 | `references/vocal_craft.md` | whole file | **KEEP** | already says "default, not a rule"; no gate |
| 35 | `references/metrics.md` | whole file | **KEEP** | definitions only |
| 36 | `references/maqam.md` | whole file | **KEEP** | facts |
| 37 | `assets/target_profile.json` | whole file | **HUMAN** | reviewer context; remove its numbers from the agent's defaults |

---

## What stays hard (closed and technical)

Keep these as hard gates. They pass T1 and T2, and no expert can "break" them
and remain valid:

- `bar_sum` — every bar sums to the meter.
- `syl_mismatch` / `no_syl` — every vocal note has a syllable, and the count
  matches.
- `grid` — durations fit `L:1/16` or `L:1/32`.
- `bad_meter`, `bad_chord`, `bad_group`, `bad_duration`, `bad_motif`,
  `bad_section`, `bad_repeat`, `bad_syl`, `bad_fill`, `bad_meta`, `bad_tie` —
  schema and syntax.
- `empty_section` / `empty_song`.
- `voice` / `bar_count` — two voices, same length.
- `abc2midi` errors/warnings.
- `DURATION unrepresentable` — abcjs parity.
- `range` — **but configurable by the owner**; the default `[51,91]` is a
  corpus margin, not a universal law.

---

## Smallest charter-compliant patch (P0)

1. **`lyric_duration.py`:** remove `SHARE_MAX`, `TEMPO_DEFAULTS`,
   `TEMPO_FLOORS` from the decision path. Keep `window()` for reporting.
2. **`intake_lyrics.py`:**
   - `choose_window_tempo` -> no automatic walk. Use `meta.tempo` if the
     composer/brief supplies one; otherwise a neutral default, reported, never
     enforced.
   - `instrumental_bars_for` -> no `share_max` rejection; report the share.
   - `grow_sections_to_bars` -> the padding becomes an opt-in suggestion, not
     an automatic rule.
3. **`abc_common.py`:** delete `max_phrase_seconds` from `DEFAULT_TARGETS`;
   delete `VOCAL_FORWARD_INS_UNDER_VOCAL`.
4. **`validate_and_inspect.py`:** `duration_flags` -> `duration_notes`
   (info); `meta.targets` only fail when the owner declared them.
5. **`SKILL.md`:** rewrite the tempo/share paragraph; keep the hard-gate list.
6. **Tests:** a score at 89 BPM with a 30% non-vocal share must pass (with a
   report); a 200 s or 280 s score must not fail for taste; a run with no BPM
   must not be forced to 66.
7. **Measure:** same lyrics, composer free. Record the tempo and share it
   chooses; compare with y (89 / 30.5%) and with the frozen 66 / 6.2% baseline.

This is a functional change, so it is 0.2.21, not a documentation patch. It
should be built in a worktree and measured before any commit.

## What this audit does to the earlier verdict

The round-2 verdict said: "F5 = the frame is the tool's doing; use a form
plan." Under the charter, the correct statement is: **the tool should not
impose a frame at all.** The form plan was a workaround for a taste gate, not
a fix. F1/F2 remain the composer's choices; that part of the verdict stands.
The "documented result only" decision was made before this charter was
applied; it does not survive P0.
