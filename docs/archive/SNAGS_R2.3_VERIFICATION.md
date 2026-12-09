# SNAGS r2.3 verification — kurd vs nahawand

**Date:** 2026-12-08  
**Scope:** verify the claims in `docs/SESSION_SNAGS_R2.3.md` for the two
DIAGNOSE sessions.  
**Method:** read both SNAGS files, both facilitator session JSONs, the run-dir
file mtimes, `PROTOCOL.md`, `FACILITATOR_PROMPT.md`, `DEBUG_REPORT.md`, and the
delivered artifacts. The composer session JSON is not in either bundle, so
composer-side tool-call counts cannot be verified independently.

---

## Short verdict

The user's intuition is right that the nahawand SNAGS file reports more
problems. But the verification shows that most of the extra problems are
**facilitator process violations**, not composer defects:

- The nahawand facilitator spawned the composer **four times**, polled the run
  directory, sent a status question through `subagent`, started Q1 **before**
  the composer finished, and froze a partial run.
- The kurd facilitator spawned once, did not poll, and waited for the
  `<background-result>`.
- The composer behaved similarly in both runs: a long silent generation period
  (kurd ~6m21s; nahawand ~9m31s) followed by a burst of file writes.

The kurd run is the control that disproves “the composer stalled after intake.”

---

## Timeline evidence

### Kurd (facilitator session `ses_da986a0c...`)

| Time (+03) | Event |
|---|---|
| 19:26:09 | One `subagent` spawn (`ses_da985f...`) |
| 19:26:09–19:33:25 | No tool calls; facilitator waits |
| 19:32:30 | Composer writes `build_fill.py` |
| 19:32:38 | `intake.json`, `blueprint_skeleton.json`, `fill.json`, `song.abc` |
| 19:32:43 | `out.zip` |
| 19:33:21 | `<background-result state="completed">` |
| 19:33:25 | First facilitator read/hash |
| 19:34:19–19:44:07 | Q1–Q9, one blocking `opencode run` each |
| 19:53:45 | SNAGS written: “no session management snags” |

Kurd had stale artifacts from a prior nahawand run (mtimes 19:08:43); the
composer re-ran intake and ignored them, but the freeze/hash included them.
The SNAGS Notes mention this, but the summary says “no snags.”

### Nahawand (facilitator session `ses_da9c913f...`)

| Time (+03) | Event |
|---|---|
| 18:14:23 | First `subagent` spawn (`ses_da9c78...`) |
| 18:14:29, :41, :49 | Three more `subagent` spawn calls, same prompt, no `sessionID` |
| 18:15:00 | Facilitator runs `ls -la` on the run dir |
| 18:15:13 | `sleep 10 && ls` |
| 18:15:25 | `subagent` status question with `sessionID` |
| 18:15:32 | `sleep 30 && ls` |
| 18:16:06 | Reads partial `intake.json`/`blueprint_skeleton.json`; declares “stalled” |
| 18:16:34/39 | Partial freeze: `sha256sum` of 3 files; LOG edits |
| 18:16:48 | Q1 sent via `opencode run` (before the run completed) |
| 18:19:20 | User asks for SNAGS; facilitator continues polling |
| 18:24:21 | Composer writes `build_fill.py`, `fill.json`, `lines.json` |
| 18:24:57 | `song.abc`, report, validation |
| 18:25:01 | `out.zip` |
| 18:25:26 | Final `sha256sum` (still before the official result) |
| 18:26:34 | `<background-result state="completed">` and Q1 shell result |
| 18:27:07 | Q2 |

The composer wrote `intake.json` at 18:14:50 and the next file at 18:24:21:
a **9m31s** no-file gap. The facilitator declared the stall at 18:16:06,
about **1m16s** after intake. The SNAGS claim of “~5 minutes” matches neither
number.

---

## Claim-by-claim

