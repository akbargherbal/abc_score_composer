# Notes: the arrangement step is the first decisive decision (v0.3.13)

Status: research notes, 2026-12-18. **Not a plan and not a gate.** These are
observations kept so they are not lost when the owner writes the 0.3.14 repair
plan. Branch `research` is documentation-only.

Source of the trace: matching DeepSeek package
`research/redo_982e3dca/samples/deepseek/out.zip`, steps 1–14 of
`research/WORKFLOW_0.3.13.md`. Reference `y` stays at
`research/compare_v0.3.13/samples/y/kurd_982e3dca.abc` and is a quality
direction, not a note template.

**Do not lose these four points (details in the sections named):**
1. The direct cause of the uniform form is `line_bars` being one number per
   section, not per line; the fix candidate is a per-line bar map (§2).
2. The 5-minute limit did not force the cut: 5 bars were unused at 108 BPM,
   and 136 bars at 110 BPM fit 300 s with no trade (§3).
3. It is cascading: the boxes are written into 7 files and all later steps
   sit on them. The step-11 octave slips are the opposite: local data in 13
   lines, fixable without replanning the form (§7).
4. The ceilings disagree (275 / 280 / 284 / 300); 289 s passes only through
   300 (§4).

Whole-walkthrough defect table with importance, urgency and pipeline position:
**§10** (added 2026-12-19). Coverage check of that table against
`research/redo_982e3dca/FINDINGS.md`: **§11** (added 2026-12-19).

---

## 1. What happened

Step 10 (`Form/tempo + skeleton`) is the first step where a musical structure
is actually chosen. Everything before it is setup, words, scan, budget and a
written brief.

The composer wrote its own `arrangement.json` (preset `epic_arc`, modified) and
`arrange.py apply` turned it into the skeleton:

- 8 sections, **130 bars**, **289 s** at **108 BPM**, 4/4.
- Intro 2 lines x 3 bars + 4 lead bars; verse_1 8 x 4; interlude_1 8 bars;
  verse_2 8 x 4; interlude_2 4 bars; verse_3 6 x 4; chorus 4 x 4; outro 4.
- **110 sung bars + 20 instrumental bars (15%)**.
- A recorded `shorter_line` trade: 24 of 28 lines sit at 4 bars, cost
  **1.14 beats per syllable** (the natural floor is **1.41**).
- The scan floors were 5 bars for 24 lines and 4 bars for 4 lines. So the
  arrangement cut 24 lines below their own floor, all by the same amount.

Cost of the tools: `arrange.py options` 0.42 s, `arrange.py apply` 0.72 s,
~23 MB. The model's authoring time is not measurable (no session log in
`out.zip`).

---

## 2. The direct cause: `line_bars` is one number per section

This is the finding to keep. The schema in `arrangement.json` gives a section
one `line_bars` value, and the code applies that same value to every line in
the section:

```python
# arrange.py, lines 423-442
for i in mine:
    lb = int(b["line_bars"])
    floor = int(bylines[i]["est_bars"])
    line_bars[i] = min(lb, floor)
```

So `verse_1` with `line_bars: 4` gives all eight verse lines 4 bars, the
15-syllable line and the 11-syllable line alike. There is no per-line field.
A line cannot get 5 bars unless the composer splits the section into smaller
sections (`verse_1a`, `verse_1b`, ...) or the schema changes.

Supporting evidence:

- `arrange.py` line 181: presets set `"line_bars": chorus_bars if kind ==
  "chorus" else verse_bars` — uniform per section.
- `arrange.py` lines 259-276: every one of the 10 options is priced with the
  same uniform line bars, and all 10 carry a `shorter_line` trade.
- `references/arrangement.md` lines 36-73: `line_bars` is described as the
  per-line target but the example uses one value (`"line_bars": 4`) for a
  whole section.
- `min(lb, floor)` also means a section can never give a line more than its
  scan floor, so the arrangement cannot compensate a long line even if the
  composer wants to.

**Ranking of responsibility**

1. **Tool/schema (primary):** one `line_bars` per section, uniform presets,
   uniform doc example, options that all need a trade.
2. **Composer choice (secondary):** chose 4 bars (better than the 3-bar
   presets), kept the owner's 8/8/6 verse grouping and a 4-line chorus, but
   did not split sections, did not spend the leftover bars on long lines, and
   gave 20 bars to instruments.
