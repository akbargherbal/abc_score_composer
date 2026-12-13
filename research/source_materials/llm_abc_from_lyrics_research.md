# Why LLM Agents Write Valid but Mediocre ABC Scores From Lyrics

*Research notes, December 2026. Scope: composing a melody in ABC notation from lyrics plus a style prompt, with Antara's Classical Arabic poem as the running example.*

**How to read the confidence tags**

- **[Verified]**: directly supported by a source I read.
- **[Partly verified]**: sources support part of the claim; the rest is my reasoning.
- **[My inference]**: reasoning from what I read. No source tested it.

---

## TL;DR

1. **Valid and musical are different things.** In one 2026 study, models scored near 100% on "stays in the scale" and still failed to produce the requested style. Syntax correctness had essentially no relationship to musical quality. This explains your "valid but mediocre" observation. **[Verified]**
2. **The model knows music facts but does not apply them.** It can define an interval and still miscompute one in ABC. **[Verified]**
3. **ABC is a counting problem disguised as text.** Every bar must add up exactly, voices must stay in sync, and one slip can ruin a section. **[Partly verified]**
4. **Fitting words to notes is a craft with very little training data.** Aligned lyric and melody pairs are scarce, and the relationship is strict in some ways and loose in others. For Classical Arabic I found no direct study at all. **[Verified for general lyric-to-melody; Arabic is my inference]**
5. **Nobody has a good automatic "is it beautiful?" test.** So models and agents are rarely optimized for it. **[Verified]**
6. **Your Nahawand example is less of a microtone problem than I first guessed.** Nahawand can be played without quarter tones. The bigger gap is ornamentation, such as melisma and glides, which ABC only approximates. **[Verified]**
7. **What works best so far is splitting the job.** Let code handle the counting and the rules, and let the model make constrained musical choices. **[Partly verified; the pipeline in section 5 is my synthesis]**

---

## 1. The problem in one paragraph

Writing 3,000 tokens of text is easy for an LLM. Writing 3,000 tokens that (a) add up bar by bar, (b) stay in a mode, (c) land syllables on sensible beats, (d) shape a phrase with tension and release, and (e) sound good, all without ever hearing a note, is a different task. Length is not the obstacle. The obstacle is that the output must satisfy many exact constraints, and its quality can only be judged by ear and by cultural taste. Tooling fixes the first group of constraints (syntax, bar lengths). Nothing in a normal agent loop fixes the second group (shape, prosody, style, beauty).

---

## 2. Why it's hard, in plain English

### 2.1 "Valid" and "good" are almost unrelated

A recent benchmark on South Asian classical music asked 9 top LLMs to write ABC from lyrics. The strongest model produced the right *genre* about 95% of the time, but the right *specific style* only about 40% of the time. Models that scored 99–100% on scale adherence sometimes scored 0% on style accuracy. The correlation between ABC syntax accuracy and human-judged style was close to zero (r = −0.06). The authors also note that the automatic metrics can be "satisfied trivially" by output that human annotators found stylistically unrecognizable. **[Verified]** (Kader et al., 2026)

**In your example:** an agent can output a perfectly parseable `K:Dm` melody that stays inside D natural minor, and that tells you nothing about whether it sounds like a Nahawand *tarab* vocal line.

### 2.2 The model knows the facts but doesn't use them

An ISMIR 2024 study found that models could explain what ABC notation is and define musical concepts, yet failed to apply that knowledge in the task. In one example GPT-4 mistook a *duration digit* (`4`) for an *interval* ("a fourth apart") and the whole calculation went wrong. The authors compare this to the "reversal curse," where a model learns "A is B" but cannot use "B is A." **[Verified]** (Zhou et al., 2024)

ABC-Eval (2025) reports the same pattern at larger scale, describing a gap between LLMs' theoretical music knowledge and their practical symbolic reasoning. **[Verified]**

A related warning from the South Asian study: scaling up a model within one family gave almost no gain, and a reasoning-focused model was not better than a plain one. So "just use a bigger or smarter model" is not a safe fix. **[Verified]**

### 2.3 ABC is a counting task disguised as text

