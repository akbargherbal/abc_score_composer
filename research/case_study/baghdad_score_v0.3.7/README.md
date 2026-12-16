# Case study: the v0.3.7 `baghdad_score` package

This is the complete generated package from the **v0.3.7 run (Claude,
2026-12-12)** on the Baghdad poem. The owner supplied it on 2026-12-16 as the
case study for the next sessions, under the lenses developed on 2026-12-15 and
2026-12-16.

- **Archive:** `0307_baghdad_score.zip`
  (sha256 `6eb6bbf7f6a8bb0a45570fc785a8ec4cea10221e19250e4d6f0fb2940a87e317`).
  The extracted files sit beside it unchanged.
- **Score:** `09_song.abc` is the report's `baghdad_score`: `M:4/4`, `L:1/16`,
  `Q:1/4=92`, `K:Dm`, two voices, 97 bars (96 + stop bar), 418 notes. It is
  byte-identical to the file the owner supplied as `/content/09_song.abc` on
  2026-12-16.
- **Version:** written by **v0.3.7** (`15_trace.jsonl`: `package_out.py` 0.3.7).
  The research branch sits on 0.3.8; the latest release is **v0.3.9**. 0.3.9
  relaxed some gates (target waivers, optional plan mean pitch, adapted style
  terms without a number), but the architecture is the same: plan first, gates
  count, read-back measures.
- **Why it is committed:** the repo rule is "do not commit generated output."
  The owner explicitly asked for this package to be kept as the case study, so
  it is a deliberate exception. Do not treat it as a template.

## What is in the package

| Files | What they are |
|---|---|
| `00_lyrics.txt`, `01_lyrics_working.txt` | The poem as received and worked. |
| `02_brief.json`, `02_brief.md` | Brief, assumptions, style ledger, and five lines the agent wrote (B1–B5). |
| `03_shape.json`, `03_shape.md` | Sections, relations, anchors. |
| `04_form_plan.json`, `04_plan.json` | The plan: bars per section. |
| `05_lyrics_scan.json`, `06_intake.json` | Syllable scan, intake, `line_plan`. |
| `07_blueprint_skeleton.json`, `08_fill.json` | The bar skeleton and the filled melody. |
| `09_song.abc` | **The score.** |
| `10_song.report.json`, `10_craft.json` | Report and craft tests (9/9 pass). |
| `11_song.validation.abc` | Validation copy. |
| `12_record.json`, `12_record.md` | The record card. |
| `13_read_back.json`, `13_read_back.md` | Read-back numbers for the five ear questions. |
| `14_provenance.json`, `15_trace.jsonl` | Provenance and content hashes. |
| `16_work/` | The agent's own generators and scratch: `gen.py`, `gen2.py`, `finalize.py`, `update_plan.py`, `lines.json`, `lines_bars.json`, `budget.json`, `blueprint_skeleton.orig.json`. |

Suggested first read: `02_brief.md` → `03_shape.md` → `04_plan.json` →
`09_song.abc` → `13_read_back.md` → `16_work/gen2.py` → `06_intake.json`
(`line_plan`).

## What the package already shows

Starting facts for the agenda, not conclusions:

- **The ceiling shrank the form.** `02_brief.md`: the full lyric is 120 bars and
  "overruns the 265 s ceiling at every tempo in range, so the form is compressed
  to 96 bars at 4 bars per line; 92 BPM gives 250 s." The ceiling comes from a
  corpus-derived fit (`06_intake.json` `duration.source`: cap 0.371 s/letter,
  p95 upper bound). A duration statistic became a gate and set the box.
- **The box is in the generator.** `16_work/gen2.py` writes each vocal line as
  3 pitch bars plus an answer bar, or 4 pitch bars whose last ends `r:1`. The
  four bars are not only the plan's budget; the composer's own script hardcodes
  the box (and the trailing rest).
- **The plan's breath was computed and not used.** `06_intake.json`
  `line_plan` gives every line weights, an inner breath on 24/24 lines, and
  varied endings (`ending_rest` 2, `ending_hold` 7, `ending_run` 15). The score
  has **no inner breaths**; every line ends with a rest — 13 with a single beat
  (`z4`), 11 with a whole silent bar (`Z`).