3. **Brief (secondary):** no target for line-level contrast, inner rests, or
   chorus development; only "rests at line ends".
4. **Owner's 5-minute limit: not a cause.** It is a budget, and the budget was
   not exhausted (see §3).

---

## 3. The limit was not the problem; the spending was

At 108 BPM, 300 s allows **135 bars**. The song used **130**. Five bars were
left unused. At 110 BPM, 300 s allows **137 bars**; 136 bars at 110 BPM is
296.7 s, which fits the owner's limit with no trade at all.

So the squeeze was a choice, not a forced cut:

- 24 lines were cut to 4 bars while 5 bars were still available in the
  budget.
- The 20 instrumental bars were spent before the vocal lines were topped up.
- Choosing 108 BPM instead of 110 added 5 s and made 136 bars (302 s) look
  impossible.

Owner clarification recorded 2026-12-18: 5 minutes is a **maximum**, not a
target; a shorter song is fine. So the 289 s length is acceptable. The
quality-relevant loss is **room per line** (1.14 vs 1.41 beats per syllable),
not the duration.

---

## 4. What it costs musically

- **Uniform boxes.** Lines of 11 and 16 syllables get the same 4 bars. The
  long line must either crowd syllables or drop breath/melisma.
- **Equal verses.** 32 / 32 / 24 bars with identical line lengths; nothing in
  the structure marks a verse as different from another.
- **Literal chorus.** The 4 chorus lines are the repeated final bayt; without
  a planned difference the second pass is a copy, not a lift.
- **Short interlude_2.** 4 bars against 8 for interlude_1; risks being a short
  repeat of the same idea instead of an answer.
- **Ceiling disagreement.** The same run records 275 s (card), 280 s (cap),
  284 s (p95) and 300 s (owner limit / brief). 289 s passes only through the
  300 door. This does not break the melody but weakens the audit: two tools
  disagree about whether the song is legal.

What it does **not** decide: whether the melody uses the room it has. Rests,
rhythm cells, melisma and a real second voice are written in steps 11-14. If
the melody step breaks the symmetry, the arrangement cost is smaller than it
looks. That is the open question to check next.

---

## 5. Repair directions (candidates for the plan, not decisions)

Ordered by leverage, not by effort.

1. **Per-line bar map.** Let `arrangement.json` carry
   `line_bars: {"verse_1.L1": 5, "verse_1.L2": 4, ...}` (or a per-section
   list), validate the sum, and keep the existing `shorter_line` trade
   pricing. This removes the root cause instead of compensating for it.
2. **Options table with variation.** `arrange.py options` should offer at
   least one no-trade option and one option with per-line bars, and should
   price instrumental bars in the total, so the composer sees the real menu.
3. **Spend the leftover bars.** A rule in the composer brief: if the budget
   has room, give it to the longest lines first, not to a uniform round
   number.
4. **Line-level contrast target.** Add a brief target or a judge note for
   inner rests / breath and for a different ending per verse. Keep it out of
   the gate: the charter says code counts, the mind judges.
5. **Chorus development.** Plan the second chorus pass as a lift (higher
   layer, different ending, or an answer from the instrument) instead of a
   literal repeat.
6. **One ceiling.** Pick the owner's limit (300 s) as the only ceiling,
   propagate it to budget/intake/brief, and make `check-brief` compare the
   brief number with `budget.json` instead of trusting it.
7. **Melody-step compensation.** If the schema change is too large for
   0.3.14, require explicit rests and varied rhythm cells inside the 4-bar
   boxes. This treats the symptom; it does not remove the uniform box.

8. **Leap/octave report row (§9).** `validate_and_inspect` and `audit_score`
   already print `step_ratio`/`leap_ratio`/`repeat_ratio`; they do not flag a
   single interval of an octave or more, so 44 octave-marker slips passed
   `--strict`. A report row (never a gate) such as "largest leap, count of
   leaps >= 8 st, and the bars where they occur" would surface the slips at
   step 14 without ranking taste.

Related reading (not evidence for this song): the line-box family of bugs in
`docs/BUG_REPORTS/bug_report_0.3.10_line_box.md` on `main`.

---

## 6. What would change this conclusion

- If step 11 writes rests, varied rhythm cells and different endings per
  verse inside the 4-bar boxes, then the arrangement is a constraint, not the
  main cause.