- Each bar has to add up exactly. In your SheetSage2 output, with `L:1/16` and `M:4/4`, the first vocal bar `z4 D2 D2 A2 A2 A2 z2` is 4+2+2+2+2+2+2 = 16 sixteenths. Change one `F2` to `F3` and the bar is silently 17/16 long. I tested a small checker (section 5) and it catches exactly this. **[My example, tested]**
- A paper adapting an LLM to ABC points out that small local errors can invalidate an entire sequence, while musical meaning spans many measures. **[Verified]** (Kumar et al., 2026)
- In the ISMIR study, several smaller models could not keep the right duration per measure. **[Verified]**
- Multiple voices make it worse. Your example interleaves a vocal voice and an instrumental voice, with rests such as `Z4|` in the idle voice. The model has to track bar counts per voice or the voices drift apart. ComposerX, a multi-agent composer, lists inter-voice alignment as a main limitation, blaming text LLMs' difficulty with polyphonic ABC. **[Verified]**
- Tokenization may add noise. Research on ABC tokenization found that how you split ABC into tokens changes output quality, and that plain subword (BPE) tokenization scored lower on a music-similarity measure than bar-aware alternatives. Results on BPE are mixed across studies, though. **[Partly verified]**

### 2.4 Fitting words to notes is a subtle craft with little data

Lyric-to-melody research describes the lyric/melody relationship as strict but weak: some alignment rules are firm (syllable count, stressed syllables, phrase endings) while the actual correlation is hard to learn. Aligned lyric-melody data is scarce, so end-to-end models tend to produce poor quality. **[Verified]** (CSL-L2M, ReLyMe, ROC)

Good prosody here means important words line up with important notes, and rising or falling pitch follows the words. **[Verified]** (REFFLY)

**In your example:**

- Every line of your poem ends in the same sound (`-mi`: *muḥallimi*, *al-jutthami*, *mudhammami*, *al-adlami*, *al-adhami*...). That strong rhyme is a built-in cadence signal at every line end. A good composer would use it, for example by resolving to the same pitch each time. **[My inference]**
- Classical Arabic with full diacritics has a precise syllable weight structure. A doubled consonant (*shadda*), as in مُحَلِّمٌ, closes the previous syllable and makes it heavy: *mu-ḥal-li-mun*. Meter and weight are rule-based and can be computed. An LLM seeing subword tokens has to *infer* them. Whether it does so reliably is unstudied as far as I could find. **[My inference]**
- The poem is in *al-Kāmil*, the same meter as Antara's Mu'allaqa. A source I found gives the poem's foot pattern in kamil. A fixed meter implies a natural long/short rhythm skeleton for each line. **[Verified for the meter of the Mu'allaqa; applying it to your exact lines is my inference]**

### 2.5 The model cannot hear

Ordinary agent loops can parse, render and check the score, but nobody listens. Human composers constantly revise by ear. Several systems try to imitate this with review and revision agents, or with an automated aesthetic scorer after the fact. **[Partly verified]** I did not find a study showing a live audio-listening loop for ABC agents. That absence is itself my best explanation for why "proper tooling" fixes validity but not beauty. **[My inference]**

### 2.6 Output tends toward generic and repetitive

Observed behavior, not just a hunch:

- GPT-4's output in the ISMIR study was valid but had repetitive, simple rhythm without much progression, and models sometimes copied the motif from the prompt instead of developing it. **[Verified]**
- In the South Asian study, for most models the majority of outputs fell into no recognizable style category, meaning generic. **[Verified]**

*Why* it happens (for example post-training favoring safe, likely sequences) is my hypothesis, not something these papers tested. **[My inference]**

### 2.7 Arabic style specifics: ornament matters more than pitch grid for Nahawand

I originally guessed microtones would be a main issue. For this poem's mode they are not:

