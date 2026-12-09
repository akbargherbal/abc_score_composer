# Deliberation: the paradigm shift

**Subtitle:** From composition-as-generation to composition-as-decision-situation

**Status:** OPEN — deliberating, not implementing.  
**Opened:** 2026-12-09  
**Owner:** the project owner  
**Facilitator:** the agent working in this repository  
**Source:** the isolated chat at `local_workspace/v0222/chat/`  
**Rule:** no code, no schema, no release until the paradigm is named, the
symptoms are traced to causes, and the smallest experiment is agreed.

> This is a living document. It will be revised each time we re-read the chat.
> It records the shift, the symptoms, the risks, and the experiments — not a
> plan.

**In one paragraph.** The old paradigm asks the model to generate a good score
and validates the output. The new paradigm designs the situation in which a
**decided** piece can emerge, makes the score answer to a decision record, and
relocates the human to the two ends: intent at the front, the ear at the back.
The three levels are **valid → decided → beautiful**. The brief, the shape and
the corpus are symptoms when they appear without the shift, and instruments when
they appear inside it.

---

## Document index

**Future session start:** read this document, then
`docs/CORPUS_REUSE_NOTE.md`; check `PROGRESS.md` for the 0.2.23 scope. Do not
start from the code alone.

### Created or edited this session

| Document | Status | What it is | Read it when |
|---|---|---|---|
| `docs/DELIBERATION_paradigm_shift.md` | current | this deliberation: the old and new paradigm, symptoms, risks, experiments, re-reading rounds | first |
| `docs/CORPUS_REUSE_NOTE.md` | current | the corpus reuse policy for v0.2.23: no discouragement, provenance only, visibility, the audit checklist and the known blockers | before touching the corpus, intake, novelty, the composer prompt or the template |
| `PROGRESS.md` | edited | the planned 0.2.23 scope: corpus reuse audit | when starting the release |
| `references/corpus.md` | edited | the corpus reference: 4–5/5-star Arabic pop, source, limits | when reading the corpus's role |
| `assets/PROVENANCE.md` | edited | the corpus provenance: selection, limits, hashes | when checking assets |

### Source and evidence you will need

| Document | What it is |
|---|---|
| `local_workspace/v0222/chat/` | the isolated chat: the session JSON, four docs, two scores, the waveform |
| `docs/ai_tools_principles.md` | the charter: tools count, no taste gates, statistics for the reviewer |
| `sessions/from_the_end/P0_RESULT.md` | the free-run evidence: 200 s vocal, 0.00 sung rests, 144/144 instrument |
| `feedback.md` | earlier measured feedback: "the skeleton decides the dramaturgy before the model writes a note" |
| `docs/charter_audit.md` | the P0 audit: what was removed and why |

---

## 0. How to use this document

The subject of this document is **the paradigm** that produced the brief, shape
and corpus problems. Those artifacts are evidence, not the thesis. The subject
is the shift from composition-as-generation to composition-as-decision-situation.

How the loop works:

- the facilitator (the agent) re-reads the chat at each round;
- each round picks **one theme**, not the whole chat;
- each round tests the theme against the code, the artifacts and the ear;
- each round updates this document;
- no round ends with code.

The test for every proposal: **is this a feature, or is it part of the shift?**
A proposal that only adds a document, a check, or a number is a feature. A
proposal that changes the unit of work, the default, the product, the failure,
the order, the role or the judgment is part of the shift.

---

## 1. The input: the isolated chat

### 1.1 The files

| File | What it is |
|---|---|
| `local_workspace/v0222/chat/session-060df3a6-3679-4a6b-bdb1-9328708f9b74.json` | the full 59-message session |
| `local_workspace/v0222/chat/docs/llm_abc_from_lyrics_research.md` | the technical research input |
| `local_workspace/v0222/chat/docs/good_music_vs_mediocre_music.md` | the plain-language "what is missing" document |
| `local_workspace/v0222/chat/docs/the_interpreter_role.md` | the role between client and composer |
| `local_workspace/v0222/chat/docs/brief_antara_horse.md` | a worked one-page brief |
| `local_workspace/v0222/chat/scores/ai_agent.abc` | the agent-written score the owner found mediocre |
| `local_workspace/v0222/chat/scores/suno_ss2.abc` | the SheetSage2 transcription the owner found alive |
| `local_workspace/v0222/chat/scores/kurd_lyrics_style_antara.txt` | the shared lyrics + style input |
| `local_workspace/v0222/chat/SS/audacity_ss.png` | the waveform comparison |

### 1.2 What it is, and what it is not

It is:

- an **isolated critique**, based on two scores and a listening impression; it
  did not see `SKILL.md`, the scripts, the charter or the P0 result;
- a **set of hypotheses** about why a valid score can be musically dead;
- a **plain-language vocabulary** the owner can use: clock, spreadsheet, movie,
  promise and payoff, return and climb, ink on paper;
- a **symptom language** — it names what is wrong more clearly than it names
  what to do.

It is not:

- a specification;
- evidence that the proposed layers will improve the music;
- infallible. One example: the Antara brief proposes that "the opening line
  comes back," but the poem already offers a different return — the **last
  bayt of Verse 3**, repeated in the Outro. The brief may be inventing one on
  purpose, which is allowed; the point is that the interpreter should see the
  text's own structure before inventing. The human gate exists for this.

### 1.3 Reading map

