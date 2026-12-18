# Comparing y (desired) and y' (candidate)

`y` is a reference score we admire — often a SheetSage2 transcription of a good
render made from the same words, prompt and style. `y'` is what our AI agents
actually wrote.

## Before comparing: identity check

A reference is only a reference for the same song. Before opening the lenses:

- Match the candidate's `lyrics.txt` / `brief.json` with the reference's track
  ID, dataset row, source metadata or lyrics.
- A SheetSage2 ABC often has no lyrics; record its source identity (track ID,
  dataset row, filename plus owner confirmation) instead of assuming it matches
  the candidate's words.
- Check the same maqam/mode, language and style family. If they differ, stop and
  write a short note: the comparison is void and why. Do not list gaps between
  two different songs.
- If identity is unknown, mark the comparison unverified and say what would
  confirm it; do not claim same-song causes.

## What `y` is for

- It shows a **musical direction and quality**: melodic shape, breath, motion,
  how the instrument behaves, how sections contrast, how endings land.
- It is **not a template**. Do not say "copy bar 12" or "match 96 bars".
- It may contain **transcription noise**: wrong octaves, odd rhythms, missing
  lyrics, impossible leaps, split words from automatic transcription. Mark a
  trait as "probable artifact" when it looks like a transcriber mistake, not a
  target.
- It has only the ABC file (often no lyrics, brief, or report). State which
  lenses are weaker because of that.

## The comparison lenses

Use the same measure definitions on both sides. Never compare a whole-song
number on one side with a section number on the other.

### 1. Words and breath

- Line breaks, inner rests, breath room, syllable density, long holds.
- Heavy/light syllables and rhyme landing.
- Syllable split quality (Arabic long vowels chopped?).
- Are lyrics on the notes (`w:` lines) in the main score?

### 2. Melody: motion and memory

- Step/leap/repeat mix, direction, range and center.
- Short motif returning changed; phrase endings; contour variety.
- Peak placement, chorus height, repeated shape, scale walks.
- Long/short note mix inside phrases.

### 3. Rhythm and time

- Bar rhythm variety, syncopation, onsets per beat.
- How long notes and rests shape the phrase, not just how many notes.
- Is the rhythm a breathing line or a mechanical grid?

### 4. Form and contrast

- Section order, lengths, proportion.
- What changes between verse and chorus, first and second chorus.
- Instrument entry/exit, interludes, intro/outro jobs.
- Does energy ever drop or thin out?

### 5. Second voice

- When the instrument speaks: under the voice, between lines, alone.
- Does it answer with a motif, drone, scale runs, or repetition?
- Register, independence, and rests. Does it have its own tune?
- Remember: a drone or call-and-response can be a deliberate Arabic choice.

### 6. Maqam, pitch grammar and words fit

- Degree movement and cadence notes; stable vs wandering.
- Ornaments, quarter-tone notation, microtonal intent.
- Stress/rhyme support.
- Be humble: the project has no full Arabic theory reference; label as
  hypothesis.

## How to phrase a difference

For each important difference say:

- **y does:** <observable trait with bar range> [tag]
- **y' does:** <observable trait with bar range> [tag]
- **Why it matters to the ear:** <one plain sentence> [likely ear]
- **Confidence:** score fact / likely ear / needs ear

Prefer concrete bar references over adjectives. "`y` leaps a fifth at bars
18–20 and then repeats a note twice; `y'` walks by steps through the same line"
is useful. "`y'` is boring" is not.

## Rank before writing

Keep the top 3–5 differences by ear impact. A long list buries the point. If
`y'` has a strength the reference lacks, say so; not every difference is a
failure.
