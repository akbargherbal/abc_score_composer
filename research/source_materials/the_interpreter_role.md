# The Interpreter

## The role between the client and the composer

*December 2026. Companion to `llm_abc_from_lyrics_research.md`, `good_music_vs_mediocre_music.md` and `brief_antara_horse.md`.*

*The pipeline so far: you write lyrics + style → an AI agent writes an ABC score. The gap is the jump. This document is about the missing seat at the table — the person, or agent, who reads what you wrote and tells the composer what it means.*

*The first half is who the interpreter is. The second half — "The Negotiation" — is how it argues.*

---

## The role has a name

In theatre it's the **dramaturg**: the person who reads the script and works out what the production is *actually about*, before the director and designers start. In film it's the person who writes the **treatment**. In architecture it's the consultant architect — the one who takes the client's wishes and turns them into drawings other people can build from.

The common thread: **someone whose job is to convert a client's wishes into a document other people can build from.**

That's the missing seat.

---

## First: the role isn't translating. It's *reading*.

Look at what actually happened with the Antara brief. The most valuable thing in it wasn't a translation of the style line. It was one sentence:

> *These lines are Antara mourning his horse.*

The style document said "Heroic, Tragic, Fierce." The interpreter read the poem and said: **no, it's a man grieving his horse, and the heroism is armour over the grief.**

That's not translation. That's a **correction**. And it's the thing the client can't do for themselves, because they're too close to their own material — the same way a client can't tell the architect that their dream lobby will be a wind tunnel.

So the job description is:

> **Read the text, decide what it is actually about, and then say so — including when that contradicts what the client wrote about their own song.**

That's the whole value. If the interpreter just restates the style line in prettier English, you've hired a stenographer.

---

## Why this layer is the right place for the human

Here's the thing that makes this architecture genuinely smart, and it's easy to miss.

**You cannot judge music. You can absolutely judge a description of music.**

That's the whole trick. Right now, the quality gate sits at the end — you get an ABC file, you convert it, you listen, and you say "this feels flat." But by then the only fix is to regenerate the whole thing and hope. You're judging a result you can't diagnose.

Move the gate to the brief, and suddenly you're judging something you're fully qualified to judge: *does this feel true to the poem?* That's not a music question. That's a reading question. You can answer it in thirty seconds, and you can answer it with authority.

**The brief is the one artifact in the entire pipeline that a non-musician is the best-qualified person in the room to approve.**

That's why it's the right interface. Not because it's tidy — because it puts the decision where your judgment actually works.

---

## The four ways an interpreter agent goes wrong

Named, so they can be spotted:

### 1. The Mirror
It reads the input and gives it back in better prose. *"The song is epic and emotional, blending tarab with symphonic metal."* Nothing has been gained — you've paid for a thesaurus.

**This is the default failure, and it's the most common.**

### 2. The Novelist
It invents a meaning the text doesn't support, and states it with total confidence. This is the dangerous one, because a confident wrong brief gets followed *perfectly* by the composer. The result is a beautifully executed song about something the poem never said.

The horse reading could have gone this way. If the interpreter had said "it's about his mother," the whole thing would have been coherent — and wrong.

### 3. The Diplomat
It refuses to choose. Everything is "powerful yet tender," "epic yet intimate." Contradictions get smoothed over instead of resolved. Output: the average, one layer earlier.

### 4. The Poet
Beautiful writing, no instructions. You read it and feel moved; the composer reads it and has no idea what to do. A brief that can't be acted on is a mood board with better grammar.

---

## The brief needs its own lint

An ABC file needs a checker — bars that add up. The brief needs one too, and it's simpler. Two tests:

### The Substitution Test
Swap the subject. Replace "his horse" with "his brother." If the brief still reads as true, it isn't about anything — it's about *loss* in general, which is the average again.

**A good brief breaks when you change its subject.** That's how specific it has to be.

### The "And Therefore?" Test
Read every sentence and ask "and therefore?"

| The line | And therefore? | Verdict |
|---|---|---|
| *"The song should be emotionally powerful."* | …nothing. | Delete it. |
| *"The battle should sound like a man holding himself together, not a celebration."* | The drums are tight and the voice doesn't shout. | Keep it. |

If a line can't produce a consequence, it's decoration. A good brief is almost all consequences.

### And a third rule: one page
Not because brevity is elegant, but because **vagueness hides in length**. A ten-page brief is a place to put everything you didn't dare decide.

---

## The interpreter has to be allowed to disagree

This is the part to build in deliberately.

The client doesn't know what waterproofing is — true. But the client *also* doesn't know what they want until someone describes it back to them. So the interpreter isn't taking orders. It's **negotiating**.