Use this map for targeted re-reads; do not re-read all 59 messages every round.

| Theme | Chat messages |
|---|---|
| The original problem; the two scores; the waveform | 0, 1–11 |
| The grid; prediction; repetition; silence; layering | 11, 14 |
| Chorus as a job; return; tarab vs hook | 17 |
| The seven pitfalls; the listening test; generating vs choosing | 20 |
| "No compiler for interesting"; properties vs adjectives; selection | 27 |
| Brief vs spec; three documents; reference tracks; the horse | 30 |
| The Antara brief | 34 |
| The interpreter role; four failure modes; the human gate; no music tools | 37 |
| Negotiation; false/resource/real contradiction; scheduling; the price | 44 |
| What makes a good writer; Clerk/Auteur/Polisher; the interview | 54 |
| The workflow: shape first, peak first, frame, fill outward, critic, prune | 57 |

### 1.4 The seed sentence

The chat contains one sentence that is larger than the rest:

> **"You cannot ask an LLM for good music. You can only build a situation in
> which good music is the only thing that survives."**

That is not a tip about prompting. It is a statement about where quality comes
from. The rest of the chat — the brief, the shape, the corpus, the critic, the
selection — are consequences of taking that sentence seriously.

The paradigm shift in this document is the move from *asking the model* to
*designing the situation*. The brief, the shape and the corpus are the first
visible parts of that situation. They are symptoms when they appear without the
shift, and instruments when they appear inside it.

---

## 2. Symptoms vs causes

The brief, the shape and the corpus are symptoms, not the subject. The symptoms
are:

| Symptom | Where we see it |
|---|---|
| The score is valid but sounds like a grid | `ai_agent.abc`; the P0 run's 200-second unbroken vocal, 11 rhythms, 0.00 sung rests |
| The brief, if it exists, is read and ignored | the one-shot loop has no place for intent |
| The corpus pulls the form toward the pop centre | `intake_lyrics.py:1527–1529`; the `reference` block; `--seeds` |
| The measurements are ignored | the default card hides them; the loop has no read-back |
| The form defaults to the pop vocabulary | section kinds and `chorus_lift`; the corpus's top forms |
| The releases do not move the ear | 22 releases of correctness, format, craft and charter work; P0's verdict |
| The human judges at the end, where they cannot diagnose | the MP3 listen; no approval gate at the intent |
| The model is the ceiling | P0: "the model's choices are the ceiling" |
| The work is one agent's job | the interpreter, composer and critic collapse into one context |
| The product is the score package | the brief, the shape and the decision record are not delivered |

The question is not "how do we fix each symptom?" The question is:

> **What paradigm produced all of these symptoms at once?**

The answer, in this document, is **composition-as-generation**. The next section
names it. The section after that names the alternative.

---

## 3. The old paradigm: composition-as-generation

### 3.1 The model

The old paradigm can be stated in one paragraph:

> The model is a composer. Give it the lyrics and the style, and it writes the
> score. The tool is a validator: it checks the notation, counts the syllables,
> measures the output and reports. The corpus is the reference. The process is
> one-shot and left-to-right. The human listens at the end and says yes or no.
> Validity is the gate; taste is the human's. More features and more
> constraints make it better. The release is the unit of progress.

This was not stupid. It is the paradigm that took the project from *invalid* to
*valid*. It built the instrument: the parser, the compiler, the inspector, the
native ABC format, the charter, the P0 experiment, the debug template.

**The 22 releases were not a mistake. They built the instrument.** The mistake
would be to keep building the instrument when the bottleneck has moved.

### 3.2 The assumptions

| Assumption | Why it was reasonable | What it costs now |
|---|---|---|
| The model is a composer | It has read more about music than any human | It produces the average of its reading, not a decision |
| Quality is in the notes | Notes are what the file contains | The grid, the missing return, the drone, the silence — all are relations, not notes |
| The score is the product | The runtime consumes ABC | The intent, the shape and the decision record are lost; revision is a patch on a patch |
| The corpus is the reference | It is the largest Arabic ABC set we have: a 4–5/5-star selection of Arabic pop | It is the common practice of one broad genre; using it as a target pulls a qasida toward pop |
| The tool is a validator | The tool can count and parse; it cannot judge | The tool has no third role: scaffold, mirror, read-back |
| The process is one-shot, left-to-right | It is how a model writes | The peak is never chosen; the first bar sets the pattern; no revision |
| The human judges at the end | The ear is the final judge | The human cannot diagnose an MP3; the gate is too late and too coarse |
| Validity is the gate | Invalid scores are useless | A valid but undecided score passes as "OK" |
| More features/constraints = better | Each release fixed a real defect | The ear does not move; the situation is unchanged |
| The model's knowledge is the bottleneck | It knows the theory but not our grammar | It has the knowledge; it lacks a reason to reach for it |
| The release is progress | A release is visible and testable | The release treadmill replaces the experiment |
| The work is one agent's job | One context is simpler | The interpreter, composer and critic cannot disagree with each other |
| The plan is a grid of bars | The skeleton is already there | A grid is not a shape; it has counts, not intent |

### 3.3 How the assumptions produced the symptoms

