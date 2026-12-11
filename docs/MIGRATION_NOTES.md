# Migration notes: the skill and the paradigm

**Subtitle:** Anticipated problems, anti-patterns and open questions

**Status:** OPEN — a living record for the migration sessions. No code.  
**Opened:** 2026-12-09  
**Owner:** the project owner  
**Companion:** `docs/DELIBERATION_paradigm_shift.md`  
**Rule:** record what might break, rot or turn into ceremony *before* anything is
changed. This is a risk map, not a plan.

> A living document: the current understanding, not the history. When a finding
> is superseded, replace it; when a decision is made, it goes in the
> deliberation’s decision log. Do not append a second version.

**In one paragraph.** The skill works. The paradigm is a different way of
deciding. The migration is not an import: the v0223 session ran blind to this
skill, so its words and artifacts collide with ours. The technical surface is
small — the tools, gates and notation stay — which is exactly why the danger is
absorption rather than breakage. The migration must rename honestly, make the
shape a source rather than a ritual, and prove the change with the ear. This
document keeps the anticipated problems visible while we do that.

---

## 0. How to read this

- One problem per section; a finding is written down before it is solved.
- **Feature or shift?** unchanged from the deliberation.
- **No code, no schema.** This is anticipation, not implementation.
- If a finding is settled, it moves to the deliberation’s decision log; if it is
  wrong, it is replaced. This file is not a second deliberation.
- **§8 is the working list.** Everything before it is risk and reasoning; §8 is
  what the implementation plan is built from.

---

## 1. The migration posture

**Where the bundle came from (owner’s account, 2026-12-11).** The owner took this
skill’s output — `ai_agent.abc`, written by v0.2.21 or v0.2.22, near-identical to
0.2.23 in implementation — and gave that score to an expert AI agent **without
telling it which skill produced it**. The chat asked one question: why can’t
`ai_agent.abc` be like `suno_ss2.abc`? The comparison score is not a person’s
work: it is a Suno track generated from the lyrics and style in
`kurd_lyrics_style_antara.txt`, whose MP3 was transcribed to ABC with
`m-a-p/SheetSage2`. Heard as audio, it is alive where the skill’s own score is
boring. `references/v0223_docs.zip` is the record of that chat.

**Why the provenance matters.** The agent was blind to the skill. It diagnosed a
**score**, not a pipeline, and never saw our tools, formats or gates. Its
documents are therefore an **outsider’s diagnosis**: strong on what the notes are
missing, unreliable on how this repo works. Its fourteen steps, `plan.json`,
`plan_lint` and `compare.py` are inventions for a toolchain it never saw. They are
not instructions about this project.

**Two traps, one posture.** Ignoring the bundle throws away the only expert
reading we have. Implementing it imports a pipeline that does not fit. We do
neither: we **adapt**. Take the habit, rebuild it in our own words and tools,
leave the rest. The bundle is inspiration and a defect catalogue — not a spec, not
a plan to execute.

- **Migration, not import.** The v0223 session had no context of this skill. It
  used “brief” and “shape” innocently. Take the *habits*, not the table.
- **The skill is not sacred.** It can be renamed, reordered and cut. What must
  survive: the tools, the hard gates, native ABC, the notation math.
- **JS→TS, not an engine swap.** Add the new layer gradually; keep the runtime
  working; let the ear be the compiler.
- **The Antara plan is a specimen, not a target.** The value is the missing
  habit, not the artifacts.

---

## 2. Vocabulary collisions

| Word | In the skill today | In the paradigm | Resolution |
|---|---|---|---|
| **brief** | the style block intake parses; `intake_lyrics.py` calls its output “a compact structural brief” | the interpreter’s reading | reserve **brief** for the reading; call the old one the **style prompt** |
| **shape** | only “line shape” (a craft term, a smaller unit) | the composer’s one-page piece shape | **shape** = the page, written inside the composer before a note; “line shape” stays a craft term |
| **form plan** | `form_plan/1` JSON, authoritative for sections and bars | the machine-readable translation of the shape | keep **form plan** for the structural JSON — order, bars, voice split, metre, copy; the shape feeds it; relations stay on the page |
| **anchors** | “frame” is the v0223 step name (Step 6); no equivalent unit in the skill | the composer’s three anchor bars: opening, peak, return | use **anchors** for the first of the three moves; “frame” stays the v0223 step name and the header decisions, not ours |

