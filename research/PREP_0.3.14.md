# Preparation for the v0.3.14 quality plan

Status: discussion note only. This is not a plan. It changes no skill, tool,
gate, test or release.

Sources: `research/sessions/2026-12-18.md`,
`research/redo_982e3dca/FINDINGS.md` and its two diff reports,
`docs/ai_tools_principles.md`, and the current `SKILL.md` and scripts. Read
`research/CONTEXT.md` first. The archived reports in
`research/archive/retracted_compare_v0.3.13/` are retracted wrong-song
comparisons and are not sources here.

---

> **Matching redo complete (2026-12-18):** §1 below uses the matching
> Antara/Kurd packages under `research/redo_982e3dca/` (DeepSeek and Nvidia
> Ultra; owner correction, not Super). The archived reports in
> `research/archive/retracted_compare_v0.3.13/` stay retracted and are not
> evidence. The charter checks and non-comparative code facts stand.

## 1. What the matching v0.3.13 redo says is wrong

The two matching v0.3.13 candidates are valid, complete and cheap. They write
the right 28-line Antara poem in Maqam Kurd and keep all 385 syllables, but both
are still below the desired direction `y`. The gap is the shape of the song.
Evidence is measured in the matching packages and in `y`:

| Area | What `y` does (direction, not a template) | DeepSeek matching package | Nvidia Ultra matching package | Where the cause sits |
|---|---|---|---|---|
| Breath | Rests inside sung bars about 19%; 37 sung bars with a rest ≥0.5 beat; longest run 12.0 s | Rest share 0.091; only one line-end rest per line (1–1.5 beats); longest run 8.33 s | Rest share 0.0; no rest in any sung bar; one 91.43 s run (bars 9–48) | Shorter-line trade; no tool inserts a rest; line plan off; reports never act |
| Melodic memory | 30% repeated notes, 15% leaps, 55% steps; range 22 st | 2% / 14% / 83%; range 24 st; 532 notes (1.38/syllable) | 2% / 29% / 69%; range 12 st; 385 notes (1.00/syllable) | Model stepwise default; no contour chosen; motion numbers advisory |
| Rhythm variety | 0.63 distinct bar rhythms; mixed note lengths and endings | 0.182; 8 cells for 28 lines | 0.051; 5 bar patterns / 98 sung bars | One-bar cell repeats; free cells reused; no feedback |
| Second voice | Own answers and three varied interludes; under the voice 5.6%; range 33 st, 8 pcs | Two cells looped; same motif in both interludes; under voice 29.1%; 24 st, 7 pcs | Two cells cycled; identical 8-bar interludes; under voice 61.2%; 8 st, 6 pcs | `ins/1` has only two cells; `write_ins.py` repeats them |
| Form growth | 9 varied blocks (23/12/13/9/25/6/18/13/6), three returns and three instrumental breaks | 8 blocks; two 32-bar verses, one late 16-bar chorus; lift +5 st; tonic close | 9 blocks; three choruses, two identical interludes; lift +4 st; tonic close | 3–4 bar line trade; no instruction or chooser for a developed return |
| Words and style | No lyrics in `y`, so word-fit is not comparable | 28/28 lines and 385/385 syllables; style ledger 22 rows, 4 targets met; words only in validation copy | 28/28 lines and 385/385 syllables; brief style ledger empty, key/maqam missing, check-brief fails; words only in validation copy | Runtime `w:` only in validation copy by design; style ledger lost before brief; delivery does not re-check brief |
| Choice | One reference direction, then a hoped-for better seed | One pass; craft `phrasing` and `variation` below, never block | One pass; craft `phrasing` and `variation` below, never block | No comparison, shortlist, filter or ear; E6 still out of scope |

What is already good and must be kept: valid ABC and exact bar sums; 28/28 lines
and 385/385 syllables in both matching runs; Maqam Kurd flat second and no
natural second in both; tonic close in both; chorus lift +5 st (DeepSeek) and
+4 st (Nvidia); DeepSeek's full style ledger and 1.38 notes/syllable melisma;
Nvidia's three chorus returns and two interludes; near v0.3.12 token cost.

The short sentence: the skill builds a correct skeleton, but several tool
limits and missing cues set a low musical ceiling; a number gate is not the
answer.

---

## 2. What "quality" can mean without a numeric ruler

