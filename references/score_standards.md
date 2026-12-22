# ABC Score Standards — YuE2 Native Dialect

**Audience:** an AI agent asked to write an ABC score that **YuE2** can consume.
**Scope:** what YuE2's native ABC dialect accepts, what its parser rejects, and what causes bad conditioning or glitches during YuE2 generation. This is **not** a general ABC 2.1 guide and contains no project-specific style, corpus, or duration rules. For validation inside this skill, see §6; downstream host tools are named separately there.

**Sources of truth:** YuE2's `yue2-music` skill docs (its abc-editing, generation-and-covers and abc-repair references), the SheetSage2 native `score_to_abc` / `validate_serialized_abc` serializer, and the vendored official helper `plumbing/yue2_instrumental/abc_tools.py` (in the downstream YuE2 host project, not in this skill pack).

YuE2's external ABC input is a **fixed two-voice symbolic plan**. It is not full ABC, and the generator does not repair an invalid score. A syntactically valid score is still only a symbolic condition; it does not guarantee every note is sung/played in the audio.

---

## 1. Hard format contract (native parser rejections)

Output **one raw UTF-8 ABC file**, LF line endings, no Markdown fences, no BOM, no prose, no blank lines, no trailing junk.

### Exact header

The header must be in this exact order and form:

```abc
X:1
T:
M:4/4
L:1/32
Q:1/4=88
V: Vocal clef=treble name="Vocal Melody" snm="Vocal"
V: Ins clef=treble name="Ins Melody" snm="Inst."
K:Dm
```

- `X:1` — exactly this first line.
- `T:` — **empty**. Do not put a title in `T:`.
- `M:<n>/<d>` — one explicit fractional meter; numerator positive integer, denominator a positive power of two up to 1024 (e.g. `4/4`, `2/4`, `3/4`, `6/8`, `5/8`, `7/8`). Do not write `M:C` or `M:4/4` twice in the header.
- `L:1/<d>` — one unit length for the whole score; denominator a power of two up to 1024. `L:1/32` is the common native choice; `L:1/16` or another power of two is accepted if every bar is expressible. Do not change `L:` mid-score.
- `Q:1/4=<integer>` — positive integer quarter-note BPM. One tempo only, fixed for the whole score. `Q:81` or non-quarter tempos are not native; convert them.
- Two exact voice declarations, in this order:
  - `V: Vocal clef=treble name="Vocal Melody" snm="Vocal"`
  - `V: Ins clef=treble name="Ins Melody" snm="Inst."`
- `K:<key>` — one standard major or minor key signature from the helper's 15 major and 15 minor spellings (`Cb`, `Gb`, `Db`, `Ab`, `Eb`, `Bb`, `F`, `C`, `G`, `D`, `A`, `E`, `B`, `F#`, `C#`; `Abm`, `Ebm`, `Bbm`, `Fm`, `Cm`, `Gm`, `Dm`, `Am`, `Em`, `Bm`, `F#m`, `C#m`, `G#m`, `D#m`, `A#m`). `Cb` and `Abm` are seven-flat key names and are accepted. Do not write `K:B minor`, `K:C:maj`, modal names, or tonic spellings outside that list such as `G#` major or `Fb` major; use `K:Bm`, `K:C`.

### Body layout

The body is a sequence of **groups**. Each group is a `V: Vocal` block immediately followed by a `V: Ins` block:

```abc
% verse
V: Vocal
"Dm"D8F8A8G8|F8E8D8z8|
V: Ins
D8F8A8G8|Z|
```

Rules:

- **Both voices are mandatory** in every group and must cover the same number of measures and the same elapsed time.
- Each voice block has **exactly one music line** (after any group-boundary `M:` / `K:` fields). Do not split a voice across multiple music lines.
- Each music line contains **1–4 measures** after expanding `Z` rests.
- Music lines must end with a **plain `|`**. Do not end with `|]`, `]`, or no barline. An empty measure (`||`) is invalid.
- Section comments are lines starting exactly with `% ` (percent + space) on their own line **before a group**, never inside a voice block. Use only these exact labels:
  `% intro`, `% verse`, `% pre-chorus`, `% chorus`, `% bridge`, `% interlude`, `% outro`.
  Do not append numbers or suffixes (`% verse_1`, `% interlude_2` are rejected by the strict instrumental converter). `% interlude` maps to `bridge` in `generate.py`'s tag plan. `% instrumental` is accepted by the low-level instrumental compiler but is **not** in `generate.py`'s `lyrics_from_score` tag vocabulary: `generate.py` warns and ignores it, and a score with no other valid label fails. `generate.py`'s tag plan strips trailing digits, so it accepts `% verse_1`; that does not make suffixed labels legal for the strict instrumental converter. Keep exact section ids in `song.report.json`, not in the ABC comments.