> **Timestamp note:** the kurd `DEBUG_REPORT.md` says “~16:39–16:42 UTC,” but
> the facilitator session and file mtimes place the run at 19:26–19:33
> (+03), i.e. 16:26–16:33 UTC. Use one clock (the facilitator session JSON)
> when judging a stall or a duration. The nahawand “~11 minutes” is close to
> the measured 10m32s from spawn to `out.zip`.

| Claim | Evidence | Verdict |
|---|---|---|
| **Snag 1:** Composer stalled after intake for ~5 min; resumed after Q1 | Intake 18:14:50; next file 18:24:21; Q1 18:16:48; result 18:26:34 | **False as stated.** The composer was working; the facilitator declared a stall after ~1m16s and sent Q1 mid-run. Q1 did not unblock it; Q1 returned only when the run finished. |
| **Snag 2:** Composer continued working during interrogation for ~11 min; 20 tool calls | Q1 18:16:48 → result 18:26:34 = **9m46s**; composer JSON absent | **Partly true, wrong cause.** Q1 overlapped the run. The duration is ~9m46s; the 20-tool-call count is not verifiable from the bundle. The root cause is early Q1, not composer interpretation. |
| **Snag 3:** Multiple tool calls per `opencode run`; Q1 11 min, Q2 2 min | Q1 9m46s; Q2 18:27:07→18:28:06 = **59s**; Q3 **57s**; Q4 **1m54s**; Q5 **1m39s**; Q6 **1m17s**; Q7 **59s**; Q8 **1m36s**; Q9 **48s** | **True observation, wrong category.** `opencode run` blocks until the composer stops; multiple tool calls are expected. Q2 was ~59s, not 2 min. This is a transport design property, not a composer snag. |
| **Snag 4:** Files written during interrogation | `build_fill.py`/`fill.json` 18:24:21; `song.abc` 18:24:57; `out.zip` 18:25:01; v1 artifacts 18:36:12 | **True, but a consequence of early Q1.** The protocol freeze should happen after `state="completed"`; the facilitator froze a partial run at 18:16:34 and started Q1 at 18:16:48. |
| **Snag 5:** Subagent follow-up queuing avoided | Native `opencode run` used | **Not a snag**; the fix worked. |
| **Snag 6:** Duplicate `<background-result>` | Two notifications at 18:26:34 (subagent + shell) | **True, handled; not a snag.** |
| **Snag 7:** Model differs from template default | Both preflights: `opencode/deepseek-v4.1-flash-free#low` | **True for both runs; not session-specific.** |
| **Snag 8:** Target profile loaded by default | Both preflights; 4 deltas | **True for both runs; a skill defect, not a session snag.** |
| **Snag 9:** `abc2midi` missing | Nahawand compile error; kurd `abc2midi OK` | **True for nahawand only; environment.** |
| **Snag 10:** `author_fill.py` rejects `|` | `author_fill.py:68`; nahawand `lines.json`; kurd used row mode | **True for nahawand only; skill bug.** |
| **Kurd:** No session management snags; one spawn; no polling; native CLI | One `subagent` at 19:26:09; no tool calls until 19:33:25; Q1–Q9 sequential | **True for session management.** But stale artifacts were present and hashed; that is a template hygiene defect the summary omits. |

---

## Omitted facilitator snags (nahawand)

These are not in the nahawand SNAGS file, although the user asked for them:

1. **Four spawn attempts** at 18:14:23, 18:14:29, 18:14:41, 18:14:49, with the
   same prompt and no `sessionID`. The tool returned the same session ID each
   time, so no duplicate child ID is visible, but the protocol says “Phase R
   uses the `subagent` tool once.” The facilitator’s own reasoning at 18:15:00
   says: “I think the issue is that I’m calling the subagent tool repeatedly.”
2. **Polling before the result:** `ls` at 18:15:00, `sleep 10 && ls` at
   18:15:13, `sleep 30 && ls` at 18:15:32, reads at 18:16:06, and repeated
   `cat`/`ls`/`sleep` from 18:19:20 to 18:25:26. `PROTOCOL.md` says: “Do not
   run `ls`, `sleep`, `ps`, `find`, or read the run directory.”