**Settled:** brief = the reading; style prompt = the raw style block; shape =
the composer’s page; form plan = the JSON; anchors = the opening, peak and
return, with the return naming its change. The shape has four parts — spine,
section table, relations in prose, what was cut — and the relations stay on the
page; the form plan translates order, bars, the voice split, metre changes and
copy/tag.

**Decided:** the brief carries technical parameters (tempo, maqam, meter). The
style prompt is the raw input; the brief extracts what the composer needs.

---

## 3. Paper on the wall

A document is paper when it is approved, admired and filed — and never open at
the moment a decision is made. It fails one of two ways: it decides nothing, or
it decides the *judgment* instead of the music.

Working names for the failure modes:

### 3.1 The brief

- **The Mirror** (and **the Adjective**). Restates the input in better prose, or
  says “powerful yet tender.” No bar can honor it or violate it.
- **The Spec** (and **the Cage**). Specifies so much it becomes a second
  implementation. The composer obeys the letter and the reading dies; or quietly
  disobeys and the brief is a lie.
- **The Late Brief** (and **the Confident Guess**). Arrives after the score, or
  never in the composer’s context; or the interpreter asserts a meaning the
  owner never gave. The decision was already made — by time, or by the
  interpreter.
- **The Brief That Sings.** The prose is so moving it does the emotional work;
  the score gets a pass. The most dangerous, because it looks like success.

### 3.2 The shape

- **The Form Plan in Prose** (and **the Default**). Section order and bars, no
  relations — it duplicates intake. Or “cold, then hot, then quiet” with no
  proportions, and the composer’s habits fill the gaps.
- **The Plan** (and **the Compliance Memo**). The shape answers the brief line
  by line — “the brief says X, so I will do Y.” It becomes a second brief, and
  the peak, the cut and the return are inherited from adjectives. Test: does any
  line decide something the brief did not?
- **The Handoff** (and **the Gate**). The shape is written outside the composer,
  passed in, or approved before notes. Then it is a brief, a permission slip or a
  gate — not the composer’s first act. The table can be right and the placement
  still wrong.
- **The Spreadsheet** (and **the Tyrant**). Density 8, intensity 7, 16 bars: the
  owner cannot judge it, the composer fills to numbers, the ear is replaced by a
  table. Or the shape becomes a gate and deviation is forbidden.
- **The Filing Cabinet** (and **the Diary**). Written, then never opened during
  the fill; the composer fills left to right and the shape fades. Or written
  after the notes, always true, never guiding.
- **The Permission Slip** (and **the Trailer**). The composer writes the plan
  for the music it already intends, so the plan certifies the default. Or the
  story is so vivid the owner hears the imagined piece and credits the written
  one.

The shape may use density and intensity numbers as shorthand. The fault is when
the number replaces the relation; §5.2 keeps those numbers out of the plan.

### 3.3 Shared

- **The Ritual.** Produced because the process requires it. Delete it and
  nothing changes.
- **The Duplicate.** The brief and the shape say the same thing at two lengths.
- **The Verdict.** The document becomes the judge: “the brief says X, so it is
  good.” The ear is displaced.
- **The Product.** The paperwork is delivered as if it were the song.
- **The Countersignature.** The document claims the owner’s authority for rules
  someone else wrote, without a mandate. Test: name the delegation. The
  interpreter is the owner’s representative at the front; that is representation,
  not a counterfeit signature. Without the mandate, it is the interpreter’s
  taste wearing the owner’s name.
- **The Quota Record** (and **The Theatre**). A record of exactly three
  decisions, one of them a cut, because the process asked for three. The entries
  exist for the form, not for the piece; delete them and no one asks where
  anything came from. The tell is the count: a number is a target, and a target
  gets manufactured. The theatre is any entry written to show the composer
  decided — a difference made for the record, not for the bar.

### 3.4 The four tests

1. **Deletion.** If we delete it, which decision changes?
2. **Contradiction.** Can the score prove it wrong?
3. **Swap.** Swap it with another song’s document. Does the output change?
4. **Timing.** Who reads it, and is there still a decision to make when they do?