- No blank lines. No `%%` directives. No additional `X:` tune or trailing text after the final barline.
- Both voices are **monophonic**: no stacked notes, no chords written as note stacks, no overlapping notes within a voice. `Ins` is one monophonic melodic line (instrumental theme/solo), not a piano accompaniment staff.

### Meter, key, and tempo changes

- A meter change starts a **new group** with the same `M:` field added immediately after **each** `V:` line (after `V: Vocal` and again after `V: Ins`), before its music line.
- A key change starts a **new group** with the same `K:` field added immediately after **each** `V:` line, or can be written inline as `[K:<key>]` **attached to the music line** at the same musical position in **both** voices:
  ```abc
  V: Vocal
  [K:Dm]D8F8A8G8|...
  V: Ins
  [K:Dm]D8F8A8G8|...
  ```
  **Never write `[K:...]` alone on its own line inside the body** (e.g. a line containing only `[K:Dm]`). The strict helper reads that as a music line and rejects it because it does not end with `|`. For instrumental conversion tools, prefer group-boundary `K:` fields; the converter accepts an inline key change at a bar start and rejects one that occurs inside a measure.
- Meter and key timelines must match between `Vocal` and `Ins` exactly.

Example of a group-boundary meter/key change:

```abc
% verse
V: Vocal
M:2/4
K:G
"G"G8z8|G8z8|
V: Ins
M:2/4
K:G
D8F8|Z|
```

- Tempo cannot change mid-score; there is only the single integer `Q:1/4=` header. Encode rubato/feel in the style prompt, not as multiple tempos in ABC.

### Pitches, durations, rests, and ties

Pitch letters `A-G` are octave 4; lowercase `a-g` are octave 5. `C` = C4 = MIDI 60; `c` = C5 = MIDI 72; `C,` = C3; `c'` = C6. Octave marks `,` lower and `'` raise by octaves.

Accidentals: `^` sharp, `_` flat, `=` natural, `^^` double sharp, `__` double flat. Native YuE2/SheetSage2 convention propagates an accidental by **letter across all octaves** until the next barline or key change (after `^F`, both `F` and `f` are sharp in that bar). Tied continuations across a barline retain the previous pitch. If you are translating from another ABC parser that resets accidentals per octave, write the explicit accidental on every affected note instead of relying on that parser's semantics.

Allowed duration multipliers are **only**:

```text
1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48
```

Each duration is a multiplier of the `L:` unit; a missing number means `1`. No fractional durations such as `/2`, no tuplets `(3`, no grace notes `{...}`, no broken rhythms `A>B`, no ornaments/decorations. Split an unsupported duration into allowed values joined by same-pitch ties:

- `E10` must be written `E8-E2` (ties on the same pitch).
- A rest has no tie: `z10` becomes `z8z2`.
- A chord change under a held note must split the note with a tie: `"C"E16-"Am7"E16` (the second token must not become a new attack unless that is intended).

Every measure must sum **exactly** to the active meter in `L:` units. Examples with `L:1/32`:

| Meter | Units per measure |
|---|---:|
| `2/4` | 16 |
| `3/4` | 24 |
| `4/4` | 32 |
| `6/8` | 24 |
| `5/8` | 20 |
| `7/8` | 28 |

Rests:

- `z` / `zN` — ordinary rest of the given duration.
- `Z` — one complete resting measure in the current meter.
- `Z2`, `Z3`, `Z4` — two, three, or four consecutive complete resting measures. `Z1` is invalid (use `Z`), and there is no `Z5` or higher because groups hold at most four measures.
- `Z` counts measures, not `L:` units. Do not compress a rest that contains a chord or key change into `Z`; keep ordinary `z` rests at the event positions. A rest cannot carry a tie, accidental, or octave mark.

Ties `-` may connect only equal sounding pitches. No tie may enter a rest, and no tie may remain unresolved at the end of the score.

### Chord symbols

Chord symbols are **allowed only in `Vocal`** and only as double-quoted symbols:

```abc
"Dm"D8F8A8G8|"Gm"z32|
```

- Supported qualities (exact suffixes): `major` (no suffix), `m`, `dim`, `aug`, `7`, `maj7`, `m7`, `dim7`, `m7b5`, `sus4`, `sus2`, `6`, `m6`, `7sus4`, `m(maj7)`.
- Roots and optional slash basses use pitch names with optional sharps/flats/double accidentals, e.g. `"Dbaug"`, `"F#m7/C#"`, `"Gm6/Bb"`, `"A7/E"`.
- Unsupported: colon syntax (`"C:maj"`), extensions (`"Cmaj9"`, `"C13"`, `"A7alt"`), numbered slash degrees (`"/1"`), arbitrary annotations. Reduce them to a supported core chord rather than inventing syntax.
- Chord symbols belong only in `Vocal`, even while `Vocal` is resting. `Ins` must not contain chord symbols. Put a chord at the onset it applies to; do not put conflicting chord symbols at the same onset.
- If the chord changes during a held note, split the note with a tie as above so the chord event has an exact onset.