- Maqam scales are generally microtonal, but some maqamat, such as Nahawand and 'Ajam, use no quarter tones and can be performed on 12-tone instruments. Your own style tags say "Natural Minor Scale (Aeolian)", which is consistent with that. **[Verified]** (Wikipedia, *Arabic maqam*)
- What ABC cannot express well is the *behavior*: continuous glides, ornaments, and the expressive inflections that make *tarab* delivery. The South Asian paper makes the same point for raga ornamentation and says ABC's ceiling on stylistic faithfulness is independent of model quality. **[Verified, by analogy for Arabic]**
- For maqamat that do use quarter tones, representation choices clearly matter. A 2026 Persian-melody paper (PerFormer) built a symbolic representation with explicit microtonal categories and got a Transformer to generate microtonal melodies. **[Verified]** ABC 2.1 reportedly has quarter-tone accidentals, but I did not verify that, and playback support in common tools is a separate question. **[Unverified]**

### 2.8 No one can measure "beautiful" automatically

The South Asian study shows automatic metrics operate at the syntax and pitch-distribution level and fail to capture cultural style; a survey cited there reports weak correlation between automatic music metrics and human judgment. **[Verified]** If you can't score it, you can't train against it or let an agent self-improve against it.

### 2.9 Agents add coordination problems

- ComposerX found that feedback from its review agent is sometimes poorly translated into ABC by the composing agents. **[Verified]**
- The ISMIR study argues that asking a model to produce a whole well-formed piece in one step is unreasonable: even human composers found it hard to follow one-step instructions, and the standard tricks (chain-of-thought, in-context examples) helped inconsistently. **[Verified]**
- Multi-agent systems still help. ComposerX and CoComposer both beat single-agent baselines, though CoComposer's authors report that a dedicated audio model, MusicLM, still produced better music. **[Verified]**

---

## 3. Why your SheetSage2 example looks better than from-scratch output

Your example was *transcribed from finished audio*, so many hard decisions were already made by the audio model and the performance. Reading it by eye, I noticed:

1. **Form was decided elsewhere.** It has labeled sections (intro, verse, chorus, interlude), with the chorus returning three times. The structure came from the Suno track, not from the lyrics alone.
2. **Phrase lengths are irregular and natural.** Bars switch to `M:2/4` for short phrase endings, and vocal rests of different lengths sit between phrases like breaths. An agent composing from text must invent these.
3. **A long held final note** (`A16-`) closes the end of the piece, a real performance decision.
4. **There are no `w:` lyric lines in your example.** It is a melody only, with no syllable-to-note alignment. So even this good score doesn't demonstrate lyric alignment, which is the hardest part of your actual task.

I didn't research SheetSage2 itself, so I'm treating it as a transcription model, as you described. **[My inference throughout this section]**

In short, the transcription inherits taste from audio, and the from-scratch agent has to supply taste, structure, and prosody with no audio to copy.

---

## 4. Solutions and innovations tried

| Approach | Idea | Helps with | Doesn't fix | Evidence |
|---|---|---|---|---|
| **Music-specialized fine-tuning** (ChatMusician) | Continue pretraining an LLM on ABC and music-theory text | Valid syntax, structure, theory knowledge | Transfer to other traditions: it scored lowest of 33 models on the South Asian benchmark | ChatMusician paper; Kader et al. |
| **Lyric-aware tokens and tuple formats** (SongComposer) | Pair each lyric word with note attributes (pitch, duration, rest) as tokens; extend the vocabulary; train in stages | Word-to-note alignment, token ambiguity | Only Chinese and English training data | SongComposer paper |
| **Staged or template pipelines** (TeleMelody, ReLyMe, ROC) | Lyrics to a rhythm/structure template, then template to melody; or apply songwriting rules during decoding; or retrieve and re-create melodies | Alignment, data scarcity (ROC needs no paired data) | Errors can accumulate across stages; rules are hand-written | TeleMelody/ReLyMe/ROC papers |
| **Better tokenization and representation** | Interleaved ABC for voices, bar-level patching, byte-fallback tokenizers, music-specific vocab, explicit microtonal events | Voice alignment, rhythm precision, microtone coverage | Doesn't teach taste | Multitrack tokenization paper; PerFormer; Legato 2 |
| **Preference training with a learned judge** (NotaGen, "CLaMP-DPO") | Use a music-text embedding model to pick "chosen" vs "rejected" generations, then optimize with DPO | Musicality and prompt-controllability without human ratings | Judge is only as good as its training distribution | NotaGen (IJCAI 2025) |
| **Multi-agent workflows** (ComposerX, CoComposer) | Melody, accompaniment, review and revision agents | Quality over single-agent, error fixing | Voice alignment; translating critique into notes | ComposerX; CoComposer |
| **Multi-step, expert-style prompting and data** | Break composition into steps modeled on human composers; add self-evaluation | Reasoning failures on one-shot composition | Not consistently helped by chain-of-thought | Zhou et al.; ByteComposer (as described there) |
| **Neuro-symbolic compilation** (MazzikaAI) | Expert rules handle idiom and microtonal structure; a foundation model handles sound | Reliable maqam grounding, with measurably more quarter-tone content | It targets audio generation, not ABC | MazzikaAI (2026) |
| **Tool loops** (validate, render, retry) | Parse and render, then regenerate on failure | Validity, which is your current state | Beauty, style, prosody | Zhou et al. render-success tests |