- If the matching report shows a healthy rest share and rhythm variety, the
  loss is mostly the literal chorus and the equal verses, not the room.
- If the owner's ear prefers the tighter 4-bar reading, the "wasted room"
  argument weakens and only the symmetry/chorus points remain.

Until then: step 10 is the first decisive step, and its decisive weakness is
**uniform line bars chosen by the schema, then spent without variation**.

---

## 7. Cascading vs local (clarified 2026-12-18)

The step-10 uniform box is **cascading**: `arrange.py apply` writes the
4-bar lines into `01_lyrics_working.txt` tags, `05_lyrics_scan.json`,
`02_budget.json`, `02_brief.json` trade, `04_form_plan.json`,
`06_intake.json` and `07_blueprint_skeleton.json`; `sketch_melody.py` boxes,
`melody.json` cell sizes, `08_fill.json`, `ins.json` sections and the compiled
ABC all sit on those numbers. Changing the box means redoing steps 10-17.

The step-11 octave slips are **local**: they live in 13 lines of
`08_melody.json` (44 tokens), are copied straight into `08_fill.json` and the
compiled `09_song.abc`, and are only *measured* by the reports. No later
decision reads them: `write_ins.py` reads only `blueprint_skeleton.json` and
`ins.json`, and `author_fill.py` only expands cells. Fixing them means editing
44 degree tokens and re-running fill/compile/validate (steps 12, 15, 16), not
re-planning the arrangement. They are decisive for how the score sounds if
left in, and they pollute the tallies slightly (reported `tessitura` +5.0 st;
with the slips normalised the section means put the lift near +4.5 st, still
above the +3 target; range Eb3-Eb5 would narrow). The rhythm/rest choices in
`melody.json` are likewise local to melody + fills, but are partly enabled by
the cascading 4-bar boxes.

---

## 8. Example rule (owner decision, 2026-12-18)

**Rule: an example is either correct or removed. No example is better than a
wrong example.** This applies to every worked example in the skill, the
references and the assets, not only to the second voice.

Audit of the examples touched by the step-13 trace (read-only; the shipped
skill is not edited on this branch):

| Example | What it teaches | Verdict |
|---|---|---|
| `references/arrangement.md` lines 128-160, `ins.json` snippet | `motif` + `answer` + rules; intro motif on instrumental + answer on `line_ends`, verse_1 answer on `line_ends`, interlude motif on all, outro motif + `rest_bars` | **Wrong/misleading.** It is a partial map (intro, verse_1, interlude_1, outro only), so copying it fails section coverage; it puts the answer on `line_ends`, which the code implements as the whole last sung bar, and never says so; and the agent's packaged `answer` cell is this example's `motif` cell exactly (`5 b6 5 4 b3`). |
| `references/vocal_craft.md` lines 120-129, two-bar answer | "The instrument rests under the first bar and answers the one-beat gap in the second" (`ins: "r:1 5:1"`) | **Right idea, wrong path.** It is the old inline fill format; `ins/1` (two fixed cells, one rule per section) cannot express a per-line gap whose length differs (1 vs 1.5 beats). Needs a current-format example or removal. |
| `assets/example_craft_fill.json` + `example_craft_blueprint_skeleton.json`, called the "craft model" in `vocal_craft.md` line 99 | A model that "passes all five ear tests" | **Wrong/outdated as a model.** It does pass the five craft checks (phrasing/tessitura/variation/counterpoint/climax), but on a fresh compile+audit it fails the HARD maqam row for Kurd (natural 2nd present) and 6 of 8 FEEL rows: under-vocal 88% (text says "not a continuous accompaniment"; audit band is <=60%), 1 interlude, instrumental share 3%, instrument range 19 st, 10 interlude notes, chorus lift 1.9 st. It is 2/4 at 76 BPM and uses `R1`-`R4` motif transformations (`+oct`, `vary:end-b2`) that the `ins/1` path does not offer. |

Repair-plan consequence: every kept example must be regenerated from a clean
current run and must pass the same commands the model is told to run
(`check-brief`, `compile_abc --strict`, `validate_and_inspect --strict`,
`audit_score`); stale or non-executable examples are deleted, not annotated.
A short docs check (run the examples, fail on drift) is the natural way to keep
this rule from rotting, but it is a plan item, not something this branch does.

---

## 9. Compile: faithful serializer, no musical check (step 14, 2026-12-19)

