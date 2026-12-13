# Why your AI writes credible but forgettable ABC scores

**As of December 2026** · Based on 15 sources checked

## The short answer

Your score is not failing because the model cannot count bars or spell a scale. Your tools already solved that. It is failing because the model writes the safest possible next note, and nothing in the loop ever chooses between alternatives. The result is a melody that walks up and down the scale in small steps, almost never repeats a note, almost never leaps, and rarely stops — the musical equivalent of someone speaking in a flat monotone. The LoRA alone is a repeatable 7.5/10; the score is supposed to lift that by a point or two, but instead it drags the render down to roughly 6–6.5/10. The single best next step is to add a choosing step: generate several short candidates, measure them with the rulers you already have, and keep the one with a real shape. That is a setup fix, not a model upgrade.

## What I looked at

You want lyrics plus a style prompt to become an ABC score, and that score to seed Yue2 with your `arabmaqamrock-blend-yue2-lora`. Your skill v0.3.7 runs a sensible pipeline: brief, shape, form plan, lyric scan, `fill.json`, compile, inspect. The deterministic tools handle bar sums, syllable counts, maqam spelling and MIDI validation. That is the right architecture.

The example is `baghdad_score`: D minor / Nahawand, 4/4, 92 BPM, two voices, **96 musical bars** (97 in the file with the native stop bar). It compiles, passes all nine craft tests, lifts the chorus by five semitones, and puts the climax at bar 47. That is real progress. The score is valid, and the structure is not random.

Two assumptions: the model is a current frontier model, and the score is a **seed** added to the LoRA, not a finished track. The LoRA alone is the repeatable 7.5/10 baseline; the score is supposed to lift that, not replace it. I also treated the earlier report as a lead, not a source. I checked its citations; the ones I use here are real. But its emphasis is off for your case: it spends most of its space on counting and tokenization, which your tools have largely solved, and it says 104 bars when the score is 96. The bigger miss is that it does not measure the melody's shape — which is exactly where your ear is reacting.

## What's going wrong

### 1. The model takes the safest melodic path
**Status:** Built in · **Confidence:** High

**What's happening:** Imagine walking down a dark hallway with one hand on the wall. The next safe step is always the nearest one. A language model picks the most likely next note, and in melody the most likely move is a small step. It also avoids repeated notes and silence, because those can feel like "nothing is happening." The result is a tune that moves, but never *goes* anywhere.

**How it shows up in your task:** I measured the vocal line in `09_song.abc`. There are 418 sung notes and 395 moves between them. About **97 of every 100 moves are a whole step or less**. Only about **3 in 100 are leaps**. Only about **6 in 100 repeat the same pitch**. Your own reference file says steps should be at most about 69 in 100, repeats at least about 25 in 100, and rests at least about 23 in 100; this score sits at about 16 in 100 rests. On the three numbers that make a melody feel human, it is far outside the range of the music you already like.

**What the evidence says:** Zhou et al. (ISMIR 2024) found GPT-4's generated music was valid but had "repetitive and simple rhythm without enough progression and variation." Kader et al. (2026) found that most model outputs fell into no recognizable style category — generic. A 2025–2026 paper on **typicality bias** explains the mechanism: human raters reward familiar answers, so aligned models learn to produce the most typical answer, which collapses variety. This is not a one-time prompt mistake. It is the default.

### 2. Nothing in the loop chooses
**Status:** Setup · **Confidence:** High

**What's happening:** Think of a writer who produces a draft and never deletes a sentence. Your skill generates, measures, and patches. It never says "this bar is weaker than that one; throw it away." The composer writes the whole `fill.json` in one pass, and the three revision passes fix named failures. There is no shortlist, no comparison, no ear.

**How it shows up in your task:** The craft report is a report card, not a steering wheel. All nine tests pass, and the score still sounds flat. Your own research puts it best: "A script generates. A musician chooses. The gap is that nobody is choosing." The model is doing the generating; the choosing is missing.

**What the evidence says:** Zhou et al. (2024) argue that asking a model to produce a whole well-formed piece in one step is unreasonable, and that even human composers struggle with one-step instructions. NotaGen (2025) and CoComposer (2025) both add a judge after generation — a learned score or an audio model — to pick the better output. Best-of-N selection is standard in code generation; it is younger in music, but the principle is the same.

