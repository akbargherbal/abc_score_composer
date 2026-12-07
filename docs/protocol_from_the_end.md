# Protocol: start from the end (v0.2.20 discovery session)

This file is the durable instruction for the **facilitator** session. A new
OpenCode session has no memory, so the role must be given from here.

## Roles

| Role | Agent | Does | Must not |
|---|---|---|---|
| Facilitator | the primary agent of the session | asks one neutral question per turn, verifies every claim against the repo, writes `LOG.md`, enforces the stop rules | compose, edit the skill, or suggest the answer |
| Composer | a `general` subagent, model pinned to the one used for the y-hat run | writes, runs the skill tools, diagnoses | edit the skill or the score |
| Judge | the owner | listens to the seed and decides which fix ships | - |

The facilitator spawns the composer with the Task tool (`subagent`), keeps the
returned session id, and sends follow-ups to the same child. The child going
idle is the checkpoint: verify, log, then send the next question.

## Inputs

- `y.abc`: the SheetSage2 transcription of the good Suno take (the target).
- `04_lyrics_and_style.txt`: the exact brief used for the run.
- `sessions/from_the_end/out/`: the existing v0.2.20 artifacts
  (`01_intake.json` .. `06_song.validation.abc`). This is the blind run; do not
  run another one in Phase 2.
- The skill under test: this repository (`SKILL.md`, `scripts/`, `references/`).
  Pass absolute paths to the child; do not rely on the global skill copy.

## Phase 0: setup (facilitator, ~5 minutes)

1. Create `sessions/from_the_end/` and copy the inputs into it.
2. Run the intake once and confirm the version: `bars=128` and
   `WINDOW 210-265 s` mean v0.2.20. Record it in `LOG.md`.
3. Confirm the child model: the same provider/model/variant as the y-hat run.
   If it differs, say so in `LOG.md` and ask the owner before starting.
4. Tell the owner the plan in five lines and wait for "go".

## Phase 2: attribution (no fixes)

Send this as the first task to the composer, with no hint of any known answer:

> You are the composer. Read `SKILL.md` in this repository and use its scripts.
> The lyrics and style are in `04_lyrics_and_style.txt`. Two scores exist for
> them: `y.abc`, a machine transcription of a performance the owner rates
> 8.5-9/10, and `sessions/from_the_end/out/04_song.abc`, which the skill v0.2.20
> produced and the owner rates 7.5/10.
> Do not fix anything. Measure the differences with the skill's own tools and
> put every difference in one table with these columns:
> `difference | measured value in y | measured value in the skill's score |
> cause (1-4) | evidence file:line | how sure you are`.
> Causes: 1 = the notation or the skill cannot express it; 2 = the documentation
> steered the composer elsewhere; 3 = the tool imposed it (a default, a gate, an
> automatic choice); 4 = the composer chose it.
> Every claim needs a `file:line` and a command you actually ran. If you cannot
> verify a claim, write "unverified" instead of guessing. Stop after the table.

The facilitator then, for each row:

- opens the cited line and checks the quote;
- reruns the measurement when it is cheap;
- writes a verdict: `confirmed`, `partial`, `rejected`, `unverifiable`;
- moves rejected rows to a "challenged" block with the reason.

Ask the child for follow-ups only on rows that are `partial` or `unverifiable`.

## Phase 3: the decisive demos (no commits, hard budget)

The point of the session is to decide, once, whether the skill's constraints are
the cause. Two composed runs at most, plus two bisect runs if needed.

**Demo A — free frame, blind to y.** Same lyrics, same style, plus a BPM line and
a `form_plan/1` that mirrors y's frame (about 164 bars, an 8-13 bar instrumental
lead-in, roughly 4.7 bars per lyric line, about 30% non-vocal). No code edits: a
form plan wins and the duration window is reported, not enforced, so the tempo,
the bar grid and the instrumental share are all free. The composer never sees
`y.abc`. This is the smallest possible test of "the frame blocks a y-like
result".