### 3.5 Signals of absorption

| Signal | What it means |
|---|---|
| The form matches the lyric headers | the shape did not overrule the skeleton |
| The shape is in the package but not in the fill | filing cabinet |
| The read-back names checks, not bars | the shape was adjectives |
| The shape reads like a description of the finished score | it was written after the notes, not before |
| The old loop sentence survives | the order did not change |
| Every song carries the same chord loop | a default decided before the composer (3.6) |
| The read-back answers with adjectives | the five questions were not asked |
| The record has exactly the required number of entries | a quota wrote it |
| A document claims the owner’s voice but names no delegation | the countersignature |

### 3.6 The silent default progression

`intake_lyrics.py` injects a four-bar chord loop (`i–iv–VI–V`) into every
skeleton; the CHANGELOG names it: “silent default progression … so it
compiles.” The composer never chose it. It arrives before the first note and
colours every melody written over it.

This is the default failure in its purest form: not a bad rule, but a
**decision made before the decision**. The composer reads a harmony it did not
ask for, and the score inherits a pop grid that the LoRA re-harmonises anyway.

**The test.** Compile the same blueprint with and without `ch`. The output
differs only by the chord labels and the spelling of full-bar rests — no pitch,
no rhythm, no syllable, no bar. The loop buys nothing mechanically; what it
buys is uniformity in the writing.

**Signal of absorption:** every song carries the same progression, and nobody
can say who chose it.

**Decision:** the project does not use chords; removal is deferred to the
implementation pass.

**To remove later (deferred, recorded here so it is not lost).**

- `scripts/intake_lyrics.py`: stop writing `ch` into skeleton bars — the three
  `bars.append({…"ch": …})` sites in `build_plan_sections` (≈868, 872, 875)
  and the four in `build_skeleton` (≈994, 1000, 1003, 1007), plus the tonic
  write at ≈1012, and the `resolve_progression` / `chord_loop` path that feeds
  them (≈690, 720, 735, 1437). The `--progression` and `--generic-progression`
  flags go with it, or become explicit opt-in.
- Nothing at the compiler. `ch` is optional there; absent means no chord symbol,
  and a full-bar rest is written `Z`.
- Check before deleting: `build_plan_sections` and `build_skeleton` tolerate an
  empty loop.
- Test after deleting: a skeleton with no `ch` compiles, passes the native
  format check, and raises no `bad_chord`.

Deferred to implementation; the format tolerates chord-free scores.

---

## 4. The shape as a source, not a judge

The shape is the composer’s first act: one human-readable page, written before a
note, inside the composer. It carries the spine, the section table, the relations
in prose, and what was cut. The form plan is its JSON translation — order, bars,
the voice split, metre changes and copy/tag — not the shape itself.

A source is read from, not judged by. The brief says *why*; the shape says
*when*; the notes say *how*. Each is the next link’s premise, not its judge.

**Its influence is over three things only:**

- **Order** — what happens, in what sequence, for how long. The form plan can
  carry this.
- **Relation** — what returns, what contrasts, what is withheld, where the peak
  sits relative to the density. The form plan cannot carry this; it is why the
  shape exists.
- **Memory** — the whole-piece view a bar-by-bar fill cannot hold.

**It is not a source of:**

- **Content** — pitches, rhythms, ornaments. The fill decides.
- **Verdict** — good or bad. The ear decides.
- **Permission** — whether to proceed. The owner decides.

**Two measures of influence:**

- **Leverage.** Change the shape and the music should change. Move the peak and
  the density, register and silence follow; change the return and the last
  section follows; delete the shape and the skeleton’s default returns.
- **Legibility.** A judge says “no.” A source says “this is what you are
  deviating from.” The shape does not forbid departure; it makes departure mean
  something.

---

## 5. Preventing the shape from becoming ritual

The test is the definition: **if deleting it changes nothing, it is ceremony.**
The skill already gives the seam: `SKILL.md` says the skeleton is *“a starting
point, not a decision.”* The shape is supposed to be that decision.

The four conditions below assume the shape is the composer’s own first act. A
shape that arrives from outside is already a handoff or a gate.

