# Provenance of the abcsim assets

These files come from `akbargherbal/abcsim`, handoff revision **3**:

- tag: `handoff-0.2.3-r3`
- commit: `91a999f94d6cdce600c9b95dd048b7c58462af9a`
- folder: `handoff/skill_0.2.3/`

At integration time the abcsim remote's `main` pointed at `91a999f`; the `r3`
tag name was not published on the remote (only `handoff-0.2.3-r2` was). The
commit, not the tag name, is the pin. Do not substitute `handoff-0.2.3-r2`:
its `novelty_check.check()` is broken.

## Source corpus

- 670 Suno-generated songs, transcribed with SheetSage2 into two-voice ABC.
- The source selection is **4–5/5-star Arabic pop**.
- 599 kept after near-duplicate removal (71 near-duplicate files removed).
- 596 have a usable vocal track and are represented in the fingerprint bank.
- Transcriptions use 12-TET quantization, so there are no quarter-tones.
- The corpus has no lyrics and no rating labels; it has no expert human
  curation beyond the star-rating selection.

**The phrases and fingerprints derive from AI-generated songs.** They are the
owner's source material: copy, adapt and reuse them. The source matcher and the
provenance ledger are receipts for the human reviewer; they are not warnings,
originality tests or plagiarism verdicts.

## Files and SHA-256

| File | Bytes | SHA-256 |
|---|---:|---|
| `assets/phrase_bank.json` | 34,788 | `a0253b2a55c6ac9975546197718b6e29a289a217c2916ca4ae809e1d1b4a446d` |
| `assets/corpus_fingerprints.bin` | 630,382 | `d2bfa38503e8ba6cdaebbfc09b502a4699ac97b038352fbbd0a63a6f1c6b4830` |
| `assets/corpus_profile.dedup.candidate.json` | 20,371 | `69980610e4db09953fb8473e424ac637e5220103125f440ab3b50d90104df430` |
| `scripts/novelty_check.py` | 15,443 | `d153fdd4d6e24be0deaf504eb4a7a1792c17ed5a86033afc4ee55f160c49865f` |
| `scripts/corpus_use.py` | 7,845 | `1eeadd5eb5faae3a2185c5c90898fa6c57d36f6710facf347009fea44ca5ef80` |
| `tests/fixtures/suno-0100.abc` | 4,563 | `f819582caf1eca48225f87cccb55f7bf91db1afa0e16063c5e767c343597d2d7` |

`tests/fixtures/suno-0100.abc` is an unmodified corpus song from
`670_arabic_songs_abc_scores.zip` (same abcsim commit). It exists as the
positive control for the source match and as a whole-song reuse fixture. It is
source material; copying and adapting it are allowed.

## What is shipped and what is not

- `phrase_bank.json` — shipped; read by the runtime tools that offer phrase
  material (`intake_lyrics.py`, `sketch_melody.py`, `corpus_use.py`). The
  `build_rhythm_vocab.py` builder is a source-checkout maintenance script and
  is not installed.
- `corpus_fingerprints.bin` — shipped (`bottom-256` sketch, stamped threshold
  `0.08`), read by `novelty_check.py` and `validate_and_inspect.py`.
- `corpus_profile.dedup.candidate.json` — **not shipped**; kept in the source
  checkout for inspection only. `assets/corpus_profile.json` is unchanged.
- `novelty_check.py` — the source matcher, shipped beside `abc_common.py`.
- abcsim's `assets/alt/` fingerprint variants (`full`, `k512`, `k128`, `k64`)
  are **not** shipped. Phase 7 may swap one in later.
- abcsim's own source, tests, and documentation are not copied.
- The installed skill carries runtime files only. Test fixtures such as
  `assets/example_prompt.txt`, `example_intake.json`, `example_fill.json`,
  `example_blueprint_skeleton.json` and `example_craft_intake.json` stay in
  the source checkout for tests and study; the four behavior examples named
  by `references/vocal_craft.md` are installed.

`novelty_check.py` (the source matcher) is MIT-licensed (Copyright (c) 2026
akbargherbal), the same license as this repository.

## Source profile and fixtures (not from abcsim)

These files are not abcsim assets. They are the owner's source measurements and
the regression fixtures built from them.

| File | Role |
|---|---|
| `assets/target_profile.json` | `target_profile/2`, measured from the four LoRA transcriptions below. Regenerate with `scripts/measure_targets.py`; do not hand-edit. |
| `tests/fixtures/target/lora/*.abc` | The four SheetSage2 LoRA transcriptions of the same 28-line poem (2/4 or 4/4, 70–77 BPM). These set the four-file bands. |
| `tests/fixtures/target/sectioned/goldfish_sectioned.abc` | The labelled goldfish reference. It supplies the section-dependent metrics (`verse`/`chorus` medians, peak, density, lengths, contour overlap), which are one-file evidence (`n=1`). |
| `tests/fixtures/target/agent/bear_agent_4-4_93bpm.abc` | The agent's 4/4 candidate-like score. It is the regression case for the target deltas (range, Ins density, repeat, chords), not a quality reference. |
| `tests/fixtures/form/goldfish_form.json` | A `form_plan/1` fixture: intro 17, verse 40, chorus 24, bridge 9 with a 1/4 bar, final chorus 42. |
| `tests/fixtures/target/lyrics_only.txt` | The 28-line/399-syllable lyric portion used for pace and the intake `SCORE` stop test. |

The exact owner file `hilarious-goldfish.abc` was not in the fix pack, so the
reference is inferred from exact metric agreement with the goldfish LoRA
transcription. Section labels for the other three LoRA files are not available;
that is why every section-derived value is marked `n=1` and no four-file
section distribution is claimed.