`compile_abc.py` was reproduced on the packaged inputs in 0.18 s / 23 MB; all
three outputs (`09_song.abc`, `10_song.report.json`,
`11_song.validation.abc`) are byte-identical to the package. `--strict` exits
clean: `ok: true`, 0 errors, 0 warnings, 130/130 bar sums, 532 vocal notes,
324 instrument notes, 385/385 syllables, 28/28 lines.

What it owns: degrees and beats to ABC notation, key spelling, chords, voice
alignment, bar sums, grid fit, syllable attachment. What it never does:
choose a note, filter pitches to the maqam, compare intervals, or judge
repetition. That is why the step-11 octave slips (44 within-line leaps of
>= 8 st in 13 lines; 43 of 10 st, 1 of 11 st; 46 in 33 bars when cross-line
jumps are included) survive compile and `--strict` untouched and become
literal ABC (e.g. `intro.L1` bar 7 `c2D2c4` = C5-D4-C5).

Two small factual notes for the repair plan:

- `line_map` in the compile report already contains everything needed to see
  the uniform form: 26 lines of 4 bars + 2 intro lines of 3 bars, and
  `leftover_beats` 1.5 on 26 lines and 1.0 on 4. The data is there; nothing
  reads it.
- The delivered runtime ABC labels all three verses `% verse` and both
  interludes `% interlude`, so the file does not name its own sections (the
  report keeps the ids). The runtime file also has no words by design; words
  live in the validation copy only. The inspector reports 129 bars because it
  trims the final full-rest bar as the native stop bar; the file has 130.

### How the slips arose (degree spelling, 2026-12-19)

Degree octaves are fixed: in D/kurd `1` = D4 and degrees 1-7 climb from it
(`1` D4, `b2` Eb4, `b3` F4, `4` G4, `5` A4, `b6` Bb4, `b7` C5), so `1+` = D5
and `b7-` = C4. There is no phrase-relative octave. The composer wrote high
phrases but kept writing `1` for the tonic:

- `intro.L1` wrote `b7 1 b7` aiming at C-D-C steps; correct is `b7 1+ b7`
  (C5-D5-C5) or `b7- 1 b7-`. As written it is C5-D4-C5 (-10, +10 st), which
  compiles to `c2D2c4`.
- `intro.L2` wrote `b2- ... 1`: `b2-` is Eb3, a whole octave below the
  intended `b2` (Eb4), so `_E,` -> `D` is +11 st.
- `verse_3.L5` repeats `b7 1` (11 slips, alternating C5<->D4).

So the errors are octave-marker typos (a missing `+` on the upper tonic or an
extra `-` on an upper neighbour), written without checking the compiled
pitches. The per-line list of the 13 affected lines is in
`research/WORKFLOW_0.3.13.md` row 11.

### Detection options (recorded from the 2026-12-19 discussion)

1. **Interval report row.** `validate_and_inspect` already parses the pitch
   list and computes `leap_ratio`; print the largest leap, the count of leaps
   >= 8 st, and the line/bar/note pairs. Report only, never a gate.
2. **Octave-marker suspicion check.** Adjacent notes >= 8 st apart, especially
   `b7 <-> 1` or `b2- -> 1`, with a message naming the likely missing or
   extra octave marker. Same data as (1), clearer wording.
3. **`compile_abc` warning** (not a strict error) on any vocal interval
   >= 8 st, so the composer sees it on the compile report.
4. **Readable pitch listing** per line (`c2D2c4` or `C5 D4 C5`) for a quick
   sanity read, and clearer card/doc wording (`b7` is above `1`; `-` moves a
   whole octave, not a step).
5. **`audit_score` / judge review** can notice the 24 st range as a symptom,
   but it runs after the score and was not part of the unattended run.

---

## 10. Defect classification across the 18-step walkthrough (2026-12-19)

Inventory for the repair plan; not a plan and not a gate.

**Scales used**

- **Importance** (impact on the delivered score if left unfixed):
  **Critical** = shapes most of the score; **High** = clearly audible defect
  or a misleading signal; **Medium** = weakens control or measurement;
  **Low** = auditability / housekeeping.
- **Urgency** (for the 0.3.14 repair plan): **P0** = root cause, fix first;
  **P1** = include in 0.3.14; **P2** = next pass or policy question; **P3** =
  cleanup when convenient.
