# Proposal: an ABC score judge for this project

Drafted 2026-12-18 on `research`. This is a proposal for discussion, not a plan
or a commitment.

## The gap

The project proves a score is valid and cheap to make. It does not tell the
owner whether the score is worth rendering. The owner hears that something is
wrong but cannot name it, because naming musical faults is a skill the owner has
not been taught.

The missing role is a judge: an agent that reads a finished score package and
says, in plain English, what it sees, what it expects the ear to hear, where the
weak parts are, and what the owner should listen for. It does not write or edit
the score.

`docs/ROLES.md` already names this role as the future **critic**: it reads the
score and writes a critique page with bar references. The judge skill is that
role's eye. It can start as a skill without wiring the critic agent.

## What the judge is and is not

**It is:**

- a post-score reviewer for the owner;
- read-only: it reads the song folder or `out.zip` and writes one page;
- honest about certainty: separates what the score shows, what it probably
  sounds like, and what needs the owner's ear or a render;
- allowed to say "I cannot tell from the score."

**It is not:**

- a composer or editor;
- a gate, and it never blocks a package;
- a ruler the composer reads before writing;
- a source of one overall score, star rating or pass/fail grade.

The judge speaks to the owner after the score exists. If its notes ever go back
to the composer as targets, it has become a ruler. The same numbers after the
score are a mirror; before the score they are a ruler.

## What the judge reads

Required:

- `song.abc` (and `report.json` when present)
- `lyrics.txt` or `lyrics_working.txt`

Optional, when present:

- `brief.json`, `arrangement.json`, `form_plan.json`, `melody.json`, `ins.json`,
  `fill.json`, `intake.json` / `lyrics_scan.json`
- full-review pages (`shape.md`, `record.md`, `read_back.md`, `craft.json`)

The judge runs counting tools or a small read-only facts script first. The
model owns the interpretation, not the counting.

## What the judge writes

One page for the owner, plus optionally a small JSON evidence sheet. The page is
short enough to read on a phone. Its shape:

1. **One-sentence verdict.** Is this score worth rendering? What is its main
   strength and its main weakness? In ear words, not jargon.
2. **Three verdicts kept separate, never merged into one number:**
   - **Brief / mechanical:** did it do what the brief asked? (usually already
     known from `report.json`)
   - **Craft / generic tells:** does the score show the machine defaults
     (same rhythm every line, no breath, scale walk, copied chorus, drone
     instrument, no memory point)?
   - **Ear / render:** what cannot be known until it is heard?
3. **Findings by lens** (below). Each finding has:
   - a bar or line reference;
   - a plain-English explanation;
   - one tag: **score fact**, **likely ear**, or **needs ear**;
   - a confidence level when it rests on thin evidence.
4. **What the judge cannot tell.** Voice, pronunciation, tuning, timbre, mix,
   and how Yue2/LoRA will treat the seed. These need the owner's ear or an A/B
   render.
5. **At most three listening checks.** Specific short ranges, e.g. "bars 33–40:
   does the oud answer the singer or just hold a note?" The owner listens and
   confirms or rejects the judge. The ear has the last word.

No numeric overall score. No list of "violations". A deviation can be a good
choice if it serves the song; the judge asks "choice or default?", not "rule
broken?".

## The five lenses

These are the judging questions. They are inspired by the external
`music-composition-skills` repo (below), translated into this project's setting.

### 1. Words and breath

- Does each line breathe, or only stop at the end?
- Does the line box fit the words, or are syllables packed or stretched?
- Do heavy and light syllables fall where the words want them?
- Does the ending of a line match its meaning and its rhyme?

Plain-ear ask: read the line in your head. Is there time to breathe inside it?
Does a long word land on a long note, or on a quick cluster?

### 2. Melody: motion and memory

- Is it a line or a scale walk? Steps, leaps, repeats, direction.
- Where is the center, the range, the peak, the low point?
- Is there a short motif that returns changed, or every line a new shape?
- Does the chorus lift in height, size or energy, or only in name?
- Repeat/sameness: same rhythm every line, same cadence every time, a phrase
  repeated unchanged once too often.

Plain-ear ask: hum line 1, then line 4. Can you remember either? Does the
melody ever jump, stop or surprise you, or does it just slide?

### 3. Form and contrast

- Section order, lengths, proportions. Does the song have a point, or is every
  block the same size?
- Does the second chorus differ from the first, by design?
- Is there a non-vocal memory point (a motif, an answer, a sound)?
- Does anything get quieter or thinner, or does the song only add?
- Intro and outro: do they have a job?