**The comparison:** if the shape leaves the skeleton’s form intact — same
sections, same proportions, no new relation — it decided nothing.

**Four conditions for a real shape:**

1. **It overrules the default.** The peak in the wound, not the
   battle; a return the headers do not have; a silence the default would not
   leave. A shape that cannot lose is a ritual.
2. **The form plan is derived from it, not from the skeleton.** The form plan is
   where the shape becomes enforceable in the only way the skill allows:
   section order and bar counts. Delete the shape and the skeleton’s form wins
   again.
3. **The fill is written against its relations, section by section.** The form
   plan carries order and bars; the shape carries sparsest, return, hang. If the
   composer fills left to right and never opens the shape, it is a filing
   cabinet.
4. **The read-back answers it.** Each relation gets a bar number or an
   admission. A claim that cannot be answered with a bar was an adjective;
   delete it.

**The structural witness.** The owner does not approve the shape. The guard is
answerability: the read-back answers each relation with a bar, and the owner
checks that answer at the exit, with the score. Independence — a fill context
that did not write the shape, so it cannot be retrofitted — is parked: the
harness does not yet force it, and the read-back cannot prove the shape came
first. The human gate is at the end, not in the middle.

**The trap:** fixing ritual by making the shape a gate. If it becomes a schema
or a pass/fail check, it turns into the Spreadsheet or the Tyrant. The shape is a
source, not a judge. The form plan carries the bars; the composer holds the
relations; the tools measure; the ear decides.

**A ritual has nothing independent to answer to. Give the shape a wager — a
bar, a number, a decision the score can prove wrong — and, when the harness can,
a separate context.**

### 5.1 The score stage re-enters the old loop

The score stage is where the old loop re-enters. The new order is shape → form
plan → score, but it is easy to read as “translate the shape into a form plan,
then fill the plan.” That is the old left-to-right fill with new names: the form
plan becomes the skeleton, the shape is never opened, and the score is valid but
undecided.

The guard is the three moves: **anchors first** (opening, peak, return; the
return names its change), then fill against the shape’s relations section by
section, then subtract. The read-back must answer with a bar or an admission;
the decision record must name what the brief and shape did not specify.

**The boundary.** The shape fixes the spans and names the three anchor bars; the
anchor move writes the bars themselves; the fill chooses every bar except those
three; the read-back reports the bars. The anchors are frozen: a fill that needs a
different one stops the fill, records the revision, and does not edit silently.
A relation is a direction, not a coordinate: a list of bars to hit would be the
spreadsheet one level up. The fill writes a **bayt** at a time — the ṣadr and
ʿajuz answer each other — with the **shaṭr** as the breath and the **section** as
the check. The unit follows the text’s own shape.

**The subtraction’s boundary.** Subtraction is one pass after the fill, before
the read-back. It prunes inside the spans the shape fixed; a whole-section cut is
a shape revision, said aloud. It clears around the anchors but does not cut
inside them; an anchor cut is a revision, said aloud. The unit is whatever the
ear can hear — a bar, a part, a phrase, an ornament. Its test is reversibility:
put the cut back, and something must change. A cut that could be restored
without a difference was tidying.

The test is still deletion: remove the shape, translate the skeleton into a form
plan, fill it. If the score is the same, the shape was a caption.

### 5.2 The plan becomes the stage

The v0223 session’s `plan.json` is not this repo’s form plan. `form_plan/1`
carries order, bars, the vocal/instrumental split, metre changes and copy/tag.
The v0223 plan adds density, intensity, register, sounding voices and two
curves, and gates them with `plan_lint` — adjacent density, equal lengths,
required peak/silence/return, entry/exit per section. Importing that would make
the plan the stage: the fill satisfies numbers, lint becomes the composer, and
forced alternation becomes the new clock — every section different is as
predictable as every section the same.

**Keep the structural plan; reject the taste gate.**

- The relations stay on the shape page; the fill reads both. A relation is
  answered in the read-back, not filled as a number.
- Density, intensity and register stay on the shape page as shorthand for the
  relation; the report measures them after the score. The plan carries neither.
- `plan_lint` is not imported. Technical validation stays; the header-only code
  path is to be removed, so the plan becomes the only way to build a skeleton; the
  read-back checks the shape's structural claims.
