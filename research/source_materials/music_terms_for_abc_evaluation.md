# Music Terms for Evaluating an ABC Score

*A plain-language glossary for people with no music education. Each term is followed by why it matters, the mistake an AI agent usually makes, and what to instruct it to do instead.*

*Companion to `good_music_vs_mediocre_music.md`, `the_interpreter_role.md` and `brief_antara_horse.md`.*

---

## Before you start: terms describe, they don't grade

In software, *error handling* is a best practice — if you skip it, you are wrong. Music terms are not like that.

*"Four-square phrasing"* is a description. A march wants it. A tarab qasida doesn't. **The term names the thing; the brief or the genre decides whether it's a fault.**

So use this glossary to **name** what you're hearing, not to pass judgment. Judgment comes from the brief.

---

## How to read each entry

Every term has four parts:

| Part | What it tells you |
|---|---|
| **In plain words** | The idea, no jargon |
| **Why it matters** | What it does to the listener |
| **The LLM trap** | Why an AI agent gets this wrong by default |
| **What to instruct instead** | A sentence you can actually give an agent |

Terms run from the most common (words anyone discussing music uses) to the least common (specialist vocabulary).

---

# Tier 1 — The everyday vocabulary

These are words you'll hear in any conversation about music.

---

## 1. Texture

**In plain words:** How much is going on at once, and how it's spread between high and low. A single voice is thin texture. A choir plus orchestra is thick texture. The same notes can feel crowded or spacious depending on texture alone.

**Why it matters:** Texture is the cheapest and strongest tool in arranging. You can change the entire emotional weight of a passage without changing a single note — just by adding or removing what's underneath it. A chorus doesn't feel big because it's louder; it feels big because the texture opened up.

**The LLM trap:** The model writes **one constant texture** for the whole piece — usually voice plus a held pad, or voice plus a drone. The reason is subtle but important: a steady texture can never be wrong at any single moment. Changing texture requires deciding *when* to thin out, and that is a whole-piece decision the model isn't making. So it picks the texture that survives every bar, and the piece has no shape.

**What to instruct instead:**
> *"Assign a texture to every section — bare, medium, or full. No two adjacent sections may share the same texture. Name which parts drop out at each change."*

---

## 2. Register and Tessitura

**In plain words:** **Register** is a band of pitch — low, middle, high. **Tessitura** is where a voice mostly *sits* within its range. A singer might be able to reach very high notes (range) but spend most of a song in the middle (tessitura). These are different things, and tessitura is the one that matters.

**Why it matters:** The ear reads height as intensity. Moving the tessitura upward is how a chorus lifts **without getting louder**. This is one of the most reliable tricks in all of music, and it costs nothing — the same melody, sung higher, feels like a different statement.

**The LLM trap:** The model stays in one comfortable band for the entire piece. This happens because it optimises **note by note, not section by section** — and any single note in the comfortable band is plausible. Forty plausible notes in the same band produce a flat piece. The failure is invisible locally and obvious globally, which is exactly the kind of failure a left-to-right generator cannot see.

**What to instruct instead:**
> *"Give each section a target tessitura. The final section's average must be measurably higher or lower than the first. Report both numbers before writing notes."*

---

## 3. Dynamics and the Dynamic Arc

**In plain words:** **Dynamics** is loud and soft. The **dynamic arc** is the shape of loudness across the whole piece — where it swells, where it drops, where it holds still.

**Why it matters:** Dynamics tell the ear what matters. Without them, every moment has the same weight, and the listener has no way to know which part to pay attention to. A piece with no dynamics isn't "neutral" — it's exhausting, because the listener has to supply all the emphasis themselves.

**The LLM trap:** Two failures stack here. First, **ABC notation has almost no dynamic vocabulary** — you can't write "play this sadly" in a score. Second, the model treats expression as something a performer will add later. So it writes nothing, hands over a flat file, and the renderer plays every note at one volume. Expression is silently delegated to a performer who never arrives.

**What to instruct instead:**
> *"Every section must state a dynamic level and contain at least one change within it. If the format cannot express dynamics directly, encode them structurally: fewer notes, longer notes, lower register, or silence."*

This second sentence is the important one. **In ABC, feeling has to be written into the notes.**

---

## 4. Phrasing (and the Caesura / General Pause)

