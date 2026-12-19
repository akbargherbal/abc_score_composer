# Open questions: going through the report bit by bit

This is the agenda for the `research` branch. It is not a plan and not a
commitment. Each block names what the report claims, the assumption underneath,
the question to put to the owner, and what would change the conclusion. The
owner can take them in any order.

Use `research/CONTEXT.md` first, then `research/REPORT.md` for the argument,
then this page for the discussion.

**Latest (2026-12-19):** the v0.3.15 assessment is in
`research/FACTS_0.3.15.md` (mechanical M01–M09, quality Q01–Q10, design facts
D01–D06, reference measurement table, external library review, §7 dataset
example method with SheetSage2 caveat and first pattern card, update rules). It
is the evidence base for the next repair plan, not the plan. The three-model
feedback intersection is `research/FEEDBACK_0.3.15.md`; context is
`research/CONTEXT.md` §13. Packages are saved in `research/v0315_output/`;
§8 maps dataset witness candidates (rows 2/23/26/38) to the three agents'
shortfalls. The design questions for the next release were answered on
2026-12-19; `research/FACTS_0.3.15.md` §9 holds the ten 0.3.16 decisions
(cards plus judge, mechanical then quality, behavior not reference, Q01–Q10
scope, release 0.3.16). Items 1–11 below remain the wider report agenda.

**Next session:** trace one matching package step by step through
`research/WORKFLOW_0.3.13.md` to study why the AI agent cannot write a
high-quality score. Use the real matching case study
`research/redo_982e3dca/` (`FINDINGS.md`, `diff_deepseek.md`,
`diff_nvidia.md`; DeepSeek is the default trace candidate, Nvidia Ultra is
available for comparison) against reference `y` at
`research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`. The archived reports
in `research/archive/retracted_compare_v0.3.13/` are retracted and must not be
cited as evidence. Items 2–11 below remain the wider
report agenda from earlier sessions. This page remains the report's own
agenda.

---

## 1. The short answer: why does the score drag the LoRA down?

**Report says:** the LoRA alone is a repeatable 7.5/10; the score is supposed to
lift that by a point or two, but the AI-written score lands around 6–6.5/10.
The lyrics feel out of sync, and the score forces wrong pronunciation. The score
is not merely average; it is subtracting from the baseline.

**Assumption:** the score is the variable that changes the render, and a
better-shaped, better-aligned score will at least return the LoRA to its 7.5
baseline and ideally push it higher.

**Ask:** when you compare a LoRA-only track to a LoRA+score track, is the drop
mainly in pronunciation, timing, or the melody itself? Which one would you fix
first?

**Would change the conclusion:** if the drop is mostly pronunciation, the
problem is the syllable-to-note setting, not the melodic shape. If it is mostly
timing, the problem is the rhythm/prosody handoff. If it is the melody, the
report's four causes stand. If the LoRA-only output is not a stable 7.5 at all,
the baseline needs re-measuring before the comparison means anything.

---

## 2. Cause 1: the safest melodic path

**Report says:** the vocal line is about 97% steps, 3% leaps, 6% repeats, 16%
rests. That is a scale walk.

**Assumption:** the owner's ear reacts to the *shape* of the line — the lack of
leaps, repeats and silence — more than to the notes themselves.

**Ask:** which moments in `baghdad_score` feel dead to you? Is it the whole
line, the chorus, or specific bars? Can you point to one bar that feels alive in
a Suno/LoRA track, and one that feels dead here?

**Would change the conclusion:** if the owner cannot hear the difference between
a step and a leap, the report's vocabulary is wrong for the owner, even if the
numbers are right. We would need a different way to describe the problem.

---

## 3. Cause 2: nothing chooses — is this E6?

**Report says:** the loop generates and checks, but never chooses. Best-of-N
would add the missing step.

**Assumption:** the project's existing E6 concept is the right frame, and the
report's Option A is a version of E6.

**Ask:** E6 was declared out of scope for 0.3.0. Do you want to reopen it now,
or is the report missing why it was deferred? What would "selection" mean for a
seed, as opposed to a finished song?

**Would change the conclusion:** if E6 was deferred because the brief/shape
experiments (E1/E2) had not yet shown a difference, the branch should check
whether those experiments have since produced evidence. Selection may be
premature if the material is still the bottleneck.

---

## 4. Cause 3: the checks see the problem but do not use it

**Report says:** the step/leap/repeat/rest bands are advisory; the variation
gate is pitch-blind; a narrow melody passes 9/9.

**Assumption:** the bands are a valid diagnosis of "dead," not just a Western
pop preference.

**Ask:** are the reference bands descriptive of the music you actually like, or
are they an artefact of four SheetSage2 transcriptions? Which of the four
numbers (steps, leaps, repeats, rests) would you trust your ear on?

**Would change the conclusion:** if the owner's liked scores also sit near 97%
steps, the band is wrong for this style and the report's main evidence weakens.
The branch should re-measure the 177 liked scores and the four favourites before
treating the gap as a failure.

---

## 5. Cause 4: the form and accompaniment copy and drone

**Report says:** `chorus_2` copies `chorus`; the instrument is silent for 61/97
bars and holds a D pedal in the chorus; 14–15 syllables are compressed into four
bars.

**Assumption:** the copy and the pedal were defaults, not deliberate choices for
this poem.

**Ask:** was the `copy_from` intentional? Did you want the second chorus to be a
near-photocopy? Is the D pedal a style choice (a drone is common in some Arabic
music) or a fallback? What did you want the oud to do?