- Defaults are named or removed: the silent chord loop goes; the plan is
  mandatory in the new pipeline, so lyric headers no longer decide; the existing
  `meter_changes` / `metric_break` carry the reference’s metre changes.
- The score has **two notated voices**, the reference format. The four “sounds”
  in the Antara table are arrangement cues from the v0223 session, not `V:`
  lines.

### 5.3 Form-plan anti-patterns

The form plan is the structural translation of the shape: order, bars, the
voice split, metre changes and copy/tag. These are the ways that translation
goes wrong. None is a gate; the taste gate is §5.2.

- **The Quota.** Bar budgets are fixed before the text is scanned; the fill pads
  or stretches to fit. Guard: scan syllables and stress first; budgets are
  ranges or maxima, and the fill may return bars.
- **The Wrong Machine.** `kind` defaults to `verse`/`chorus`; a qaṣīda or mazhab
  does not fit the enum. Guard: name the form before the kinds; through-composed
  is a valid form, and a return is not mandatory.
- **The Photocopy Plan.** A return is written as `copy_from` with no named
  change. Guard: every return names its delta — register, texture, second line,
  tail or journey.
- **The Roster.** Sounding voices are listed, but entries and exits are not;
  the arrangement becomes a static list. Guard: per section, name the entry, the
  exit and what each part carries. Two notated voices; the rest are cues.
- **The Syllable Squeeze.** `vocal_bars` is fixed before the stress and syllable
  scan; prosody breaks and the singer fights the tune. Guard: scan the text
  first; line endings and stress constrain the bar count.
- **The Uniform Target.** Density, intensity, register and texture all move, or
  none do; there is no still axis. Guard: the shape names what holds still and
  what moves; the plan carries only the structure.
- **The Template.** The Antara table is copied to the next song: six sections,
  the same crossing. Guard: derive the plan from this song’s shape; the table is
  evidence of one decision.
- **The Creep.** Motifs, syllables and per-bar targets enter the plan; it grows
  into a skeleton or a score, and the fill becomes clerical. Guard: the plan
  carries order, bars, the voice split, metre changes and copy/tag; the notes
  stay with the fill.

**The test for all eight:** if the fill adds no decision the plan did not
already make, the plan has eaten the fill.

### 5.4 The fill’s traps

Every trap is a bar that is valid on its own. The fill has the smallest view —
one bar, then the next — so the locally safe choice wins by default and the
anchors are undone one plausible bar at a time.

**The seven named pitfalls, at fill time:**

- **The Clock.** The safest next bar is the last bar. Guard: write to the
  section’s relation, not the previous bar; a repeat is chosen, not defaulted.
- **The Spreadsheet.** “Fill” means output; an empty bar looks unfinished. Guard:
  silence is a shape fact with a bar; the fill may leave bars empty.
- **The Flat Line.** The middle band is never wrong note by note. Guard: the
  section’s height is a shape fact; the fill may not leave the band.
- **The Endless First Act.** The return is decided early, so the fill’s version is
  burying it — the return section treated as another verse, or a competing idea.
  Guard: the return anchor is frozen; no new home idea after it.
- **The Amnesiac.** New notes feel like progress. Guard: the home idea is stated
  before the fill; new material is a decision-record entry.
- **The Photocopy.** The return bar exists, so paste is cheapest. Guard: the
  return names its change before the fill, and the fill delivers it at the bar.
- **The Drone.** A held note cannot clash. Guard: the second line’s entry, exit
  and cargo are declared; a hold longer than a bar is a marked pedal.

**Five more that bite at the fill:**

- **Delegated feeling.** ABC has no word for expression, so the fill writes one
  level and assumes a performer. Guard: encode feeling structurally — fewer or
  longer notes, lower register, a part dropping out.
- **The Unset Text.** The fill is where note meets syllable. Guard: scan first;
  one note per syllable unless melisma is marked; return bars rather than stretch
  a line.
- **The False Label.** A label is a contract. Guard: no “chorus” whose material
  does not return.
- **The Metronome.** The fill inherits the chord grid. Guard: the shape names
  where a change is delayed.
