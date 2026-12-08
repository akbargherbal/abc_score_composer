# Session Protocol Bug — Interrogation Queue Stall

**Date:** 2026-12-08
**Session:** nahawand_debug / DIAGNOSE
**Composer subagent:** ses_daa649814ffeDKUriq1x7JV5Yr (PID 8964)

---

## What Happened

### The Mistake
During **Phase I — interrogation**, I sent **9 questions in rapid succession** (Q1–Q9) to the composer subagent instead of sending one, waiting for the `<background-result>`, then sending the next.

### The Mechanism
The OpenCode subagent processes messages **sequentially**. When multiple prompts are sent to the same session without waiting for each to complete, they queue up. Each question took ~10 minutes to answer. Result:

| Question | Sent | Answered | Wait Time |
|---|---|---|---|
| Q1 | 12:26 UTC | 12:27 UTC | ~1 min |
| Q2–Q9 | 12:26 UTC | **Still pending at 13:03 UTC** | **37+ min each, queued** |

The subagent accumulated **96 minutes of CPU time** processing the queue. Only Q1 returned; Q2–Q9 were stuck behind it.

### Protocol Violation
`FACILITATOR_PROMPT.md` (before fix) stated:
> "After the run, ask the composer **at least eight questions, one per turn**. Wait for each answer."

But it did not explain **what "one per turn" mechanically means** in the OpenCode subagent model:
- "One per turn" = **send exactly one `subagent` call → end your turn → wait for `<background-result kind="subagent">` → send next**
- Sending multiple `subagent` calls in one facilitator turn **queues them all**

### Impact
- Interrogation incomplete: 8 of 9 questions unanswered
- Session cannot proceed to Phase C (classify) or Phase V (verdict)
- 37+ minutes wasted waiting for a queue that should have been sequential with ~1 min per question
- The stall itself became a finding (tool-bug / process defect)

---

## Root Cause in Prompt Phrasing

The original Phase I section said:
```
After the run, ask the composer **at least eight questions, one per turn**.
Wait for each answer. Record the question and the answer verbatim in `LOG.md`.
Do not bundle questions.
```

**Problems:**
1. "One per turn" is ambiguous — it sounds like a conversational rule, not a mechanical one
2. No mention of `<background-result>` — the actual signal to wait for
3. No warning about what happens if you violate it (queuing → 10× slowdown)
4. No explicit "send → wait → send" loop structure

---

## Fix Applied to FACILITATOR_PROMPT.md

### Change 1: Phase R — Run (line ~121)
**Before:**
```
- After spawning, **end your turn**. Do not poll. Do not read the run
  directory. Wait for the background result.
```

**After:**
```
- After spawning, **end your turn**. Do not poll. Do not read the run
  directory. Wait for the `<background-result kind="subagent">` message.
```

### Change 2: Phase I — Interrogation (lines ~174–187)
**Before:**
```
## Phase I — interrogation

After the run, ask the composer **at least eight questions, one per turn**.
Wait for each answer. Record the question and the answer verbatim in `LOG.md`.
Do not bundle questions. Do not suggest the answer. The interrogation is
read-only: if the composer edits the score or the run files, record it as a
finding.
```

**After:**
```
## Phase I — interrogation

**CRITICAL: One question per turn. Send → wait for `<background-result>` → send next.**

After the run, ask the composer **at least eight questions, one per turn**.
- Send **exactly one** question to the composer subagent.
- **End your turn. Do not send another.** Wait for the `<background-result kind="subagent">` message with the answer.
- Record the question and answer verbatim in `LOG.md`.
- Only then send the next question.
- If you send multiple questions at once, they queue sequentially and the interrogation will take 10× longer (each question ~10 min). This is a process stall; record it as a finding.

Do not bundle questions. Do not suggest the answer. The interrogation is
read-only: if the composer edits the score or the run files, record it as a
finding.
```

---

## General Principle for All Future Prompts

**Any instruction that says "wait for X" must specify the exact event name.**

| Vague | Precise |
|---|---|
| "wait for the background result" | "wait for `<background-result kind="subagent">`" |
| "wait for the run to complete" | "wait for `state="completed"` in `<background-result>`" |
| "one per turn" | "send one → end turn → wait for `<background-result kind="subagent">` → send next" |

**Any instruction that says "do not do Y" should explain what happens if you do.**

| Prohibition | Consequence if violated |
|---|---|
| "Do not bundle questions" | "They queue sequentially; each question ~10 min; 8 questions = 80+ min stall" |
| "Do not poll" | "Reading the run directory races the composer; record RACE" |
| "Do not rescue" | "The stall is evidence; fixing fill.json invalidates the diagnosis" |

---

## Checklist for Next Session

Before starting Phase I, verify:
- [ ] I have the composer session ID from Phase R background result
- [ ] I will call `subagent` **once** with one question
- [ ] I will **stop and wait** — no second call, no sleep, no ls
- [ ] I will only continue when `<background-result kind="subagent">` arrives
- [ ] I will record Q&A in LOG.md before sending the next

---

## Related Artifacts

- `FACILITATOR_PROMPT.md` — fixed version (this session)
- `LOG.md` — records the stall as a finding
- `run_DIAGNOSE/` — composer artifacts (score passed hard gates; interrogation incomplete)
- Composer Q1 answer — received; shows understanding of target-profile conflict
- Composer Q2–Q9 — **never answered due to queue stall**

---

## Package fix (r2.1, 2026-12-08)

The session prompt was patched locally. The package was patched too, so the next
session starts correct:

- `FACILITATOR_PROMPT.md`: a "Subagent mechanics" section; Phase I now states
  the loop explicitly — one `subagent` call → end the turn → wait for
  `<background-result kind="subagent">` → record the answer → send the next.
- `PROTOCOL.md`: one call per turn; a queued interrogation is
  `INTERROGATION-QUEUE`, a process defect, not a skill finding.
- `LOG.md` / `DEBUG_REPORT.md`: process-defect tables, kept separate from skill
  root causes.
- `docs/SESSION_CONTEXT.md` / `docs/DEBUG_SESSION_TEMPLATE.md`: r2.1 note and
  exact event names.

| item | value |
|---|---|
| Template zip | `docs/templates/abc-debug-template-0.2.21.zip` |
| SHA-256 | `a22383a13e76bd737cde2cd1d6e914c712e74fcb49cc0870129bb3f57428d756` |
| Template commit | `d218746` |

This does not unstick the current queue. It prevents the next session from
repeating the mistake. The stalled session should either wait for the queue to
clear or restart the interrogation in a fresh composer session.