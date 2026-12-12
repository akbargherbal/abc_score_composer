# abc-score-writer 0.3.3: progress

Branch: `release/0.3.3`
Plan: `docs/archive/PLAN_0.3.3.md`
Last updated: 2026-12-12   Tests: 340 passed, 7 skipped, 39 failed
Next: the owner decides whether the rhythm plan, deferred to 0.4.0, is brought
into 0.3.4. The 0.3.3 run is evaluated below; the `v0.3.3` tag is still the
owner's call.

Suite: source 340 passed, 7 skipped, 39 failed; extracted `dist/` 332 passed,
11 skipped, 39 failed. Every failure names `abc2midi: NOT FOUND`. The VM has no
`abcmidi`. The deployed smoke test stops on the same missing binary. This is
recorded, not hidden.

## 0.3.3 — put the why where it acts

- [x] W0 baseline: branch `release/0.3.3`, tag `pre-0.3.3`, suite recorded
- [x] W1 subtract: composer card points at the loop; craft reference keeps the example
- [x] W2 the eight rules: five questions, two arithmetic rules, one owner rule
- [x] W2b the brief carries a validated `duration` range
- [x] W3 roles and memory: interpreter pace, ROLES, DECISIONS, CONTEXT
- [x] W4 release: `VERSION` 0.3.3, CHANGELOG, dist, extracted suite
- [x] Post-plan: claude.ai upload in `dist/abc-score-writer-0.3.3-claude.skill`; converter skill in `.opencode/`
- [x] `dist` keeps only 0.2.23 and 0.3.3; old archives removed
- [x] Merged into `main`
- [x] Post-release: the claude.ai 0.3.3 run read and measured (below)

The two problems this release set out to fix:

1. **Length is arithmetic.** Time = bars × beats ÷ tempo. The 0.3.2 run made
   147 bars at 84 BPM = 7:00.
2. **Monotony is composition.** The 0.3.2 run sang for 231 s without a rest,
   used 7 bar rhythms in 138 bars, and held 42% of notes for a beat or more.

The 0.3.3 run shows which half of that landed: the first problem is fixed, the
second is not. Numbers below.

The 0.3.2 page is archived at `docs/archive/PROGRESS_0.3.2.md`.

## The 0.3.3 claude.ai run — evaluated

Artifacts: `/content/claude_v0303` (`claude_v0303.zip` plus the exported
conversation). The export was read once, for this page; the rule changed
underneath it. It is 2 messages and 72 blocks: 2,636 characters of prose,
111,751 of tool payload, thinking reduced to one-line titles. The file that
explains the failure, `compose.py`, never reached the package; only the log's
raw payload held it, at block 39.

**Decision:** the pack is the unit of evaluation. No chat export is read. A log
says what the agent saw, not what the pipeline did, and it changes with every
provider. The test for a pack: handed the zip with no log and no skill folder,
can a reader name the cause? If not, the pack is incomplete.

**Verdict: the plumbing held; the music did not.** The run passed every gate
and delivered clean. The score is dull, and it is dull for a reason the
research notes already name.

| | 0.3.2 | 0.3.3 run | reference |
|---|---|---|---|
| length | 7:00 | 6:19 | brief 4:30–7:00 |
| longest run without a rest | 231 s | 16.5 s | — |
| distinct bar rhythms | 5% | 8% | floor 28% |
| notes held ≥1 beat | 42% | 70% | ceiling 10% (seconds, not beats) |
| chorus lift | — | +7 semitones | — |
| call and response | — | 0.92 | floor 0.69 |

Length is solved. Breathing is solved. Monotony is not; on note length this
run is worse than 0.3.2 was.

### What the agent actually did

- It never composed bars. It wrote `compose.py`, whose `dur_pattern` returns
  one of four rhythms (`[1,1,2]`, `[2,1,1]`, `[1,2,1]`, `[1,1,1,1]`, plus two
  dotted variants). Quarter and half notes only. Every bar is one of those
  shapes with different pitches.