Plain-ear ask: where did your attention catch? Does the last chorus feel
bigger than the first, or the same? Did the song ever take a breath?

### 4. Second voice

- When does the instrument speak: with the singer, between lines, alone?
- Does it answer with a motif, or drone a pedal or repeat one pattern?
- Does it have its own rhythm and register, or double the voice?
- Are its rests and entrances a choice? A drone or call-and-response can be
  right for Arabic music; the judge asks whether it was chosen.

Plain-ear ask: when the singer stops, does the instrument say something or hold
a note? Could you hum its part? Does it ever get out of the singer's way?

### 5. Maqam, pitch grammar and words fit

- Does the line move through the maqam's degrees in a way that has shape, or
  does it wander / sit on one safe set?
- Do cadences settle on stable degrees where the words settle?
- Are stressed syllables and rhyme supported by pitch shape?

This lens is the most uncertain. The project has no Arabic music theory
reference yet, and most borrowed rules come from Western pop. The judge must
mark these findings as hypotheses, use the owner's liked scores as a
descriptive comparison, and avoid declaring a style rule it cannot back.

## What we take from `music-composition-skills`

The external repo is 29 Chinese plain-text pop-composition skills. It has no
turnkey judge and no code. We take its thinking patterns, not its thresholds.

**Take:**

- `mc-ai-tell-audit`: keep two or more separate questions (did it follow the
  brief? does it show machine defaults? how does it sound?) and never merge
  them into one number. Its "high compliance still sounds like AI" warning.
  Its symptom-to-check table. Its "ear is the final judge" and blind-pair rules.
- `mc-case-studies`: every rule carries its evidence level; an untested rule is
  a technique, not a law. Check whether the measure is measuring the thing. Do
  not reuse the generator's definitions to prove the generator right.
- `mc-arrangement-arch`, `mc-form`: ask "choice or default?" and allow a
  deviation with a stated reason. Contrast between sections. Second verse and
  second chorus must not be photocopies. Non-vocal memory point. Ending types.
- `mc-melody`: motion, range, phrase endings, cliché traps, the plain-ear
  questions. Not its hard leap limits.
- `mc-symbolic-score`: notation mapping and the small verification loop. Our
  own tools already own most of this, so little is needed.
- `mc-vocal-direction` (summary only): breath, dynamics by section, chorus
  variation, delivery. Audio-dependent parts are out of scope for a score judge.

**Do not take:**

- its 20-point lint and 14 AI-tell counts as pass/fail gates or a single score;
- Western pop hard limits (leap sizes, section bars, chord rules, energy must
  descend) as rules for Arabic maqam or as gates in this project;
- style libraries, audio/mix/synth analysis, Suno render prompts;
- the whole Chinese library. Translate only the pieces we adapt into English.

## Draft skill shape

Working name: `abc-score-judge` (a skill, not a release change).

```text
.opencode/skills/abc-score-judge/
  SKILL.md                    judge stance, process, output shape
  references/lenses.md        the five lenses in detail
  references/plain-ear.md     glossary: ear words for non-musicians
  references/evidence.md      evidence levels and charter limits
```

If testing shows every run writes the same counting helper, add one read-only
`scripts/judge_facts.py`. Reuse `audit_score.py` and `report.json` where they
already answer the question.

## How we test it (skill-creator loop)

Use the `skill-creator` process: draft, run on realistic packages, review with
the owner, improve, repeat.

Test packages already on the branch:

1. `research/case_study/baghdad_score_v0.3.7/` — known weak score. A useful
   judge should find the scale walk, the silent instrument, the copied chorus
   and the missing inner breath without being told the answer.
2. One or more of the v0.3.12 three-model packages under
   `docs/BUG_REPORTS/evidence/v0312_three_models/` — different models, shared
   shape.
3. A fresh v0.3.13 package from the owner (when available) — the current
   workflow, model-chosen cells.
4. A good reference from `tests/fixtures/good/` — a sanity check that the judge
   can praise and does not manufacture faults.
5. A package missing optional files — the judge degrades honestly.

Baseline is the current `audit_score.py` card alone. The review asks the owner
whether the page pointed to something real and useful, and whether the listening
checks were easy to answer.

Objective checks for the skill output:

- every fault cites a bar, line or file;
- every claim is tagged score fact / likely ear / needs ear;
- no single overall score or grade;
- no new gate or target order;
- brief compliance and generic tells are kept separate;
- at most three listening checks, each short and concrete.

## Open decision

Before drafting: should the first version speak **only to the owner** (explain
and guide listening), or also produce **a short note for the composer** on the
next run? The recommendation is owner-only first: it keeps the judge a mirror,
not a ruler.