### 3. The checks can see the problem, but they don't use it
**Status:** Setup · **Confidence:** High

**What's happening:** Picture a car with a dashboard full of warning lights and no connection to the steering. Your `metrics.md` already defines the right numbers: step share, leap share, repeat share, rest share. But they are printed only with `--reviewer` and explicitly "never gate a score." The one hard variation gate counts different bar rhythms, not pitches. A copied bar counts once, and a narrow melody can still pass.

**How it shows up in your task:** The score passes variation at 0.48 against a 0.28 target, but the gate is **pitch-blind**: it sees that the bar rhythms differ, not that the tune is a scale walk. The reference bands would have flagged it instantly: steps 0.97 against a maximum of 0.69, repeats 0.06 against a minimum of 0.25, rests 0.16 against a minimum of 0.23. Also, the `ins_under_vocal` target is 0.5 while your reference band says 0.23, so that gate is looser than the music you like. The loop is measuring the right things and then ignoring them.

**What the evidence says:** This is mostly internal evidence, and it is the strongest kind for your case: your own files contain both the failure and the ruler that would catch it. Kader et al. (2026) support the general point: automatic metrics can be "satisfied trivially" by output that human listeners find unrecognizable.

### 4. The form and accompaniment are set up to copy and drone
**Status:** Setup · **Confidence:** High

**What's happening:** Imagine photocopying the chorus and hiring a backing band that holds one note. The shape file pre-commits the second chorus to copy the first (`copy_from: "chorus"`, `tag_from_bar: 5`). The instrumental line is silent for 61 of 97 bars, and in the chorus it plays a literal D pedal — the same note over and over. That is your own "Photocopy" and "Drone" pitfalls, written into the plan before the model plays a note.

**How it shows up in your task:** `03_shape.json` says chorus 2 copies chorus from bar 5; `09_song.abc` shows `D,16` and `D,2D,2D,2D,2D,8` in the chorus instrument. 61 of 97 instrumental bars are `Z` (silent). The vocal lines fit 14–15 syllables into four bars, and the melisma target is 1.2 — barely above one note per syllable. So the setting is almost syllabic: every syllable gets roughly the same weight, and the poem's long/short pattern is not audible. That is likely why the lyrics feel "out of sync" even when the syllable count is correct. Because the words are forced onto notes that do not follow the poem's stress, the singer is pushed into wrong pronunciations — the part the LoRA alone usually gets right; the score is overriding it. The line endings are also mixed (some rest, some on the tonic, some on the fifth), so the strong `-mi` rhyme never becomes a musical signal.

**What the evidence says:** Your own `good_music_vs_mediocre_music.md` names these exact failures and explains why they happen: copying is easy, transforming is a decision; a held note is always "correct," so it is the safest choice. Research on structure in symbolic music makes the same point: repetition without transformation is not development. This is not an LLM limitation; it is a plan limitation.

## Can it be fixed?

| Cause | Can it be solved? | The way around it |
|---|---|---|
| **Safest melodic path** | Built in: work around it | Ask for specific gestures — one leap, one repeated note, one silence per phrase — and generate several candidates so the safe one is not the only one. |
| **No choosing step** | Setup: fix now | Add best-of-N: 4–6 short candidates, score with the measurements you already have, listen to the top two. |
| **Blind checks** | Setup: fix now | Use the reference bands to **rank** candidates, not just report on them. Add a pitch-aware motif/return check. Keep hard gates for validity. |
| **Copy/drone form** | Setup: fix now | Remove `copy_from` for the last chorus or require a new tail; require the instrument to answer in at least some bars; stop forcing 14-syllable lines into four bars. |

**Overall verdict:** The built-in part — the model's pull toward the safest next note — will not disappear. But you do not need it to. A composer's *choosing* can be built around it. The other three causes are setup, and you can fix them this week because the measurements already exist. The model does not need to become a better composer; the loop needs to become a chooser.

## Best ways forward