- **Scope**: **Cascading** = written into files later steps build on (needs
  replanning from that step); **Global** = shapes the whole score but lives
  in one file/choice; **Local** = one cell/file, cheap re-run; **Tooling**,
  **Process**, **Docs** = measure, gate, workflow or documentation behaviour.

| ID | Defect / limitation | Origin -> seen (step) | Primary cause | Scope | Importance | Urgency | Fix type / size |
|---|---|---|---|---|---|---|---|
| D01 | `arrangement.json` gives one `line_bars` per section, not per line: 26/28 lines forced to 4 bars (2 intro lines 3); room 1.14 beats/syllable vs natural floor 1.41; box written into 7 files | 10 -> 10-15 | Tool/schema (`arrange.py`) | Cascading | Critical | P0 | schema + options; M |
| D02 | 108 BPM + `shorter_line` trade chosen while 136 bars at 110 BPM = 296.7 s fits the 300 s limit with no trade; at 108, 300 s allows 135 bars and 130 were used (5 unused) | 6/7/10 -> all bars | Agent/brief choice (interpreter assumption + composer) | Cascading | High | P1 | options/guidance; S-M |
| D03 | Ceilings disagree: budget card 275 s vs brief 300 s; report note says 287 s is above the 220-275 window while under the owner ceiling; `check-brief` trusts the brief's 300 | 6-9, 15 | Tool/contract (`song_budget`, `check-brief`) | Process | Medium | P1 | unify ceiling + check; S |
| D04 | Melody mechanical: 123/142 melisma groups are 2-note neighbour turns; 4 duration values; cells A-D one frame; rests only at line ends (0 inner rest, 0 full-bar vocal rest in verses/chorus); variation 0.182 vs 0.28 (y 0.629); step/leap/repeat 0.83/0.14/0.02 (y 0.55/0.15/0.30) | 11 -> 15/judge | Agent/composer (melody choice) | Global | High | P1 | schema/guidance + report; M |
| D05 | 44 octave-marker slips in 13 lines (43 of 10 st + 1 of 11 st; 46 in 33 bars with cross-line jumps); `b7 1` meant `b7 1+`; `b2-` = Eb3 meant `b2` Eb4; range inflated to Eb3-Eb5 (24 st); compile freezes them literally (`c2D2c4` = C5-D4-C5) | 11 -> 14 -> 15 | Agent/composer (degree typos; no interval check exists) | Local | High | P1 | interval report row + clear warning; S |
| D06 | Chorus literal repeat: L1/L3 share 17/18 pitch tokens, L2/L4 16/19; verse_2.L7 = verse_3.L6; +5 st lift is register only | 11 | Agent/composer (choice) | Global | High | P2 | guidance/report row; S |
| D07 | Second voice weak and schema-limited: `ins/1` has only 2 fixed cells (`motif`, `answer`); `write_ins.py` reads no melody; motif = literal ascending scale of 2 octaves; answer is 1 bar repeated 28x at `line_ends` and plays inside the last sung bar; interlude_2 = first half of interlude_1; 29.1% under vocal (y 5.6%); 324 notes; 24 st range / 7 pitch classes | 13 -> 14-15 | Tool/schema (`ins/1`, `write_ins.py`) + agent content | Global | High | P1 | schema extension + report; M-L |
| D08 | Wrong or stale examples (owner rule: correct or removed): `references/arrangement.md` ins snippet is partial (4 of 8 sections), puts `answer` on whole-bar `line_ends`, and its `motif` cell is the agent's `answer` cell verbatim; `vocal_craft.md` gap-answer example is the old inline format `ins/1` cannot express; `assets/example_craft_fill.json` "craft model" fails HARD maqam and 6/8 FEEL on a fresh audit | Skill docs (guides 13-14) | Docs/examples | Docs | High | P1 | regenerate from clean run or delete; docs check; M |
| D09 | `call_response` misleading: counts only fully silent vocal bars with any instrument note; 19/19 silent bars give 1.0; the 28 answers inside sung bars and their end rests are invisible | 15 | Tool/measure (`validate_and_inspect`) | Tooling | Medium | P1 | count rests/gaps or report two numbers; S |
| D10 | No leap/interval report row: `leap_ratio` is overall only; no largest leap or bars; the 44 slips pass `--strict` | 14-15 | Tool/measure (no interval check) | Tooling | Medium | P1 | report row, never a gate; S |
| D11 | Craft BELOW cannot fail `--strict`/package and triggers no composer revision: phrasing 0, variation 0.182, climax +1 st (target 2); 6 pass / 3 below | 15-16 | Policy/by design (charter; `SKILL.md`) | Process | Medium | P2 | policy discussion, not a taste gate; S |
| D12 | FEEL/audit bands pass on mechanical shapes: instrument range 24 st is the band boundary met by the scale motif; 96 interlude notes from 2 identical interludes; under-vocal 29% under 60%; melisma 1.38 via turns; 8/8 FEEL | 15 | Tool/measure (`benchmark_profile`) | Tooling | Medium | P2 | band/profile review; S-M |
| D13 | Brief style ledger mostly prose: 16/22 style rows adapted and unenforced; only 2/28 lines anchored (spine and sample); `meter` missing from `assumed` | 7 -> 11-15 | Interpreter/brief | Process | Medium | P2 | brief guidance; S |
| D14 | `check-brief` blind spots and not enforced: never reads `style.txt`/`input.txt`; trusts the brief ceiling 300 vs budget 275; `scheduled.where` checked as text only; direct skill loop does not run it and `package_out.py` delivery never calls it, so no session log proves it ran (Nvidia Ultra brief missing fields still shipped) | 8 | Tool/gate (`paper.py`, package_out) | Process | Medium | P2 | gate checks + enforce before package; S |
| D15 | `song_state.py verify` is presence-only: checks `song.abc`/`report.json` exist non-empty, zip readable, zip has `09_song.abc` and `12_report.json`; no `report.json` ok check, no hash compare with `15_trace.jsonl`, no folder-vs-zip compare; a tampered zip member still verified exit 0 | 17 (also 18) | Tool (`song_state.py`) | Tooling | Medium | P2 | hash + report check; S |
| D16 | Overwrites hide history: `arrange.py apply` rewrites scan/budget/lyrics tags; `write_ins.py` overwrites `fill.json`; interpreter step-5/9 files absent; no session/token log (cost unmeasurable); `status.json`/`RUN.md` outside zip | 5/9/12/16 | Pipeline design | Process | Low | P3 | keep versions/logs; S |
| D17 | Input edited before save: `---` separator added after the style line (`16_work/input.txt` 2908 B vs pinned 2904 B, sha differs); words unchanged (2508 B, 385 syllables); who inserted it is not visible | 1 -> 4 | Runner/process workaround | Process | Low | P3 | store owner paste verbatim, separator elsewhere; S |
| D18 | Presentation/environment: runtime ABC has no `w:` words (by design; words only in validation copy), no audio/MIDI render, section comments collapse to `% verse` x3 and `% interlude` x2, `abc2midi` missing, inspector trims final rest bar (129 vs 130 bars), `done` needs step-2 `status.json` | 14-18 | Design/environment | Process | Low | P3 | labels/optional midi/notes; S |
| D19 | No selection or feedback loop: each run is one pass with no reference comparison, shortlist or ear feedback; advisory craft rows do not trigger revision; model default fills the gaps | 11-15 (run design) | Policy/process (no revision/chooser) | Process | High | P2 | architecture/policy decision; M-L |
| D20 | No rest mechanism: `author_fill.py` inserts no rests; breath/line-plan advice is off by default (`metrics.md` line 94); phrasing stays a report by charter | 11 -> 15 | Tool/process (`author_fill`, defaults) | Tooling | High | P1 | rest-insertion option + default-on breath advice; S-M |

