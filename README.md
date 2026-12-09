# abc-score-writer

A lean, deterministic skill for composing SheetSage2-style two-voice ABC
scores from Arabic lyrics and a style prompt.

The model writes a **Blueprint** (scale degrees, beats, syllables, chords,
motifs). Python does the notation math and validation. No third-party packages.

This is a clean-room replacement for the legacy `02_maqam-score`
patch-by-patch workflow. The old architecture mixed composition with notation
repair; this one separates them: the model composes, the compiler and
inspector measure, and the model patches the Blueprint rather than the ABC.

Version 0.2.x adds the missing **vocal craft** layer. The corpus can measure a
transcription, but it has no lyrics, so it cannot tell whether a tune follows
the words. Since 0.2.19 the default inspector card is deliberately minimal:
hard gates, the lyric `DURATION` result and the measured vocal range. CRAFT,
target comparison, variety, PACE and corpus bands remain in the JSON and under
`--verbose`; the source match is reviewer-only (`--sources`). They are
references measured on a small sample, not targets, and the agent is not asked
to chase them. Since 0.2.7 the score length
is bounded by the Arabic letter count in the lyrics. Form plans, per-bar meter,
intra-bar chords and declared style exceptions are optional Blueprint features.
Since 0.2.8 a `compile_abc.py --check` dry run reports all fill problems at
once, and `references/metrics.md` is the single source of truth for every
number. The rules, terminology and a worked eight-bar bayt are in
`references/vocal_craft.md`; profile provenance is in `references/corpus.md`.
All bands are provisional and advisory.

## Quick start

Run these from the installed skill folder (the repository root in a checkout):

```bash
SKILL=/path/to/project/.opencode/skills/abc-score-writer

python3 "$SKILL/scripts/intake_lyrics.py" --in prompt.txt -o intake.json \
  --skeleton blueprint_skeleton.json

# optional: a target form
python3 "$SKILL/scripts/intake_lyrics.py" --in prompt.txt -o intake.json \
  --skeleton blueprint_skeleton.json \
  --form-plan form.json

python3 "$SKILL/scripts/compile_abc.py" \
  --skeleton blueprint_skeleton.json --fill fill.json -o song.abc \
  --intake intake.json --report song.report.json \
  --validation-out song.validation.abc --strict

python3 "$SKILL/scripts/validate_and_inspect.py" song.abc \
  --report song.report.json --validation song.validation.abc \
  --abc2midi /path/to/abc2midi
```

Write `voc`/`ins` rows in `fill.json`; `syl` defaults to the skeleton but may
be overridden per bar. The skeleton carries a silent starting chord order, so
the score compiles without a harmony decision. The inspector prints the hard
gates, the lyric `DURATION` result and the vocal range; add `--verbose` for the
full measurement card. `--line-plan plan` prints an optional line card; the
default intake omits it. The 0.2.17 duration window still applies.

The delivered `song.abc` uses the YuE2 native two-voice layout: paired
`V: Vocal` / `V: Ins` blocks, one music line per voice, 1–4 bars per line, no
`w:` lyrics, chord symbols on the vocal, `Z` for silent bars, and a final
full-bar rest stop bar when the last bar is not already a rest. The stop bar is
a technical tail; `bars` and `predicted_seconds` stay the musical values, while
`native.file_bars` / `native.file_seconds` describe the serialized file.
`song.validation.abc` keeps the lyric `w:` rows and the older layout for
abc2midi.

### Lyric duration window

Intake sizes the score from the words. From 0.2.15 a lyric with 400–800 Arabic
letters (Unicode `Lo` in U+0600–U+06FF, so tashkeel, punctuation and Latin text
do not count) uses the p95 fit `111.1 + 0.3126 × N`, rounded to ten seconds:
the cap is 280 s at N = 553, the accepted window is 230–275 s. 328–399 and
801–829 use the same window with a thin-data notice; outside 328–829 the old
`0.371 s/letter` cap and tempo 74 are kept.

The window is filled with 4-bar instrumental blocks (intro and outro first,
then interludes) and never by lengthening a verse or chorus line. The tempo
starts at 66 BPM for 2/4 and 110 for 4/4, walks down until a block fits, and
non-vocal bars stay at or below 20% (`share_max`). A tempo in the brief wins;
if it needs a larger share, intake prints a warning instead of changing it.
An explicit `--form-plan` is authoritative (the window is reported, not
enforced), and `--no-fit-duration` keeps the header-derived form. The compiled
score's report carries the window, and the inspector's `DURATION` line flags
both an overrun above `max` and a score below `min`.

## Install

The repository root **is** the skill folder. Install it with the allowlist
script; it copies only runtime files, never `tests/`, `docs/`, release notes or
development scripts:

```bash
# from the repository root (the root is the skill folder)
./install.sh --project /path/to/your/project
# OpenCode:  /path/to/your/project/.opencode/skills/abc-score-writer
./install.sh --project /path/to/your/project --claude
# Claude Code: /path/to/your/project/.claude/skills/abc-score-writer
./install.sh --global              # ~/.config/opencode/skills/abc-score-writer
./install.sh --global --claude     # ~/.claude/skills/abc-score-writer
```

The destination directory name **is** the skill ID: it must stay
`abc-score-writer`, because OpenCode and Claude Code derive the skill name from
the folder. `--force` replaces a non-empty destination; `--list` prints the
allowlist without copying anything.

`abc2midi` is required for validation. Install it with your package manager
(`apt-get install abcmidi`, `brew install abcMIDI`) or set `ABC2MIDI`.

## Corpus profile

