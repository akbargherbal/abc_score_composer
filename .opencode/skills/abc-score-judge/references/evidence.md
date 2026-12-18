# Evidence and the charter

Adapted for this project from patterns in the external
`music-composition-skills` repo. We took the way it guards its judgments, not
its numeric checklists.

## Three separate answers

Keep these apart; never merge them into one score:

1. **Delivery / brief** — did the mechanical work pass, and did the score do
   what the brief plainly asked? (Usually already in `report.json`.)
2. **Generic tells** — does the score show the machine defaults this project
   already knows: same rhythm every line, scale walk, no breath, copied
   chorus, silent or droning instrument, no memory point?
3. **Ear / render** — how it actually sounds, especially with the LoRA. This is
   untested until the owner listens or a render is heard.

A score can follow every rule and still sound like nobody chose anything. That
is the gap this judge exists to name.

## Evidence levels

State the level when a claim rests on thin ground:

- **Score fact** — counted or seen in the files. Give the range. Check the
  main score itself, not only the validation copy or report.
- **Likely ear** — a prediction from score shape and craft knowledge. Say
  "probably" or "likely".
- **Needs ear** — voice, pronunciation, tuning, timbre, mix, and how the seed
  steers Yue2/LoRA.

Where a claim comes from a rule, know what kind of rule it is:

- measured on the owner's liked scores or the four reference takes (still
  small: n = 4; descriptive only);
- a project craft report;
- a general craft idea (often Western pop, not Arabic music);
- your own taste. Label it as opinion.

Do not reuse the generator's own definition to prove the generator right. If a
measurement looks off, ask whether it measures the thing you are claiming.

## Choice or default

A deviation is not a fault by itself. Ask: did the writer choose this, and does
it serve the song? A drone can be intentional; a literal chorus return can be
the form; an unusual line length can carry the words. The fault is the hidden
default, not the unusual choice.

If the brief or arrangement gives a reason, record it. If one is missing, say
"looks like a default" rather than "wrong".

## What not to borrow from the external library

- Its 20-point self-check and 14 AI-tell count as pass/fail gates.
- Its hard Western-pop limits (leap sizes, sections must break 8 bars, energy
  must descend, chord rules).
- One overall compliance score.
- Its audio/mix/synth/style-library rules that cannot be read from a score.

The project charter: code owns counting and memory; the mind owns rhetoric.
Any number shown before writing becomes a target the composer chases. The same
numbers after the score are a mirror for the owner. This judge is that mirror.

## Comparing with a reference

In compare mode, the reference `y` is a ceiling for inspiration, not a
mandatory form. Do not turn its bars, notes or statistics into targets for the
composer. Treat `y` as evidence of a musical direction; compare traits in plain
words. When a difference could be a SheetSage2 mistake, say so before blaming
the composing skill.