- **The agent wrote its own test.** `02_brief.md` B2–B5 are checkable lines the
  agent authored; the read-back hits them (`24 of 24 lines end with a rest`;
  instrument 36 of 97 bars; chorus +5.2 st; outro lowest).
- **The instrument is silent because the brief asked.** B4 asks for the
  instrument "under fewer than half of the sung bars"; the instrument is silent
  for 61 of 97 bars and speaks in one-bar answers. The style asked for call and
  response; the proxy counted bars.
- **The chorus is 8 bars after a 32-bar verse**, the same size as the intro and
  outro; `chorus_2` copies the chorus head. The song has only two sizes.

## Agenda for the next session

Big-picture questions only. Plain English, one question at a time. The 177
dataset is a sanity check after the score, never an input to it. The Claude
chat session is context for the owner's concerns, not evidence. The full
background is in `research/sessions/2026-12-15.md` and
`research/sessions/2026-12-16.md`.

### A. What are we doing in the workflow that defeats the end goal?

1. **The clock shrinks the form.** A corpus-derived duration ceiling forced the
   poem from five bars per hemistich to four. Is the ceiling serving the song
   or ruling it?
2. **The four-bar box lives in three places** — the plan budget, the intake
   share, and the composer's generator. Which one can move without the others
   putting the box back?
3. **The agent writes its own checkable lines** (B2–B5) and then passes them.
   Is the song passing the agent's numbers instead of the owner's ear?
4. **The instrument is silent because the brief asked for silence.** Which one
   is the mission — the style word or the countable proxy?
5. **The breath the words asked for was computed and dropped.** Why can the
   intake card be ignored without anyone noticing?
6. **The chorus is two lines after eight lines of verse.** Is there any
   mechanism in the workflow that could make a chorus the point of a song, or
   only a section with different numbers?

### B. Which tools or constraints cause problems instead of facilitating solutions?

7. **The duration ceiling is a corpus statistic used as a gate.**
   `references/metrics.md` says it "is a gate"; the charter says corpus
   statistics are for the human reviewer, never an input. Is this a charter
   conflict?
8. **Each ear question has its cheapest countable form.** Read-back: 39
   returning cells, 24/24 line ends with rest, 6/6 sections answer. All pass
   while the ear complaint stands. Which of the five ear questions is doing
   real work, and which is a proxy?
9. **The style ledger turns a prompt into a few numbers.** Microtonal ornaments
   dropped; enunciation dropped as production; metal scheduled as
   `chorus_lift=3`; choir adapted to `call_response=0.5`. Which translation
   loses what the prompt was asking for?
10. **The agent wrote its own generator** (`16_work/gen2.py`) and edited the
    skeleton and the plan. Is that the skill being bypassed, or the agent doing
    what an agent does?
11. **0.3.9 relaxed gates, not the architecture.** Do waivers and the optional
    mean pitch touch the line box or the dropped breath, or only the paperwork?

### C. Which assumptions in the workflow may hurt the mission?

12. **"The score is a finished arrangement."** The package decides two voices,
    orchestration, style. Is the seed a finished song, or a hint Suno copies?
13. **"Suno copies what it hears."** If Suno copies words and timing more than
    melody, which parts of this package were wasted work?
14. **"Validity is the goal."** 9/9 gates pass, 0 waived. The package proves
    validity. Is the missing half a chooser (selection), or the order (words
    before bars)?
15. **"The opening bayt can be the chorus."** The target is a modern
    verse/chorus song; the source is a 12-bayt poem. Did the workflow decide to
    reshape the text, or only cast lines as sections?
16. **"A breath is a rest that fills the bar."** If a breath must change with
    the words, what in the pipeline could carry that change when the plan is a
    card, never a gate?
17. **"The plan is memory, not a recipe."** In this package, what did the plan
    decide that the words never got to ask for?

The owner picks the order.