**Would change the conclusion:** if the owner wanted a drone and a literal
return, the report is wrong to call them failures. The issue would move to
whether the model can execute a *deliberate* drone and a *deliberate* return,
rather than whether they exist.

---

## 6. The seed use-case: full arrangement or monophonic lead?

**Report says:** Option C — write a monophonic lead sheet (8–16 bars, hook plus
two variations) and let Yue2/LoRA do the arrangement.

**Assumption:** the current two-voice arrangement is more than the seed needs,
and the extra voices give the model more chances to be generic.

**Ask:** what does Yue2 actually need from the score? Does it follow a lead
better than a two-voice arrangement? Have you tried seeding with a simpler score?
Would losing the counter-line feel like a loss, or a relief?

**Would change the conclusion:** if Yue2 needs the two voices to produce the
arrangement you want, Option C is a dead end. If it does not, Option C may be the
highest-payoff change in the report.

---

## 7. Lyrics and prosody: what does "out of sync" mean?

**Report says:** the melody gives every syllable roughly the same weight; the
poem's long/short pattern is not audible; the `-mi` rhyme does not become a
musical signal.

**Assumption:** the owner's "out of sync" is about stress and phrase shape, not
just syllable count.

**Ask:** when you say the lyrics feel out of sync, is it that the words land on
the wrong beats, that the wrong syllables are long, that the line endings do not
match the rhyme, or that the singer seems to run out of breath?

**Would change the conclusion:** if it is only syllable count, the existing scan
and intake are the right tools. If it is stress and quantity, the model needs a
prosody skeleton it cannot ignore, and the branch should look at `line_plan.py`
and `prosody_weight.py`.

---

## 8. The LoRA A/B: how do we know a "better" score renders better?

**Report says:** the score is a seed; a better-shaped score should give the LoRA
more to work with.

**Assumption:** the LoRA rewards musical shape in the ABC, not just correct
syntax.

**Ask:** can we run a controlled test — same lyrics, same style, two scores
(current vs selected), render both, and listen blind? What would count as a win?

**Would change the conclusion:** if the LoRA output is the same for both scores,
the score is not the bottleneck. The branch should move to the LoRA, the render
settings, or the style prompt.

---

## 9. The research gaps

**Report says:** the bands are n=4; Arabic prosody is unstudied; the model may
not produce leaps on request; the melisma target may be wrong.

**Assumption:** these are honest uncertainties, not reasons to stop.

**Ask:** which gap bothers you most? Do you want to close one with a small
experiment, or design around all of them?

**Would change the conclusion:** if the owner wants a single decisive experiment,
the branch should pick the one with the highest information value — likely the
LoRA A/B or the re-measurement of the 177 liked scores, not another prompt tweak.

---

## 10. The future: what would make this branch successful?

**Report says:** the model does not need to become a better composer; the loop
needs to become a chooser.

**Assumption:** the next meaningful shift is environmental (selection), not a
new model or a new gate.

**Ask:** if this branch produces one change to the project, what should it be?
A selection stage? A simpler seed format? A better prosody handoff? A decision
to stop tuning the model and tune the situation?

**Would change the conclusion:** if the owner wants the branch to remain pure
research with no implementation, the success condition is a clearer map of the
assumptions, not a feature.

---

## 11. v0.3.12: three models, one score shape

**Finding:** v0.3.12 is acceptable in quality and much cheaper in tokens, but
three different language models (Claude, DeepSeek, Nvidia) produced scores that
share the same first four instrumental bars, 80–91% of the instrument bars, the
same accompaniment patterns, the same form family and almost the same length
(292.5 / 295.4 / 292.8 s). The vocal notes differ, but even there the models
rewrote all 24 lines from the deterministic draft and still share most line
rhythm labels and cadences. Details: `research/sessions/2026-12-17.md`.
The SWOT of the current workflow is in
`docs/BUG_REPORTS/SWOT_0.3.12_workflow.md` (with the three run packages under
`docs/BUG_REPORTS/evidence/v0312_three_models/`).

**Assumption:** the sameness is not a model coincidence. It comes from the
0.3.12 default loop letting scripts fill the creative cells: `arrange.py`
(form, tempo trade), `sketch_melody.py` (melody draft), `author_fill.py`
(rhythm and note lengths), `write_ins.py` (second voice and interludes).

**Charter conflict:** `docs/ai_tools_principles.md` says tools may solve
counting, arithmetic, syntax and closed memory, not melody or rhetoric, and
names seizing creative choice (`مصادرة الاختيار الإبداعي`) as harmful. The token
saving is mostly in counting, formatting and validation — those can stay with
code. Removing automatic choices from the creative cells need not restore the
old token burn if the model writes only the smallest identity-carrying object
and the script expands and checks it.

**Ask:** which cell should return to the model first — the instrument voice,
the rhythm/note lengths, or the form/tempo defaults — and which cells stay
fully deterministic? The smallest test is one cell across the same three
models, measuring both similarity and token use.

**Would change the conclusion:** if freeing one cell makes the three scores
meaningfully different without a token jump, the boundary is about right and
the other cells can follow. If the scores stay similar after freeing them, the
cause is elsewhere (model distribution or constraints still in the loop). If
token use jumps back, the model is being asked to write too much instead of a
small choice.

---

## A note on order

The report's order is not the only order. The owner may want to start with the
thing they can hear (cause 1 or 4), the thing they can test (the LoRA A/B), or
the thing that reopens a settled decision (E6). Follow the owner's order. The
job is to keep the assumptions visible, not to march through the list.
