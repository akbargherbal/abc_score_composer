# Deliberation: the paradigm shift

**Subtitle:** From composition-as-generation to composition-as-decision-situation

**Status:** OPEN — deliberating, not implementing.  
**Opened:** 2026-12-09  
**Owner:** the project owner  
**Facilitator:** the agent working in this repository  
**Source:** the isolated chat at `local_workspace/v0222/chat/`  
**Rule:** no code, no schema, no release until the paradigm is named, the
symptoms are traced to causes, and the smallest experiment is agreed.

> A living document: the current understanding, not the history. **Content rot is
> the enemy.** When a new understanding supersedes an old one, replace or delete
> the old text; do not append a second version. If two statements conflict, the
> older one goes.

**In one paragraph.** The old paradigm asks the model to generate a good score
and validates the output. The new paradigm designs the situation in which a
**decided** piece can emerge, makes the score answer to a brief and a contract,
and relocates the human to the two ends: intent at the front, the ear at the
back. The levels are **valid → decided → beautiful**. The brief, the shape and
the corpus are symptoms without the shift, and instruments inside it.

---

## 0. How to use this document

- One theme per session; test it against the code, the artifacts and the ear.
- **Feature or shift?** A feature adds a document, a check or a number. A shift
  changes the unit, the default, the product, the failure, the order, the role
  or the judgment.
- No code, no schema, no release until the smallest experiment is agreed.
- **No append-only edits.** The body says what is true now; the decision log says
  what changed. Adding a new claim without reconciling the old one is how this
  document rots.

---

## Start here next session

**Where we left (2026-12-09).** The paradigm is named. The pipeline is linear:
owner (lyrics + style) → interpreter (brief) → owner approves → composer
(shape → score) → owner's ear. No critic.

The brief is a 5-minute read; the contract is 5–7 promises inside it. The first
act is reading, not intake. The order is brief → shape → corpus → fill.

**Next move, not code.** Write the Antara brief in that shape, then choose the
first experiment (E1 + E2 on Antara) and its stop rule. The open decisions are
in §11.1.

**Read first:** this block, §5 (artifacts), §10 (experiments), §11 (open
questions); then `docs/SESSION_CONTEXT.md` and `docs/CORPUS_REUSE_NOTE.md`.

**Known contradiction:** the local `.opencode/agents/composer.md` still says
*"Do not copy its notes, intervals or rhythm. Your setting of the words must be
your own."* Reconcile it before any run that uses that role.

---

## 1. The thesis

The chat's largest sentence:

> **"You cannot ask an LLM for good music. You can only build a situation in
> which good music is the only thing that survives."**

That is not a prompting tip. It is a claim about where quality comes from. The
brief, the shape, the contract, the corpus and the selection are consequences of
taking it seriously.

The shift is from *asking the model* to *designing the situation*: the
decisions, the roles, the artifacts, the tools, the corpus order, the human gate,
the experiment culture. The decision is the core. A piece is not good because it
is valid; it is good because it is **decided**, and then because it is
beautiful.

The brief, the shape and the corpus are not the thesis. They are the first
visible parts of the situation — symptoms without the shift, instruments inside
it.

---

## 2. The diagnosis: the order is wrong

The project is not short of tools. It is short of the right first act.

The loop is `intake → fill → compile → inspect → package`: an
**implementation-first** strategy. Intake is already notation — headers become
sections, tempo becomes a placeholder, words become syllables. The agent's first
move is to treat the song as a file. The tools do not merely support that
strategy; they **are** the strategy. More tools reinforce the order.

The missing first act is a **reading**: say in plain English what the song is
about, with no BPM, no bars, no ABC. The missing second act is a **shape**: what
happens, in what order, where it peaks and stops. The chat's documents are
*why → when → what*. The pipeline jumps from lyrics and style straight to
*what*.

That is why the brief is **ink on paper**. A pipeline with no place for intent
absorbs any document. The brief is not ignored because it is badly written; it
is ignored because the defaults, the artifacts and the order are stronger.

| Symptom | Where |
|---|---|
| Valid but grid-like | `ai_agent.abc`; P0's 200-second unbroken vocal, 11 rhythms, 0.00 sung rests |
| Brief read and ignored | the one-shot loop has no place for intent |
| Corpus pulls to the pop centre | target-form print, p50s, seeds |
| Measurements not acted on | the card hides them; no read-back |
| Human gate at the end | the MP3 listen; no approval at the intent |
| Releases do not move the ear | 22 correctness releases; P0's verdict |
| Model is the ceiling | P0: "the model's choices are the ceiling" |
| Product is the score package | the brief, shape and contract are not delivered |

**Evidence.** P0: 144 bars, a 200-second unbroken vocal, 0.00 sung rests, 11
rhythms. The tool measured it; the loop did not act. The 22 releases built the
instrument; none changed the situation. Details:
`sessions/from_the_end/P0_RESULT.md`.