The charter (`docs/ai_tools_principles.md`) says code owns counting and
memory; the mind owns rhetoric. It forbids a numeric taste target, a template
made from a favourite work, passing corpus statistics to the composer, and a
hard gate built on an incomplete reference.

So for 0.3.14, quality is a **direction read by the ear and the judge**, not a
score or a threshold. Six plain lenses:

1. **Breath:** the singer pauses inside phrases, not only at line ends, and the
   pause follows the words.
2. **Memory:** repeated notes and returning shapes give the ear something to
   hold; the line is not only a walk to the next neighbour note.
3. **Rhythm:** lines do not all use one skeleton; phrase endings vary.
4. **Second voice:** the instrument answers in the gaps with its own material
   instead of looping two cells under the voice.
5. **Growth:** a returning section changes in size, height or activity instead
   of copying itself.
6. **Words and style reach the score:** the scanned words are not corrupted,
   and the style request survives into the brief and the writing card.

These six are review lenses for the human and for `abc-score-judge` compare
mode. They are never printed to the composer as numbers, targets or gates.

Charter tests for any proposed change:

1. **Cost of the error:** does the tool prevent an expensive counting or
   memory mistake?
2. **Coverage:** is the reference closed and complete? If not, it reminds; it
   does not block.
3. **Human exception:** could an expert break the rule and make something
   better? If yes, code must not forbid it.
4. **Separation:** are statistics from liked works kept away from the agent as
   a target?

---

## 3. Candidate workstreams for 0.3.14

These are candidates to select from, not a committed order. Each names its
kind, the evidence, the charter check and the smallest test.

### A. Line size and breath room: words set the bars, tempo comes last

**Kind:** order and arithmetic bug (safe code change) plus a trade rule.

**Evidence:** in the matching redo, the scan floors are 5 bars for 24 lines and
4 for 4; both models recorded a `shorter_line` trade to fit 300 s at 108 / 105
BPM. DeepSeek wrote 26 lines at 4 bars and 2 at 3 (cost 1.14 beats/syllable);
Nvidia wrote 14 lines at 3 and 14 at 4 (cost 1.02). The earlier bug report
(`docs/BUG_REPORTS/bug_report_0.3.10_line_box.md`) proposed the fix but it is
still not the default path: `arrange.py options` offers the short-line trade as
an ordinary option and `apply` accepts it with a reason string.

**Change to propose:** the scan's bar need sets the line box; tempo is the
free variable chosen last from the fit table; `shorter_line` is allowed only
as a deliberate, visible trade, never as the silent way to meet a ceiling.
Line bars have one owner from scan to form plan to fill. Keep the owner's
ceiling tension open; do not raise the ceiling to hide the order bug.

**Charter check:** counting and order are code's job. An expert may still
choose a shorter line on purpose, so keep the explicit trade rather than a
hard ban. No taste number is added. The ceiling statistic stays a boundary
the owner sets, not a hidden target.

**Smallest test:** on the same poem, the default options table offers a
five-bar line path; a tempo in range fits without cutting lines; any cut
needs an explicit trade with exact cost.

### B. Breath and rhythm: the model writes them, with no auto-repeat helper

**Kind:** schema/instruction correction.

**Evidence:** `melody/2` already accepts explicit `r:<beats>` rests and named
rhythm cells. But `author_fill.py` inserts nothing and a one-bar cell repeats
across a line by rule: DeepSeek wrote rests only at line ends (1–1.5 beats),
one per line, and reused 8 cells; Nvidia wrote no rests in any sung bar (rest
share 0.0) and only 5 distinct bar-rhythm patterns across 98 sung bars.

**Change to propose:** keep explicit rests and cells as the only source of
rhythm; make cell reuse an explicit choice, not a silent auto-repeat; show the
model a short prose card of phrase choices (breathe inside the phrase, end with
a hold, run into the next phrase) rather than numeric targets or stats. Do not
add a required-rest rule or a rest-ratio band.

**Charter check:** expansion and bar sums stay in code. Whether and where to
pause is rhetoric, so the model decides; an expert may sing a whole line
without a rest, so no hard gate. No corpus number reaches the composer.

**Smallest test:** two different rhythm cells and explicit inner rests appear
in the written `melody.json`; no rest is inserted where the model wrote none;
the fill still checks exact sums.

### C. Second voice: allow more than two ideas (`ins/2`)

**Kind:** schema limit.