- **The Wallpaper.** Ornament is none or everywhere. Guard: ornament only at
  marked moments, and the fill names what it emphasises.

**The prompt trap.** The glossary’s “what to instruct instead” lines are quotas —
no two adjacent sections may share a texture, every section needs a rest, no
instrument from bar one to the end. Handed to the fill, they produce a rest token
in the least damaging bar, forced alternation (a new Clock), and a grace note on
the repeat (a Photocopy with a wiggle). They are read-back questions, not fill
orders. The fill is not kept honest by pre-deciding its cells; it is kept honest
by subtraction.

**The three places:** before the fill (spans, anchors, silence bar, return
change, second-line entry and exit, form name, syllable scan); during the fill
(write to the relation, anchors frozen, chosen repeats, new material recorded,
empty and returned bars allowed); after the fill (the five read-back questions,
each with a bar, and the ear as the gate).

### 5.5 The record’s traps

Every entry is a true sentence that costs nothing to write. That is the danger:
prose is cheap, and a plausible line looks like a decision.

- **The Quota.** The number is the target, so the entries arrive in the required
  count. Guard: no count; ask *would this cost a hunt if it were wrong?*
- **The Fabricated Reason.** A line that cites a bar and a relation that do not
  mean what it says. Guard: the citations must resolve, and the ear must hear
  the claim at the bar.
- **The Retrofit.** Written after the score, every entry is true and none
  guided. Guard: written at the moment of decision; the anchors are the first
  three because they exist before the fill.
- **The Theatre.** An entry that exists to show the composer decided — a
  difference made for the record. Guard: the choice would be made with no record
  present.
- **The Orphan.** A bar with no entry and no relation. Guard: an orphan is a
  verdict, not a gap — nobody decided that bar, and the fault is the composer’s.

**The citation check.** Every B# exists in the brief, every R# in the shape,
every bar in the score. A broken citation is decoration, not a trace. That is a
syntax check, not a taste check, so it belongs with the technical gates.

**The test for all five:** if the record could be deleted and no one would ask
where a decision came from, it was paperwork.

---

## 6. Writing Python in Rust

The migration can fail without breaking anything. The words change; the pipeline
keeps its shape. The carriers are not in `SKILL.md` — they are in the scripts,
the schema, the tests and the session harness. Each one still rewards the old
move.

| Carrier | What it rewards | What the paradigm needs |
|---|---|---|
| **One file, one pass** | the blueprint holds shape, bars, notes and syllables together | a shape artifact that exists before the notes |
| **The skeleton decides first** | `intake_lyrics.py --skeleton` writes sections, bars, chords and syllables | the composer decides the shape; intake supplies text |
| **The mechanical fill** | `author_fill.py` cuts lyric lines into bars | the fill decides relations, not cells |
| **Reuse is copy** | `same_as`, `take`, `from`, `voc_shift`, `vary:end-b2` | a return that changes, not a copy |
| **Green is the goal** | `test_must_pass_set`, `test_separation` (good vs weak), `--strict` | the ear; gates check syntax only |
| **Numbers are the only vocabulary** | target bands, `step_ratio`, `repeat_ratio`, p10–p90 | relations and anchors |
| **The harness skips the interpreter** | the brief is raw lyrics + style; one clean run | read brief → shape → form plan → anchors → fill → subtract → read-back + decision record |

**One file, one pass.** The template’s `blueprint_schema.md` says it outright:
*“The Blueprint is the only file the model composes.”* Shape, bars, chords, notes
and syllables live in one JSON, written in one go. There is no shape file, no
anchors file, no decision record, so the shape is whatever the first bars imply —
the anchors are retrofitted by construction, because the format gives them
nowhere to exist first.

**The skeleton decides first.** `intake_lyrics.py --skeleton` writes the sections,
the bar counts, the chords and the syllable references before the composer
starts. The composer is handed a structural skeleton and fills pitch cells. The
paradigm says the shape is the composer’s first act; the tool says it is intake’s.

**The mechanical fill.** `author_fill.py` says of itself: *“It is a mechanical
helper, not a composer: it does not choose pitches.”* It cuts lyric lines into
bars. A stage that fills cells cannot be the move that decides what is withheld.