- It reused the intro melody as verse 1's melody, note for note.
- It read `author_fill.py -h` and then did not use it.
- It never ran `validate_and_inspect.py` and never ran a craft check. Final
  checks still said ok.
- It spent 17 of its 72 blocks proving `--check-fill` wrong: 24 `bar_sum`
  errors were false, because the checker ignores rest tokens.
- `package_out.py` stopped on a missing `provenance.json`. The skill calls
  that file "a receipt", not a step. It found out by reading the source twice.

### Why: the two docs said it first

`references/v0223_docs.zip` → `llm_abc_from_lyrics_research.md` §2.6 cites the
ISMIR study: LLM output is "valid but has repetitive, simple rhythm without
much progression", and "models sometimes copied the motif from the prompt
instead of developing it". That is this score, written before this run existed.

The same doc's §5 puts rhythm in code: "Generate a rhythm skeleton by
program... Ask the LLM for pitch contour only." That was never built.
`author_fill.py` only carries the durations the model already wrote.
`craft_checks.py` measures variety, but nothing calls it in a run.

**No part of the pipeline owns rhythm.** The brief owns parameters, the shape
owns form, the compiler owns bar sums, paper owns the pages. In this run a
four-item Python table owned rhythm.

The evaluation frame is blind to it, too. "The five that catch almost
everything" in the same zip's `music_terms_for_abc_evaluation.md` — stop,
height, return, second line, peak — are the five questions 0.3.3 turned into
rules. This score passes all five. Not one of the fifteen terms is about how
long a note lasts inside a bar.

### Where the fix lives

Not in a sixth rule. A rule keeps the decision with the model and only moves
the target. This agent already satisfied five rules and wrote a dull score; a
sixth would be satisfied the same way.

The fix is an artifact, next to `brief.json` and `shape.json`: a **rhythm
plan**, built by code from the lyric scan — syllable counts, line ends,
syllable weight, section character — fixing a duration for every slot before
any pitch exists. The model writes degrees against that grid. Durations stop
being a choice and become countable, reviewable and visible on a page before a
melody exists.

This is not a new idea. `PLAN_0.3.2.md` §7 defers exactly this —
`rhythm_skeleton.py` and a pitch-only fill — to 0.4.0, calling it "the right
long-term fix". Bringing it into 0.3.4 reverses that deferral, so the owner
should do it knowingly rather than by drift.

The craft numbers stay, but for the owner. Handing "variety 0.08, need 0.28"
to a model that cannot hear invites sixteenth-note confetti until the number
passes.

This is an experiment, not a correction: the research calls the pipeline "my
synthesis, not a published system" and only partly verified.

### Open questions

1. **Two duration windows disagree.** The brief says 270–420 s; the intake
   window (letters × 0.371 s) says 210–265 s. The brief's floor sits above the
   window's ceiling. The song is 379 s and the report says `over: 0`,
   `ok: true`, because `fit: form_plan` — the plan governs. That is by design,
   but two numbers naming the same thing should not disagree by that much.
2. **Why the run skipped §6.** `validate_and_inspect.py` was never run, and
   nothing noticed. Either the step is optional and the text should say so, or
   the delivery check should require it.

## Agenda

1. The owner decides: bring the rhythm plan (`PLAN_0.3.2.md` §7, deferred to
   0.4.0) into 0.3.4, or keep it in 0.4.0?
2. Before any skill change: make the pack diagnosable alone. A trace written by
   the scripts, the whole song folder and its ad-hoc scripts, a real
   `provenance.json`, and a plan-vs-song diff. No provider log anywhere in it.
3. Build the rhythm plan alone and run one song through it, on the same brief
   and lyrics as this run, so only one variable moved.
4. Tag `v0.3.3` when the owner says so.

Housekeeping once 0.3.4 opens: branch `release/0.3.4` from `main` at the
`v0.3.3` tag, baseline tag `pre-0.3.4`, one checkpoint per agenda item, release
tag `v0.3.4`. One commit per item, pushed. `PROGRESS.md` rides in the same
commit. Resume: fetch, read the git log and this page, run the suite, continue at
`Next`.