**In plain words:** **Phrasing** is how the music breathes — where musical sentences begin and end. A **caesura** is a break in the middle of a line. A **general pause** is when everything stops at once.

**Why it matters:** Music is punctuation as much as it is notes. A phrase is a clause; a cadence is a full stop. If nothing ever breaks, nothing is punctuated — and if nothing is punctuated, nothing means anything. This is the difference between a speech and a person reading a list.

**The LLM trap:** It fills every gap. This isn't random: a generative model is rewarded for producing output, and **an empty bar looks like an unfinished bar** to it. It also cannot hear that a phrase has ended, so it keeps adding material to a sentence that was already over.

**What to instruct instead:**
> *"Every section must contain at least one full-bar rest in the lead voice. Mark every phrase ending explicitly. No phrase may run longer than [N] bars without a break."*

---

## 5. Hook

**In plain words:** The short thing you remember. Two to four bars, simple enough to hum, distinctive enough to recognise after one hearing.

**Why it matters:** A hook is what makes a piece **portable** — it survives leaving the room. It's also the thing that makes repetition feel like a reward instead of a loop: you recognise it, and recognition is pleasurable.

**The LLM trap:** It writes **new material instead of repeatable material.** Novelty feels like progress to a generative model — each new bar is a fresh achievement. It has no mechanism for deciding "this is the important bit, protect it and bring it back." So it produces an anthology: interesting once, memorable never.

**What to instruct instead:**
> *"Write one 2–4 bar idea and state it at least three times, each time altered. Name the bars where it appears. The final statement must be recognisable as the same idea."*

---

# Tier 2 — The structural vocabulary

These are the words trained musicians use to talk about how a piece is built.

---

## 6. Cadence

**In plain words:** How a phrase ends. A cadence can be a full stop (strong, finished), a comma (open, continuing), or a question mark (unresolved). The word comes from the same root as "cadence" in speech — a falling-off.

**Why it matters:** Cadences are the punctuation of music, and they are what tell the listener where they are in the sentence. A piece with no cadences runs on forever; a piece where every phrase ends the same way is equally lifeless, because every comma sounds like a full stop.

**The LLM trap:** It usually ends phrases by simply **stopping**. Or it ends every phrase identically, because one reliable ending is the safest choice. Both failures come from the same root: **the model doesn't know where the phrase is**, so it can't plan an ending for it.

**What to instruct instead:**
> *"Every phrase must end with a deliberate cadence. Vary them: at least one strong close, at least one open or unresolved ending. State which is which, and at which bar."*

For a poem that ends on an unanswerable question, the unresolved cadence is not a flaw — it's the point.

---

## 7. Harmonic Rhythm

**In plain words:** How often the chords change. One chord per bar is fast harmonic rhythm. One chord held for four bars is slow. The chords themselves can be identical in both cases — only the *rate* differs.

**Why it matters:** The speed of harmonic change is one of the strongest signals of energy and urgency. Fast changes feel restless and driving. Slow changes feel spacious and heavy. Varying it is one of the easiest ways to make a piece breathe.

**The LLM trap:** **One chord per bar, forever.** It's the simplest pattern that is always technically valid, so it's what a model with no plan will produce. The result is a metronome: the harmony ticks over at a constant rate and never comments on anything.

**What to instruct instead:**
> *"Vary the harmonic rhythm between sections: at least one section with a chord per bar, one where chords are held for two or four bars, and one place where the change is deliberately delayed."*

---

## 8. Counterpoint and Voice Independence

**In plain words:** **Counterpoint** is two or more independent melodic lines running at the same time. **Voice independence** means each part has its own identity, rather than one melody plus backing. A **counter-melody** is a second tune written to fit against the main one.

**Why it matters:** Independence gives the ear something to follow besides the voice, and gives the voice something to push against. Music with independent parts feels like a conversation. Music without them feels like a speech into a wall.

**The LLM trap:** It writes a **drone** or a pad — a held note, or a chord that sits still. The reason is that **a held note is always consonant**: it cannot clash with anything, so it cannot be wrong. It's the safest possible choice, and it quietly ruins everything above it, because a melody with nothing underneath it has nothing to lean on and nothing to fight.

> The technical name for a held note under moving harmony is a **pedal point**. Used deliberately, it's powerful. Used as filler, it's the single most common sign of an unarranged score.

**What to instruct instead:**
> *"The second part must have its own melodic line with its own shape. It may not hold a single note for more than one bar unless that hold is a deliberate pedal, marked as such."*