**Reuse is copy.** The grammar has `same_as`, `take`, `from`, `voc_shift` and
`vary:end-b2`. The return is a copy with a small transform. The Photocopy
anti-pattern is not a risk here; it is a documented feature and the cheapest one.

**Green is the goal.** `test_must_pass_set` requires the good fixtures to show a
clean card; `test_separation` fixes bands that split good from weak; `--strict`
can make craft flags hard. The composer learns “pass the inspector.” That is the
checklist-as-gate, moved into the tests.

**Numbers are the only vocabulary.** `target_profile.json` bands, `step_ratio`,
`repeat_ratio`, p10–p90. What can be measured is what the model can optimise. The
anchors have no number, so they are skipped — not from laziness, but because
nothing asks for them.

**The harness skips the interpreter.** `SESSION_CONTEXT.md` runs the brief as raw
lyrics + style and says the session is “the brief and the local skill only.” The
interpreter is documented but not in the loop. The shipped composer role still
lists `intake, fill, compile, inspect, package`.

**The assumption underneath.** *A richer schema means more control.* It does not.
A schema that holds everything in one object is a one-pass composer with more
fields. Control comes from the order of artifacts, not the detail of the format.

**What has already migrated.** `DEFAULT_TARGETS = {}`: “A target exists only when
the owner declares it.” The tool has stopped supplying the decision. That is the
model for the rest.

**The test.** After a run, is there an artifact whose existence proves the shape
came before the notes? Today there is none. Everything is born in the same file
at the same time. Until there is one, the new paradigm is vocabulary, not
structure.

---

## 7. Difficulty

**Technically small; behaviorally large.** The tools barely move. The risk is not
breakage; it is absorption — doing the migration superficially and changing
nothing.

**Easy:**

- The rename (a handful of doc lines).
- The new artifacts are prose; no schema, no dependency.
- The form plan already exists; it is authoritative for order and bars.
- Compile, inspect, validate, package are untouched.

**Small but fiddly:**

- `SKILL.md` has a test that pins its headings (`tests/test_skill_md_contract.py`). Brief and shape cannot be appended; they must replace detail or move to references.
- `scripts/intake_lyrics.py` (~65 KB) prints corpus seeds by default and target
  p50s. Putting the corpus after the shape means changing that default or the
  role’s attention; the file has golden tests.
- The composer role lives inside
  `docs/templates/abc-debug-template-0.2.23.zip`. Easy to edit; still a packaged
  artifact.

**Genuinely hard:**

- Making the record a trace, not a quota. A count is easy to audit; the chain is
  not, and nothing enforces it.
- Making the shape a source, not a ritual. No tool enforces it.
- Making the shape independent of the fill (parked). The process cannot by
  itself force the second context; the harness has to.
- Changing the default and the order. **The header-only intake path is to be
  removed; then the form plan is the only way to build a skeleton; the composer
  role is rewritten to read brief → shape → form plan → anchors → fill → subtract
  → read-back + decision record.**
- Proving it with the ear.

**The comparison:** a JS→TS migration with a weak compiler. Types can be added,
but nothing forces the runtime to be right; behaviour and tests do. Here the
“compiler” checks notation only. The strategy is checked by listening.

**Bottom line:** low risk of breaking; high risk of doing it and nothing
changing. Easy to perform; hard to make real.

---

## 8. The migration inventory: keep, adapt, retire, build

**Why this section exists.** Eight sessions designed the chain; nothing in it is
wired. This is the working list the implementation plan will be built from. It
sorts the existing skill by the charter’s four tests, not by taste.

**The sorting rule** (`docs/ai_tools_principles.md`):

| Test | Question | If yes |
|---|---|---|
| Costly error | Does leaving it out cause a silent counting or memory error? | build it |
| Coverage | Is the reference closed, with no exceptions? | it may be a hard gate |
| Expert | Can an expert break it and still be right? | never a gate |
| Separation | Is it a statistic from liked work? | reviewer only |

**Keep.** The parser, the compiler, bar sums, native ABC, `abc2midi`,
`DURATION unrepresentable`, the syllable and metre scan, `form_plan/1` as the
structural JSON, provenance receipts, local repair by bar range. Counting and
syntax are the charter’s first category, and they already work.

