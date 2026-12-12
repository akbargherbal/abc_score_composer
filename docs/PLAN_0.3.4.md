# Implementation Plan — 0.3.4: words, time, and a vocabulary of rhythms

**Date:** 2026-12-12
**Status:** rewritten on the owner's instruction. Replaces the earlier 0.3.4
plan (rhythm assigned by code), which the owner rejected.
**Base:** `release/0.3.4`, branch from `main` at `3eb0602`, `VERSION` 0.3.3
**Source:** the 0.3.3 claude.ai run; the evaluation is archived at
`docs/archive/PROGRESS_0.3.3.md`
**One sentence:** the ceiling comes from the words; the composer works under it;
the corpus offers rhythm shapes it may use or ignore.

---

## 0. In plain words

Last session made a 6:19 song. Every check passed. It sounded boring.

Three causes, and only one of them was the model being lazy:

1. **The words were spread too thin.** 342 syllables over 6:19 is one syllable
   every 1.1 seconds. The same words at the measured natural pace are 3:08.
2. **Nothing knew the limit.** The words can honestly carry 4:25. The brief
   asked 6:19. No step compared the two. One field, `duration.over`, was typed
   as `0` and never measured.
3. **The composer had no rhythm examples.** `SKILL.md` taught legal note values
   but never showed a rhythm. So the model invented four and used them 108
   times. The repo was holding 63 real bar rhythms and never offered them.

So this release is not a new rule. It is three missing pieces of plumbing.

---

## 1. The workflow this has to scale

Same five steps for a 12-line lyric or a 60-line one. Nothing in them knows this
song.

1. **Lyric and style come in.**
2. **The interpreter reads and prices.** It runs one counting command, then does
   its own job: says what the poem is about, and says what the length costs.
3. **The brief carries the ceiling.** One number, derived from the words. The
   owner approves the brief, not the number.
4. **The composer works inside it.** Any length up to the ceiling. Shorter is
   normal. It sees the brief, not the poem.
5. **The end check is one inequality.** Song seconds ≤ ceiling. Arithmetic, not
   taste. A failure names the bars to cut.

**The scaling rule: derive, never store.**

- letters ← the lyric
- ceiling seconds ← letters × the measured pace
- bars ← ceiling and the brief's tempo
- syllables per bar ← syllables ÷ bars

The 0.3.3 failure was one *stored* constant (`BARS_PER_PHRASE = 4` in
`lyric_duration.py`) fighting a *derived* ceiling. Stored and derived drift
apart. Both must be derived.

On the 0.3.3 lyric the chain reads: 507 letters → 188 s natural → 265 s ceiling
→ 76 bars at 69 BPM → about five syllables per bar, against 3.6 today. The
density problem fixes itself once the ceiling is applied, and the corpus is not
consulted to get there.

---

## 2. What changes

| Piece | From | To |
|---|---|---|
| `scripts/song_budget.py` (new) | — | one card: letters, natural length, ceiling, bar budget |
| `brief.json` | a wish, `270–420` | the wish, plus the derived ceiling and its price |
| `scripts/rhythm_menu.py` (new) | — | per bar, the corpus shapes that fit |
| `assets/rhythm_vocab.json` (new) | — | 63 real bar rhythms, durations only, built from the phrase bank |
| `intake_lyrics.py` | `"over": 0` typed | the real difference, or nothing claimed |
| `compile_abc.py` | no length check | `duration_over`, naming the bars to cut |
| `measure_targets.py` | long = 1 beat | long = 1 second, scaled by tempo |
| `package_out.py`, `provenance.json`, `trace.jsonl` | 3-byte provenance | the agent's own scripts and what ran |

Already on the branch and now dropped: `assets/rhythm_cells.json` (hand-made
shapes) and the `rhythm_plan.py` mode that assigns a cell to every bar. The
owner's objection stands: choosing `1 1 2` over `1 2 1` is phrasing, and
phrasing belongs to the composer. `author_fill.py --rhythm/--pitch` is reverted
with it; the menu is enough for this release.

---

## 3. Decisions

1. **Duration is a derived ceiling, not a chosen target.** The lyric's letters
   set the maximum. Nothing stores it.