`assets/corpus_profile.json` is mined from the 670-file SheetSage2 corpus.
`references/corpus.md` is the readable summary. Rerun the miner with:

```bash
python3 scripts/mine_corpus.py --corpus /path/to/670_arabic_songs_abc_scores \
  --out assets/corpus_profile.json
```

## Target profile (0.2.6)

`assets/target_profile.json` (schema `target_profile/2`) holds reference
measurements from the owner's four LoRA transcriptions of the same 28-line
poem: meter/tempo defaults, the `[51, 91]` range gate, chord and Ins figures,
melody ratios and pace. Section-dependent metrics are one-file evidence (`n=1`)
from `goldfish_sectioned.abc`; the four-file bands are marked provisional. The
numbers stay in the JSON and under `--verbose`; they are not orders. The corpus
stays for structural statistics only. Regenerate from a folder of ABC files,
the words, and a labelled file:

```bash
python3 scripts/measure_targets.py --abc-dir /path/to/transcriptions \
  --lyrics words.txt --sectioned labelled.abc \
  -o assets/target_profile.json
```

Every band is wide, provisional, and named with its source in the JSON. The
The owner's real Style-block brief (`wolf_lyrics_style.txt`) was not in the fix
pack, so intake was checked on the lyrics-only file.

## Optional abcsim assets (0.2.3)

Three assets from `akbargherbal/abcsim` are shipped, all optional and read by
scripts rather than by the model. Their provenance (tag, commit, SHA-256, and
the AI-generated source corpus) is in `assets/PROVENANCE.md`.

- **Phrase seeds.** `assets/phrase_bank.json` holds 48 real vocal phrases in
  the Blueprint `degree:beats` grammar. Intake prints up to three matching
  8-beat seeds by default (`--seeds N`, cap 3; `--seeds 0` opts out):

  ```bash
  python3 scripts/intake_lyrics.py --in prompt.txt -o intake.json \
    --skeleton blueprint_skeleton.json --seeds 3
  ```

  Seeds are stdout-only: `intake.json` and the skeleton are unchanged. They
  are offered only for 8-beat lines; a 16-beat shatr gets no seed rather than a
  mismatched one. `mode=any` marks a fallback when the maqam has no matching
  phrase. The whole block is capped at 400 bytes; each seed names its source
  and bars.
- **Source match (reviewer-only).** `scripts/novelty_check.py` compares a
  compiled melody with `assets/corpus_fingerprints.bin` (a 630 KB bottom-256
  sketch of 596 deduped songs, stamped threshold `0.08`). It prints a neutral
  `SOURCE MATCH` line, with no status or verdict. The inspector shows it only
  with `--sources`; default and `--verbose` are silent. It never fails a build
  or rewrites a melody.
- **Dedup profile candidate.** `assets/corpus_profile.dedup.candidate.json` is
  for inspection only; `assets/corpus_profile.json` is unchanged.

Coverage is uneven: the bank has 8 Kurd, 8 hijaz, 8 rast, 15 nahawand, and
**1 bayati** phrase, and only 3 of 48 phrases are 16-beat. Bayati and 16-beat
lines usually fall back or get no seed. The corpus is AI-generated (Suno,
transcribed with SheetSage2), so a seed is a starting contour, not a quality
guarantee. Phase 6 (does seeding help?) was not run in this environment; seeds
therefore stay off by default.

## Tests

```bash
ABC2MIDI=/path/to/abc2midi python3 -m unittest discover -s tests -p 'test_*.py'
```

The tests cover Arabic syllabification and sadr/ajuz roles, the unvocalized
fallback, a full compile/validate round trip, the report `line_map`,
bar-sum/chord/syllable rejection, craft separation, the LoRA flags matrix and
profile regeneration, form plans and per-bar meter, intra-bar chords, target
comparison, accepted style flags, the intake `SCORE` stop, a miner smoke test,
source-match controls, the syllable-driven line grid, and the seed budget,
schema guard, and 16-beat rule. The 0.2.23 suite is 275 tests, 3 skipped.

## Files

- `SKILL.md` — the workflow the model follows.
- `references/blueprint_schema.md` — full Blueprint schema, `line_map`, form plans, and error codes.
- `references/metrics.md` — the one authoritative table of metric definitions, formulas, reference bands and sources.
- `references/vocal_craft.md` — prosody, phrase shape, motif, register and form.
- `references/corpus.md` — corpus percentiles, forms, chord loops, riffs, dedup note.
- `assets/craft_thresholds.json` — provisional craft thresholds and calibration.
- `assets/target_profile.json` — `target_profile/2`: LoRA range, tessitura, harmony, Ins/melody bands, defaults, and source.
- `assets/example_*` — a working 30-bar example (prompt, intake, skeleton, Blueprint, ABC).
- `assets/phrase_bank.json` — 48 optional 8/16-beat vocal phrases (`phrase_bank/2`).
- `assets/corpus_fingerprints.bin` — bottom-256 source-match sketch (630 KB, threshold 0.08).
- `assets/corpus_profile.dedup.candidate.json` — deduped profile candidate, inspection only.
- `assets/PROVENANCE.md` — abcsim tag/commit, source corpus, SHA-256 for every asset.
- `scripts/novelty_check.py` — stdlib-only neutral source matcher (reviewer-only).
- `tests/fixtures/` — the reference scores, the form-plan fixture, the target/sectioned fixtures, and the source-match control.
- `docs/DEBUG_SESSION_TEMPLATE.md` — the generic 0.2.23 debug-session zip and setup steps (session artifact; not installed by `install.sh`).
- `docs/SESSION_CONTEXT.md` — the v0.2.23 debugging idea, state and reading order.