| Assumption | Symptom |
|---|---|
| The model is a composer | It writes the safest next bar forty times; the sum is a loop |
| Quality is in the notes | It never asks what stops, what returns, what changes height |
| The score is the product | The brief is optional; the decision record does not exist |
| The corpus is the reference | The target-form print and the p50s; the pop form; the centre of one genre |
| The tool is a validator | The measurements are hidden or advisory; there is no read-back |
| One-shot, left-to-right | No peak, no frame, no revision; the first bar sets the pattern |
| The human judges at the end | The owner listens to an MP3 they cannot diagnose |
| Validity is the gate | "Valid but mediocre" is the normal result |
| More features = better | 22 releases; the ear is unmoved |
| The model's knowledge is the bottleneck | More docs; the model reads them and still does not look |
| The release is progress | Another plumbing release instead of an experiment |
| One agent | The brief is re-interpreted by the composer; the critic is the same voice |
| The plan is a grid | The skeleton decides the dramaturgy before the model writes a note |

### 3.4 The evidence

The old paradigm is not a strawman. It has a real track record, and the track
record is the evidence for the shift:

- **P0** (`sessions/from_the_end/P0_RESULT.md`): 144 bars, 240 s, 72 BPM,
  16.7% non-vocal; `rest_ratio_sung = 0.00`; `ins_under_vocal = 1.00`;
  `ins_active = 144/144`; 11 distinct bar rhythms; a 200-second unbroken vocal;
  step ratio 0.878. The tool measured it; the loop did not act on it.
- **The 22 releases**: correctness, format, craft and charter work. Necessary,
  but none of them changed the *situation*; they changed the instrument.
- **The intake defaults**: the lyric headers become sections; four or five bars
  per hemistich; a silent `i–iv–VI–V` chord loop; a tempo placeholder.
- **The corpus in the decision path**: the target form printed at
  `intake_lyrics.py:1527–1529`; the `reference` block at `1376–1400` and
  `1418–1419`; the optional seeds at `1530–1537`.
- **The one-shot contract**: `SKILL.md` ends in `out.zip`; `package_out.py` is
  the only terminal; there is no approval gate.
- **The hidden measurements**: the default card shows the hard gates, duration
  and range; the section medians, rests, density and instrument mode are in
  `--verbose` or the JSON, where the loop does not look.

The conclusion is not "the tool is bad." The conclusion is: **the instrument is
good enough; the situation is the bottleneck.**

### 3.5 What the corpus is

The corpus is:

- **Arabic pop**;
- a **4–5/5-star selection** of Suno-generated songs;
- 670 songs, 599 after near-duplicate removal, 596 with a usable vocal,
  transcribed by SheetSage2;
- 12-TET quantized, with no lyrics and no `w:` lines.

It is high-quality within Arabic pop. It is not mediocre. But it is still:

1. **one broad genre** — Arabic pop, not the qasida / tarab / metal hybrid this
   project often aims at;
2. **a distribution** — the p50 is the centre of that genre's common practice,
   not a normative standard;
3. **descriptive** — it says what Arabic pop does, not what this poem should do;
4. **limited** — 12-TET, no lyrics, one transcriber; it cannot model tarab
   ornament or Arabic prosody.

The critique is not "the corpus is bad." It is: **a high-quality selection of
one broad genre, used as a normative target before the decision, pulls a
different genre toward its centre.** The quality of the corpus makes the pull
stronger, not weaker.

The corpus is a **source**, not a contaminant. Copying, remixing and adapting
its material are legitimate uses; the tool's job is to record provenance, not to
discourage reuse. The distinction that matters:

- **Material use** — quoting a phrase, reusing a riff, adapting a section,
  remixing a whole song: encouraged. The corpus was compiled for this.
- **Standard use** — treating the corpus's form or averages as the target the
  piece must match: that is the drag, because it pulls a different genre toward
  the centre of Arabic pop.

A provenance line ("reused from song X, bars 5–8, adapted") is a receipt. A
similarity warning ("too close to song X", "not original") is discouragement,
and it does not belong in the agent's loop. The agent should never abstain from
good material because a checker made it feel like cheating.

See `docs/CORPUS_REUSE_NOTE.md` for the reuse policy and the audit checklist.

---

## 4. The new paradigm: composition-as-decision-situation

### 4.1 The one sentence

> **From "ask the model to generate a good score" to "design the situation in
> which a decided piece can emerge, and make the score answer to it."**

The word *situation* is doing the work. It includes the decisions, the roles,
the artifacts, the tools, the corpus order, the human gate, the selection and the
experiment culture. The *decision* is the core of the situation: a piece is not
good because it is valid; it is good because it is **decided**, and then because
it is beautiful.

This is the shift as we currently read it. The name, the boundaries and the
sequence are open questions (§12); the point is to have a candidate that is
specific enough to test, not a slogan.

### 4.2 The three-level quality model

| Level | What it means | Who can judge it | How it is checked |
|---|---|---|---|
| **Valid** | The notation is correct | The tool | Hard gates: bar sums, syllables, grid, syntax, `abc2midi` |
| **Decided** | The piece is the result of explicit choices on the dimensions that matter: form, register, density, silence, texture, return | The tool and the owner | Completeness and consistency against the owner's plan; a contract, not a taste law |
| **Beautiful** | The last 10%: the phrase that makes the hair stand up | The owner's ear | Not checkable; not guaranteed; the human's |

The current skill stops at **valid**. It does not require or check **decided**;
a decided score is an accident, not a property of the loop. And it cannot
produce **beautiful** scores by itself.