2. **There is no floor.** A song under the ceiling is normal. The 0.3.3 window's
   `min_s` becomes a note, not a rule.
3. **An overrun is a hard error.** It is arithmetic, like a bar sum. The same
   inequality is checked twice: when the brief is written, and when the score is
   compiled. No taste is judged.
4. **Rhythm is offered, not assigned.** The corpus shapes are material. The
   composer may use, bend or ignore them, and nothing scores the result.
5. **The vocabulary is corpus-built, not hand-built.** Real shapes from real
   songs; no template distilled from a small sample.
6. **The interpreter gets counting tools, not note tools.** It must not write
   ABC. It must not do arithmetic by hand either. This changes the settled
   reading of the interpreter document, and it is recorded in
   `docs/DECISIONS.md`.
7. **The corpus stays optional.** Its averages are never a target the song must
   match.
8. **`fill.json` keeps its schema.** Nothing in this release changes the
   compiled artifact.
9. **The pack is the record.** No chat export is read; a pack that cannot name
   its own cause is incomplete.

---

## 4. Workstreams

### W0 — baseline (done)

Branch `release/0.3.4`, tag `pre-0.3.4`, suite recorded (350 passed, 7 skipped,
39 `abc2midi` failures — the VM has no `abcmidi`).

### W1 — the budget card (P0)

`scripts/song_budget.py --lyrics lyrics.txt --tempo 69 --meter 4/4
[--out budget.json]`

- Reuses `lyric_duration.py`. Adds no constants.
- Prints one card: letters, natural seconds (`0.371 s/letter`), ceiling seconds
  (p95, rounded, five seconds under), the bar budget at that tempo and meter,
  and syllables per bar — syllables counted from the lyric with
  `prosody_weight.weights` and labelled an estimate.
- Writes `budget/1`.

**Done when:** on the 0.3.3 lyric it prints 507 letters, 188 s, 265 s, 76 bars;
on `assets/example_*` it prints without error; a different tempo changes the bar
budget and nothing else.

### W2 — the brief carries the ceiling (P0)

- `SKILL.md` §1: run the budget card before writing the brief.
- `brief.json` `duration` gains `ceiling_seconds` and `natural_seconds`; the
  brief also carries the `bar_budget` from the card, so the form is built to fit
  instead of being trimmed afterwards.
- `paper.py check-brief` fails a brief whose `max_seconds` exceeds its own
  `ceiling_seconds`, unless a reason is recorded with `--allow-long`. The reason
  is stored in `duration.allow_long`, so the record survives the check. The
  check is an inequality on numbers already in the file; it recomputes nothing.
- `agents/interpreter.md`: allow shell for `song_budget.py` only; every other
  shell action stays denied, and note writing stays impossible. The role text
  says counting tools are expected.
- The research document keeps its wording; the later reading is recorded in
  `docs/DECISIONS.md` (counting tools yes, note tools no).

**Done when:** the 0.3.3 brief (270–420 s) is rejected against its 265 s
ceiling; a brief inside the ceiling passes; `--allow-long` needs a reason.

### W3 — the rhythm vocabulary (P0)

- `scripts/build_rhythm_vocab.py`: read `assets/phrase_bank.json`, cut each
  phrase into bars of its meter, keep the durations, drop the pitches, count the
  distinct shapes. Write `rhythm_vocab/1` with `meter`, `syllables`, `beats`,
  `count`, `sources`.
- `scripts/rhythm_menu.py --skeleton skeleton.json --vocab rhythm_vocab.json
  [--out rhythm_menu.json]`: for each sung bar, the shapes that fit its syllable
  count and meter, most common first. Bars whose density the corpus barely uses
  are named in one line — 3 syllables in a 4-beat bar appears once in 48
  phrases — but that is a remark, not an error.
- Delete `assets/rhythm_cells.json`; `rhythm_plan.py` becomes `rhythm_menu.py`,
  keeping only the slot reader and the prosody weights. Revert
  `author_fill.py --rhythm/--pitch` and `tests/test_rhythm_plan.py` with it.