**Rollups**

| View | Counts |
|---|---|
| By urgency | P0: 1 (D01) - P1: 9 (D02, D03, D04, D05, D07, D08, D09, D10, D20) - P2: 7 (D06, D11, D12, D13, D14, D15, D19) - P3: 3 (D16, D17, D18) |
| By importance | Critical: 1 (D01) - High: 8 (D02, D04, D05, D06, D07, D08, D19, D20) - Medium: 8 (D03, D09, D10, D11, D12, D13, D14, D15) - Low: 3 (D16, D17, D18) |
| By scope | Cascading: 2 (D01, D02) - Global: 3 (D04, D06, D07) - Local: 1 (D05) - Docs: 1 (D08) - Tooling: 5 (D09, D10, D12, D15, D20) - Process: 8 (D03, D11, D13, D14, D16, D17, D18, D19) |
| By primary cause | Tool/schema/measure/gate: 9 (D01, D03, D07, D09, D10, D12, D14, D15, D20) - Agent/composer/brief: 5 (D02, D04, D05, D06, D13) - Docs: 1 (D08) - Policy/process/pipeline/environment: 5 (D11, D16, D17, D18, D19) |

**Reading of the table for the plan**

- Fix D01 first: it is the only Critical/P0, and it is the only reason many
  later choices were squeezed. D02 and D03 are the same decision family
  (budget ceiling and no-trade option).