The new paradigm adds the middle level. The brief, the shape and the corpus are
the first artifacts of the **decided** level. The contract and the read-back are
its checks. The corpus is its source. The human gate is its judgment.

**Decided is not a synonym for good.** A piece can be decided and still fail the
ear; the contract checks consistency with the plan, not the worth of the plan.
The owner's approval of the brief is what makes the decision worth executing. The
machine checks that the score kept its promise; the ear checks whether the
promise was worth making.

This is the grand scheme the owner is asking for: **valid → decided →
beautiful**, with the human relocated to the two ends (intent and ear) and the
machine owning the middle (structure and evidence).

### 4.3 The five big shifts

#### Shift 1 — From output to decision

- **Old:** the unit of work is the note or the bar; the product is the score;
  success is validity plus a listen.
- **New:** the unit of work is the **decision**; the product is the **decision
  record**; success is **valid + decided**, and then the ear.
- **Concrete implication:** the composer writes the shape before the notes; the
  peak and the frame are chosen; the score is the residue of the decisions.

This does not make the model a clerk. Execution is where the hundreds of unsaid
decisions live; the shape says what the notes must serve, not which notes to
write. The model still makes the unprompted choice that the brief could not
specify — that is where character lives.

#### Shift 2 — From notes to relations

- **Old:** quality is a property of the notes; the metrics are global averages.
- **New:** quality is a property of the **relations** between parts: contrast,
  return, silence, density, register, texture. The score is a system of
  differences.
- **Concrete implication:** measure the deltas between sections, not only the
  song's averages; make the return map visible; the shape card is a reading of
  the relations.

#### Shift 3 — From the model to the situation

- **Old:** the model supplies the taste; the tool validates; the corpus is the
  reference; one agent does the work.
- **New:** the situation supplies the conditions; the model executes; the tool
  scaffolds and mirrors; the corpus is a source; a cast of roles disagrees
  with itself.
- **Concrete implication:** the interpreter is a separate context with no music
  tools; the composer sees the brief and the shape, not the raw tags; the
  critic reads in a fresh context; the corpus comes after the decision.

#### Shift 4 — From the end to the front

- **Old:** the human listens at the end; the gate is the MP3.
- **New:** the human approves the **intent** at the front (the brief, the
  shape) and remains the **ear** at the end. The machine checks the middle.
- **Concrete implication:** the brief is the one artifact the non-musician owner
  is best qualified to judge; the approval gate moves upstream; the score is
  checked against the approved intent.

#### Shift 5 — From releases to experiments

- **Old:** progress is a version, a feature, a fixed gate.
- **New:** progress is a **hypothesis**, a controlled run, a listening verdict,
  a decision. A failed experiment is a result.
- **Concrete implication:** stop the release treadmill; run one variable at a
  time; hold the model constant; let the ear decide. The 22 releases built the
  instrument; the next progress is an experiment, not another feature.

### 4.4 The cast of roles

| Role | Responsibility | Context and tools | Gate |
|---|---|---|---|
| **Owner** | Intent, approval, the ear | Reads the brief and the shape; listens | Approves the brief; judges the ear |
| **Interpreter** | Reads the text, negotiates, writes the brief | No music tools; a different context; prose only | The owner's approval |
| **Composer** | Writes the shape, then the score | The brief, the shape, the lyrics for syllabification; not the raw style tags | The hard gates and the contract |
| **Critic** | Reads the score as a listener; asks the five questions | A fresh context; the brief, the shape, the card | Reports; does not patch |
| **Tools** | Count, validate, scaffold, mirror, check the contract | Stdlib; the parser, compiler, inspector | Hard gates + owner-declared contract |
| **Corpus** | Source and provenance | Visible after the decision; for the composer to reuse and the reviewer to inspect | Never a default, never a target; a receipt, not a warning |

The cast is not bureaucracy. It is the minimum number of *different contexts*
needed for the work to disagree with itself. One agent cannot be the
interpreter, the composer and the critic at the same time; it will agree with
itself.

### 4.5 The artifacts: the decision record

| Artifact | Question it answers | Who owns it | What it enables |
|---|---|---|---|
| **Brief** | Why does this exist? Who is it for? What should it do? | Interpreter; owner approves | The intent; the spine; the exclusions |
| **Shape** | What happens, in what order, where does it peak and stop? | Composer | The order of decisions; the bar budget; the register/density/silence plan |
| **Contract** | What did the piece promise, and did it keep it? | Composer; owner approves | A check against the plan, not against taste |
| **Score** | Which notes, in which bars? | Composer | The runtime artifact |
| **Evidence** | What did the tools measure? | Tools | The mirror; the read-back |
| **Review** | What does a listener hear at 0:15 / 1:45 / 3:30? | Critic; owner | The revision; the freeze |

The ABC is one artifact among several. The **package is the product**. That is a
product shift, not a documentation shift.

### 4.6 The new vocabulary

The vocabulary carries the paradigm. The old words carry the old assumptions.

| Old word | New word | Why |
|---|---|---|
| Composer | Executor of a shape | The model has knowledge, not a situation |
| Validator | Scaffold / mirror / gate | The tool has a third role beyond pass/fail |
| Reference | Source / provenance | The corpus is material to reuse, not a standard to match |
| Chorus | Return / climb | The Arabic form may not have a chorus |
| Average (model output) | Relation / contrast | Quality lives in the differences |
| Output | Decision record | The score is evidence, not the whole product |
| Release | Experiment | Progress is a hypothesis, not a version |
| OK | Valid + decided | Validity is not the end of the job |