**Done when:** every shape sums to its meter; the menu covers every sung bar of
the 0.3.3 skeleton; 4-syllable bars get at least eight shapes; a 2/4 skeleton
also gets a menu; the menu never fails for a thin syllable count.

### W4 — the end check (P0)

- `compile_abc.py` computes the score's seconds at its own tempo and compares it
  to the brief's ceiling.
- Over: error `duration_over` with the actual seconds, the ceiling, and the bars
  to cut.
- Under: silence. A non-empty `duration.allow_long` is the only way past, and
  the error prints it.
- `intake_lyrics.py` stops writing `"over": 0`; it records the real difference
  when it can, and claims nothing when it cannot.

**Done when:** the 0.3.3 score reports 379 s against 265 s and names about 32
bars; a score at 250 s passes; no code path writes a zero it did not measure.

### W5 — one report for the eyes (P1)

- `measure_targets.py` counts a long note in **seconds**, scaled by tempo.
  `craft_checks.py` already does; the two share one definition and the beat
  definition goes.
- The card prints: distinct bar rhythms, long-note share, syllables per bar,
  seconds per syllable, and the ceiling next to the actual.
- Reviewer only. None of it becomes a gate.

**Done when:** one long-note definition is left in the code; the card shows the
ceiling beside the song; the 0.3.3 score reads 5% long by seconds, not 70%.

### W6 — the pack (P1)

- `provenance.json`: skill version, `VERSION`, input fingerprint, scripts run.
- `trace.jsonl`: one line per script call — argv, version, fingerprints, exit
  code, seconds.
- `package_out.py`: add `work/` for every agent-written file that is not a slot;
  refuse an empty `provenance.json`.

**Done when:** the 0.3.3 package, rebuilt, contains `compose.py` and names it in
the trace.

### W7 — docs, tests, release

- `SKILL.md` §1 and §5, `references/blueprint_schema.md`,
  `references/metrics.md`, `CHANGELOG.md`.
- Tests: `tests/test_song_budget.py`, `tests/test_rhythm_vocab.py`,
  `tests/test_duration_gate.py`, plus a contract test that no code writes
  `"over": 0` without measuring.
- `VERSION` 0.3.4, SKILL frontmatter, dist, extracted suite.
- One owner run on the same lyric and style as the 0.3.3 run.

---

## 5. Housekeeping

Branch `release/0.3.4`, baseline tag `pre-0.3.4`, release tag `v0.3.4`.

Checkpoints: C1 W1+W2, C2 W3, C3 W4+W5, C4 W6, C5 W7.

One commit per workstream item, pushed after each. `PROGRESS.md` in the same
commit, three lines: last item, next item, suite result. No force-push, squash
or rebase of a shared branch. If a push fails: say so, keep committing, write a
`git bundle` after each step.

Resume: fetch, read the git log and `PROGRESS.md`, run the suite, continue at
`Next`.

Stop only for an open decision, a conflict with §3, an unfixable push, or the
release tag.

Before each push, read the changed docs for rot, contradiction and confusion.

---

## 6. Out of scope

- Any new taste gate. The rhythm and variety numbers stay reports.
- Comparing a score to corpus averages.
- Melisma.
- Pitch-only authoring (`author_fill.py --rhythm/--pitch`). Removed from the
  branch and deferred; the menu is enough here.
- Changing the fill schema or the compiled ABC.
- Re-tuning `est_bars` from corpus data.

---

## 7. Definition of done

- [ ] `song_budget.py` derives letters, natural length, ceiling and bars from a
      lyric, with no stored numbers.
- [ ] A brief above its ceiling fails; one inside it passes.
- [ ] The vocabulary is built from the phrase bank, not written by hand; every
      shape sums to its meter.
- [ ] The menu covers every sung bar and never fails on a thin bar.
- [ ] A score over the brief's ceiling fails with the bars to cut named; a score
      under it does not.
- [ ] One long-note definition remains.
- [ ] The pack contains the agent's own scripts and a non-empty provenance; a
      reader can name the cause with no chat log.
- [ ] Suite green with `abc2midi`, run twice; extracted `dist/` green.
- [ ] Changed docs pass the rot / contradiction / confusion read.
