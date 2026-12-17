# Arrangement: form, sketch, second voice and audit

The default loop plans a piece before it writes notes. The lyric tags are
where the words were, not the shape the song must take. Four deterministic
tools sit around the engine:

| Tool | Input | Output |
|---|---|---|
| `arrange.py suggest` | `lyrics.txt`, `brief.json`, time limit | `arrangement.json` (a draft to read or edit) |
| `arrange.py apply` | `arrangement.json`, `lyrics.txt`, `brief.json` | re-tagged `lyrics_working.txt`, `lyrics_scan.json`, `budget.json`, updated `brief.json`, `form_plan.json`, `intake.json`, `blueprint_skeleton.json` |
| `sketch_melody.py` | `lyrics_scan.json`, `form_plan.json`, `brief.json` | `melody.json` draft |
| `write_ins.py` | `blueprint_skeleton.json`, `fill.json`, `brief.json` | the `ins` cells of `fill.json` |
| `audit_score.py` | one or more `.abc` files and `assets/benchmark_profile.json` | HARD/FEEL table; optional `--json` and `--brief` |

## Arrange

```bash
python3 scripts/arrange.py suggest --song-dir song \
  --tempo-min 90 --tempo-max 110 --max-seconds 299
# read song/arrangement.json; edit line bars, section order or cues if needed
python3 scripts/arrange.py apply --song-dir song --engine .
```

`--preset auto` is the default. It picks `epic_arc` (intro, verses, three
choruses, two interludes, outro) when the brief's `targets` or `style_terms`
ask for `chorus_lift`, `call_response`, choir, epic, symphonic, metal, electric
oud, belting or backing voices; otherwise it picks `plain` (intro, verses,
outro). Force `--preset epic_arc` or `--preset plain` when the brief is
ambiguous.

`suggest` tries the richest plan first (`chorus 4 bars/line`, `verse 3`,
`interlude 8`, `lead 8`) and falls back to leaner knobs only if needed. Inside
the first plan that fits `max_seconds * margin` (default 0.98), it chooses the
slowest tempo in the range. `--step` defaults to 1 BPM.

### `arrangement.json`

```json
{"schema": "arrangement/1", "preset": "epic_arc", "meter": "4/4",
 "tempo": 104, "tempo_min": 90, "tempo_max": 110, "step": 1,
 "max_seconds": 299,
 "sections": [
   {"kind": "intro", "name": "Intro", "id": "intro",
    "lines": [1, 2], "line_bars": 3, "lead_bars": 8,
    "cue": "single clean oud | close-mic'd, plate reverb, short decay"},
   {"kind": "chorus", "name": "Chorus 1", "id": "chorus_1",
    "lines": [9, 12], "line_bars": 4, "cue": "..."},
   {"kind": "interlude", "name": "Interlude 1", "id": "interlude_1",
    "bars": 8, "cue": "..."}]}
```

- `lines` is a 1-based inclusive pair of sung lyric lines. Every lyric line
  must appear once, in order; `apply` refuses a gap or a reorder.
- `line_bars` is the per-line bar target. A value below the scan floor is a
  cut and is priced; a value above the floor is capped at the floor so the
  `shorter_line` trade stays legal.
- `lead_bars` / `tail_bars` add instrumental bars to a sung section;
  `bars` sizes an instrumental section.
- The `id` must match the scan's section key (for example `chorus_1.L1`).
  `apply` checks it and names the mismatch.
- `apply` re-tags only `lyrics_working.txt`; `lyrics.txt` and `source.json`
  are never touched, and `check_lyrics.py` must pass.

### Length and the brief

`apply` writes `parameters.meter` and `parameters.tempo`, records the tempo in
`assumptions` when it changed, and puts the arranged form's bars in
`duration.bar_budget`. When the owner's hard limit is higher than the
lyric-derived ceiling, the arranged brief uses that limit as `ceiling_seconds`
and `max_seconds`, and records a `shorter_line` trade with exact `line_bars`
and `cost.beats_per_syllable` whenever any line is shortened.
`budget.json` is regenerated from the saved lyric and keeps the unarranged
floor and room table; a trade card there is expected. `paper.py check-brief`
recomputes from the scan and the trade.

After `apply`, update the brief's style ledger so `scheduled` and `adapted`
rows name the real arranged sections and the declared targets match what the
arrangement can deliver. `audit_score.py --brief` prints a `STYLE` warning for
a dropped word or a row with no recorded delivery. `check-brief` stays the
validator.

## Melody sketch

```bash
python3 scripts/sketch_melody.py --song-dir song
```

The sketch writes a complete `melody/1` file: one pitch per scanned syllable,
degrees inside the maqam, a low intro/verse register, each chorus higher than
the last, sadr endings open and ajuz endings on the tonic, a step limit with
phrase-head leaps, and two-note turns on a share of heavy syllables (or spread
through the line when the scan has no weights). It prints a contour table.
Read it, then overwrite any line in `melody.json` where the phrase should say
something specific. The sketch is a draft; the model still owns the melody.

`--melisma` sets the share of syllables given a two-note turn (default 0.22);
`--maqam` overrides the brief's maqam; `-o` writes another path.

## Second voice

```bash
python3 scripts/write_ins.py --song-dir song
```

Run it after `author_fill.py` and before `compile_abc.py`. It writes only the
instrument cells:

- **lead-in / tail**: an oud taqsim that states the maqam and lands on the
  dominant or tonic;
- **interlude**: gallop, rising and falling 16th-note runs, sequence and
  cadence; the second interlude adds a swell and held top note;
- **sung bars**: an answer figure at the end of each line, more gallop bars in
  verse 2, choruses and the final chorus (the wall of sound);
- **outro**: the final bar is a full-bar rest, so the compiler does not add an
  extra rest bar after the planned form.

The patterns are written for 4/4. Another meter exits with a clear message;
the composer writes that second voice by hand. Every bar sums exactly and
every note is a maqam degree. The script is idempotent.

## Audit

```bash
python3 scripts/audit_score.py song/song.abc --max-seconds 299 \
  --maqam kurd --brief song/brief.json
```

`audit_score.py` prints one column per score so a new score can sit beside a
reference. Bands are in `assets/benchmark_profile.json` (override with
`--profile`). `--json` prints the measurements.

HARD rows describe the brief's core promises: duration under the limit with
the profile margin, vocal maqam fit (flat second present, natural second
absent for Kurd/Bayati), and ending on the tonic. FEEL rows describe what the
ear notices: chorus lift of at least 3 semitones, at least two interludes,
instrumental share 12-40%, average vocal note at most 0.8 beat, instrument
range at least 24 semitones, at least six scale tones, at least 40 notes in
interludes, and instrument under vocal at most 60%.

The audit is a report tool. `package_out.py` does not read it; delivery still
follows the mechanical gates in `references/gates.md`. Exit code 1 means any
input failed a HARD row.