### 4.7 The shift in one page

> **Old:** the model generates a score; the tool validates; the corpus is the
> reference; the human listens at the end; the release is progress.
>
> **New:** the situation decides; the model executes; the score answers to a
> decision record; the human approves intent and keeps the ear; the experiment
> is progress.
>
> **The three levels:** valid → decided → beautiful.
>
> **The five shifts:** output → decision; notes → relations; model → situation;
> end → front; releases → experiments.
>
> **The symptoms** — the ignored brief, the grid, the corpus drag, the hidden
> metrics, the pop form, the release treadmill, the model ceiling — are all
> consequences of the old paradigm. Fixing them one by one is the feature
> treadmill. Changing the paradigm is the way out.

---

## 5. What changes, concretely

This is the "what needs to change" table. It is not a plan; it is the shape of
the change.

| Layer | Old | New | Concrete change | What stays |
|---|---|---|---|---|
| **Product** | the ABC score | the decision record + the score | the package carries the brief, the shape, the contract, the score and the evidence | the native ABC format; the runtime artifact |
| **Process** | intake → fill → compile → package | decide → shape → peak/frame → fill outward → compile → read-back → contract → prune → package | the shape is written before the notes; the peak is first; the read-back is a required step | the compiler, the inspector, the package |
| **Defaults** | lyric headers; 4/5 bars; chord loop; corpus p50s | the shape; the poem; the owner's intent | the form comes from the shape, not the headers; the corpus leaves the decision path | the lyric parsing; the syllable count; the bar arithmetic |
| **Roles** | one agent | a cast: owner, interpreter, composer, critic | different contexts and permissions; the composer does not re-interpret | the skill's technical loop |
| **Tools** | validator | scaffold, mirror, gate, contract | the shape card, the contrast deltas, the return map, the read-back questions | the hard gates; the measurements |
| **Corpus** | reference / target | source + provenance, visible after the decision | make it visible and easy to reuse; record provenance; remove the target-form print and the novelty warning from the composer's path; move the p50s to the reviewer | the corpus as a library; reuse is allowed |
| **Vocabulary** | chorus; average output; OK | return/climb; relation; valid+decided | the shape speaks `return` and `climb`; `kind` remains the ABC label | the section kinds as labels |
| **Development** | release | experiment | one hypothesis, one variable, one listening verdict; a failed experiment is a result | the test suite; the instrument |
| **Success** | valid | valid + decided; beautiful is the human's | the contract checks decidedness; the ear checks beauty | the owner's final judgment |
| **Memory** | the corpus | the decision record; the corpus as a library | the brief/shape/contract is the memory of intent; the corpus is the memory of idiom | the corpus's descriptive role |
| **Human** | listener/judge at the end | approver of intent + ear | the brief is the human gate; the MP3 is the final ear | the ear's authority |
| **Model** | composer/genius | executor/critic in a situation | the model is not asked to supply taste; it is asked to execute and to read | the model's knowledge; its local fluency |

The sentence that holds the table together:

> **This is not a rewrite. The instrument stays. The charter stays. The gates
> stay. What changes is the situation in which the instrument is used.**

### 5.1 The project's operating system

The shift is not only in the artifact; it is in how the project decides what to
do next. The old operating system:

- **Unit of progress:** a release.
- **Unit of evidence:** a green test suite.
- **Changelog:** a feature log.
- **Corpus:** the standard.
- **Docs:** the manual.
- **Role of the agent:** implementer.
- **Role of the owner:** reviewer of releases.
- **Success:** the gate passes.

The new operating system:

- **Unit of progress:** an experiment — a hypothesis, a control, a listening
  verdict.
- **Unit of evidence:** the ear, plus the test suite as a compatibility guard.
- **Changelog:** a decision log; what we learned, not only what we shipped.
- **Corpus:** a library and a source; reuse is allowed; provenance is recorded.
- **Docs:** the decision record and the deliberation; the manual is secondary.
- **Role of the agent:** facilitator, experimenter, reader; not only an
  implementer.
- **Role of the owner:** approver of intent and the ear; not only a reviewer of
  releases.
- **Success:** a piece the owner wants to hear again — and a situation that can
  produce another one.

This is the part that answers "release 22 and still stuck." The releases were
the right operating system for building the instrument. They are the wrong
operating system for making the music. The instrument is built; the next
progress is an experiment.

---

## 6. The symptoms, re-read through the new paradigm

This section takes the symptoms from §2 and reads them again. The point is that
each symptom has a *feature fix* and a *paradigm fix*. The feature fix is the
instinct of the old paradigm — another flag, another threshold, another release.
The paradigm fix is what this document is about.

### 6.1 The brief is ignored

- **Old reading:** the brief is a document the composer should read.
- **New reading:** the brief is a **precondition**. The composer cannot proceed
  without it; the shape derives from it; the contract checks it.
- **Feature fix:** write a better brief. **Paradigm fix:** make the brief an
  input to the pipeline, not a memo beside it.

### 6.2 The score is a grid

- **Old reading:** the melody is too repetitive; add variety.
- **New reading:** the unit of work is the bar, so the model fills bars. The
  grid is the *form of the work*, not a defect in the notes.