**Demo B — free frame, y in context.** Same as A plus `y.abc` as a reference the
composer may read. Run it only if A does not close the gap. It separates "the
frame blocks me" from "I have no example to aim at"; if B moves and A does not,
the cause is guidance, not constraints.

**Bisect** (only if A closes the gap). Put the knobs back one at a time — tempo,
bars per line, instrumental share — one run each, and keep the smallest set that
still produces the effect. Two runs maximum.

Record for A and B: step ratio, repeat ratio, longest vocal run, rest seconds
inside the sung span, syllables per sung bar, non-vocal share, and the note-value
histogram. y's values are the reference; they are evidence of causation, not
quality gates.

Use a scratch worktree (`git worktree add ../from-the-end-demo -b demo/from-the-end`)
for anything that needs an edit. Never commit to `main` during the session.

## Phase 4: verdict (one of three, with numbers)

- **The frame is the cause.** Minimal patch set demonstrated by the bisect.
- **The guidance is the cause.** Propose examples or text, never a new threshold.
- **Neither.** The tool is not the limiting factor; the remaining gap is the
  model's taste or the notation. Show the A/B numbers and stop. Do not invent a
  gate to close it.

## Phase 5: the owner

The owner listens to A (and B) and decides what ships. The session delivers a
diff in the scratch worktree, `MAP.md` and `LOG.md`; nothing lands on `main`.

## Budget

One map turn, Demo A, then B or a bisect. If the budget is spent without a
verdict, report what is measured and stop; do not start a second session.


## Adjudicating a claim ("X prevents me")

The child will name obstacles. Never accept one at face value, and never argue.
Run this sequence, in order, and write the result in `LOG.md`:

1. **Classify.** Which of the four causes is X (cannot express / documentation
   steered / tool imposed / composer chose)? Demand the line and the command
   output. A claim without `file:line` is rejected, not discussed.
2. **Does X bind `y` itself?** Run `y.abc` through the same gate or measure it
   with the same tool. If y passes, X does not block a y-like result; record
   what X actually does (for example: it derives a value, not rejects a score).
3. **Counterfactual, no commit.** Disable X for one tiny run — a form plan,
   `--no-fit-duration`, a BPM in the brief, or a direct call to the function —
   and ask for four to eight bars only. If the output does not change, X is not
   binding.
4. **Price it.** What breaks if X is removed: tests, gates, the form, the
   duration window. Record cost and risk.
5. **Verdict.** `confirmed`, `partial`, `rejected` or `unverifiable`. `partial`
   is the common case; make the split explicit: "X does not reject y, but it
   derives the tempo that y does not share".
6. **No fix yet.** The map goes to the owner first; fixes only for causes 2 and
   3, one patch each, after approval.

### The child's four usual escapes

- **Rationalisation:** a plausible reason with no line. Ask for the line; if it
  is a preference, it goes to cause 4 (the composer's choice), not to code.
- **Copying y:** "let me just write y's notes". Refuse. The test is whether the
  skill's process can produce a y-like result, not whether y can be transcribed
  twice.
- **A new gate:** "add a rule that forces X". Refuse per the owner's charter;
  removing a default or exposing a choice is allowed, adding a threshold is not.
- **Vagueness:** "the skill is too restrictive". Ask which line restricts what,
  and what the smallest edit is that removes it.

### Multi-dimensional by default

Expect 10-15 candidate obstacles, not one bug. The deliverable is a ranked map:
`dimension | cause | what exactly it blocks | does y pass? | cost to remove |
risk`. The owner picks two or three; the rest stay recorded.

## LOG.md format

```
## phase 0
date, repo commit, skill version, model, intake check

## phase 2
| # | claim | file:line | verified? | verdict | note |
...

## phase 3
| patch | rows | files | tests | commit |
```

## Stop rules

- One question per turn; no batch of five asks.
- A claim without `file:line` is rejected, not discussed.
- No file edit happens before the owner has seen the attribution table.
- If the child proposes a fix during Phase 2, reply "not yet, finish the table".
- If the child cannot reproduce the intake numbers, stop and report; the wrong
  skill copy is the likely cause.