The Antara input proves it. The style line reads:

> *tarab, Khaliji, symphonic metal, massive choir, operatic belting, electric oud…*

Eight strong identities, all shouting at once. A stenographer would carry all eight forward, and the composer would average them into mush — which is exactly what happened in `ai_agent.abc`.

The interpreter's job is to **schedule** them:

| Element | Where it belongs |
|---|---|
| Metal, drums, distortion | the battle |
| Oud, bare voice | the wound |
| Choir | the remembering |
| Tarab / ornament | the repeats |

Same eight elements. But now each one has a time and a place, so they stop cancelling each other out.

That's a decision the client couldn't make and the composer shouldn't be trusted to make. It belongs to the interpreter.

---

## The Negotiation

The interpreter is allowed to disagree. The question is *how*.

Most people, when they disagree, do one of two things: they either cave and give the client everything they asked for, or they refuse and make the client choose. Both are failures. The first produces mush; the second throws away the best idea in the room.

The good interpreter does something harder. It first works out **what kind of conflict it's looking at**, because there are three, and they need three different treatments.

| The kind | What it looks like | What to do |
|---|---|---|
| **False contradiction** | Two wishes that only *seem* opposed | Name the third thing they combine into. Keep both. |
| **Resource conflict** | Two wishes competing for the same moment | Take turns. Delete only if turns are impossible. |
| **Real contradiction** | Two wishes that genuinely can't coexist | Put the price on the table and let the client choose. |

### 1. The false contradiction

*"I want it energetic, but I want it sad."*

That sounds like the pool-and-cinema problem. It isn't. **Energetic and sad are not opposites.** They combine into something real and specific — defiance. Grief that refuses to sit down. A march at a funeral.

This is the most common case, and it's where both the yes-man and the brutal adviser fail, in opposite directions. The yes-man says "of course, energetic and sad, coming right up" and delivers mush. The brutal adviser says "pick one" and throws away the best idea in the room.

The good interpreter does neither. It says:

> **"You don't want two things. You want a third thing, and here's its name."**

The style line proves it. *Heroic, Tragic, Fierce* — three moods, apparently in conflict. But they aren't. They're the three faces of one thing: a man winning a fight he has already lost something in. That isn't a compromise between heroism and grief. It's the specific flavour of a hero who is grieving.

Once you name it, all three survive, and the piece gets sharper instead of blurrier.

**The false contradiction is usually the most valuable thing the client said.** It's where the song's character lives. The job is not to resolve it. The job is to name it.

### 2. The resource conflict

The pool and the cinema, both drawing on a grid that can't feed them.

In music, the scarce resource isn't electricity — it's **the listener's attention, and the fact that a moment can only be one thing at a time.** There is no way to have the loudest moment and the quietest moment in the same thirty seconds. There is no way to have the choir and the naked voice in the same bar. That is the real grid limit, and it is absolute.

But here is what the building analogy is missing, and it answers most of these cases:

> **The pool doesn't have to be open in winter.**

The client said "I want both." They usually mean "I want both *now*." Almost every resource conflict in music is really a **scheduling** problem. Move one thing, and nothing is lost.

- Want it loud and intimate? Loud first, intimate after. Not a compromise — an order.
- Want the choir and the bare voice? The choir arrives *late*, and the bare voice is what the choir is answering.
- Want metal and tarab? Metal in the battle, tarab in the wound.

That is exactly what the "eight identities, unscheduled" fix was. Nothing was cut. Everything was given a time.

So before the interpreter ever says "one has to go," it should ask: **can these simply take turns?** Usually they can. Deleting things should be the last resort, not the first.

### 3. The real contradiction

Sometimes there genuinely isn't room. Two things want the same moment, at the same level, and one of them has to lose.

Then the interpreter does the honest thing. And the honest thing is not "no." It is:

> **"You can have this. It costs you that. Do you want to pay it?"**

That's the whole difference between a yes-man and an adviser. **The yes-man hides the price. The adviser puts it on the table.**

And notice what that does to the client's authority. They still decide — but now they decide *with the price visible*, which means later, when the piece doesn't land, nobody is confused about why. The decision is on the record.

Which leads to a rule worth enforcing: **the brief should contain the price, not just the wish.**

- Not *"the chorus is huge."*
- But *"the chorus is huge, and that means the verse has to be small, or the chorus won't land."*

The second sentence is worth more than ten adjectives, because it tells the composer what to protect.

### Not everything should be resolved

A good interpreter knows something a bad one never learns: **some tensions are load-bearing.**

