# Progress: 0.2.5-preview (session 1)

Status after the first implementation session. The authoritative brief is
`docs/fix_plan_v0.2.5.md`; this file records what landed, what was decided, and
what is deliberately left for the next session. Nothing here claims an improvement
in owner ratings — all checks are offline.

Published: tag `v0.2.5-preview`, commit `15da5d0`, pre-release
https://github.com/akbargherbal/abc_score_composer/releases/tag/v0.2.5-preview
(with `.zip` and `.skill` attached). `main` is pushed to the same commit.

## What is done

| Item | Landed | Where |
|---|---|---|
| W0 harness | Yes | `scripts/measure_targets.py` writes `assets/target_profile.json`. Reuses `abc_common.parse_abc` and `craft_checks.rhythm_variety_ratio`; reports meter, BPM, sung s/line, syl/s, notes/s, notes/syl, long share, whole-song variety, longest run, minutes. `--exclude` measures but excludes files from the bands. Copies of the five fixtures + 28-line poem live in `tests/fixtures/target/`. |
| W0 acceptance | Yes | Running on `fixtures/` (with `*_agent_*` excluded) reproduces the plan's section-2 table within rounding. Regeneration of the shipped profile is byte-identical (`tests/test_target_fixtures.py`). |
| W1 pace | Yes | `parse_style` prefers the target profile's meter/tempo; a tempo in the Style block still wins. `build_skeleton` uses that meter instead of hard-coded 4/4. `est_bars_for` still budgets 2/4/4 bars, so whole-bayt rules are intact. Breath is capped at half a bar in `compile_abc.py`. Default interlude removed from `SKILL.md`; interludes are opt-in. |
| W1 inspector | Yes | `pace` JSON block (sung seconds, total minutes, syl/s, s/line, source) and `pace_flags`; compact card prints `PACE` when syl/s is outside the band. Compiled scores use the report's syllable count; bare ABC uses `w:` lines or an estimate marked `source: estimated`. |
| W2 long notes | Yes | `long_note_share_min: 0.17` → `long_note_share_max: 0.10` (ceiling). Advice rewritten in `SKILL.md` rule 5 and `references/vocal_craft.md`: mostly short notes, 1–1.3 per syllable, rare hold at a cadence; "let the important words ring" and "turn `:.5` into `:1`/`:2`" removed. |
| W3 corpus bands | Yes | Moved from fix-list `flags` to `band_flags`, printed only under `--verbose` as `BAND (info)`. Compact cards on all four LoRA fixtures are clean. |
| W4 variety | Yes | `rhythm_variety_ratio()` added; per-kind **and** whole-song ratios with a 0.28 floor. Repeated sections counted once. Denominator = sung bars, so 2/4 and 4/4 compare. Bear flagged, LoRA clean. |
| W5 verbatim repeat | Yes | `same_as` kept. `verbatim_repeats` metric + `INFO` line pointing at bar-level `from`/`take` with explicit `voc`. Recompiles verified byte-identical. |
| W6 | **Not done by design** | Factual note added to `SKILL.md` and `references/maqam.md`: the label picks the key and feeds a post-hoc check; it does not shape the melody. Chord loop untouched — needs owner approval. |
| W7 example | Yes | Re-authored by halving the old example's note values into 2/4 (30 bars, 84 BPM from the brief, 1.35 notes/syllable, 8% long). Regenerated `example_intake.json`, `example_blueprint_skeleton.json`, `example_fill.json`, `example_blueprint.json`, `example_song.abc`. |
| W7 tests/docs | Yes | New `tests/test_target_fixtures.py` (4 tests). Deliberately updated `test_roundtrip.py` (0.17 assertion → ≤0.10 ceiling + PACE; excellent.txt long-note advisory filtered; 07 now checked for "not whole bayts"), `test_intake_kinds.py` (meter-aware placeholder fill), `test_representable.py` (1.25-beat unrepresentable durations in 2/4, L:1/32), and the fill-override test. Updated `CHANGELOG.md`, `VERSION`, `README.md`, `SKILL.md` front matter, `references/corpus.md`, `references/vocal_craft.md`, `references/maqam.md`. |

## Numbers from this session

Owner's 28-line poem, lyrics-only portion (no `[End]`, no trailing `SCORE` blocks):

| | v0.2.4 baseline | v0.2.5-preview |
|---|---|---|
| meter / tempo | 4/4, 93 BPM (corpus p50) | 2/4, 74 BPM (LoRA median) |
| compiled bars | 112 | 112 |
| sung seconds / line | ~10.3 s budget | 6.46 s |
| total | 289 s (4.8 min) | 182 s (3.0 min) |
| syllables / second | ~1.38 | 2.21 |
| flags | long-note floor fired; corpus-band fix flags; no PACE concept | PACE clean; band notes informational |