- **Feature fix:** add a rhythm-variety flag. **Paradigm fix:** change the unit
  of work from the bar to the decision; write the shape first; write the peak
  first.

### 6.3 The corpus pulls to the pop centre

- **What the corpus is:** a 4–5/5-star selection of **Arabic pop** — 670 Suno
  tracks, 599 after dedup, 596 with a usable vocal, transcribed by SheetSage2;
  no lyrics; 12-TET. It is high-quality within its genre.
- **Old reading:** the corpus is an asset that has become a liability.
- **New reading:** the corpus is *descriptive* data being used *normatively*,
  before the decision. The problem is the position, the authority and the
  genre — not the quality of the data, and not the act of copying. A high-rated
  Arabic pop selection is still a pop selection; using it as a form target pulls
  a qasida toward pop. Reusing its material is encouraged.
- **Feature fix:** remove a threshold. **Paradigm fix:** move the corpus after
  the decision; make it a source and a provenance ledger; keep the target form
  out of the composer's decision artifact.

### 6.4 The measurements are ignored

- **Old reading:** the inspector hides the useful numbers in `--verbose`.
- **New reading:** measurement is separated from decision. The numbers are a
  report card at the end, not the language of the plan.
- **Feature fix:** print more numbers. **Paradigm fix:** make the measurements
  the language of the shape and the contract; add the read-back; measure the
  relations, not only the averages.

### 6.5 The form defaults to pop

- **Old reading:** the corpus's top forms are pop forms.
- **New reading:** the corpus is Arabic pop, and its top forms are Arabic pop
  forms. The problem is not the genre's origin; it is that the form vocabulary
  is inherited from the corpus instead of decided from the poem. A qasida is
  being asked to be a chorus song.
- **Feature fix:** add a form plan. **Paradigm fix:** make the form a decision
  from the poem and the brief; use `return`/`climb`; let the interpreter say
  "none of these forms."

### 6.6 The return is missing or copied

- **Old reading:** add a chorus; vary the repeat.
- **New reading:** "return and change" is a *relation* the tool does not
  measure. The schema can copy; it cannot see development.
- **Feature fix:** add `recompose`. **Paradigm fix:** add a return map and a
  contrast check; make the return one of the shape's poles.

### 6.7 Silence is absent

- **Old reading:** the rest ratio is low; add rests.
- **New reading:** silence is a **decision**, not a gap. The old paradigm treats
  output as the only evidence of work, so silence looks like failure.
- **Feature fix:** add a rest minimum. **Paradigm fix:** make silence one of the
  shape's dimensions; the peak can be the barest bar; the contract can promise a
  full-bar rest in every section.

### 6.8 The human gate is at the end

- **Old reading:** the owner listens to the MP3 and says yes or no.
- **New reading:** the owner cannot diagnose an MP3, but can judge a
  description. The gate is at the wrong layer.
- **Feature fix:** a better render. **Paradigm fix:** move the approval to the
  brief and the shape; keep the ear as the final judge.

### 6.9 The model is the ceiling

- **Old reading:** try a stronger model.
- **New reading:** the model is being asked to supply the situation it does not
  have: a shape, a commitment, a reader. A stronger model helps, but the
  situation is the leverage.
- **Feature fix:** a bigger model. **Paradigm fix:** design the situation; use
  the model as an executor and a critic, not as the source of taste.

### 6.10 The releases do not move the ear

- **Old reading:** another feature; another release.
- **New reading:** the release is the wrong unit of progress. The 22 releases
  built the instrument; the next progress is an experiment on the situation.
- **Feature fix:** more features. **Paradigm fix:** hypotheses, controls, a
  listening verdict; the experiment is the unit of progress.

### 6.11 The brief is ink on paper

- **Old reading:** the brief is a document problem; write it better.
- **New reading:** the brief is a **paradigm problem**. A pipeline with no place
  for intent will absorb any document. The brief is not ignored because it is
  badly written; it is ignored because the pipeline's defaults, artifacts,
  checks and order are stronger than a document.
- **Feature fix:** a better template. **Paradigm fix:** change the defaults, the
  artifacts, the checks and the order — or the brief remains ink.

---

## 7. What does not change (the guardrails)

The shift is not a license to rebuild everything. These stay:

- **The charter's core:** tools count, calculate, check syntax and prevent
  hallucination; they do not impose taste; a hard gate is allowed only for a
  closed, exhaustive reference; statistics from liked works are for the human
  reviewer, not the agent's target.
- **The technical gates:** bar sums, syllables, grid, syntax, `abc2midi`,
  `DURATION unrepresentable`.
- **The native ABC format:** the runtime contract.
- **The measurements:** the inspector's numbers remain the common language; the
  shift adds relations and a read-back, it does not delete the old metrics.
- **The motifs, the form plan, the line plan, the recompose path:** the raw
  material of the shape layer.
- **The owner's ear:** the final judge. The machine can check decidedness; it
  cannot check beauty.
- **The goal:** not to guarantee "wow"; to make the remaining problem the last
  10%. A piece that is valid and decided, and still not moving, is a different
  problem from a piece that is a grid.

The contract is the charter-compatible form of the new paradigm. It is not a
taste gate: it checks the score against the owner's declared plan, not against
the corpus's common practice. The scaffold is not a gate either: it forces a
decision and shows its consequences; it does not judge the decision.

---

## 8. The risks of the shift

A paradigm shift has its own failure modes. These are the ones to watch.