**Evidence:** `scripts/write_ins.py` accepts exactly `motif` and `answer` and
repeats them cyclically (`cell[k % len(cell)]`). Both matching candidates use
the same motif in both interludes; Nvidia expands it under 61.2% of sung bars
and makes bars 49–56 and 91–98 identical. `y` uses three varied interludes and
plays under only 5.6% of sung bars.

**Change to propose:** allow several named cells and a per-section choice of
which cell plays, plus a way to write a distinct interlude or answer. The
model still writes small compact cells; the tool only expands, checks maqam
and bar sums, and inserts no pattern library. Keep the missing-field stop.

**Charter check:** removing a schema constraint returns creative choice to the
model; the code still owns expansion and counting. No pattern default is added.
A human could break any "two cells" idea and make better music, so do not keep
the cap as a rule.

**Smallest test:** one `ins.json` can produce different answers for verse and
chorus and different interludes; a missing section still stops with a named
fix; no new required delivery slot beyond the updated work file.

### D. Form growth and section change

**Kind:** instruction plus option shape, not a gate.

**Evidence:** the matching form blocks are regular: DeepSeek has two 32-bar
verses and one late 16-bar chorus; Nvidia has three 16/16/24-bar labeled
choruses and copies an 8-bar interlude exactly. Both use 3–4 bar line boxes.
The arrangement schema already allows custom sections, cues and bars; nothing
asks for a change on return.

**Change to propose:** make the music card explicitly mention the return
choice (change size, register, density or keep a deliberate copy) in prose;
show the model the section sizes it already has. Do not require a second
chorus to be longer, and do not fail a copied section mechanically.

**Charter check:** rhetoric stays with the model; no structural copy gate
becomes a hard rule because a deliberate repeat can be right. Option tables
remain arithmetic.

**Smallest test:** run the same poem on the two models and read the section
table; a deliberate return is explained; no new gate is added.

### E. Word and style plumbing: fix the scanner and the handoff

**Kind:** correctness bugs and memory plumbing.

**Evidence:** `compile_abc.py` deliberately has no `w:` lines in the runtime
`song.abc` (they live only in `song.validation.abc`); both matching candidates
share that, and `y` has no lyrics at all. Nvidia's matching `brief.json` has
`style_terms: []`, no targets/spine/lines and omits key/maqam; running
`paper.py check-brief --require-parameters --require-duration --require-style`
on the delivered package fails. DeepSeek's brief passes and its ledger has 22
rows / 4 targets. The style line was in `16_work/style.txt`; it was lost before
the brief. The earlier Baghdad material showed a long-vowel split (`بغداد` into
three pieces); the matching Antara splits were not judged by a native speaker.

**Change to propose:**
- Check the earlier long-vowel split bug (`بغداد` became three syllables in the
  Baghdad material); fix it where the rule is closed and unambiguous, and keep
  estimated/ambiguous scans as reports, never a prosody gate.
- Decide with the owner whether the runtime `song.abc` should carry `w:` lines
  for the renderer; if yes, change the pipeline; if no, document the reason.
- Check why the style ledger was lost between input and brief; make the
  handoff preserve it and show the live terms to the composer. Make sure the
  intended `check-brief` step runs (or re-run it in delivery) so an empty
  ledger or missing key/maqam cannot pass silently. A schema check may remind;
  an empty or weak style ledger is not proof of bad music and must not become a
  taste gate.

**Charter check:** Arabic syllable counting is a counting bug (safe code fix
when the reference is closed). Style terms are memory: the tool keeps them and
shows them; it does not score whether the music is "melismatic enough".

**Smallest test:** the earlier long-vowel case is checked/fixed if still open;
a style file with terms produces a non-empty brief ledger that passes
`check-brief`; the runtime score `w:` decision is made and checked.

### F. Feedback and selection (E6): blind filter plus the owner's ear

**Kind:** environment shift; this reopens the 0.3.0 out-of-scope decision, so
it needs the owner's explicit yes or later.

**Evidence:** both matching candidates keep the same defaults despite the
reports; craft `phrasing` and `variation` are below in both and never block;
the composer sees no reference or chooser; there is one pass.
`research/redo_982e3dca/FINDINGS.md` records the shared limits and the
DeepSeek/Nvidia differences. `docs/archive/MIGRATION_NOTES.md` defines E6 as N
candidates, a blind structural filter, and the owner's ear; the filter may not
judge taste.