---

## 5. A practical pipeline for a Python developer

**This is my synthesis, not a published system.** Each stage maps to a failure mode above. The principle is that code owns everything countable, and the LLM makes only constrained musical choices.

1. **Normalize the lyrics.** Make sure diacritics are complete. Keep Arabic text as real Unicode in `w:` lines (note that tokenizers built from music-only corpora can lose text, which one sheet-music paper fixed using byte fallback).
2. **Syllabify and weigh in code.** Short or long syllable, with shadda and sukun handled by rules. Don't ask the LLM.
3. **Scan the meter** (*'arūḍ*, kamil here) to get a long/short skeleton and line boundaries, and to verify each line scans.
4. **Plan the form in text.** Let the LLM propose sections from stanza structure and repetition (for example, which block is a refrain), and review the plan.
5. **Generate a rhythm skeleton by program.** Fix the bar budget per line from the skeleton; put long syllables on strong beats or longer notes.
6. **Ask the LLM for pitch contour only,** as scale degrees or intervals in a small JSON object, constrained to the maqam (Nahawand: D tonic, natural minor). Render ABC from that JSON yourself. This mirrors SongComposer's idea of explicit word-to-note tuples.
7. **Validate by program.** Bar sums, parse with music21, render with abc2midi, plus rule checks: range, leap limits, cadence on the tonic at rhyme points, repetition level.
8. **Rerank by sound.** Render several candidates, score them with an audio or embedding judge (CoComposer used AudioBox-Aesthetics for evaluation; NotaGen used CLaMP 2 as a training judge), and keep the best.
9. **Add ornament last.** Inject grace notes, ties, or MIDI pitch-bend for melisma as a separate post-process, since ABC cannot hold true glides.

### Sketch: bar-length checker and render check

The checker is simplified (single voice, no chords or tuplets, whole-bar `Z` rests skipped). I tested it on a valid bar and on a bar deliberately broken with `F3`; it flagged the broken bar as 17/16.

```python
import re
import subprocess
from fractions import Fraction

NOTE = re.compile(r"""
    (?P<grace>\{[^}]*\})?
    (?P<tok>[zZx] | (?:\^{1,2}|_{1,2}|=)?[A-Ga-g][,']*)
    (?P<num>\d*)(?P<slash>/*)(?P<den>\d*)
    (?P<tie>-)?
""", re.X)

def bar_lengths(body, unit=Fraction(1, 16)):
    out = []
    for bar in re.split(r"\|+\]?:?|:\|", body):
        bar = bar.strip()
        if not bar or bar.startswith(("V:", "M:", "%")):
            continue
        total = Fraction(0)
        for m in NOTE.finditer(bar):
            if m.group("tok") == "Z":      # whole-bar rest: skipped in this sketch
                total = None
                break
            n = int(m["num"]) if m["num"] else 1
            d = 1
            if m["slash"]:
                d = int(m["den"]) if m["den"] else 2 ** len(m["slash"])
            total += unit * Fraction(n, d)
        out.append((bar, total))
    return out

def bad_bars(body, meter=Fraction(4, 4), unit=Fraction(1, 16)):
    return [(b, t) for b, t in bar_lengths(body, unit)
            if t is not None and t != meter]

def renders(abc_path, midi_path):
    """True if abc2midi accepts the file (needs abcMIDI installed)."""
    r = subprocess.run(["abc2midi", abc_path, "-o", midi_path],
                       capture_output=True, text=True)
    return r.returncode == 0
```

Run the bar check per voice before rendering, and feed any failing bars back to the generator as a precise, local fix request instead of "try again."

---

## 6. What I could not verify

- **Arabic-specific lyric-to-melody work with LLMs.** I found none. The Arabic points in section 2.4 are reasoning, not citations.
- **How tokenizers treat Arabic diacritics** in LLMs. Not studied in anything I read.
- **Why outputs are generic.** The behavior is documented; the cause (for example post-training) is my hypothesis.
- **ABC 2.1 quarter-tone accidentals** and how widely players support them.
- **A live audio-listening loop for ABC agents.** I found no direct study, so I can't say how much it would help.
- **SheetSage2** details; I took your description at face value.
- Some figures (for example ChatMusician's parse rates versus GPT-4's) came from a secondary summary of the paper, so check the paper before quoting them.

Most sources are arXiv preprints; ChatMusician (ACL Findings 2024), the ISMIR 2024 study, NotaGen (IJCAI 2025) and SongComposer (ACL 2025) have appeared at venues. The South Asian benchmark, ABC-Eval, the PerFormer paper and MazzikaAI are recent and I would treat them as less settled.

---

## 7. Sources

**Failure analyses and benchmarks**
- Zhou et al., *Can LLMs "Reason" in Music?* (ISMIR 2024): https://arxiv.org/abs/2407.21531
- Zhao et al., *ABC-Eval* (2025): https://arxiv.org/abs/2509.23350
- Kader et al., *Exploring LLMs for South Asian Music Understanding and Generation* (2026): https://arxiv.org/abs/2606.05522
- Kumar et al., *How Far Can Pretrained LLMs Go in Symbolic Music?* (2026): https://arxiv.org/abs/2601.22764

**Models and systems**
- Yuan et al., *ChatMusician* (ACL Findings 2024): https://arxiv.org/abs/2402.16153
- Ding et al., *SongComposer* (ACL 2025): https://arxiv.org/abs/2402.17645
- Wang et al., *NotaGen* (IJCAI 2025): https://arxiv.org/abs/2502.18008
- Deng et al., *ComposerX*: https://arxiv.org/abs/2404.18081
- Xing et al., *CoComposer* (2025): https://arxiv.org/abs/2509.00132

**Lyric-to-melody and prosody**
- Zhang et al., *ReLyMe*: https://arxiv.org/abs/2207.05688
- *Re-creation of Creations (ROC)*: https://arxiv.org/abs/2208.05697
- Chai and Wang, *CSL-L2M*: https://arxiv.org/abs/2412.09887
- *REFFLY* (prosody definitions): https://arxiv.org/abs/2409.00292

**Tokenization and representation**
- *Exploring Tokenization Methods for Multitrack Sheet Music Generation*: https://arxiv.org/abs/2410.17584
- *Does Notation Matter? MusicXML Tokenisation...*: https://arxiv.org/pdf/2610.34247
- *Analyzing Byte-Pair Encoding on Monophonic and Polyphonic Music*: https://arxiv.org/abs/2410.01448
- *LEGATO 2* (text-aware ABC tokenizer with byte fallback): https://arxiv.org/pdf/2607.05769

**Arabic and microtonal music**
- *Arabic maqam* (Wikipedia): https://en.wikipedia.org/wiki/Arabic_maqam
- *Arab tone system* (Wikipedia): https://en.wikipedia.org/wiki/Arab_tone_system
- Antara's Mu'allaqa and its meter (Cherkawi, GERFLINT): https://gerflint.fr/Base/Mondearabe5/cherkawi.pdf
- Hosseinabadi et al., *PerFormer* (NIME 2026): https://nime.org/proc/nime2026_30/
- *MazzikaAI* (2026): https://arxiv.org/abs/2608.10360