| Risk | Early signal | Mitigation |
|---|---|---|
| **Bureaucracy / ceremony** | More artifacts than the score; the owner stops using it | The subtraction test: every new artifact must replace an old step or a default; one shape, one card |
| **Checkbox music** | Every promise met, nothing felt; contrast for contrast's sake | Every promise traces to a brief line; the spine is the first line; cap at ~7; the ear is the judge |
| **The cast as a Rube Goldberg machine** | The interpreter, composer and critic pass the buck; no one owns the piece | One owner for the decision record; the composer owns the shape; the critic reports, does not patch |
| **The human bottleneck** | Every run waits for the owner; the owner approves without reading | The brief is short and decision-shaped; two readings, not a blank page; the gate is only at the brief |
| **Endless deliberation** | The document grows; no experiment runs; "we need to think more" | A round must end with a question or an experiment, not only prose; the smallest experiment is the exit |
| **The model ceiling** | The score obeys the shape but is dull | Hold the model constant; add a stronger-model arm; do not blame the layer alone |
| **The old defaults reassert** | The form matches the lyric headers; the corpus print returns | The shape must be the source of the form; the corpus leaves the decision path |
| **The corpus reasserts** | The p50s and top forms return to the intake JSON | The source is after the decision; the reviewer artifact is separate |
| **The "wow" gap** | Structurally sound, not moving | Accept the limit: the goal is the last 10%, not a guarantee |
| **The paradigm as a slogan** | The words "situation", "decided", "decision record" appear without changing a default | The "paradigm or feature?" tests; the experiment; the ear |
| **The organization cannot sustain the cast** | Too many roles for one owner and one agent | Start with the minimum: owner + interpreter + composer; add the critic only if the read-back fails |
| **The meta-risk: the paradigm as an excuse** | "We cannot implement until the paradigm is perfect" | The paradigm is tested by a small experiment, not by more deliberation |

The meta-risk is the most important. The owner asked not to rush, and that is
right. But deliberation is also a way to avoid the experiment. The document
should end each round with a concrete question or a small test, not only with
more prose.

---

## 9. The experiments (the smallest tests of the paradigm)

The paradigm is not proven by the document. It is proven by a small experiment
that can fail honestly. The rules:

- one variable at a time;
- a control (the current 0.2.22);
- a treatment (the new situation);
- a listening verdict at 0:15 / 1:45 / 3:30;
- a failed experiment is a result, not a failure.

| # | Experiment | Hypothesis | Control | Treatment | Verdict |
|---|---|---|---|---|---|
| E1 | The brief gate | An approved brief changes the score's form and shape | current 0.2.22 | brief approved by the owner; composer sees it | the score's form matches the brief, not the lyric headers; the owner hears a difference |
| E2 | The shape | A hand-written shape changes the section profile | current 0.2.22 | shape + 4 relational promises | section medians/density/rest/ins mode follow the shape |
| E3 | The read-back | The composer revises when faced with the shape card | composer self-review | shape card + five questions | the revision changes the card; the ear agrees |
| E4 | The corpus order | Removing the target-form print and p50s changes the form | current intake | intake without the corpus in the decision path | the form is decided from the poem, not the corpus |
| E5 | The model | A stronger model with the same situation improves the ear | current model | stronger model, same brief/shape | the ear prefers it; the shape is still obeyed |

All experiments hold the composer model constant unless the experiment is E5.
Otherwise a change in the ear cannot be attributed to the situation.

The first experiment should be **E1 + E2 on Antara**, because the brief and the
shape are the first artifacts of the decided level. The sequence is open: E4 is
the cheapest, E3 is the most surprising, E5 is the most expensive.

The meta-experiment: **does the paradigm change the conversation?** Does the
owner judge the brief, not just the MP3? Does the facilitator ask "what did the
piece decide?" instead of "did it pass?" That is the real test of the shift.

---

## 10. The "paradigm or feature?" tests

Apply these to any proposal before writing code. A proposal that passes none of
them is a feature. A proposal that passes several is part of the shift.

1. **The unit test.** Does it change the unit of work (note/bar → decision/shape)?
2. **The default test.** Does it change what happens when nobody decides?
3. **The product test.** Does it change what is delivered (score → decision
   record)?
4. **The failure test.** Does it change what can fail (a violated promise, not
   just a bad bar)?
5. **The order test.** Does it change what comes first (shape before notes;
   corpus after the decision)?
6. **The role test.** Does it change who does what, in which context?
7. **The judgment test.** Does it change where the human gate sits?
8. **The subtraction test.** Does it remove or replace something old, or only
   add?
9. **The ear test.** Can the owner hear a difference at 0:15 / 1:45 / 3:30?
10. **The charter test.** Does it pass T1–T4: costly error if absent? exhaustive
    reference? can an expert break it and be right? is it a liked-work statistic
    handed to the agent?

The "ink on paper" test is a subset: defaults, artifacts, failures, order. If a
proposal changes none of those four, the brief will be absorbed.

---

## 11. What we are not doing yet

- No code, no schema, no version bump, no release.
- No global hard gates from the seven pitfalls.
- No automatic scorer or reranker.
- No re-mining of the 670-file corpus into a shape corpus.
- No assumption that "chorus" is the universal return.
- No "big bang" 0.3.0. If the paradigm is real, it will survive a small
  experiment; if it only works as a big rewrite, it is probably not real.