3. **Status question through `subagent` with `sessionID`** at 18:15:25.
   `FACILITATOR_PROMPT.md` says: “Do not send a status question” and “Do not
   use `subagent` with a `sessionID` for a question.”
4. **Q1 before the background result** at 18:16:48. The protocol says Phase I
   starts after Phase F, and Phase F confirms `state="completed"`.
5. **Partial freeze:** `sha256sum` of 3 files at 18:16:34, before `out.zip`.
   The final hash at 18:25:26 also preceded the official result at 18:26:34.
6. **No run-dir cleanup:** the kurd run dir contained stale files from a prior
   nahawand run (mtimes 19:08:43); the nahawand run dir was clean. This is a
   template hygiene defect, not a composer snag.

---

## Why the asymmetry happened

- The kurd facilitator followed the protocol: one spawn, end turn, wait.
  The composer was silent for ~6m21s before writing files; that was normal.
- The nahawand facilitator did not wait: it spawned repeatedly, polled, asked
  a status question, declared a stall after ~1m16s, and sent Q1 before the run
  finished. The composer then wrote files during the Q1 window, which the
  SNAGS recorded as “composer continued during interrogation.”
- The nahawand SNAGS therefore attributes to the composer a cascade that the
  facilitator started. The kurd run is the control: same composer model,
  similar silent generation, no polling, no “stall.”

The “10 snags” count is inflated:

- Genuine session-management issues: repeated spawns, polling, status
  question, early Q1/partial freeze (~4).
- Non-snags: native transport fix, duplicate notification (2).
- Shared skill/config: target profile, model route (2).
- Nahawand-only environment/skill: `abc2midi`, `|` (2).

The kurd “0 snags” is accurate for session management but omits the stale
run-dir hygiene issue.

---

## Recommendations for r2.4 template

1. **Enforce one spawn.** Add a wrapper or a preflight check that records the
   composer session ID and refuses a second `subagent` spawn without it.
2. **Enforce no polling.** After spawn, the facilitator ends the turn. Do not
   `ls`, `sleep`, `ps`, `find`, `cat`, or send a status question. If the model
   violates this, the SNAGS must record it as a facilitator snag, not a
   composer snag.
3. **Add a “silent generation is normal” note.** The composer may spend
   6–12 minutes before writing files (kurd 6m21s; nahawand 9m31s). Do not
   declare a stall before the `<background-result>`.
4. **Freeze once, after `state="completed"`.** A `freeze.py` should refuse if
   `out.zip` is absent or the result is not completed; a partial hash must be
   marked `partial` and redone.
5. **Clean the run dir before spawn.** `run_DIAGNOSE` must be empty; preflight
   should fail if it is not. The kurd stale artifacts are the example.
6. **Preflight `abc2midi` readiness** and install it before the run.
7. **Separate tables:** session snags, skill defects, environment/config.
   Do not combine them into one count.
8. **Require exact timestamps** from the facilitator session JSON, not memory.
   The “~5 minutes” and “11 minutes” figures are not exact.
9. **Record user mid-run messages as context.** The nahawand user asked for
   SNAGS at 18:19:20 while Q1 was running; polling had already started, but
   the request added pressure. The kurd user message came before the spawn.
10. **Use the kurd run as the control** when judging “stall” claims. A silent
    composer is not a stalled composer until the background result says so.

---

## Bottom line

- The nahawand SNAGS file is **not** a clean record of composer/skill problems.
  It is a record of a facilitator that violated the r2.3 protocol and then
  attributed the consequences to the composer.
- The kurd SNAGS file is **mostly accurate** on session management, but its
  “no snags” summary should also note the stale run-dir artifacts.
- The user’s intuition (“kurd fewer, nahawand more”) is correct as recorded,
  but the cause is **process**, not the composer or the skill.
- The r2.4 template should enforce the protocol mechanically, not rely on the
  facilitator model to follow prose instructions.