**Change to propose:** if taken now, have N candidates written, a blind
structural filter remove obviously dead ones using simple structural checks
(for example: a phrase with no inner breath; a second voice that only loops
one cell; a copied return with no change), and the owner's ear pick. The
composer never sees the filter's numbers or the reference `y`. The filter may
reject outside a range; it may not rank beauty.

**Charter check:** the filter must not become a taste ruler; it does not pass
statistics to the composer; the owner's ear stays the judge. This is a bigger
token and ear cost, so test on the same samples first.

**Smallest test:** on the same poem, N=2 or 3 candidates from the fixed
pipeline; the filter rejects the known dead cases without judging style; the
owner hears the survivors blind; record whether the picked seed is above the
single-pass candidate.

### G. Option C: monophonic lead sheet seed

**Kind:** product choice, not part of the likely 0.3.14 fix.

The report suggested a smaller monophonic seed. The owner has not decided
whether losing the two-voice arrangement is a loss or a relief. Keep this as a
separate experiment (one A/B render with Yue2), not folded into a plan.

---

## 4. Two possible release shapes

### Shape 1 (recommended): fix the ceiling first

0.3.14 is the material-fix release: workstreams A–E (plus instructions in D),
with no new numeric gate and no selection machine yet. Acceptance uses the
same poem, style and models as v0.3.13, judged with `abc-score-judge` compare
mode and the owner's ear against the direction of `y`, never against `y` as
a template. Token cost stays near v0.3.13. E6 selection follows in its own
experiment once the tools stop forcing the low ceiling.

**Why:** the case study shows the candidates could not choose breath, more
than two cells, or varied boxes because the pipeline made those hard. A
chooser over broken material would only pick the least-bad version of the
same ceiling. A small release also keeps the plan testable and the token cost
bounded.

### Shape 2: fix the ceiling and include a minimal E6 now

0.3.14 contains A–E plus F. It costs more tokens (N candidates) and needs the
owner's ear on every song, so it is a larger commitment. It may be justified
if the goal is specifically "stop shipping a below-baseline seed now".

**Why not yet:** the material limits are the first thing the case study
points at; selection does not create a rest or a third idea by itself.

---

## 5. Decisions the plan needs from the owner

Ask one at a time; none is settled by this note.

1. **Scope:** choose Shape 1 (material fixes first; selection later) or
   Shape 2 (include minimal E6 now). This sets the workstreams.
2. **Line size and ceiling:** accept the line-box order (words set bars, tempo
   last) and the explicit shorter-line trade, and confirm which ceiling the
   owner wants for the 0.3.14 acceptance run.
3. **Quality acceptance:** confirm that the six plain lenses plus the owner's
   ear and judge compare mode are the standard, with no numeric target passed
   to the composer.
4. **Second voice extent:** how many ideas and how much through-writing to
   allow in `ins/2` while keeping token cost bounded.
5. **Reference use:** confirm `y` stays a direction read by the judge/human,
   never a template, and its measures never go to the composer.

---

## 6. Skeleton for the plan when agreed

Not a plan yet. The eventual `docs/PLAN_0.3.14.md` should follow the
housekeeping shape of `docs/PLAN_0.3.13.md`:

- Branch `release/0.3.14` from `main` at the 0.3.13 release commit; baseline
  tag `pre-0.3.14`; one commit per item; push every commit; `PROGRESS.md` in
  the same commit; checkpoints `C0` to `Cn`; resume protocol; no force-push.
- W0 baseline and plan.
- W1 line box order and time fit (A).
- W2 breath and rhythm cells (B).
- W3 second voice schema (C).
- W4 form growth and style/word plumbing (D, E).
- W5 docs, same-poem acceptance on the same models, judge compare evidence,
  owner ear notes, version and artifacts.
- Optional W6 only if Shape 2 is chosen: minimal blind filter plus owner
  choice (F).

Each workstream must name: files, change, tests, the four-test result, and
the evidence that the change did not become a taste gate or a hidden default.

---

## 7. What not to do in 0.3.14

- Do not copy `y`'s notes, bar counts or section sizes.
- Do not pass `y`'s measures or the 177-dataset statistics to the composer.
- Do not add rest, repeat, leap, step, variation or section-length thresholds
  as gates.
- Do not require every line to contain a breath; an expert may sing a phrase
  straight through.
- Do not turn an advisory report into a blocking error.
- Do not add a critic, manager or automatic chooser unless the owner chooses
  Shape 2.
- Do not fix a tight ceiling by silently raising it; fix the order first.
