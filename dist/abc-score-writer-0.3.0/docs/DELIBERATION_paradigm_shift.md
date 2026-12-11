# Deliberation: the paradigm shift

**Subtitle:** From composition-as-generation to composition-as-decision-situation

**Status:** OPEN — deliberating, not implementing.  
**Opened:** 2026-12-09  
**Session:** 7 (2026-12-11) — **closed**: the decision record is a **trace**, not a list of bold ones; the count is withdrawn (§5.7); nothing was drilled, so the trace is unexercised until E1. **Next theme:** the implementation plan, built from the inventory in `MIGRATION_NOTES` §8.  
**Owner:** the project owner  
**Facilitator:** the agent working in this repository  
**Source:** the continuing chat, whose transcript is not in this workspace. That
chat ran on one score: this skill’s `ai_agent.abc` (v0.2.21 or v0.2.22, near
identical to 0.2.23), handed to an expert agent **blind to the skill** and set
against `suno_ss2.abc` — a Suno track from `kurd_lyrics_style_antara.txt`,
transcribed by SheetSage2. Its documents travel as
`references/v0223_docs.zip`; extract to `local_workspace/v0223/` (gitignored)
when the loose files are needed. The bundle was formerly v0222. Provenance and
posture: `docs/MIGRATION_NOTES.md` §1.
**Rule:** no code, no schema, no release until the owner calls for them. Naming
and symptoms come first; the experiment is a later question, not the next step.

> A living document: the current understanding, not the history. **Content rot is
> the enemy.** When a new understanding supersedes an old one, replace or delete
> the old text; do not append a second version. If two statements conflict, the
> older one goes.

**In one paragraph.** The old paradigm asks the model to generate a good score
and validates the output. The new paradigm designs the situation in which a
**decided** piece can emerge, makes the score answer to a brief and a shape,
and relocates the human to the two ends: intent at the front, the ear at the
back. The levels are **valid → decided → beautiful**. The brief, the shape and
the corpus are symptoms without the shift, and instruments inside it. The v0223
continuation supplied the brief, the interpreter and the composer’s discipline;
it also supplied a new way to relapse — the five minimums as a gate. The
paradigm is still the situation, not the checklist.

---

## 0. How we work

**The owner’s terms (2026-12-09).** This is a discussion, not a plan. Talk
simple; walk carefully. One thing at a time — no bundles of questions, no plan,
no code. Bring a thought and let the owner react to it. The owner is the judge;
the facilitator does not deliver an ear verdict or lock a decision the owner has
not made. Nothing is rushed; the point is to get it right, not to finish.

**How the facilitator talks.** Normal English. Short sentences, everyday words,
one idea at a time. No corporate-speak, no committee language, no jargon unless
it is explained in the same breath. If a sentence needs a glossary, rewrite the
sentence. The owner should never have to ask what a sentence means.

**The facilitator’s known failure modes:** bundling several moves into one turn;
treating the skill as fixed while the new ideas are guests; and inventing a test
that rewards being different — a quota for decisions, a bar for contrarianism.
Call it out. The count in the decision record was one of these, and it is
withdrawn (§5.7).

**What the owner is optimizing for.**

1. **Strategy over tools.** The plateau since 0.2.13 is a missing way of
   deciding, not a missing script. More tool fixes will not move it.
2. **Migration, not import.** The v0223 session ran blind to this skill, so its
   vocabulary and artifacts do not fit as-is. Take the habits; then refactor,
   merge and retire our own parts so they fit. The analogy is JS→TS, not
   bolting on an engine. **The v0223 documents are witnesses, not law**: where
   they contradict this document, this document wins until the owner reopens
   the question.
3. **Correctness over sacredness.** The skill can be renamed, reordered, cut.
   What must survive is what works — the tools, the gates, native ABC, the
   notation math. “Don’t break things” means don’t break the working parts, not
   don’t change things.
4. **The Antara plan is a specimen, not a target.** It shows how an expert
   plans; the value is the missing habit, not the table.

**House rules.** One theme per session; test it against the code, the artifacts
and the ear. **Feature or shift?** A feature adds a document, a check or a
number; a shift changes the unit, the default, the product, the failure, the
order, the role or the judgment. **No code, no schema, no release** until the
owner calls for them; the experiment is a later question, not the next step.
**No quotas.** A document that asks for a fixed number of decisions manufactures
them; ask *what did you decide*, and take what comes.
**No append-only edits.** The body says what is true now; the decision log says
what changed. Adding a new claim without reconciling the old one is how this
document rots.

---

## Start here

**Words used here.** **v0223** — the earlier session whose uploaded documents are
witnesses, not law (§0). **Span** — the range of bars a section occupies; the
shape fixes the spans. **Bayt** — one two-line unit of a classical poem, made of
a **ṣadr** (first half-line) and an **ʿajuz** (second half-line) that answer each
other; a **shaṭr** is one half-line, the breath. **Anchor** — one of the three
fixed bars: opening, peak, return. **Read-back** — the composer’s report that
answers the shape with bars and numbers (§5.4).

**The v0223 continuation (2026-12-09).** It produced the brief, the interpreter
role, the composer’s workflow, the evaluator’s two checklists and the
vocabulary. It was written **blind to this skill** — its author saw a score, not
our tools — so its plan is an outsider’s diagnosis: adapt it, never execute it
(`MIGRATION_NOTES` §1). The brief is `docs/brief_antara_horse.md` inside
`references/v0223_docs.zip`. It has a spine, exclusions and three example rules.
Those rules are the checkable lines; there is no separate document.

The implementation plan’s five minimums are a **craft floor**, not the definition
of done. Its “freeze when green” is the old validity gate in new clothes. The
plan is the best composer workflow we have; it is not yet the paradigm.

The pipeline is linear; the flow is charted in §6. No critic, and no signature
in the middle. The brief is a 5-minute read; its checkable lines are the
examples at the end. The first act is reading, not intake. The order is
brief → shape → corpus → fill.

**Where the discussion is (2026-12-11, session 7).** It is on the **score
stage**. The shape, the anchors, the fill and the subtraction are settled (§5.2,
§5.4); the read-back (§5.4) answers five questions; the decision record is
settled in part — a trace, not a quota (§5.7) — and its ear-side checks have not
been exercised; the composer’s method is a proposal, not code. The vocabulary
is settled — **brief** = the reading, **style prompt** = the raw style block,
**shape** = the composer’s page, **form plan** = the JSON translation — order,
bars, the voice split, metre changes and copy/tag. The brief carries technical
parameters (tempo, maqam, meter).

**The shape, settled (2026-12-10).** It is the composer’s first act, written by
the composer itself before a note — not a document handed in from outside, and
not a gate. One human-readable page: spine, section table, relations in prose,
what was cut. Markdown is packaging. The relations stay on the page; the form
plan translates order, bars, the voice split, metre changes and copy/tag. It is a
decision, not a plan to satisfy the brief. See §5.2.

**Anchors, settled (2026-12-10).** The three anchors are opening, peak and
return. The return must name its change — register, texture, second line, tail or
journey — before the fill; the read-back points to the bar; the owner judges
whether it is audible. A return that cannot name a change is a copy.

**The fill, settled (2026-12-11).** The shape fixes the spans and names the three
anchor bars; the anchor move writes the bars themselves; the fill chooses every bar
except those three; the read-back reports the bars. The anchors are frozen — a
fill that needs a different one stops the fill, records the revision, and does
not edit silently. A relation is a direction, not a coordinate: a list of bars to
hit would be the spreadsheet one level up. The fill writes a **bayt** at a time,
the ṣadr and ʿajuz answering each other; the **shaṭr** is the breath, the
**section** is the check. The unit follows the text: bayt for a qaṣīda, line for
a refrain song, phrase for prose-like lyrics. Its traps are in `MIGRATION_NOTES`
§5.4.

**Subtraction, settled (2026-12-11).** It removes rather than polishes: a section
that repeats a job, a phrase that explains the last one, a part that only
doubles, an ornament that marks nothing, a repeat that adds nothing. This is the
second cut: the shape cuts before the fill — what the piece will not contain;
subtraction cuts after it — what the writing produced. It is one pass after the
fill, before the read-back; the cutter needs the whole piece to see what is
redundant. It prunes inside the spans the shape fixed; a whole-section cut is a
shape revision and must be said aloud. It clears around the three anchors but
does not cut inside them; an anchor cut is a revision of a whole-piece decision,
said aloud. The unit is whatever the ear can hear — a bar, a part, a phrase, an
ornament — and reversibility is the only size rule: put the cut back, and
something must change, or it was tidying.