**The 0.2.23 test.** The corpus audit changed the shipped documents and the
debug template, but not the local composer role. The composer the facilitator
spawns here still says *"Do not copy its notes, intervals or rhythm. Your setting
of the words must be your own."* The acceptance test greps `SKILL.md` and
`references/`, not the live prompt. The policy reached the document, not the
role.

The instrument is good enough; **the order is the bottleneck**.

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

Evidence: `sessions/from_the_end/P0_RESULT.md`, `feedback.md`,
`docs/charter_audit.md`.

---

## 4. The new paradigm

> **From "ask the model to generate a good score" to "design the situation in
> which a decided piece can emerge, and make the score answer to it."**

### 4.1 The three levels

| Level | Meaning | Judge | Check |
|---|---|---|---|
| **Valid** | notation correct | tool | hard gates |
| **Decided** | explicit choices on form, register, density, silence, texture, return | tool + owner | consistency with the owner's plan; a contract, not a taste law |
| **Beautiful** | the phrase that makes the hair stand up | owner's ear | not checkable, not guaranteed |

The skill stops at **valid**. The new paradigm adds **decided**. The brief,
shape and corpus are its first artifacts; the contract and read-back are its
checks; the human gate is its judgment.

**Decided is not good.** A decided piece can still fail the ear. The contract
checks that the score kept its promise; the ear checks whether the promise was
worth making.

### 4.2 The five shifts

1. **Output → decision.** The unit is the decision; the product is the decision
   record plus the score.
2. **Notes → relations.** Quality lives in contrast, return, silence, density,
   register and texture.
3. **Model → situation.** The situation supplies the conditions; the model
   executes; the tool scaffolds and mirrors; the corpus is a source; the roles
   disagree.
4. **End → front.** The owner approves intent at the front and remains the ear
   at the back.
5. **Releases → experiments.** Progress is a hypothesis, a control and a
   listening verdict.

### 4.3 Two open tensions

**Executor or collaborator?** Execution is where the unsaid decisions live. If
character lives in the unprompted choice, the model is not only an executor; it
is a collaborator. The better role is **interpreter of the shape**: serves the
spine, allowed to argue.

**Spec or environment?** The chat says *"many samples plus a filter gives you
the best the model can do."* The document has not made **selection** a shift.
Brief, shape and contract are spec tools; selection is an environment tool. The
document has the first, not the second.

---

## 5. The artifacts: brief, shape, contract

One page, two layers: a **5-minute read**, a **60-second retell**.

- **Brief** — the reading: why it exists, who it is for, what it should do.
  Spine and exclusions. No BPM, no bars, no ABC.
- **Shape** — the timeline: what happens, in what order, where it peaks and
  stops.
- **Contract** — the checkable part: **5–7 promises**, each traceable to a
  brief line.

The Antara brief is the model. It already holds all three in embryo, including
three rules:

| The brief says | The contract becomes |
|---|---|
| "The energy drains. It does not build." | The final section is quieter and sparser than the first. |
| "The peak is the barest one." | At the key line, every other instrument stops for a full bar. |
| "Same words, same notes, different meaning." | The last section repeats the opening melody; only the accompaniment changes. |

The contract is not the hard gates. The gates are technical; the contract is
intentional. The tool reports it; the owner judges the promise.

**Current lean:** the contract is a **report the composer must answer before
packaging**, not a hard gate. That keeps the charter. Whether it should gate is
open.

Two rules keep it from becoming ceremony:

- **"And therefore?"** Every line must force a decision; otherwise delete it.
- **Size.** Past one page, it becomes a second implementation and is ignored.

**Order:** brief → shape → corpus → fill. The shape decides the form; the corpus
supplies material. Material use is allowed; standard use is the drag. See
`CORPUS_REUSE_NOTE.md`.

**Input, not memo.** The composer sees the brief, not the raw tags. Brief and
contract travel in the package; the contract is answered before packaging.

---

## 6. The roles

The pipeline is linear:

**Owner (lyrics + style) → Interpreter (brief) → Owner approves → Composer
(shape → score) → Owner's ear.**

| Role | Responsibility | Context |
|---|---|---|
| **Owner** | intent, approval, the ear | reads the brief; listens |
| **Interpreter** | reads, negotiates, writes the brief | separate; prose only; no music tools |
| **Composer** | shape, then score; uses the tools | brief, shape, lyrics for syllabification; not raw tags |

No critic for now. Add one only if the read-back fails. The composer uses the
existing tools; they are not a separate stage.

---

## 7. The guardrails

- **Charter.** Tools count, check syntax, prevent hallucination; they do not
  impose taste. A hard gate needs a closed, exhaustive reference. Liked-work
  statistics are for the reviewer.
- **Technical gates stay.** Bar sums, syllables, grid, syntax, `abc2midi`,
  `DURATION unrepresentable`.