**Adapt.**

- **The inspector card** — from pass/fail to evidence: bars and numbers, read by
  the reviewer, not a target for the composer.
- **The report** — add the five read-back answers (deliberation §5.4).
- **`compare.py`** — becomes selection at the situation level: N candidates, a
  blind structural filter, the owner’s ear picks (E6). The filter may not judge
  taste.
- **The blind critique** — a report, never a role or a gate.
- **The alignment check** — keep one note per syllable; phrase-end alignment
  becomes a marked exception, because melisma is legitimate.

**Retire.**

- The header-only intake path. Lyric headers may not decide the form.
- Target-form print, seeds and p50s **in the composer’s context**. The same
  numbers after the score are a mirror; before it, they are a ruler.
- `test_separation`, `--strict`, and the target bands as targets.
- The five minimums as gates.
- `plan_lint`, and the v0223 plan’s density/intensity/register fields.
- “Freeze when green.”
- The silent chord loop (§3.6).
- “One file, one pass” as a rule. The blueprint stays as the score format; it
  stops being the only artifact.

**Build — from scratch, and it is little.**

1. **Numbered brief lines** (B1, B2 …). A convention, not code.
2. **Numbered shape relations** (R1, R2 …). A convention.
3. **The record, and a home for it in the package.**
4. **The citation check** — a small script: every B# exists, every R# exists,
   every bar exists. It is a syntax check, so it may be a hard gate.
5. **The composer role rewrite** — text: brief → shape → form plan → anchors →
   fill → subtract → read-back + record.

**The one real machine: selection.** N candidates, a blind structural filter,
the owner’s ear. It is the only item that changes the situation rather than the
wiring, and it is E6 — after E1.

**Two gaps this list exposes.**

- The deliberation says measurements stay; the charter says liked-work
  statistics never reach the agent. Both hold if the split is stated: the
  technical report (bar sums, errors) goes to the composer; the statistical
  report (p50s, bands, separation) goes to the owner.
- The v0223 plan’s Step 1 gate — “at least ten checkable lines” — is a quota,
  the same disease as the withdrawn decision count.

**What must not be built.** A new taste gate; a band the composer chases; a plan
linter; a quota on decisions; a scorecard that reaches the composer; a second
document that repeats the brief. Each would re-import the old paradigm under a
new name.

**The launch pad: seven questions for the implementation plan.**

1. Where does the brief live, and how are its lines numbered?
2. Where do the shape relations live, and how are they numbered?
3. Where does the record live in the package, and what reads it?
4. What does the composer role say, in what order, and what does it no longer
   read?
5. What leaves the composer’s context: seeds, p50s, the target form, the chord
   loop?
6. What is the smallest citation check, and where does it run?
7. What must exist before E1 can fail honestly?

---

## 9. Open questions

| # | Question | Lean |
|---|---|---|
| 1 | How is the read-back recorded? | one line per relation: bar or admission |
| 2 | What is removed to make room in `SKILL.md`? | move detail to references; keep the loop sentence honest |
| 3 | What is the smallest change that would be absorbed? | the rename alone; it changes no decision |
| 4 | What counts as “not absorbed”? | the shape changes the form; the ear hears it |
| 5 | Does the citation check become a script? | later, with the gates; it checks syntax, not taste |

---

## 10. Pointers

| Document | What it is |
|---|---|
| `docs/DELIBERATION_paradigm_shift.md` | the paradigm, the tests, the experiments |
| `SKILL.md` | the agent-facing skill; the loop and the brief/shape artifacts |
| `scripts/intake_lyrics.py` | seeds, p50s, intake |
| `tests/test_skill_md_contract.py` | fixed headings test |
| `docs/templates/abc-debug-template-0.2.23.zip` | the live composer role |
| `references/v0223_docs.zip` | the v0223 session’s documents, tracked with the repo |
| `local_workspace/out.zip` | the composer’s run: intake, skeleton, fill, score, report |
| `references/v0223_docs.zip` → `docs/scores.zip` | the reference material: `suno_ss2.abc`, `ai_agent.abc`, the clip |

---

*Anticipation, not a plan. When a finding is settled, it moves to the
deliberation’s decision log.*