- No premature cast. Start with the owner, the interpreter and the composer; add
  the critic only if the read-back fails.
- No paradigm as a slogan. The words must change a default, an artifact, a
  failure or an order, or they are decoration.

---

## 12. Open questions and decision log

### 12.1 Open questions

| # | Question | Options | Current lean | Status |
|---|---|---|---|---|
| 1 | Is "composition-as-decision-situation" the right name? | decision / situation / architecture / something else | provisional; the name must earn its keep | open |
| 2 | Is the three-level model right? | valid → decided → beautiful | yes, provisionally; the middle level is the new work | open |
| 3 | What is the unit of work? | note/bar / decision/shape | the decision, with the bar as its consequence | open |
| 4 | What is the product? | score / decision record | the decision record + the score | open |
| 5 | What is the human's role? | listener/judge / approver of intent + ear | approver at the front, ear at the end | open |
| 6 | What is the tool's third role? | validator / scaffold+mirror+gate | scaffold and mirror, plus the existing gates | open |
| 7 | What is the corpus's role? | reference / source+provenance | source after the decision; provenance for the reviewer; no warning | open |
| 8 | What is the first experiment? | E1 / E1+E2 / E4 | E1+E2 on Antara; E4 as the cheapest first test | open |
| 9 | What would make us stop? | the ear says no / the model ceiling / the ceremony | all three; define the stop rule before the experiment | open |
| 10 | What do we remove to make room? | target-form print / form-plan detail / old defaults | start with the corpus print and the form-plan detail | open |
| 11 | How do we keep the charter? | contract as owner-declared / reviewer-only statistics | contract for the composer; statistics for the reviewer | open |
| 12 | How do we avoid the paradigm becoming a slogan? | the tests / the experiment / the ear | the experiment; the tests are the checklist | open |

### 12.2 Decision log

| Date | Decision | Status |
|---|---|---|
| 2026-12-09 | Open this deliberation; do not implement yet | accepted |
| 2026-12-09 | Reframe the document from brief/shape/corpus to the paradigm shift | accepted |
| 2026-12-09 | **0.2.23 corpus reuse audit**: the corpus is the owner's source material; copying, adapting and remixing are allowed and encouraged. The audit removes "do not copy", "novelty", "plagiarism", "too close", "not original", "avoid" from agent-facing surfaces. The corpus is visible (CORPUS line, default SEED phrases, `corpus_use.py`), provenance is a receipt (`meta.provenance`, `07_provenance.json`), the source matcher (`novelty_check.py`) is neutral and reviewer-only (`--sources`). No originality gate. | accepted |
| — | — | no design decisions yet |

---

## 13. The re-reading plan (paradigm rounds)

The chat will be re-read in rounds. Each round has one theme, a set of messages,
a code/artifact test, and an output. The document is updated after each round.

| Round | Theme | Chat messages | Test against | Output |
|---|---|---|---|---|
| 0 | The whole chat; the symptoms; the old paradigm | all | the current code, P0, the 22 releases | this document |
| 1 | The old paradigm and its assumptions | 0, 11, 27 | `SKILL.md`, `intake_lyrics.py`, `package_out.py`, P0 | an assumption audit |
| 2 | The new unit of work: decision and shape | 30, 34, 57 | the skeleton, `form_plan`, the fill | a shape/decision note |
| 3 | The new quality: relations, return, silence | 11, 14, 17, 20 | the inspector, the report, the metrics | a relations note |
| 4 | The new roles: interpreter, composer, critic, owner | 37, 44, 54 | the composer agent, the harness, the human gate | a cast note |
| 5 | The new tool role: scaffold, mirror, contract | 27, 37 | the charter, the inspector, the report | a tool-role note |
| 6 | The corpus as symptom | 11, 20; `corpus.md` | the intake reference block, target form, seeds | a corpus-role note |
| 7 | The development paradigm | P0, 22 releases | the release history, the experiment culture | an experiment note |
| 8 | Synthesis and the smallest experiment | the notes from 1–7 | the "paradigm or feature?" tests | a proposed experiment, not code |
| 9 | Decision | — | the experiment result | a decision, or a decision to stop |

### 13.1 Round 0 findings (this document)

- The brief, the shape and the corpus are symptoms; the paradigm is the cause.
- The symptoms share one cause: **composition-as-generation**.
- The new paradigm is **composition-as-decision-situation**.
- The three-level model is **valid → decided → beautiful**.
- The five shifts are output → decision, notes → relations, model → situation,
  end → front, releases → experiments.
- The instrument is good; the situation is the bottleneck.
- The first experiment should be small enough to fail honestly.

### 13.2 What to look for in every re-read

- A place where the chat assumes a strong model, a human reader, or a pop form
  from another tradition.
- A place where the chat's advice would become a taste law in our code.
- A place where our existing tools already do the job, so we do not duplicate.
- A place where the new layer would be absorbed unless a default, an artifact,
  a check or the order changes.
- A place where the corpus would reassert if it stays before the decision.
- A place where the paradigm is being used as a slogan rather than a change.

---

## 14. Revision log

| Date | Round | Focus | What changed |
|---|---|---|---|
| 2026-12-09 | 0 | the whole chat; the symptoms; the old paradigm | document opened; no decisions; next round is the old paradigm's assumptions |

---

*This document is deliberately unfinished. The next revision should be a
re-reading, not a build.*