- **Native ABC stays.** It is the runtime contract.
- **Measurements stay.** The shift adds relations and read-back; it does not
  delete metrics.
- **The ear is final.** The machine checks decidedness; it cannot check beauty.
- **The contract is owner-declared.** It checks the plan, not the corpus. A
  promise, not a taste law.

The goal is not "wow." It is to make the remaining problem the last 10%: valid
and decided but still not moving is a different problem from a grid.

---

## 8. The risks

| Risk | Signal | Mitigation |
|---|---|---|
| **Bureaucracy** | more artifacts than score | every artifact replaces an old step; one page |
| **Checkbox music** | every promise met, nothing felt | trace to a brief line; cap at 7; the ear |
| **Endless deliberation** | document grows; no experiment | end with a question or an experiment |
| **Model ceiling** | shape obeyed, still dull | hold the model; add a stronger arm |
| **Old defaults reassert** | form matches headers; corpus print returns | the shape is the source of the form |
| **Paradigm as slogan** | words without a changed default | the tests and the experiment |
| **Paradigm as excuse** | "we cannot implement yet" | test with a small experiment, not prose |

---

## 9. The tests

Before code. None passed = feature; several = shift.

1. **Unit** — note/bar → decision/shape?
2. **Default** — what happens when nobody decides?
3. **Product** — score → decision record?
4. **Failure** — can a violated promise fail?
5. **Order** — reading before intake; shape before notes; corpus after form?
6. **Role** — who does what, in which context?
7. **Judgment** — where does the human gate sit?
8. **Subtraction** — removes or replaces, or only adds?
9. **Ear** — a difference at 0:15 / 1:45 / 3:30?
10. **Charter** — T1–T4: costly error; exhaustive reference; expert exception;
    liked-work statistic?

**Ink on paper** is the subset: defaults, artifacts, failures, order. Change
none and the brief is absorbed.

---

## 10. The experiments

One variable; a control; a treatment; a listening verdict; a failed experiment is
a result.

| # | Experiment | Hypothesis | Verdict |
|---|---|---|---|
| E1 | Brief gate | an approved brief changes form and shape | form matches brief, not headers |
| E2 | Shape | a hand-written shape changes the section profile | medians, density, rests follow the shape |
| E3 | Read-back | the composer revises against the shape card | the card changes; the ear agrees |
| E4 | Corpus order | removing the target print and p50s changes the form | the form comes from the poem |
| E5 | Model | a stronger model with the same situation improves the ear | the ear prefers it; the shape is obeyed |

Hold the composer model constant except E5. First: **E1 + E2 on Antara**. E4 is
cheapest; E3 most surprising; E5 most expensive.

**Stop rule** before the run: what result makes us stop, change the paradigm, or
accept the model ceiling? Without it, the experiment cannot fail honestly.

**Meta-experiment:** does the owner judge the brief, and does the facilitator
ask "what did the piece decide?" instead of "did it pass?"

---

## 11. Open questions and decision log

### 11.1 Open questions

| # | Question | Lean |
|---|---|---|
| 1 | Spec or environment? | both; selection is the missing shift |
| 2 | Executor or collaborator? | interpreter of the shape |
| 3 | Contract: report or gate? | report the composer answers; gate open |
| 4 | First experiment? | E1+E2 on Antara; E4 cheapest |
| 5 | Stop rule? | define before the run |
| 6 | What to remove? | target-form print, form-plan detail, old defaults |

### 11.2 Decision log

| Date | Decision | Status |
|---|---|---|
| 2026-12-09 | Open the deliberation; do not implement yet | accepted |
| 2026-12-09 | Reframe from brief/shape/corpus to the paradigm shift | accepted |
| 2026-12-09 | **0.2.23 corpus reuse audit**: the corpus is source material; reuse is allowed and encouraged; provenance is a receipt; the source matcher is neutral and reviewer-only; no originality gate | accepted |
| 2026-12-09 | **Condense this document** to the current understanding; history to pointers | accepted |
| 2026-12-09 | **Linear pipeline for now**: owner (lyrics + style) → interpreter (brief) → owner approves → composer (shape → score) → owner's ear. No critic. | accepted |

---

## 12. Pointers

| Document | What it is |
|---|---|
| `local_workspace/v0222/chat/` | the isolated chat: session JSON, four docs, two scores, waveform |
| `docs/ai_tools_principles.md` | the charter |
| `sessions/from_the_end/P0_RESULT.md` | the free-run evidence |
| `docs/CORPUS_REUSE_NOTE.md` | the corpus reuse policy |
| `references/corpus.md` | the corpus source and limits |
| `feedback.md` | earlier measured feedback |
| `docs/charter_audit.md` | what P0 removed and why |
| `docs/SESSION_CONTEXT.md` | the debug-session context (0.2.23 / r2.5) |

---

*Deliberately unfinished. The next revision is a re-reading or an experiment, not
a build.*