---

## 9. Climax

**In plain words:** The peak. The moment the whole piece has been aiming at.

**Why it matters:** Without a peak there is no shape — everything is equally important, which means nothing is. The climax is also the listener's reward for paying attention; it's the reason the earlier sections had to be quieter.

**The LLM trap:** It makes the peak **the loudest and busiest bar**, because "big" is the obvious way to signal importance. And often it produces no peak at all — just uniform output from beginning to end, which reads as a piece that never decided what it was for.

There is no single standard term for a quiet climax; arrangers call it a **"quiet climax"** or describe it as **climax by reduction**. The technique: strip everything away at the moment of maximum feeling, leaving one exposed element.

**What to instruct instead:**
> *"Name the climax bar before writing a note. It must be the single most distinctive bar in the piece and must be prepared by at least one section. It is allowed to be the quietest bar, not only the loudest."*

---

## 10. Variation, Recapitulation, and Through-Composed

**In plain words:**
- **Variation** — the same idea, changed.
- **Recapitulation** — the return of earlier material, usually near the end, in a form that feels like arrival.
- **Through-composed** — music with no repeated sections at all. Each part is new.

**Why it matters:** Recognition plus change is the engine of musical pleasure. You hear something familiar (recognition), and it's different (surprise), and both happen at once. That double feeling is what people mean when they say a piece "develops."

**The LLM trap:** Two opposite failures, and it manages both:

1. **Never returns** — through-composed by accident. Every section is new material, which *feels* varied but leaves nothing to hold on to.
2. **Returns identical** — copy-paste repetition, which is the safe choice in the other direction.

Both are the model avoiding the hard decision: **what changed, and why.**

> **Important:** *Through-composed* is a legitimate form, not an insult. Your `ai_agent.abc` technically qualifies. The fault isn't that it never repeats — it's that it's through-composed **without development**, like a novel with no recurring characters.

**What to instruct instead:**
> *"Every major idea must appear at least twice, and no two appearances may be identical. Specify what changes each time: register, texture, harmony, or instrumentation."*

---

# Tier 3 — The specialist vocabulary

These are the words analysts use, and the ones that will make an expert sit up.

---

## 11. Orchestration and Scoring

**In plain words:** **Orchestration** is deciding which instrument carries which line. **Scoring** is the same decision written down. **Instrumentation** is just the list of instruments — not the same thing.

**Why it matters:** Entries and exits *are* the arrangement. A piece where every instrument plays from bar one to the end has no arrangement — it has a roster. The moment an instrument enters or leaves is a structural event, and it's often more powerful than anything the notes do.

**The LLM trap:** It assigns everything at once and never changes it. From a text prompt, a static roster is the default: all described instruments, present throughout. Nobody told it that an instrument *not* playing is a decision.

**What to instruct instead:**
> *"For every instrument, state its entry bar, exit bar, and what it carries. No instrument may be present from bar one to the last bar unless it is the lead."*

---

## 12. Prosody and Text-Setting

**In plain words:** How the words sit on the notes. Good prosody means stressed syllables land on strong beats, the melody rises and falls with the sense of the line, and the length of a phrase matches the length of a line of text.

**Why it matters:** Bad prosody makes a singer sound like they're fighting the tune — every line slightly rushed or stretched. Good prosody makes the words feel inevitable, as if the melody could not have been written any other way.

**The LLM trap:** It generates melody **without reference to syllables**. Worse in Arabic: the model has to *infer* syllable weight from diacritics, and there is no research showing it does that reliably. It ends up producing a melody that fits the *mood* of the text and not the *shape* of the text.

> **Melisma** is the related term: many notes sung on one syllable. It's central to Arabic singing — but it has to be deliberate. Uniform melisma on every syllable is not ornament; it's a refusal to set the text.

**What to instruct instead:**
> *"Syllabify the text in code before writing any melody. One note per syllable unless melisma is explicitly marked. Stressed syllables on strong beats. Line endings must land on phrase endings."*

---

## 13. Ornamentation

**In plain words:** Decoration — grace notes, runs, trills, extra notes around a main one.

**Why it matters:** Ornament is expressive when it **marks a moment**. It says "pay attention here." The same ornament applied everywhere says nothing at all.

