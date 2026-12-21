# How a song is made

A short view of one normal run: from the owner's words to the delivered zip.
Every song gets its own folder. Four helpers make the song, and each has one
job.

| Helper | Job | Writes music? |
|---|---|---|
| Song agent (manager) | Creates the folder, starts the others, checks the result, answers the owner | No |
| Interpreter | Reads the pasted words and style, measures the text, writes the brief | No |
| Composer | Plans the form, writes the melody and second voice, packs the song | Yes |
| Python tools | Count, expand, format, check and package | No |

The manager never edits the words. The composer never reads the raw paste; it
works from the brief and the saved words. The tools choose nothing musical.

## Stages

1. **Receive the words.** The manager saves the owner's paste exactly as sent,
   without retyping. The interpreter splits the style notes from the lyrics,
   scans the lines, counts syllables and letters, and estimates the room
   needed. It chooses a key, a maqam (a melodic mode), a meter and a tempo
   inside the owner's limits. Anything assumed is written down with a reason.

2. **Write the brief.** The interpreter lists the song's length, the lines,
   the one-sentence idea, every style word (kept, adapted, placed or dropped),
   and the musical targets. Then the manager checks the brief. If it is
   incomplete, the interpreter gets one retry.

3. **Plan the shape.** The composer picks sections (intro, verses, chorus,
   outro), bars per line and resting space. It must stay inside the owner's
   time and tempo range. Making a line shorter needs a recorded reason.
   Options come from a table; the table picks no default.

4. **Write the melody.** The composer writes rhythm cells and pitches for each
   line. A syllable can carry one note or a small group of notes (a melisma).
   Words, stress and style guide the choice. The composer also writes the
   second voice: a short motif and an answer, with rules for where each plays.

5. **Build the score.** Tools expand those choices into two-voice sheet music
   in ABC text format. They check bar sums, syllable counts and pitch spelling.
   They add no notes of their own.

6. **Inspect and review.** Mechanical checks run on the score. An audit prints
   hard facts and soft advice. A report called the mirror shows what the music
   does to each word: where notes repeat, stretch or rush. The composer fixes
   hard errors and answers the report's questions. Style, craft and advice rows
   are reports, not gates.

7. **Deliver.** The composer packages the files into `out.zip`: the words,
   brief, plan, melody data, score, reports and a hash for every file. The
   manager checks the zip again, outside the composer. An independent judge
   reads the finished package and writes `judge.md`. The run is marked done,
   and the owner gets one short reply with the absolute path to `out.zip`.

Only mechanical faults block delivery. The judge and the advice rows describe
quality; they never change or stop a finished song.