Target fixture matrix after the fix:

- `bear_agent_4-4_93bpm.abc`: PACE + long-note + whole-song variety flags.
- `goldfish`, `hog`, `shellfish`, `vulture`: clean compact cards, no PACE, no band note.

Verification: `python3 -m unittest discover -s tests` → **67 tests OK (2 skipped)** (baseline 63). The packaged zip was extracted and the suite re-run there: also OK. Two consecutive recompiles are byte-identical. Mandatory reading 28,074 B / 28,105 B limit.

## Decisions made (revisit only with new evidence)

1. **W1 mechanism:** 2/4 with 4 bars per shatr at ~74 BPM. Three of four LoRA files are 2/4; four bars per shatr keeps whole-bayt rules; this yields ~6.5 s for a 14–16 syllable line, close to goldfish/vulture/hog. The alternative (4/4 with 2 bars per shatr) gives the same beat count. A tempo in the brief wins.
2. **W3 option:** corpus-band flags became informational (verbose-only), not widened. W3 permits either choice.
3. **W2 ceiling:** `max(0.10, 2 × LoRA max 0.025) = 0.10`. Keeps a two-file sample from setting a ceiling below the corpus (~7%) while still catching the agent's 61%.
4. **W4 floor:** `0.85 × LoRA min 0.325 ≈ 0.28`. Whole-song ratio uses repeated-once bars and a sung-bar denominator.
5. **PACE:** syllables/second is the only gating pace metric; seconds/line is printed for context but never flagged on its own, so a short excerpt or a song with instrumental bars is not penalised.
6. **Bare-ABC estimate:** syllables are estimated as note_count ÷ the target's *most melismatic* notes-per-syllable ratio, to avoid falsely flagging a melismatic score as too fast. Source is labelled `estimated`.

## Known deviations and unverified items

- The plan's W1 acceptance asks for a total "well inside 200 to 290 s"; 28 lines × 4 bars in 2/4 at 74 BPM is **182 s**. Reaching 200 s needs ~67 BPM (outside LoRA 70–77) or extra non-lyric bars (forbidden by W1). Kept the stated mechanism and reported the number.
- The replacement example is 1.35 notes/syllable, slightly above the suggested 1.0–1.3 band (about 4% over). Its PACE and long-note metrics are inside the bands.
- No Suno render; no rating claim.
- Owner's `wolf_lyrics_style.txt` was absent from the pack; only `lyrics_only.txt` was available.
- Four transcriptions are thin evidence; every band is intentionally wide.
- `fix_skill.zip` (the unpacked brief) is intentionally untracked and excluded from dist packages.

## Next session — ordered checklist

1. **Get the real brief.** Ask the owner for `wolf_lyrics_style.txt` (lyrics + Style block). Run intake → fill → compile → inspect on it; report tempo, meter, bars, s/line, total minutes, and flags. Do not ask musical questions.
2. **Resolve the 182 s vs 200–290 s mismatch.** Decide, from more transcriptions rather than taste, whether the default tempo should be the LoRA minimum (~70) or whether the plan's total target is simply inconsistent with 4 bars/shatr. Update `target_profile.json` via the harness and re-run tests if the default changes.
3. **W6 approval.** Ask the owner whether to change the chord loop (4 chords → LoRA-like 6–9 including C). Do not change it until approved. The maqam note is already documented.
4. **More LoRA files.** Add them to a folder, rerun `scripts/measure_targets.py --abc-dir ... --lyrics ... -o assets/target_profile.json`, narrow the provisional bands, update `tests/test_target_fixtures.py`, regenerate the release.
5. **Suno check (owner side).** Render one song from a score built with the new defaults. If it still rates 5–6, run the plan's controlled one-variable test starting from the goldfish score (note length, register, chorus copy, chord loop, length), blind twice per variant. Do not add more rules before that.
6. **Optional cleanup.** Bring the shipped example from 1.35 to ≤1.3 notes/syllable if a clean rewrite is available; keep all craft/variety/PACE flags green.
7. **Final 0.2.5 release.** Once the owner's brief and W6 are settled, update `CHANGELOG.md`/`VERSION`, repackage `dist/`, and publish a non-preview release. Do not touch `corpus_profile.json`, phrase bank, register/octave, `max_phrase_seconds`, drums, quarter tones, Ins content, `%%MIDI`, the 2-round patch limit, or any LLM judge.