**The LLM trap:** Either none at all (flat), or applied uniformly across the piece (wallpaper). It cannot tell which moments deserve decoration, because deciding that requires knowing which moment is the important one — the same missing judgement as the hook and the climax.

**What to instruct instead:**
> *"Ornament only at the climax and at phrase endings. No ornament in the first section. Mark each ornament and state what it is emphasizing."*

---

## 14. Form/Label Mismatch

**In plain words:** The section names promise something the notes don't deliver. A section labelled "chorus" that never comes back is a false label.

**Why it matters:** A label is a **contract with the listener**. "Verse" means "this material will return." "Chorus" means "this is the important one." When the notes don't honour the label, the listener's map is wrong, and they feel lost without knowing why.

**The LLM trap:** It labels sections **by convention** — because that's what scores look like — while writing through-composed material. The labels are correct in form and false in content. This is a *provable* fault: you can check it mechanically.

`ai_agent.abc` does exactly this. Three sections marked "verse." The material never returns between them. The score's own map is lying.

**What to instruct instead:**
> *"If a section is labelled 'chorus', its material must return. If the material does not return, it must not be labelled 'chorus'."*

---

## 15. The Arabic Vocabulary

**In plain words:**

| Term | Meaning |
|---|---|
| **Qaṣīda** (قصيدة) | A song built on a classical poem, usually through-composed, sung by a soloist |
| **Mazhab** (مذهب) | The refrain in Arabic song form — the closest thing to a chorus |
| **Qarār** (قرار) | The low tonic register; returning to it is a structural event |
| **Jins** (جنس) | The small scale-cell a maqam is built from |
| **'Arūḍ** (عروض) | The metre of a classical Arabic poem |
| **Taqtī'** (تقطيع) | Scanning a line to extract its long/short pattern |
| **Tarab** (طرب) | The state a performance is supposed to induce — not a mood, an effect |

**Why it matters:** Naming the form changes the architecture. A **qaṣīda** is legitimately through-composed, and its engine is *intensification* — returning to a line and stretching it further each time. A song with a **mazhab** is refrain-based, and its engine is *recognition*. These are two different machines. Choosing the wrong one produces the wrong shape, no matter how good the notes are.

**The LLM trap:** It defaults to the Western verse–chorus because that's the majority of its training data. And it treats **tarab as a mood adjective** — something to sprinkle on the prompt — when it is actually a performance *goal*: the listener is supposed to be moved into a state. You cannot achieve tarab by describing it; you achieve it by building and delaying and returning until the room breaks.

**What to instruct instead:**
> *"State the form explicitly: qaṣīda, or song-with-mazhab, or a hybrid of both. If qaṣīda, development must come from intensification and ornament, not from a chorus. If mazhab, name the refrain bars and require them to return."*

---

# Quick reference

| # | Term | The one-line test |
|---|---|---|
| 1 | Texture | Does the density change between sections? |
| 2 | Register / Tessitura | Does the ending sit higher or lower than the start? |
| 3 | Dynamics | Is there any place that is louder or softer than its neighbours? |
| 4 | Phrasing | Does the lead voice ever stop for a full bar? |
| 5 | Hook | Can you hum one idea after one listen? |
| 6 | Cadence | Does each phrase end deliberately, and differently? |
| 7 | Harmonic rhythm | Do the chords ever change at a different rate? |
| 8 | Counterpoint | Does the second part have a line of its own? |
| 9 | Climax | Can you point at the peak? |
| 10 | Variation | Does something return — and is it changed? |
| 11 | Orchestration | Does any instrument enter or leave? |
| 12 | Prosody | Does one note fit one syllable? |
| 13 | Ornamentation | Is decoration saved for specific moments? |
| 14 | Form/label | Do the labels match what the notes do? |
| 15 | Arabic form | Is the form named — qaṣīda or mazhab? |

---

# The five that catch almost everything

If you only ever check five things, check these:

1. **Does the lead voice ever stop?** (Phrasing) — catches the spreadsheet.
2. **Does the height change?** (Tessitura) — catches the flat line.
3. **Does anything return, changed?** (Variation) — catches both the amnesiac and the photocopy.
4. **Does the accompaniment have its own line?** (Counterpoint) — catches the drone.
5. **Can you point at the peak?** (Climax) — catches the piece that never decided anything.

Together, those five will separate a composed score from a generated one faster than any other test — and you can run them in under a minute, with no music education at all.