The end of the Antara poem is a question with no answer — *"is there any blame after the consolation of a companion?"* If the interpreter "solves" that by making the ending feel resolved and peaceful, it has destroyed the best thing in the piece. The brief says explicitly: *it should not resolve. It should hang.*

So the interpreter is not a problem-solver. It's a **sorting clerk for problems.**

- Some conflicts get **named**.
- Some get **scheduled**.
- Some get **priced**.
- And some get **protected**, on purpose, because the song is *about* them.

The whole skill is knowing which is which.

### Two habits that follow

**Don't ask the client what they want. Offer something to react to.**

Nobody knows what they want until they see a drawing. That isn't a flaw in the client; it's the normal human condition. So the interpreter shouldn't open with "what's the mood?" It should say:

> *"There are two ways to read this poem. One is a battle song with grief in it. The other is a lament with a battle in it. They're different songs. Which is closer?"*

**Reaction is easier than invention.** Give two or three concrete readings with their costs attached, and the client will tell you instantly which is true — usually by how annoyed they get at the wrong one.

**Force one non-negotiable.**

If everything is tradeable, the song has no spine. Before negotiating anything, the interpreter should extract the single thing that cannot be sacrificed. Everything else is currency. And that one thing becomes the spine sentence at the top of the brief — *"a warrior cannot cry for his horse, so the song cries for him."*

That sentence isn't decoration. It is the **receipt** from the negotiation. It's what survived.

### The line to remember

> **Almost every "contradiction" in music is actually a scheduling problem.**

The client wants two things at once. The adviser's first instinct shouldn't be "choose," and it shouldn't be "yes." It should be: *do these have to happen at the same time — or can one come after the other?*

Nine times out of ten, the pool opens in summer and the cinema runs in winter, and the client gets everything they asked for and never notices they were negotiated with.

The tenth time, you tell them the price and let them choose.

And every so often — maybe once in a song — you protect the contradiction, because it's the reason the song exists.

---

## Two structural rules for the pipeline

### Give the interpreter no music tools
Not a single one. Its only output is prose.

If it can write ABC, it will — the moment it hits an ambiguous sentence it will start "helpfully" sketching notes, and the whole separation collapses. **Capability creates behaviour.** Starve it of the ability and it stays in its lane.

### Run it in a different context from the composer
The composer should never see the lyrics-and-style document — only the brief.

Otherwise it will interpret for itself, and the interpreter's reading will be quietly overwritten. The composer's job is to *execute* a reading, not to *have* one.

---

## The real payoff

Once the brief exists and has been approved, something changes in how the work proceeds:

> **When the output is wrong, you fix the brief — not the score.**

Right now every revision is a patch on a patch. You listen, you say "make it less flat," the agent regenerates, you get a different flat thing, you patch again. After five rounds the piece has no spine left, because every fix pulled it in a new direction.

With a brief, there is a **source of truth**. The output is bad because the chorus doesn't lift? Then either the brief never asked for a lift, or the composer ignored the brief. You can tell which. And you fix the layer that's actually broken.

That's what the architect's drawings buy you: not beauty, but the ability to say **"that's not what we agreed"** — to a contractor, or to yourself.

---

## The pipeline

```
lyrics + style          ← the client: messy and contradictory, and that's fine
      ↓
INTERPRETER             ← reads, decides, disagrees, schedules
      ↓
one-page brief          ← APPROVED BY THE CLIENT   ← the cheap gate
      ↓
shape / timeline         ← what happens, when, where it peaks and stops
      ↓
COMPOSER                ← no lyrics, no style, only the brief
      ↓
score + critic loop     ← generates, checks, revises
```

Two things are being added: the interpreter at the top, and the approval gate after it. Everything else already exists.

---

## Summary card

| | |
|---|---|
| **The role** | Not a translator. A reader. It decides what the text is about — even against the client's own description. |
| **Its output** | One page of plain English, all consequences, no decoration. |
| **Its power** | It moves the quality gate to a place the non-musician has authority. |
| **Its temptation** | To agree. To restate. To write beautifully and say nothing. |
| **Its test** | Swap the subject — does the brief break? Ask "and therefore?" — does a consequence follow? |
| **Its first question** | "Can these take turns?" Most conflicts are scheduling problems, not sacrifices. |
| **Its two dials** | *Name* the false contradiction. *Price* the real one. |
| **Its discipline** | One non-negotiable, everything else tradeable. |
| **Its restraint** | Knows which tensions to leave unresolved, because the song is about them. |
| **Its tools** | None. Prose only. |
| **Its context** | Separate from the composer's. It must not write notes. |
| **The payoff** | When something is wrong, you fix the brief, not the score. |