- The P1 cluster is cheap where it counts: D08 (docs, owner already ruled),
  D05+D10 (octave slips and the report row that would have caught them), D09
  (`call_response` truth), D04 (melody guidance/schema), D07 (second-voice
  schema). These change the ear more than their size suggests.
- Keep D11/D12 as reports, per `docs/ai_tools_principles.md`: do not convert
  craft/FEEL rows into taste gates; make their numbers honest instead.
- P2/P3 items are mostly integrity and audit convenience (D15, D16, D17, D18).

---

## 11. Coverage check against FINDINGS.md (2026-12-19)

Question from the owner: would fixing all D01-D20 close the obstacles named
in `research/redo_982e3dca/FINDINGS.md`? Short answer: **no, not all of them.**
The table removes mechanical causes and raises the floor; it cannot guarantee
model judgment, add a feedback/ear loop by itself, or settle what is unknown
about the reference and rendering.

| FINDINGS.md obstacle | Defects that touch it | After all D01-D20 are fixed |
|---|---|---|
| **Breath** (short lines, no rest tool, advice off, phrasing report only) | D01/D02 give room; D20 adds rest mechanism/advice; D04 guidance; D11 remains report | **Partial.** Room and a rest option remove the structural block, but writing inner rests still depends on the agent; phrasing stays a report by charter. |
| **Melodic memory and rhythm** (step dominance, few repeats, low rhythm variety, no feedback loop) | D04/D06 guidance; D10 measurement; D19 selection/feedback | **Partial.** Better guidance and an interval row help, and D19 opens a revision/selection path, but taste remains agent judgment and y is a direction, not a template. |
| **Second voice** (`ins/1` two cells, cyclic expansion, same motif in both interludes) | D07 schema extension; D08 corrected examples; D19 feedback | **Necessary, not sufficient.** Capacity exists after D07/D08, but the agent can still choose to reuse one motif; D19 is only a path to catch it. |
| **Style reach/memory** (Nvidia ledger lost before brief; direct loop skips check-brief; package ships incomplete brief) | D13 brief disclosure; D14 gate checks + package enforcement | **Only if D14 enforces check-brief in the direct loop/package.** It closes the Nvidia-type loss; DeepSeek already kept its ledger and met all targets, so it does not close DeepSeek's gap to y. |
| **Words** | none (both kept 28/385; no defect here) | Already satisfied as text; word-setting quality and pronunciation still need a render and the owner's ear. |
| **No step chooses a better candidate** (one-pass, no shortlist/reflect/revision) | **D19**, added by this check | **Not fixed by any earlier row**; this is an architecture/policy choice, not a local bug. Without some revision/selection hook the model default still decides. |
| **Melisma target may steer ornament** (1.35 target met at 1.38; 127 quarter-beat notes vs 29 in y) | no defect row | **Open question for the owner's ear**, not a new target; fixing other rows does not address it. |
| **Unknowns: render, pronunciation, timbre, mix; y's natural 2nd and mixed 2/4 likely SheetSage2 noise** | none | **No code fix can settle these**; they need a render and the owner's ear. |

**Consequence for the repair plan**

- Fixing all rows should clearly improve the floor: per-line room, honest
  budget/ceiling, trustworthy `call_response`/leap reports, fewer octave slips,
  a schema that can express a real second voice, corrected examples, and an
  enforced brief/archive check.
- It does not by itself produce a score like y. The remaining distance is
  the agent's musical choices, the missing chooser/feedback loop (D19), the
  breath-writing behavior (D20 only enables it), and the unjudged render /
  reference ambiguity.
- If the goal is "like y", add an owner-ear/render check and a lightweight
  revision or shortlist step to the plan; otherwise expect a cleaner, more
  controlled score, not a guaranteed reference-level one.