---

## 2. Additional hard rules and conditioning pitfalls

These mix parser rejections and conditioning traps: some are rejected by the strict helper, while others parse but produce wrong endings or harmony:

1. **Sounding final note instead of a clean final rest.** The structural parser can accept a score whose last bar contains notes, but YuE2 may sustain or cut the final note and/or run past the score. End the score with a pure full-bar rest in **both** voices after the final cadence:

   ```abc
   V: Vocal
   D8z24|Z|
   V: Ins
   D8z24|Z|
   ```

   Use a pure `Z|` in the last bar of both `Vocal` and `Ins`. If the last musical bar is a rest that carries a chord (for example `"Dm"z32|` in `Vocal`), do not turn it into `Z`; append a separate `Z|` stop bar in both voices after it. This is the clean native stop signal; do not rely on `]` or a final note as the ending.
2. **Mode / chord mismatch.** `cot="full"` expects a melody-and-chord score (chords in `Vocal`); `cot="melody"` expects a **chord-free** score. Supplying chords with `cot="melody"` does not strip them automatically. Supplying an external ABC bypasses the symbolic planner, so the score is used as given and cannot be repaired by the model.
3. **Tempo/description mismatch.** Put the intended tempo in `Q:1/4=` and keep the style text consistent with it. A score at one tempo while the prompt requests a very different tempo degrades conditioning.
4. **Accidental convention mismatch.** If a note's sounding pitch depends on a per-octave accidental convention from another ABC tool, the native parser may hear a different pitch. Write explicit accidentals where there is any ambiguity.
5. **More than four measures per line, or splitting voices across multiple lines.** The native exporter groups 1–4 measures with one `V: Vocal` line followed by one `V: Ins` line. Longer groups/other layouts are rejected by the strict helper and are outside the native format. A long section may use several groups, each with its own `V:` pair; never put two music lines inside one `V:` block.
6. **Standalone `[K:...]` lines.** A line containing only `[K:Dm]` inside the body is rejected by the strict helper; it is not a valid substitute for a group-boundary `K:` field. See §1 ("Meter, key, and tempo changes").
7. **Unsupported ABC features.** The helper rejects tuplets, grace notes, slur parentheses, broken rhythms (`>`/`<`), decorations (`!...!`), note stacks `[...]`, repeat signs `|:`/`:|`, alternate endings, `D.C.`/`D.S.`/`Coda`, `w:`/`W:` lyric lines, custom voices/directives, `P:`/`R:` fields, multiple `X:` tunes, `%%` directives, `%abc-`/`I:abc-creator` metadata, and `%%MIDI gchordoff`. Repeats must be written out in performed order.
8. **Polyphony or overlap inside one voice.** Both parts are single melodic lines. Do not put stacked note stacks in either voice; move chords into `Vocal` chord symbols and keep `Ins` monophonic. Overlap between `Vocal` and `Ins` is not a format error; the instrumental converter resolves it by its documented priority.

---

## 3. Not YuE2 format requirements (musical taste, not compatibility)

YuE2's parser does **not** require any particular:

- maqam, key, mode, chord progression, or harmonic vocabulary;
- melody contour, step/leap ratio, repeated-note rate, register, or vocal range (beyond MIDI range 0–127);
- note density, note-per-syllable count, rest percentage, off-beat ratio, or phrase shape;
- exact number of bars, sections, or duration (aside from the tempo/meter math);
- lyric syllable mapping or pronunciation sidecar in the ABC itself.

Those are compositional choices. Do not add non-native `w:` fields, phoneme annotations, or extra directives to encode them; keep the ABC limited to the dialect above. Only the fixed header/body structure, exact timing, tie/accidental semantics, chord vocabulary, and clean ending are YuE2 format/conditioning requirements.

---

## 4. Minimal valid score

```abc
X:1
T:
M:4/4
L:1/32
Q:1/4=88
V: Vocal clef=treble name="Vocal Melody" snm="Vocal"
V: Ins clef=treble name="Ins Melody" snm="Inst."
K:Dm
% intro
V: Vocal
"Dm"z32|z32|
V: Ins
D8F8A8d8|d8A8F8D8|
% verse
V: Vocal
"Dm"D8F8A8G8|F8E8D8z8|
V: Ins
D8F8A8G8|Z|
% outro
V: Vocal
D8z24|Z|
V: Ins
D8z24|Z|
```

This validates with the official strict native helper (`abc_tools.py inspect`).

---

## 5. Repair checklist for non-native input

If a score comes from another ABC source/LLM and fails the native helper, repair deliberately rather than guessing:

| Issue | Repair |
|---|---|
| Markdown fences, BOM, curly quotes, reordered header | Strip wrapper; normalize to exact header order and straight quotes. |
| `T: Title` or non-empty `T:` | Set `T:` empty. |
| `M:C`, `Q:81`, `K:B minor` | Normalize to `M:4/4`, `Q:1/4=81`, `K:Bm`. Convert non-quarter tempos to quarter BPM. |
| Other voice names / inline `V:` | Build one melodic line per role; map the lead to `Vocal`, supporting melody to `Ins`; never keep multiple simultaneous voices. |
| Note stacks `[Bdf]` / polyphony | Choose the lead note and move harmony to `Vocal` chord symbols; keep both voices monophonic. |
| Tuplets, grace notes, fractional durations, broken rhythms | Compute real durations and quantize onto a finer power-of-two grid; express with allowed duration values and ties. Record any quantization. |
| Repeats, alternate endings, D.C./D.S./Coda | Expand the repeats in performance order explicitly. |
| Pickups / incomplete bars / overfull bars | Every bar must sum exactly to the active meter. Pad a pickup bar with explicit rests to the full active meter, or give that group an explicit shorter `M:`; never silently shorten or overfill a bar. |
| Excess/unsupported chords, wrong chord staff | Reduce to supported quality vocabulary; put chords in `Vocal` only at their exact onsets. |
| Lyrics `w:`/`W:`, dynamics, articulations, MIDI directives | Move to style/lyrics prompt or discard from ABC; keep ABC limited to native notes, rests, chords, section labels. |
| Multiple `X:` tunes | Treat each separately; do not concatenate. |
| Standalone `[K:Dm]` line or multiple music lines under one `V:` | Rewrite as one music line per `V:` block; move key changes to a group-boundary `K:` field after each `V:` line, or attach `[K:...]` to the music line at the same position in both voices. |
| Section labels with numbers/suffixes (`% verse_1`, `% interlude_2`) | Use exact labels only (`verse`, `interlude`); strict instrumental conversion rejects suffixed labels. |
| Ending on a note or `|]` | Write final barline plain `|`, add a pure final full-bar `Z|` rest in both voices after the cadence; if the last musical bar is a rest with a chord, add a separate `Z|` stop bar. |

---

## 6. Validation before generation

In this skill, write the score only through `compile_abc.py` and run
`validate_and_inspect.py` on `song.abc` with its compiler report. The
validator's native-format check covers the closed rules in §1 and §2: exact
header, canonical section labels, native chord vocabulary, allowed durations,
rest/tie rules, key/meter timelines and the clean stop bar. A native-format
error on a compiled score is a hard error. On an external bare ABC file the
same findings print as informational notes, not as a delivery gate.

If the downstream YuE2 host project is available, its vendored strict helper is
the reference parser:

```bash
python3 plumbing/yue2_instrumental/abc_tools.py inspect score.abc
```

(In the upstream YuE2 skill this is `python scripts/abc_tools.py inspect
score.abc`.) Neither of those paths is shipped in this skill pack.

A successful strict parse means the score has valid native structure and exact
events. It does **not** validate section labels, does **not** guarantee
`generate.py` will derive a tag plan, and does **not** prove musical quality or
that YuE2 will realize every note; listen to the generated audio and inspect
the result separately.

Downstream host dry-run (also outside this skill pack), against the manifest
that will use the score:

```bash
python3 generate.py path/to/manifest.json --dry-run
```

This must succeed with no error and with no warning whose text includes:

- `no section comments in the tag vocabulary` — the score lacks a valid `%` label for `lyrics_from_score`;
- `ABC score has no final full-bar rest` — append a pure `Z|` stop bar in both voices;
- `the score's length could not be parsed` — only use the native constructs in this document.

That dry run checks tags, score length/cap and the final rest only; it does not
validate all native syntax. `generate.py` is more lenient than the strict
helper in some places (for example it accepts standalone `[K:...]` lines and
multiple music lines per voice, and its tag plan strips trailing digits from
section labels), so do not use its acceptance as permission to emit those
forms; keep the score strict-native.

If the score will be converted into an instrumental/melody cover with the
downstream YuE2 helpers (`plumbing/instrumentalize_scores.py`,
`plumbing/melody_score.py`), also ensure:

- `Vocal` and `Ins` are each monophonic and do not contain overlapping notes within the voice; overlap between `Vocal` and `Ins` is resolved by the converter's documented priority;
- there are no inline `[K:...]` changes inside a bar (normalize key spelling/pitches first or use a group-boundary key change);
- every section label is an exact string from the converter vocabulary: `intro`, `verse`, `pre-chorus`, `chorus`, `bridge`, `interlude`, `instrumental`, `outro` (`instrumental` is accepted by the converter but not by `generate.py`'s `lyrics_from_score` tag plan; avoid it for scored songs that derive lyrics from the score).