**The decision record, settled in part (2026-12-11).** It is not a list of bold
choices and it is not a quota. It is a **trace**: four links, so a wrong bar can
be traced to the stage that made it without a hunt — lyrics → brief (numbered
B#) → shape (numbered R#) → bar. One line per decision: bar, what, serves,
alternative; sorted by bar; written at the moment of decision. The only gate is
that the citations resolve. The four ear-side checks are §5.7.

The old wording — 3–5 choices, at least one a cut — is withdrawn. A count is a
target, and a target is manufactured: the composer would deliver exactly three
disagreements to satisfy the form, and the record would be theatre. No entry is
also an answer: it says nobody decided that bar.

The line’s four fields, the moment it is written, and the four checks are
answered on paper; none has been exercised. The owner has accepted the trace; he
has not yet seen it used. **The theme is closed:** no drill was run, because a
drill on invented data is theatre too. The first real user is E1, and a run
without numbered lines and a record cannot test it.

Two-context gap parked: nothing yet forces the fill into a separate context. The
read-back is answerability, not a gate; the ear is the only gate.

**The reference score.** The score-level comparison is §2.3: score to score,
not score to audio. `suno_ss2.abc` (in `docs/scores.zip` inside
`references/v0223_docs.zip`) is melody-only, so harmony is out of scope; the
comparison is melody, form, rhythm and instrumentation.

**The pipeline context.** The score conditions YuE2 + LoRA; the LoRA is a
filter, not a repair. The score’s share is *what* and *when*; the LoRA’s is
*how it sounds*. See §2.4.

**The migration record.** The findings are kept in `docs/MIGRATION_NOTES.md`:
vocabulary, the paper-artifact anti-patterns, the shape as a source, the
anti-ritual conditions, the toolchain carriers, the difficulty, the inventory
(§8) and the open questions. That is the theme for the next sessions —
anticipate the problems before changing anything.

**Parked, not queued.** E1/E2 are drafted. They wait until the integration
discussion settles and the owner calls for them. The stop rule stays in §10.1.

**Read first:** this block, §0 (how we work), §5 (artifacts), §6 (the flow),
§11 (open questions); then `docs/MIGRATION_NOTES.md` (the migration record) and,
inside `references/v0223_docs.zip`,
`docs/brief_antara_horse.md`, `docs/the_interpreter_role.md` and
`docs/implementation_plan_composer_antara.md`.

**Known contradiction.** The live composer role is reuse-permissive but still
implementation-first; the full account, with the role’s path, is §2.1.

---

## 1. The thesis

The chat’s largest sentence:

> **“You cannot ask an LLM for good music. You can only build a situation in
> which good music is the only thing that survives.”**

That is not a prompting tip. It is a claim about where quality comes from. The
brief, the shape, the corpus and the selection are consequences of taking it
seriously.

The shift is from *asking the model* to *designing the situation*: the
decisions, the roles, the artifacts, the tools, the corpus order, the human gate,
the experiment culture. The decision is the core. A piece is not good because it
is valid; it is good because it is **decided**, and then because it is
beautiful.

The v0223 continuation added the missing half of the thesis:

> **The writer is not the model. The writer is the model plus instructions, tools
> and a loop.** A brief gives a dozen rules; a score needs hundreds of decisions.
> Character lives in the decisions nobody specified.

That is why “hire a better writer” really means “build a better discipline.” The
model is fixed; the situation is not. The best the model can do is an average.
The situation is what makes a decision survive.

---

## 2. The diagnosis: the order is wrong

The project is not short of tools. It is short of the right first act.

The loop is `intake → fill → compile → inspect → package`: an
**implementation-first** strategy. Intake is already notation — headers become
sections, tempo becomes a placeholder, words become syllables. The agent’s first
move is to treat the song as a file. The tools do not merely support that
strategy; they **are** the strategy. More tools reinforce the order.

The missing first act is a **reading**: say in plain English what the song is
about, with no BPM, no bars, no ABC. The missing second act is a **shape**: what
happens, in what order, where it peaks and stops. The chat’s documents are
*why → when → what*. The pipeline jumps from lyrics and style straight to
*what*.

That is why the brief is **ink on paper**. A pipeline with no place for intent
absorbs any document. The brief is not ignored because it is badly written; it
is ignored because the defaults, the artifacts and the order are stronger.

| Symptom | Where |
|---|---|
| Valid but grid-like | `ai_agent.abc`; P0’s 200-second unbroken vocal, 11 rhythms, 0.00 sung rests |
| Brief read and ignored | the one-shot loop has no place for intent |
| Corpus pulls to the pop centre | target-form print, p50s, seeds |
| Measurements not acted on | the card hides them; no read-back |
| Human gate at the end | the MP3 listen; no approval at the intent |
| Releases do not move the ear | 22 correctness releases; P0’s verdict |
| Model is the ceiling | P0: “the model’s choices are the ceiling” |
| Product is the score package | the brief, shape and decision record are not delivered |
| No return, no development | three sections labelled “verse” whose material never comes back |
| Form labels promise what the notes do not do | the score’s own map is false |

**A correction from v0223.** “No chorus” is not a universal fault. A **qaṣīda**
— a song built on a classical poem, usually through-composed with a soloist — is
legitimately chorus-less. The fault in `ai_agent.abc` is not that it has no
chorus; it is that it is **through-composed without development**, and that its
labels promise a return the notes never make. A refrain is one way to return;
it is not the only way. Judge the return, not the label.

**Evidence.** P0: 144 bars, a 200-second unbroken vocal, 0.00 sung rests, 11
rhythms. The tool measured it; the loop did not act. The 22 releases built the
instrument; none changed the situation. Details:
`sessions/from_the_end/P0_RESULT.md`.

### 2.1 The 0.2.23 test

The corpus audit changed the shipped documents, the debug template and the
composer role. The old line *“Do not copy its notes, intervals or rhythm”* is
gone from the 0.2.23 template; reuse is now permitted, and provenance is a
receipt.

But the same role still says: *“Read SKILL.md … and follow its loop exactly:
intake, fill, compile, inspect, package.”* The policy reached the role; the
**order** did not. The role is reuse-permissive and still implementation-first.
That is the remaining contradiction, and it is sharper than the old copying ban.
The live role is `.opencode/agents/composer.md` inside
`docs/templates/abc-debug-template-0.2.23.zip`, not a local `.opencode` path.

### 2.2 The v0223 plan is a feature, not the shift

The continuation’s implementation plan is the best composer workflow the project
has. It adds the shape, the two poles, the exact return, the blind critique, the
render-and-measure loop and the three tool families. It is a real advance.

It is also the old paradigm wearing the new language:

- the brief becomes a checklist;
- the shape becomes `plan.json`;
- the ear becomes a blind critic;
- “done” becomes five green checks;
- “freeze when green” replaces “valid is enough.”

That is a better instrument. It is not a new situation. The score is still the
product, validity is still the gate, and the release is still progress. The old
paradigm can absorb any document; that is what makes it a paradigm.

### 2.3 The reference score: apples to apples

The comparison that started the migration is **score to score**, not score to
audio. The reference score (`suno_ss2.abc`, in `docs/scores.zip` inside
`references/v0223_docs.zip`) is a transcript of a Suno track — generated from
`kurd_lyrics_style_antara.txt`, its MP3 turned into ABC by `m-a-p/SheetSage2`;
`local_workspace/out.zip`’s `04_song.abc` is the composer’s output. Both are
scores; the production layer is not the excuse.
The reference is a **benchmark, not a gold standard**: the owner rates it
8.5/10, and the composer does not yet reach it. The target is the level, not the file. The reference is **melody-only** —
`Vocal` and `Ins`, no chord symbols — so the comparison covers **melody, form,
rhythm and instrumentation**. **Harmony is out of scope**: the file does not
carry it.

Read side by side in the migration session, the reference is **decided**, the
composer’s score is **valid**:

- the reference’s motif returns changed (an F–E–D head at the top of each
  “chorus”, a different tail each time); the composer’s score gives each verse
  a new melodic idea, and the only thing that returns is the loop;
- the reference’s instrumental is a line (runs, sequences, a 2/4 break); the
  composer’s is a loop (`D,4 z4 | z4 A,4`) — a drone;
- the reference is 4/4 with 2/4 inserts and rhythmic identity; the composer’s is
  2/4 throughout with long, even values;
- the reference has contrast and return (verse, chorus, interlude, chorus);
  the composer’s is the lyric skeleton (intro, three verses, outro);
- the reference closes on an interlude and a D; the composer’s fades through
  eight bars of rest to a low cadence.

The reference’s own labels lie: it says “chorus” three times, but the three
melodies are not the same. The head returns; the tail changes. **Judge the
return, not the label** — the rule §2 already states.

**Precedence.** The v0223 documents are witnesses, not law (§0). Take the habit
that serves the migration; do not copy the claim. Where a v0223 document
contradicts this deliberation, this document wins until the owner reopens the
question.

### 2.4 The score conditions the song; the LoRA is a filter

The pipeline is **style + lyrics + score → YuE2 + LoRA → song**. The score is a
**conditioning input**, not the product. The final product is the audio, and the
LoRA (`akbargherbal/arabmaqamrock-blend-yue2-lora`) is a major author of its
sound.

That fixes the division of labour:

- **The score decides _what_ and _when_.** Melody (with prosody), form, rhythm
  and instrumentation (who enters and leaves) — the four axes of §2.3.
- **The LoRA decides _how it sounds_.** Timbre, maqam intonation, production,
  vocal delivery, micro-ornament. Harmony, too, where the handoff is
  melody-only.

The four axes are not a taste; they are exactly the score’s share of the
equation. Everything the LoRA renders is not the score’s job.

**The LoRA is a filter, not a repair.** It colours what passes; it cannot invent
what is absent. A corrupt or undecided score has two fates: it is rendered as
such, or — worse — the model ignores it, falls back to its average, and the LoRA
dresses the average. The failure is then **pleasant**, not loud. The filter masks
the defect; it does not fix it.

So the score must **earn the model’s attention**: it must be decided on the four
axes before the LoRA can elevate it. A score that is merely valid gives the LoRA
nothing to carry.

**The v0223 documents are a defect catalogue, not a spec.**
`music_terms_for_abc_evaluation.md`,
`implementation_plan_composer_antara.md` and `good_music_vs_mediocre_music.md`
exist to bound the ways a score goes wrong, not to be implemented whole. Keep the
defect if it changes one of the four axes; drop it if the LoRA renders it. Many
of their items are performance or production — the LoRA’s share, not the score’s.

**Evaluation.** Judge the composition with a neutral render (no LoRA), and the
song through the LoRA. Otherwise the LoRA’s excellence hides the score’s
weakness.

---

## 3. The old paradigm

> The model is a composer. Give it lyrics and style, and it writes the score.
> The tool is a validator. The corpus is the reference. The process is one-shot,
> left-to-right. The human listens at the end. Validity is the gate. More
> features make it better. The release is progress.

It took the project from *invalid* to *valid* and built the parser, compiler,
inspector, native ABC, charter and P0. The 22 releases built the instrument.

Five assumptions are load-bearing:

1. **The model is a composer.** It produces the average, not a decision.
2. **The score is the product.** Intent, shape and record are lost.
3. **The corpus is the reference.** A strong selection of one genre pulls
   another to its centre.
4. **One-shot, left-to-right.** The peak is never chosen.
5. **The release is progress.** The treadmill replaces the experiment.

The v0223 plan adds a sixth, and it is the one to watch:

6. **The checklist is the composer.** If the five minimums pass, the piece is
   done. That is the old “validity is the gate” moved up a level.

Evidence: `sessions/from_the_end/P0_RESULT.md`, `feedback.md`,
`docs/charter_audit.md`.

---

## 4. The new paradigm

> **From “ask the model to generate a good score” to “design the situation in
> which a decided piece can emerge, and make the score answer to it.”**

### 4.1 The three levels

| Level | Meaning | Judge | Check |
|---|---|---|---|
| **Valid** | notation correct | tool | hard gates |
| **Decided** | explicit choices on form, register, density, silence, texture, return | tool + owner | consistency with the brief’s checkable lines; not a taste law |
| **Beautiful** | the phrase that makes the hair stand up | owner’s ear | not checkable, not guaranteed |

The skill stops at **valid**. The new paradigm adds **decided**. The brief,
shape and corpus are its first artifacts; the brief’s checkable lines and the
read-back are its checks; the human gate is its judgment.

**Decided is not good.** A decided piece can still fail the ear. The read-back
checks that the score kept the brief’s lines; the ear checks whether those
lines were worth keeping.

### 4.2 The five shifts

1. **Output → decision.** The unit is the decision; the composer’s deliverable
   is the decision record plus the score. The final product is the song the
   score conditions (§2.4).
2. **Notes → relations.** Quality lives in contrast, return, silence, density,
   register and texture.
3. **Model → situation.** The situation supplies the conditions; the model
   executes; the tool scaffolds and mirrors; the corpus is a source; the roles
   hold distinct mandates. The situation includes **selection**: many candidates
   plus a filter, not one sample plus a prompt.
4. **End → front.** The owner sets the intent at the front and judges at the
   back; nothing in between requires a signature. The pipeline runs to a score
   on its own.
5. **Releases → experiments.** Progress is a hypothesis, a control and a
   listening verdict.

### 4.3 Three open tensions

**Spec or environment?** Both. The brief and shape are spec tools; selection is
an environment tool. The v0223 plan’s `compare.py` — generate three
candidates, run the gates, keep the best — is the first appearance of selection.
It is still self-selection inside the composer’s context. The stronger form is a
situation-level stage: N candidates, blind gates, owner’s ear. That is the
missing shift, and it is not first.

**Executor or collaborator?** Execution is where the unsaid decisions live. If
character lives in the unprompted choice, the model is not only an executor; it
is a collaborator. The better role is **interpreter of the shape**: serves the
spine, decides what it leaves open, and records the decisions it made in the gaps.

**Checklist or read-back?** The five minimums are craft diagnostics, not hard
gates. The read-back answers them with bars and numbers. The moment the
minimums become the freeze condition, the piece is checkbox music. This is the
tension the v0223 plan did not resolve.

### 4.4 The writer and the gap

The composer’s job description, in one line:

> **Obey the brief, decide what it leaves open, and say what you decided.**

The v0223 continuation named the seven habits: reads the brief as checkable
lines; writes the shape before a note; spends attention on the few big decisions;
subtracts; thinks in contrasts; reads the score as a listener; throws away its
own good bars. The rarest one is not a habit:

> **It decides what the brief left open, and the piece is right because of it.**

That is the gap. A compliant writer produces competence; an interpreting writer
produces character. The decision record is how we see the difference.

---

## 5. The artifacts: brief, shape, decision record

The brief is one page, two layers: a **5-minute read**, a **60-second retell**.

- **Brief** — the reading: why it exists, who it is for, what it should do.
  Spine and exclusions. No BPM, no bars, no ABC. Its checkable lines are the
  examples at the end.
- **Shape** — the composer’s first act, before a note: one page with the spine,
  the section table, the relations and what was cut (§5.2).
- **Decision record** — the trace (§5.7): one line per decision the brief and
  shape left open — bar, what, serves (B# or R#), alternative — written at the
  moment, never to a count. No entry is also an answer: it says nobody decided
  that bar.

### 5.1 What the brief carries

The brief is the interpreter’s reading: a spine, exclusions, and a few example
lines that show how a feeling becomes something the score can be checked
against. Those lines are examples, not a second document; the composer answers
them in the read-back, and the ear judges whether they were worth keeping. The
lines are **numbered** (B1, B2 …) because the read-back and the decision record
cite them; an unnumbered line cannot be traced (§5.7).

The brief is not the hard gates. The gates are technical; the brief is
intentional. The read-back reports what the score did with it; the ear judges
whether it was worth doing.

Two rules keep it from becoming ceremony:

- **“And therefore?”** Every line must force a decision; otherwise delete it.
- **Size.** Past one page, it becomes a second implementation and is ignored.

### 5.2 The shape

The shape is the composer’s first act. It is a **one-page, human-readable
document** — Markdown is packaging, not the point — with four parts:

1. **Spine** — one sentence: what this piece is doing.
2. **Section table** — bars, density, intensity, sounds, job.
3. **Relations in prose** — the peak, the return and what changed, the silence,
   what is withheld, what overrules the lyric skeleton. The relations are
   **numbered** (R1, R2 …) so the record can cite them (§5.7).
4. **What was cut** — what the shape decides the piece will not contain. This is
   not the subtraction pass, which runs after the fill and removes what the
   writing produced (§5.4).

The table alone is a spreadsheet; the prose is what makes it a decision. The
numbers are shorthand for the relation; the plan does not carry them. The
**form plan** is its JSON translation — order, bars, the voice split, metre
changes and copy/tag — not a second shape.

The v0223 plan contains the first **decided shape** for Antara: six asymmetric
sections and two curves that cross. Density peaks in the battle; intensity peaks
in the wound, where density is lowest. That is the formal expression of the
brief’s paradox — it gets quieter and heavier at the same time.

**Specimen, not the project’s song.** The table below is the Antara specimen
from the v0223 session, kept to show the habit. It is not a template and not the
project’s next piece; the next song gets its own shape from its own brief.

| Section | Bars | Density | Intensity | Sounds | Job |
|---|---|---|---|---|---|
| S1 Warning | 8 | 2 | 2 | voice, oud | cold, public, a banner |
| S2 Battle | 16 | 6 | 5 | + band | the charge, restrained |
| S3 Battle peak | 16 | 8 | 7 | full | the horse is hit |
| S4 **Wound** | 16 | **2** | **10** | voice, oud | **the peak is the barest** |
| S5 Remembering | 12 | 5 | 6 | + choir (late) | the tribe mourns with him |
| S6 Return | 8 | 2 | 3 | voice, oud | same notes; the change must be named |

The **Sounds** column is arrangement guidance from the v0223 session, not a
voice count. The score has two notated voices, `Vocal` and `Ins` (§5.5); oud,
band and choir are cues for the renderer, not additional `V:` lines. The v0223
session did not know the handoff format, so its four names are a specimen, not
the project’s roster.

This is a **shape**, not a schema, and not a plan to meet the brief. It is the
composer’s decision about what the brief cannot decide: where the peak sits,
what is cut, what returns changed. If it reads “the brief says X, so I will do
Y” line by line, it has become a second brief. It is not submitted for
approval: the owner’s judgement is at the exit, not the entrance. The shape is
answerable to the score — where it peaked, where it stopped, what returned — and
the read-back must land on bars so the owner can check it afterwards. No
signature in the middle.

One line in the brief does not survive the table literally: the example rule
says the final section is quieter and sparser than the first, but S6 matches
S1’s density and is one point higher in intensity. The brief’s ending — same
notes, nothing else changes — is the **Photocopy** under the 2026-12-10 return
rule: a return that names no change is a copy. The S6 row’s “change must be
named” is a claim the composer must earn by naming the carrier — the reference
earned it with the tail (§2.3). The example rule is illustrative, not a gate.

**Two tests.** **Deletion:** remove the shape; if the score would be the same,
it was a caption. **Sixty seconds:** read the page, then answer “what will I
hear at the peak, and what comes back changed?” If the answer has bars and
relations, it is a shape; if it has adjectives or compliance, it is a plan
wearing the name.

### 5.3 Workflow is not the pipeline

The v0223 plan’s fourteen steps — intake, text, shape, commitments, poles,
frame, fill, alignment, lint, profile, render, critique, repair, freeze — are
the **composer’s internal method**. They are not the situation. The traveling
artifacts are the brief, the shape, the score and the decision record. Do not
confuse a better workflow with a changed paradigm.

**Placement is not cosmetic.** The v0223 plan makes the shape Step 3, inside the
composer — the right instinct. Its pipeline line also puts “shape / timeline”
before the composer, which turns the decision into a handoff. With no word for a
composer-internal shape, the other agent reached for the only machine file it
had, `plan.json`, and gated it with `plan_lint`. The table is evidence; the
placement, the name and the gate are not.

**Order:** brief → shape → corpus → fill. The shape decides the form; the corpus
supplies material. Material use is allowed; standard use is the drag. See
`CORPUS_REUSE_NOTE.md`.

**Input, not memo.** The composer reads the brief rather than the raw tags.
The brief and shape travel in the package; the read-back and the decision
record come back with the score. The style prompt does not travel; the brief
carries the technical parameters (tempo, maqam, meter).

### 5.4 The score stage: shape → form plan → score

The node after the shape is the **score stage**. Its first act is to translate
the shape into a **form plan**: section order, bar counts, the vocal/instrumental
split, metre changes and copy/tag. That is a **translation**, not a new decision.
The plan is the repo’s `form_plan/1`, not the v0223 session’s `plan.json`: it
carries no density, intensity, register or sounding-voice fields, and no
`plan_lint`. Those would make the plan the stage. The relations stay on the shape
page; a relation is answered in the read-back, not filled as a number.

**The hard condition.** The form plan is derived from the shape, not from the
lyric headers. The header-only code path is to be removed; then the pipeline
fails if no form plan is supplied. If the plan's sections are `intro / verse / verse / verse / outro`, the
shape captioned the skeleton. The test: **does the shape overrule the skeleton?**
The read-back answers with a bar or an admission; if the answer is "nowhere,"
the shape was a caption.

**The shape is a mandatory step.** No fill exists before the shape. The loop is
`intake → shape → form plan → fill`, not `intake → fill`. The implementation’s
five-step sentence — intake, fill, compile, inspect, package — is the old order
with new vocabulary (§2.1).

**The owner does not sign the shape.** The owner has two moments: give the
material at the head, judge the result at the tail. Nothing in the middle waits
for a signature. The guard is therefore structural, not human:

- **Order.** The shape exists before the fill.
- **Answerability.** The read-back lands on bars; the owner can check the shape
  against the score after the fact, with no approval step.
- **Independence (parked).** A fill context that did not write the shape would
  make a retrofitted shape impossible. It is not built: the harness does not yet
  force the split. Until it does, a shape can be written after the notes and the
  read-back cannot tell; answerability is real, independence is a known hole.

**The price, stated honestly.** A lazy brief or a generic shape now costs a
full run before anyone sees it. The mid-pipeline gate was cheap; the exit
judgement is the only gate left.

**Inside the stage:**

- the corpus material is chosen **after** the shape, to serve it;
- the text is scanned in code (syllables, metre) before any note;
- the two notated voices are declared — lead and instrument; extra instruments
  are cues, not lines;
- the score is written in three moves: **anchors** (opening, peak, return),
  then **fill** against each section’s relations, then **subtract**; the return
  anchor names its change, or it is a copy;
- the **read-back** answers the shape: where did it overrule the skeleton, where
  is the peak, what returned changed, what was cut;
- the **decision record** (see §5.7) names what the brief and the shape left
  open, one line per decision, each citing a bar and a numbered line; a count is
  never asked for.

**The fill’s boundary.** The shape fixes the spans and names the three anchor
bars; the anchor move writes the bars themselves; the fill chooses every bar except
those three; the read-back reports the bars. If the shape names a fourth bar, it
has started filling; if the fill moves an anchor, it has started shaping. The
anchors are frozen: a fill that needs a different one stops the fill, records the
revision, and does not edit silently. A relation is a direction, not a
coordinate — a list of bars to hit is the spreadsheet one level up. The fill
writes a **bayt** at a time, the ṣadr and ʿajuz answering each other, with the
**shaṭr** as the breath and the **section** as the check; the unit follows the
text’s own shape.

**The subtraction’s boundary.** Subtraction is one pass after the fill, before
the read-back. It prunes inside the spans the shape fixed; a whole-section cut is
a shape revision, said aloud before it happens. It clears around the three
anchors but does not cut inside them; an anchor cut is a revision, said aloud.
The unit is whatever the ear can hear — a bar, a part, a phrase, an ornament —
and the test is reversibility: put the cut back, and something must change; if
nothing does, it was tidying.

**Output:** the score + the decision record + the checks report. Then the
technical gates (valid), then the ear (beautiful). The LoRA comes after: its
condition is that the score has **decided**, not merely that it is valid.

**The read-back’s five questions.** The five diagnostics in
`music_terms_for_abc_evaluation.md` are not gates; they are the read-back’s
questions. Each is answered with a bar, and with the report’s number where the
report has one:

| Question | Evidence |
|---|---|
| Where does the lead voice stop? | the section’s bars without vocal (complement of `sections[].bars_with_vocal`), `rest_ratio` |
| Where does the height change? | section medians (`sections[].median`, `low`, `high`) |
| What returns, and what is different? | the shape’s designated return and its named change; `variety` signatures, `verbatim_repeats` |
| Where does the second line stop being an accompaniment? | `ins_variety`, `call_response`, per-section `ins_notes` |
| Which bar is the peak, and what is absent from it? | the shape’s designated bar; the bar’s sounding parts |

**What this is, and is not.** It is a **falsifiable self-report**, not a
measurement: the composer still writes the answer, but the answer cites a
number or a bar that the owner — or a later script — can check. Four of the
five can be answered from the report as it stands; the peak’s *quality* cannot
be measured, only its shape (the designated bar, what is absent from it).

**The failure to avoid.** Letting the fill become the stage. The form plan is
the measurable structure; the shape is the source. Filling the plan without the
shape’s relations reproduces the old loop under new names.

### 5.5 The handoff: the file format is the reference’s format

The score handed to the generator has the same **file shape** as
`suno_ss2.abc`. The owner’s rule: *whatever form the reference has, we do just
like it.*

- **Two voices**, `Vocal` and `Ins`, defined in the header in the native form.
  The shape may name oud, band or choir; those are cues for the renderer, not
  additional `V:` lines.
- **Melody only.** The reference carries **no chord symbols at all**; neither
  does the handoff. Harmony stays with the LoRA (§2.4); why chords were dropped
  is §5.6.
- **Header values vary** (key, tempo, metre); the field order does not.
- **Metre changes** are written as an `M:` field after the `V:` line, not
  inline — as in the reference.
- **Sections** are marked with `% name` comments.
- **The end** is a stop bar; no `]`.

**What is not copied: the section layout.** The reference’s
`intro / verse / chorus / interlude / …` order is one song’s decision, not a
template. The type (behavioural: unchanged return, changed return, or no
return) and the shape decide the sections. Copying the layout would make the
reference a skeleton — the very thing §5.4 forbids.

So: **format copied exactly, layout not copied.** The reference shows how a
score is written, not what to write.

### 5.6 Chords: annotation, not scaffold

The reference carries no chord symbols (§5.5). The question was whether the
composer needs them as a **scaffold** — we may not need a file, yet the agent
may need what it carries, as it needs the form plan it never hands over.

The test settles the mechanical half. The same blueprint compiled twice, with
`ch` on every bar and with `ch` removed:

- both `ok: true`, no errors;
- the whole diff is eight lines: the chord labels, and `Z` where a full-bar rest
  was spelled `z16`;
- **no pitch, duration, bar or syllable changes.**

Chords are **annotation**. They cannot improve or degrade the score; the melody
is identical. Their only possible effect is on the composer’s writing process,
not on the product.

**They do not prevent retries.** No gate requires them: `chord_distinct_min` is
a reference flag, muted on the default card, and does not change `ok`. What
does cause retries — bar sums, section counts, range, native format — is
independent of harmony. Keeping chords adds a failure class (`bad_chord`) and a
fixed four-bar loop, so it can add retries, not remove them.

**The one honest loss.** A chord name can hint at a section’s colour (home /
away). But the injected default supplies the same hint in every song —
uniformity, not stability. The shape (return) and the score’s report (density,
intensity) carry that function.

**Decision.** **The project does not want chords.** Not in the handoff, not in
the skeleton, not as an internal scaffold: the composer writes melody, and the
harmony is the LoRA’s share (§2.4). Concretely, the silent default progression
is to be dropped in the implementation pass; the injection is local to
`intake_lyrics.py` (`chord_loop` → `resolve_progression`, then written into bars
by `build_plan_sections` and `build_skeleton`), and nothing else requires a
chord. The exact removal items are listed in `MIGRATION_NOTES.md` §3.6.

The change waits for the implementation pass; no code is touched here.

### 5.7 The decision record: the trace

The record is not a list of bold choices. It is the chain that lets a wrong bar
be traced to the stage that made it — without a hunt.

```text
User: lyrics + style
   │
   ▼
Interpreter
   │  brief, numbered:  B1  B2  B3 …
   ▼
Composer
   │  shape, numbered:  R1  R2  R3 …
   │  anchors → fill → subtract
   │  record: bar | what | serves | alternative
   ▼
Gates (valid)  →  owner’s ear
```

**What earns an entry.** Not a count. One question: *if this were wrong, would it
cost a hunt?* If yes, one line; if no, skip it. The three anchors come first,
because they are already decisions with bars. A cut usually earns one, because
“where did that go?” is the first question a listener asks.

**The line.** Four fields, sorted by bar:

| Bar | What | Serves | Alternative |
|---|---|---|---|
| 96 | tail changed, head kept | R4 | copy the chorus |

Sorted by bar because that is how it is looked up. The **serves** field is the
link: a brief line (B#) or a shape relation (R#).

**When it is written.** At the moment of decision, one line. Written afterwards,
it is a report on the score; written during the work, it is a trace of it.

**The four checks when the ear rejects a bar.**

```text
bar 96
   │  1. look it up in the record
   ▼
record: serves R4
   │  does the score do what the entry says?
   │  no → COMPOSER
   ▼  2.
shape: R4 = return, tail changed
   │  does R4 name a change you can hear?
   │  no → SHAPE
   ▼  3.
brief: B3 = nothing resolves
   │  does B3 follow from the input?
   │  no → INTERPRETER
   ▼  4.
lyrics + style
      do they agree with each other?
      no  → the INPUT contradicted itself
      yes → the chain held; the difference is taste
```

Four lookups, one line each. **No entry, no relation: nobody decided that bar** —
the fault is the composer’s, and that is the fastest verdict of all.

**The only gate: do the citations resolve?** Every B# exists in the brief, every
R# in the shape, every bar in the score. A broken citation is decoration, not a
trace. This is a syntax check, not a taste check; it belongs with the technical
gates.

**What the record is not.** Not a quota — the count was withdrawn because a
target gets manufactured. Not a verdict — it says where a choice came from, not
whether it was good; the walk-back locates the cause, and the ear still judges.
Not proof of independence — it cannot show the shape came first (§5.4).

**The two ends meet here.** The brief was written to make intent auditable; the
record makes the composer’s use of it auditable. Without both, a mismatch at the
ear has two suspects and no evidence.

---

## 6. The roles

The pipeline is linear:

```text
Owner (lyrics + style)
  → Interpreter (brief)
  → Composer: shape → form plan → anchors → fill → subtract
              → read-back + decision record
  → technical gates (valid)
  → owner’s ear (composition, neutral render)
  → YuE2 + LoRA (style + lyrics + score) → song
  → owner’s ear (song)
```

The corpus is chosen after the shape, to serve it (§5.4). Keep this chart
current: it is the one picture of the flow; if the roles or the order change,
this chart changes.

| Role | Responsibility | Context |
|---|---|---|
| **Owner** | intent at the head, judgement at the tail | declares lyrics + style; listens to the composition (neutral render) and the song (LoRA); no approval inside the pipeline |
| **Interpreter** | reads, negotiates, writes the brief as the owner’s representative | separate; prose only; no music tools |
| **Composer** | shape → form plan → anchors → fill → subtract; uses the tools | brief, shape, lyrics for syllabification; the brief carries tempo, maqam, meter |

The shape and the score are both the composer’s work. The fill receives the
shape as a document; the read-back checks that its claims land on bars. That is
answerability, not independence: the separate fill context is parked, so the
read-back cannot prove the shape came first (§5.4).

No critic for now. The blind evaluator in the v0223 plan is a **report**, not a
role in the loop; if it becomes a gate, it is a critic, and the pipeline is no
longer linear.

### 6.1 The interpreter is a reader, not a translator

The interpreter’s value is the correction: *these lines are Antara mourning his
horse; the heroism is armour over the grief.* The style line says “Heroic,
Tragic, Fierce”; the interpreter says what those three are the faces of.

**The interpreter is the owner’s representative.** It speaks for the intent,
not for itself; its authority is delegated, not assumed. The mandate is what
separates representation from invention — the reading must be traceable to the
material the owner gave, and the owner can revoke it at the ear.

Four ways it goes wrong:

- **The Mirror** — restates the input in better prose; a thesaurus.
- **The Novelist** — invents a meaning the text cannot support, confidently.
- **The Diplomat** — refuses to choose; everything is “powerful yet tender.”
- **The Poet** — beautiful writing with no consequence for the composer.

Two lint tests:

- **The substitution test** — swap the subject; if the brief still reads true,
  it is about loss in general, not this loss.
- **“And therefore?”** — if a line produces no consequence, delete it.

Three kinds of conflict, three treatments:

- **False contradiction** — name the third thing they combine into; keep both.
- **Resource conflict** — schedule; can they take turns? Usually yes.
- **Real contradiction** — put the price on the table; the owner chooses.

Some tensions are **load-bearing**; protect them. The ending of Antara is one:
it should not resolve. The interpreter is a sorting clerk for problems, not a
problem-solver.

Two habits: **offer two readings to react to**, don’t ask “what’s the mood?”;
and **force one non-negotiable** — the spine sentence at the top of the brief.

### 6.2 The composer is a writer, not a model

The composer is the configuration: model + instructions + tools + loop. It reads
the brief, writes the shape before a note, writes the anchors first (opening,
peak, return; the return names its change), fills against the shape’s relations
a bayt at a time with the anchors frozen, subtracts, and records what it decided
in the gaps. It may ask **one question** before the shape; the answer is recorded.
That is not a signature: the owner does not approve the shape or the plan. It
does not read the raw lyrics-and-style document as its brief; it reads the brief,
the shape and the lyrics for syllabification. The brief carries the technical
parameters (tempo, maqam, meter); the style prompt does not travel.

The composer does not argue with the brief. It fills what the brief leaves open,
and it flags a line it cannot render — one line, one reason, at the bar where it
happens. That is a translation failure, not a difference of taste. It may not
replace the brief with its own taste: a choice that serves the spine is a
decision; a choice that serves the model’s cleverness is an Auteur.

---

## 7. The guardrails

- **Charter.** Tools count, check syntax, prevent hallucination; they do not
  impose taste. A hard gate needs a closed, exhaustive reference. Liked-work
  statistics are for the reviewer.
- **Technical gates stay.** Bar sums, syllables, grid, syntax, `abc2midi`,
  `DURATION unrepresentable`.
- **Native ABC stays.** It is the runtime notation.
- **Measurements stay, split by reader.** The shift adds relations and read-back;
  it does not delete metrics. The **technical** report — bar sums, syntax errors,
  the card’s evidence — goes to the composer. The **statistical** report — target
  bands, p50s, separation — goes to the owner. Liked-work statistics never reach
  the composer (charter).
- **The ear is final.** The machine checks decidedness; it cannot check beauty.
- **The brief carries its own checkable lines.** The interpreter writes them
  as the owner’s representative; the composer answers them in the read-back;
  the ear judges whether they were worth keeping. They check the plan, not the
  corpus. Checkable lines, not a taste law.
- **The five minimums are diagnostics, not gates.** A full-bar rest in the
  lead, a five-semitone height change, a changed return, seven distinct pitches
  for the second line, a findable peak with at most two parts: these are
  craft defaults derived from a small sample. They can be composer targets and
  owner evidence. They cannot fail a piece. An expert can break every one of
  them and still be right.
- **The blind critique is a report, not a gate.** It may name a bar; it may not
  fail the piece.
- **Freeze when the owner accepts.** Not when the checks are green. The score
  plus the decision record is the deliverable; the ear is the final gate.
- **No new threshold, band or gate** from the v0223 plan enters the skill
  without the charter test: costly error if absent? exhaustive reference? can
  an expert break it and still be right? is it a liked-work statistic?

The goal is not “wow.” It is to make the remaining problem the last 10%: valid
and decided but still not moving is a different problem from a grid.

---

## 8. The risks

Migration-specific risks — vocabulary collisions, paper artifacts, the shape as a
ritual, the absorption problem, the toolchain carriers — are recorded in
`docs/MIGRATION_NOTES.md`; §6 names the tools and assumptions that still pull the
agent back. This table keeps the paradigm-level risks.

| Risk | Signal | Mitigation |
|---|---|---|
| **Bureaucracy** | more artifacts than score | every artifact replaces an old step; one page |
| **Checkbox music** | every check met, nothing felt | trace each line to the brief; the ear |
| **The checklist as the new validity** | five green checks = “done” | diagnostics, not gates; freeze on the owner’s ear |
| **The workflow as the product** | fourteen steps, ten tools, no decision record | the traveling artifacts are brief, shape, score, record |
| **The quota record** | exactly three entries, one cut, reasons that cite nothing | no count; each entry cites a bar and a numbered line; the citations must resolve (§5.7) |
| **The interpreter as a Mirror / Novelist / Diplomat / Poet** | beautiful prose, no consequence | substitution test; “and therefore?”; one page; the ear |
| **The brief as a new spec** | composer satisfies adjectives, fills gaps with defaults | the brief is a reading; its checkable lines are examples; the decision record |
| **Endless deliberation** | document grows; no experiment | end with a question or an experiment |
| **Model ceiling** | shape obeyed, still dull | hold the model; add a stronger arm; selection |
| **Old defaults reassert** | form matches headers; corpus print returns; five minimums become the gate | the shape is the source of the form; charter test |
| **Paradigm as slogan** | words without a changed default | the tests and the experiment |
| **Paradigm as excuse** | “we cannot implement yet” | test with a small experiment, not prose |

---

## 9. The tests

Before code. None passed = feature; several = shift.

| Test | The v0223 plan | Verdict |
|---|---|---|
| **1. Unit** — note/bar → decision/shape? | shape, peak, return and the fixed frame; no decision record — the fill is still bar by bar | partial |
| **2. Default** — what happens when nobody decides? | the old intake loop is still the default; the five minimums are the new default | fail |
| **3. Product** — score → decision record? | score + a one-paragraph note; the record is not yet required | fail |
| **4. Failure** — is a violated brief line a report, not a gate? | the v0223 plan checks the brief, but as a hard gate; the shift wants a read-back report | partial |
| **5. Order** — reading before intake; shape before notes; corpus after form? | brief → shape → corpus → fill on paper; the live role still says intake first | partial |
| **6. Role** — who does what, in which context? | the same context writes the shape and the fill; no independent check | partial |
| **7. Judgment** — where does the human gate sit? | “freeze when green” is the finish line; the human gate exists only at the end | fail |
| **8. Subtraction (migration)** — removes or replaces, or only adds? | replaces the old loop, but adds 14 steps and 10 tools; does not remove the old gate | partial |
| **9. Ear** — a difference at 0:15 / 1:45 / 3:30? | unknown until E1/E2 | open |
| **10. Charter** — T1–T4 | the five minimums as hard gates are not exhaustive; an expert can break them | fail |

**Verdict.** The v0223 plan is a **workflow feature**, not the paradigm shift. It
partially passes order, unit, failure, role and subtraction. It fails product,
default, judgment and charter. The experiment will tell whether
the order alone moves the ear.

**Ink on paper** is the subset: defaults, artifacts, failures, order. Change
none and the brief is absorbed.

---

## 10. The experiments

One variable; a control; a treatment; a listening verdict; a failed experiment is
a result.

| # | Experiment | Hypothesis | Verdict |
|---|---|---|---|
| E1 | Brief | an interpreter-written brief changes form and shape (no approval) | form matches the brief, not the headers; the owner hears a difference |
| E2 | Shape | a hand-written shape changes the section profile | medians, density, rests, return follow the shape; the owner hears the crossing |
| E3 | Read-back | the composer revises against the shape card | the card changes; the ear agrees |
| E4 | Corpus order | removing the target print and p50s changes the form | the form comes from the poem |
| E5 | Model | a stronger model with the same situation improves the ear | the ear prefers it; the shape is obeyed |
| E6 | Selection | N candidates plus a blind filter beat one sample | the ear prefers the selected piece; the decision record is stronger |

Hold the composer model constant except E5. **First: E1, then E2 only if E1
moves the form.** E4 is cheapest; E3 most surprising; E5 most expensive; E6 is
the missing environment shift.

**Run sheet.** Both arms use a **test copy** of the composer role; the shipped
skill, scripts and role stay untouched. The test copy is an experiment artifact,
not a release.

- **E1 control:** raw lyrics + style, current intake-first test role, current
  loop.
- **E1 treatment:** the interpreter’s brief + lyrics for syllabification, same
  model and tools, brief-first test role; no hand-written shape.
- **E2 control:** the E1 treatment (brief only; the composer self-shapes).
- **E2 treatment:** the interpreter’s brief + the two-curve shape; same model
  and tools.
- **Both arms:** one run plus local repair; freeze the artifacts; the owner
  listens A/B without labels at 0:15 / 1:45 / 3:30. The facilitator records the
  profile; the owner judges the ear.

### 10.1 The stop rule

Write it before the run. A run that cannot fail honestly is not an experiment.

- **Stop — the paradigm fails.** If E1 and E2 both produce the same form/profile
  as their controls, and the owner hears no difference at 0:15 / 1:45 / 3:30,
  the brief and shape are ink on paper. Stop; do not build more. Return to the
  situation: roles, selection, order.
- **Change the paradigm.** If the form changes but the ear still rejects, the
  problem is not the brief or the shape. It is the material, the selection or the
  model. Move to E4/E6, or E5.
- **Accept the model ceiling.** If the shape is followed, the read-back is
  answered, the decision record is substantive, the owner still rejects the ear,
  and a stronger model (E5) also fails, then the model is the ceiling for this
  situation. Record it; do not release.
- **Role/tool bottleneck.** If the composer cannot follow the shape without
  rescue, or asks for a critic, fix the role or the tool. Do not conclude the
  paradigm.
- **Budget stop.** One composer run plus one local repair. If the facilitator
  composes, or the run needs a second full generation, stop; that is a process
  failure, not a musical result.
- **Ear stop.** If the owner cannot tell which is which, the difference is not
  audible. A profile difference is not a win.

### 10.2 The meta-experiment

Does the owner judge the brief, and does the facilitator ask **“what did the
piece decide?”** instead of **“did it pass?”**

The decision record is the answer. Ask for it before the green checks. If its
entries resolve — a real bar, a real line, a reason you can hear at that bar —
the situation is producing a writer. If the entries are the checks under another
name, or the count is exactly what was asked for, it is producing a Clerk.

---

## 11. Open questions and decision log

### 11.1 Open questions

| # | Question | Lean |
|---|---|---|
| 1 | Spec or environment? | both; selection is the missing shift; E6 after E1/E2 |
| 2 | Executor or collaborator? | interpreter of the shape; one question; decision record |
| 3 | First experiment? | E1 first; E2 only if E1 moves the form |
| 4 | Stop rule? | §10.1 |
| 5 | What to remove? | target-form print, the v0223 plan’s taste fields and `plan_lint`, old defaults, “freeze when green,” the five minimums as gates, the blind critique as a gate, the silent chord loop |
| 6 | What is the score’s floor for the LoRA? | decided on the four axes; the LoRA renders, not repairs; the exact floor is open |

### 11.2 Decision log

**Reading the log.** *Proposed* — stated and used, but the owner has not yet
accepted it; *accepted* — the owner’s decision; *superseded* — replaced by a
later row, kept only to show the change. Each row cites its section. A reversal
is a new row, not an edit of the old one.

| Date | Decision | Status |
|---|---|---|
| 2026-12-09 | Open the deliberation; do not implement yet | accepted |
| 2026-12-09 | Reframe from brief/shape/corpus to the paradigm shift | accepted |
| 2026-12-09 | **0.2.23 corpus reuse audit**: the corpus is source material; reuse is allowed and encouraged; provenance is a receipt; the source matcher is neutral and reviewer-only; no originality gate | accepted |
| 2026-12-09 | **Condense this document** to the current understanding; history to pointers | accepted |
| 2026-12-09 | **Linear pipeline for now**: owner (lyrics + style) → interpreter (brief) → owner approves → composer (shape) → owner sees the shape’s story → composer (score) → owner’s ear. No critic. | superseded 2026-12-10 |
| 2026-12-09 | **v0223 continuation ingested**: the brief, interpreter role, composer workflow and vocabulary are current; the brief is `docs/brief_antara_horse.md` inside `references/v0223_docs.zip` | accepted |
| 2026-12-09 | **The five minimums are diagnostics, not gates**; “freeze when green” is rejected | accepted |
| 2026-12-09 | **The 0.2.23 template role is reuse-permissive but still old-loop**; the policy reached the role, the order did not | accepted |
| 2026-12-09 | **The v0223 implementation plan is a workflow feature, not the paradigm shift**; it fails product, default, judgment and charter | accepted |
| 2026-12-09 | **“No chorus” corrected** to “no return / no development”; a qaṣīda may be legitimately through-composed | accepted |
| 2026-12-09 | **The owner sees the shape’s story** before notes; 60 seconds, not the notes | superseded 2026-12-10 |
| 2026-12-09 | **E1 first, E2 only if E1 moves the form**; stop rule recorded in §10.1 | accepted |
| 2026-12-09 | **Working agreement**: discussion, not planning; one thing at a time; talk simple, walk carefully; the owner is the judge | accepted |
| 2026-12-09 | **The skill is not sacred**: migration may rename, reorder and retire, provided the working parts (tools, gates, native ABC, notation math) survive | accepted |
| 2026-12-09 | **The v0223 plan is a specimen, not a target**: take the habit, not the table | accepted |
| 2026-12-09 | **Vocabulary settled**: brief = the interpreter’s reading; style prompt = the raw style block; shape = the composer’s page; form plan = the JSON. The brief carries technical parameters (tempo, maqam, meter). | accepted |
| 2026-12-09 | **Migration notes opened**: `docs/MIGRATION_NOTES.md` records the anticipated migration problems; it is the theme for the next sessions | accepted |
| 2026-12-10 | **Reference score comparison is score-to-score**: `suno_ss2.abc` is melody-only, so melody, form, rhythm and instrumentation are compared; harmony is out of scope (§2.3) | accepted |
| 2026-12-10 | **v0223 documents are witnesses, not law**: take the migration habit, not the claim; this document wins on conflict until the owner reopens the question (§0) | accepted |
| 2026-12-10 | **The reference is a benchmark, not a gold standard**: 8.5/10, and the composer does not yet reach it; the target is the level, not the file (§2.3) | accepted |
| 2026-12-10 | **The score conditions the song**: style + lyrics + score → YuE2 + LoRA → song; the score owns *what/when* (melody, form, rhythm, instrumentation, prosody); the LoRA owns *how it sounds*; harmony is not the score’s share (§2.4) | accepted |
| 2026-12-10 | **The LoRA is a filter, not a repair**: a corrupt or undecided score is rendered or ignored, and the LoRA masks the failure; the score must earn the model’s attention. The v0223 documents are a defect catalogue, not a spec (§2.4) | accepted |
| 2026-12-10 | **The score stage defined**: shape → form plan → score; the plan is derived from the shape, not the lyric headers; anchors → fill → subtract; read-back and decision record; the fill must not become the stage (§5.4) | accepted |
| 2026-12-10 | **The handoff format is the reference’s format**: two voices, melody only, no chord symbols, native metre changes, `%` section markers, stop bar; the section layout is **not** copied — the type and the shape decide the sections (§5.5) | accepted |
| 2026-12-10 | **Chords are annotation, not scaffold**: compiling with and without `ch` changes only the chord labels and the spelling of full-bar rests — no pitch, duration, bar or syllable; no gate requires them; **the project does not want chords** (no handoff, no skeleton, no internal scaffold), and the intake’s silent default progression is to be dropped in the implementation pass (§5.6) | accepted |
| 2026-12-10 | **The shape is a mandatory step; the owner does not sign it**: owner at the head and the tail only; no brief approval, no shape approval; the guard is order and answerability — shape before fill, a read-back that lands on bars; independence (a separate fill context) is parked (§5.4, §6) | accepted |
| 2026-12-10 | **The read-back answers five questions**: the five diagnostics are not gates but the read-back’s questions — where the voice stops, where the height changes, what returns changed, where the second line becomes a line, which bar is the peak; each answered with a report number or a bar; a falsifiable self-report, not a measurement (§5.4) | accepted |
| 2026-12-10 | **The shape is finalized**: the composer’s first act, inside the composer and before a note; one human-readable page with spine, section table, relations in prose and what was cut; Markdown is packaging; the relations stay on the page, and the form plan translates order, bars, the voice split, metre changes and copy/tag; a decision, not a plan to satisfy the brief, and not an approval gate (§5.2, §5.4) | accepted |
| 2026-12-10 | **The form plan stays structural**: it is the repo’s `form_plan/1` — order, bars, vocal/instrumental split, metre changes, copy/tag — not the v0223 session’s `plan.json` with density/intensity/register/sounding-voice fields and `plan_lint`; relations stay on the shape page; the header-only code path is to be removed, so the plan becomes the only way to build a skeleton; the score has two notated voices, the reference format, and extra instruments are cues, not lines (§5.4, §5.5) | accepted |
| 2026-12-10 | **The separate contract is retired**: it duplicated the brief’s rules and the shape’s schedule; the brief carries its own examples, the read-back answers them, and the decision record stays. The separate document is deleted. | accepted |
| 2026-12-10 | **The read-back is answerability, not a gate; independence is parked**: the read-back makes claims checkable with a bar or a number; it cannot prove the shape came first; a separate fill context would, but the harness does not force it; the ear is the only gate (§5.4, §6) | accepted |
| 2026-12-10 | **The three moves are anchors → fill → subtract**: “frame” is retired for our use and remains the v0223 step name; “anchors” names the opening, peak and return (§5.4) | accepted |
| 2026-12-10 | **The flow chart is in §6**: one picture of the roles and the order; it must be updated whenever either changes (§6) | accepted |
| 2026-12-10 | **The return must name its change**: at the return anchor the composer names, in plain words, what changes — register, texture, second line, tail or journey — before the fill; the read-back points to the bar, and the owner judges whether it is audible; a return that cannot name a change is a copy (§5.4, §6.2) | accepted |
| 2026-12-11 | **The anchors are frozen during the fill**: the fill may not rewrite the opening, peak or return; if it needs a different one it stops the fill, records the revision, and does not edit silently, because a silent edit would make “anchors first” meaningless (§5.4) | accepted |
| 2026-12-11 | **The shape fixes three coordinates, not a list**: the shape fixes the spans and the three anchor bars; the fill chooses every bar except those three; the read-back reports the bars. Relations are directions, not coordinates — a list of bars to hit is the spreadsheet one level up; a shape that names a fourth bar has started filling (§5.4) | accepted |
| 2026-12-11 | **The fill’s unit is the bayt**: write a bayt at a time, the ṣadr and ʿajuz answering each other; the shaṭr is the breath and the section is the check; the unit follows the text’s own shape — bayt for a qaṣīda, line for a refrain song, phrase for prose-like lyrics (§5.4) | accepted |
| 2026-12-11 | **Subtraction prunes within the spans**: it removes bars, phrases, parts, ornaments and repeats inside the sections the shape fixed; a whole-section cut is a shape revision and must be said aloud, not slid in at the end. The test is reversibility: put the cut back, and something must change, or it was tidying (§5.4) | accepted |
| 2026-12-11 | **Subtraction clears around the anchors**: it does not cut inside the opening, peak or return; it removes what crowds them so they can be heard. An anchor that needs cutting is a revision of a whole-piece decision, said aloud, exactly like the fill (§5.4) | accepted |
| 2026-12-11 | **The bundle’s provenance is recorded**: `references/v0223_docs.zip` is one expert agent’s output on `ai_agent.abc` (v0.2.21/0.2.22, blind to the skill), compared with `suno_ss2.abc` — a Suno track from `kurd_lyrics_style_antara.txt`, transcribed by SheetSage2. The posture is **adapt**: neither ignore it nor implement it; take the habit, rebuild it in our tools (§0, `MIGRATION_NOTES` §1) | accepted |
| 2026-12-11 | **Subtraction is one pass after the fill**: it runs before the read-back, because the cutter needs the whole piece to see what is redundant; the unit is whatever the ear can hear — a bar, a part, a phrase, an ornament — and reversibility is the only size rule (§5.4) | accepted |
| 2026-12-11 | **The decision record is a trace, not a list of bold choices**: four links — lyrics → brief (numbered B#) → shape (numbered R#) → bar; one line per decision (bar, what, serves, alternative), sorted by bar, written at the moment; a wrong bar is traced to its stage in four lookups (§5.7) | accepted |
| 2026-12-11 | **The count is withdrawn**: “3–5 decisions, at least one a cut” was a quota, and a quota manufactures entries; the record asks what was decided and takes what comes; an unrecorded bar is an undecided bar, and the fault is the composer’s (§5, §5.7, §0) | accepted |
| 2026-12-11 | **The composer does not argue with the brief**: it fills what the brief leaves open and flags an unrenderable line as a translation failure — one line, at that bar; a choice that serves the spine is a decision, one that serves the model’s cleverness is an Auteur (§6.2, §4.4) | accepted |
| 2026-12-11 | **Measurements are split by reader**: the technical report (bar sums, syntax errors, the card’s evidence) goes to the composer; the statistical report (target bands, p50s, separation) goes to the owner; liked-work statistics never reach the composer (§7, charter) | accepted |
| 2026-12-11 | **The record’s only gate is citation resolution**: every B# exists, every R# exists, every bar exists; the check is syntax, not taste; the four ear-side checks locate the culprit, but the ear still judges (§5.7, §7) | accepted, unexercised |
| 2026-12-11 | **Session 7 closed**: the record is settled as a trace and left unexercised; a drill on invented data would be theatre, and `out.zip` cannot test the chain because it has no numbered lines and no record; the first real use is E1 (§5.7) | accepted |
| 2026-12-11 | **The migration inventory is recorded** (`MIGRATION_NOTES` §8): keep / adapt / retire / build, sorted by the charter’s four tests; the migration is mostly deletion and rewiring — four wires, one check, one machine (selection); the next session writes the implementation plan from the inventory’s seven questions | accepted |

---

## 12. Pointers

| Document | What it is |
|---|---|
| `references/v0223_docs.zip` | the v0223 documents, tracked with the repo: brief, interpreter role, workflow, vocabulary; written by an agent blind to the skill (§0, `MIGRATION_NOTES` §1); extract into `local_workspace/v0223/` for loose files |
| `references/v0223_docs.zip` → `docs/brief_antara_horse.md` | the Antara brief: the current model of the artifact |
| `references/v0223_docs.zip` → `docs/the_interpreter_role.md` | the interpreter, the four failures and the negotiation |
| `references/v0223_docs.zip` → `docs/implementation_plan_composer_antara.md` | the composer’s fourteen-step workflow, the five minimums and the tool families |
| `references/v0223_docs.zip` → `docs/good_music_vs_mediocre_music.md` | the plain-language diagnosis: clock, spreadsheet, movie |
| `references/v0223_docs.zip` → `docs/music_terms_for_abc_evaluation.md` | the vocabulary: texture, tessitura, cadence, prosody, qaṣīda, mazhab |
| `local_workspace/out.zip` | the composer’s run (local and gitignored): intake, skeleton, fill, score, report |
| `references/v0223_docs.zip` → `docs/scores.zip` | the reference material: `suno_ss2.abc`, `ai_agent.abc`, the clip |
| `docs/MIGRATION_NOTES.md` | the migration record: vocabulary, anti-patterns, toolchain carriers, difficulty, the inventory (§8) and open questions |
| `docs/ai_tools_principles.md` | the charter |
| `sessions/from_the_end/P0_RESULT.md` | the free-run evidence |
| `docs/CORPUS_REUSE_NOTE.md` | the corpus reuse policy |
| `references/corpus.md` | the corpus source and limits |
| `feedback.md` | earlier measured feedback |
| `docs/charter_audit.md` | what P0 removed and why |
| `docs/SESSION_CONTEXT.md` | the debug-session context (0.2.23 / r2.5) |

---

*Deliberately unfinished. The next revision is a re-reading, a migration finding,
or an experiment — not a build.*
