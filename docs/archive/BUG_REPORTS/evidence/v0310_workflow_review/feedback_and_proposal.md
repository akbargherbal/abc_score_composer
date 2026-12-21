# abc-score-writer: feedback and proposed changes

Based on one song (28 hemistichs, Maqam Kurd) scored twice. Treat it as a lead, not proof.

## The two runs

| | Run 1: skill pipeline | Run 2: own method |
|---|---|---|
| Folder | `1_skill_run/` | `2_own_method/` |
| Score | `song.abc` | `song.abc` |
| Length | 152 bars, 108 BPM, 5:38 | 132 bars, 110 BPM, 4:48 |
| Craft tests | 6 of 6 passed (5 ear tests and melisma) | 3 of 5 passed |
| Failed | none | variation (0.10, needs 0.28), climax (+1 st, needs +2) |
| Rhythm source | heavy/light guess per syllable | feet of al-Kamil, split by hand |

The owner judged the Run 2 score good. No blind comparison has been made.

## What went wrong in Run 1

- **The score was tuned to the checks.** A script added turns until melisma passed (1.32 to 1.52), and the peak was raised to F5 to pass the climax test.
- **The plan was written after the melody**, so the plan check proved nothing.
- **Lyrics were retyped without the performance cues.** `check_lyrics.py` compared the copy with a copy.
- **Duration was invented** (240-275 s) because the owner gave none, then exceeded with `allow_long`.
- `vocal_craft.md`, `metrics.md`, `corpus.md` and the craft example were not read.

## What went wrong in Run 2

- The sample bayt was not shown for approval, although the process promised it.
- No separate plan or lyrics file was saved.
- Syllable counts per foot were checked by code; long and short lengths were not.
- The rhythm repeats heavily.
- One phrase scans only if غَوْغَاءُ جَرَادٍ is sung as غَوْغَا جَرَادٍ.

## Friction in the skill

- **Gate policy conflicts.** Section 5 makes the five ear tests hard gates under `--strict`. Section 6 lists four hard gates and says "Everything else is a report."
- **Decoration.** The melisma target pushes toward more notes; `references/inputs.md` says not to add decoration to reach a target.
- **Over-length lyrics.** Widening the tempo range and `allow_long` are both offered, with no preference when the owner set the BPM.
- **Register.** Nothing found on how to write a baritone line (at pitch or an octave up).
- **"Natural length:"** in section 5 heads commands whose purpose was unclear.
- **Length.** `SKILL.md` was truncated on first view.

## Keep

- The compiler: degrees and beats in, valid ABC out.
- Hard checks on bar sums, syllable counts, range and duration.
- One continuous pass: the model writes, the tools check.

## Change

1. **Start from prosody.** Identify the meter, split into feet, set rhythm from long and short syllables. Flag lines that do not scan, and define a fallback for free verse.
2. **Fit duration before bars per line.** Let the time limit choose four or five bars, and state the melisma cost.
3. **Craft tests become advice.** Change the music only for a musical reason; otherwise report.
4. **State one gate policy** in one place.
5. **Paperwork becomes a "full review" mode.** Default: lyrics, short plan, music, compile, deliver.
6. **Protect the source lyrics.** A script saves the owner's text and tags verbatim first.
7. **Put lyrics under the notes** with `w:` lines from the compiler.
8. **Offer two or three rhythm settings per foot**, varied by section.
9. **Shorten `SKILL.md`** to the default loop, one worked bayt and the input grammar.

## Proposed default loop

1. Save lyrics verbatim.
2. Read duration and BPM; ask or state an assumption if missing.
3. Scan meter; flag problem lines.
4. Fit bars per line to the duration.
5. Short plan: register per section, peak, cadences.
6. Write one sample bayt; in an interactive session, ask for approval.
7. Write the rest and compile.
8. Report failed advice tests; deliver.

## How to test it

Run the old and new versions on three or four poems, at least one not in al-Kamil, and listen without knowing which is which.