### Option A: Quick win — best-of-five with the ruler you already have (1–2 days)
**What to change:** Keep the current composer. Before writing the full 96 bars, ask for **five different two-bar hooks** for the chorus line — same syllables, same maqam. Run the inspector on each short sketch, or a simpler scorer that counts steps, leaps, repeats, rests and whether the hook returns with a changed tail. Keep the top two, listen, and pick one. Then expand that hook into the sections.

**What you gain:** Immediate variance, and a direct test of whether the model *can* write a hook when asked. If all five sound the same, that is useful information too.

**Cost/risk:** A small script to batch the calls and score the sketches. The model may produce five near-identical hooks; that would confirm the typicality problem.

**Who can do it:** You, plus a developer for the batch script.

### Option B: Proper redesign — hook first, then variations (1–2 weeks)
**What to change:** Split the composer into four stages:

1. **Hook agent:** two bars, and it must include a leap, a repeated note, and a rest.
2. **Section skeletons:** each section is the same cell with a new tail or a new height.
3. **Rhythm assignment:** code takes the rhythm from `rhythm_menu.py`, not from the model.
4. **Selection:** render three to five candidates and pick by ear plus score.

**What you gain:** It attacks causes 1–3 at once. Each stage is small, so the model is not holding the whole song in its head.

**Cost/risk:** Schema and orchestration changes. But the pieces already exist: `rhythm_menu.py`, `compile_abc.py`, the inspector.

**Who can do it:** A developer, with you judging the final two.

### Option C: Rethink — write the seed, not the song (2–4 weeks)
**What to change:** Stop asking for a full two-voice arrangement. Ask for a **monophonic lead sheet**: 8–16 bars, one hook plus two variations, clear prosody. Let Yue2 and the LoRA do the arrangement. If that works, the next step is a parametric generator.

**What you gain:** It plays to the model's strength, matches the seed use-case, and is much easier to judge. YuE2's own 2026 paper reports that symbolic planning improves expert preference, so a clean lead may condition the model better than a bloated arrangement.

**Cost/risk:** You lose direct control of the counter-line. The LoRA may or may not fill it well. But the current counter-line is mostly silence and a pedal, so there is not much to lose.

**Who can do it:** You.

**Recommended next step:** Run the one-hour test on the existing chorus line. Generate five two-bar hooks with the same lyrics and brief, score each with the existing inspector, and listen. Compare on one question — "can you hum it after one listen?" — and on the three numbers (leaps, repeats, rests). If one hook clearly wins, wire best-of-N into the skill. That is a cheap test with a real answer.

**Before:** model writes one 96-bar fill → tools check validity → patch failed bars → ship.

**After:** model writes five short hooks → code ranks shape and prosody → you hear the top two → model expands the winner → tools check validity → ship.

## What the community is doing

- **Best-of-N / candidate selection** — generate several answers, score them, keep the best. **Well-established** in software; **promising but young** in music. NotaGen uses a learned judge; CoComposer uses an audio model.
- **Learned judges and preference training** — train or use a model to score musicality. **Promising but young.** CLaMP-DPO and AudioBox-Aesthetics are the current examples; the judge is only as good as its training taste.
- **Motif-first, plan-then-fill** — decide the hook and the form before filling in notes. **Well-established** in symbolic music research. Your skill already has a version of this; it just does not enforce the hook.
- **Prosody-first and corpus rhythm** — let the words and real bar shapes drive the rhythm. **Well-established** in lyric-to-melody work (ReLyMe, CSL-L2M, SongComposer). Your `rhythm_menu.py` is the right idea, but it is optional.
- **Diversity prompting** — ask the model for several options instead of one. **Promising but young.** The "verbalized sampling" work shows a simple prompt can reduce mode collapse.
- **Audio-in-the-loop** — render and listen during revision. **Emerging.** Still rare for ABC pipelines.
- **Active debate:** one flexible agent versus a fixed workflow. AI labs increasingly lean toward fixed workflows for reliability. Your skill is already a workflow; the missing piece is a selection stage, not more agents.

## What I'm not sure about

- **The reference bands are provisional.** They come from four transcriptions. The direction is clear, but the exact cutoffs for qaṣīda may need adjusting.
- **The LoRA may not reward a "better" score.** ABC conditioning in Yue2 is new. You need an A/B render: same lyrics, current score versus selected score, and your ear.
- **The model may not reliably produce leaps and repeats when asked.** It may need examples from your 177 liked scores.
- **Arabic prosody is unstudied.** Your tools compute it, but we do not know how much the model actually uses the computed skeleton.
- **The melisma target of 1.2 may be wrong for this style.** A qaṣīda may want more stretching, or less. The current setting is almost syllabic, which flattens the words.
- **The score's range is wide, but the motion is narrow.** It spans about 29 semitones because the outro drops low, yet most moves are still small steps. Range is not the problem.
- **The earlier report's "104 bars" is wrong.** The score is 96 musical bars, 97 in the file with the stop bar. Its counting and tokenization points are real, but they are secondary for this score.

## Sources

### Research and lab sources
- **Zhou et al., "Can LLMs 'Reason' in Music?"** ISMIR 2024, arXiv:2407.21531 — knowledge/application gap; one-shot composition is unreasonable; GPT-4 output is repetitive and simple.
- **Kader et al., "Exploring LLMs for South Asian Music Understanding and Generation,"** 2026, arXiv:2606.05522 — 33 models; 95% genre accuracy but 40% style accuracy; syntax and style are essentially uncorrelated; ChatMusician scores lowest across subtasks.
- **Kumar et al., "How Far Can Pretrained LLMs Go in Symbolic Music?"** 2026, arXiv:2601.22764 — small local errors can invalidate a sequence; musical meaning spans many measures.
- **Zhang et al., "ReLyMe,"** 2022, arXiv:2207.05688 — lyric–melody rules are strict but subtle; constraints during generation help alignment.
- **Chai & Wang, "CSL-L2M,"** 2024–2025, arXiv:2412.09887 — fine-grained lyric and musical controls; alignment-aware representation.
- **Ding et al., "SongComposer,"** 2024–2025, arXiv:2402.17645 — word-level lyric–melody tuples; training data is Chinese and English.
- **Wang et al., "NotaGen,"** 2025, arXiv:2502.18008 — CLaMP-DPO, a learned judge used for reinforcement learning.
- **Xing et al., "CoComposer,"** 2025, arXiv:2509.00132 — multi-agent composition; AudioBox-Aesthetics as a judge; MusicLM still produces better music.
- **Zhang et al., "Verbalized Sampling,"** 2025–2026, arXiv:2510.01171 — typicality bias causes mode collapse; a training-free prompt can restore variety.
- **"Exploring Tokenization Methods for Multitrack Sheet Music,"** 2024, arXiv:2410.17584 — bar-stream patching scores higher than BPE on a music-similarity measure (0.9781 versus 0.9687).
- **"YuE2: Unifying Symbolic and Audio Music Generation at Frontier Quality,"** 2026, arXiv:2609.33757 — symbolic planning improves expert preference.
- **Zhao et al., "ABC-Eval,"** 2025, arXiv:2509.23350 — the gap between music theory knowledge and practical symbolic reasoning.

### Documentation
- **Your skill v0.3.7** — `SKILL.md`, `references/metrics.md`, `references/blueprint_schema.md`, `agents/composer.md`, `10_craft.json`, `03_shape.json`, `09_song.abc`.
- **Your preliminary research** — `llm_abc_from_lyrics_research.md`, `good_music_vs_mediocre_music.md`, `music_terms_for_abc_evaluation.md`.
- **Your example output** — `baghdad_score`.

### Community and anecdotal
- **Your 37 releases and session notes** — empirical evidence of what fails: counting, generic output, revision-loop burnout.

## Words I used

| Term | Plain meaning |
|---|---|
| **ABC notation** | A text-based music format: letters are pitches, numbers are lengths. |
| **LoRA** | A small add-on that specializes a base AI model for one style. |
| **Maqam / Nahawand** | The Arabic modal system; Nahawand is close to natural minor. |
| **Craft gates** | The skill's hard checks: phrasing, height, variation, counterpoint, climax. |
| **Seed / conditioning** | The score you give Yue2 to steer what it generates. |
| **Best-of-N** | Generate several answers, score them, and keep the best one. |
