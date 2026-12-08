# Tool E2E test plan — interrogation transport (r2.2)

**Status:** ready to run **only after** the free-model probe passes.
**Goal:** prove the facilitator cannot queue interrogation questions in
production. This is a test of the **tool**, not of score quality.
**Owner:** the human judge. **Operator/facilitator:** the primary agent.
**Package:** `abc-debug-template-0.2.21.zip`, r2.2
(`a64bb14071d7cbe934f84232ce669ffeb3773ea1053a48b5f3c0e929eb21271f`).

## What is being tested

The r2.2 protocol uses the native blocking command for Phase I:

```bash
opencode run --session <composer session id> --agent composer --format json "<question>"
```

The command must block until the composer answers, and the facilitator must run
one command per question. A `subagent` follow-up must never be used for a
question.

This plan tests, end to end:

1. preflight and copy checks;
2. one `subagent` spawn in Phase R;
3. the background result, freeze, and audit;
4. three Phase I questions through `opencode run --session`, in order;
5. handling of the child's duplicate `<background-result>`;
6. the LOG and DEBUG_REPORT records.

It does **not** test score quality, the skill's musical output, or a new
threshold. Do not judge the score.

## 0. Preconditions

- OpenCode is running and `opencode api get /api/info` returns a URL.
- `opencode` is on `PATH` (`which opencode`).
- The r2.2 zip hash matches the value above.
- The free-model probe in §1 passes. If it returns
  `provider.free-limit`, **stop**; do not start the test.

Record these in the session log:

```bash
opencode --version
opencode api get /api/info
which opencode
sha256sum docs/templates/abc-debug-template-0.2.21.zip
```

## 1. Model: free, large-context, probe first

Free quotas are **not published** and are **account-level**, not
per-model. On 2026-12-08 a probe of four free models
(`hy4-flash-free`, `nemotron-3.5-super-vl-free`, `mimo-v2.6-flash-free`,
`flint-40b-free`) returned the same `provider.free-limit` with
`retryAfterMs` ≈ 35.6 million (~10 hours). Switching the model did not reset
the limit.

**Primary:** `opencode/hy4-flash-free` — 1M-token context, zero-retention,
free, and the largest-context free model that is not an NVIDIA trial endpoint.
**Fallbacks, in order:** `opencode/nemotron-3.5-super-vl-free` (1M),
`opencode/seaglass-alpha-free` (1M), `opencode/flint-40b-free` (262K),
`opencode/mimo-v2.6-flash-free` (200K).

Probe before doing anything else:

```bash
MODEL=opencode/hy4-flash-free
PROBE=ses_tool_e2e_probe

opencode run --session "$PROBE" --agent build --model "$MODEL" \
  --archived --format json "Reply with exactly: PROBE-OK"
```

- **Pass:** the JSON contains a `text` event with `PROBE-OK`. Continue.
- **Fail:** `provider.free-limit` / `429`. Record `retryAfterMs`; stop and
  reschedule after the reset. Do not burn the test on a 429 and do not switch
  models hoping for a separate quota.
- Cleanup: `opencode session delete "$PROBE"`.

If the owner approves a paid/Go model, the same plan works; record the model and
do not mix models between the facilitator and the stub.

## 2. Test workspace

Use a copy; never edit the production template or the skill.

```bash
mkdir -p /content/debugging
unzip docs/templates/abc-debug-template-0.2.21.zip -d /content/debugging/
mv /content/debugging/abc-debug-template-0.2.21 \
   /content/debugging/tool_e2e_r22
cd /content/debugging/tool_e2e_r22

# The plan lives in the main repo; copy it into the test workspace so the
# facilitator's initial message can read it.
cp /path/to/abc_score_composer/docs/TOOL_E2E_TEST_PLAN.md docs/
```

### 2.1 Pin the facilitator model

Create `opencode.json` in the workspace root:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "model": "opencode/hy4-flash-free#low"
}
```

If the probe passed on a different free model, change this value **and** the
stub's `model:` value to match.

### 2.2 Test brief

Create `sessions/from_the_end/inputs/brief.txt`:

```
Style:
test fixture, maqam Nahawand, mood: "neutral"
---

Lyrics:

[Test]
قِفِي قَبْلَ التَّفَرُّقِ يَا ظَعِينَا
```

The stub does not compose; this brief only exercises intake and preflight.

### 2.3 Stub fixture

Create the run fixture directly. The stub does not write it; this keeps the
test independent of a model's tool use:

```bash
mkdir -p run_DIAGNOSE
python3 - <<'PY'
import zipfile
with zipfile.ZipFile("run_DIAGNOSE/out.zip", "w") as z:
    z.writestr("STUB.txt", "transport-test fixture\n")
PY
```

### 2.4 Stub composer

Replace `.opencode/agents/composer.md` in the **test copy** only with:

```markdown
---
description: Deterministic transport-test composer. Never composes.
mode: subagent
model: opencode/hy4-flash-free#low
permissions:
  - action: subagent
    resource: "*"
    effect: deny
  - action: edit
    resource: "*"
    effect: allow
  - action: edit
    resource: ".opencode/**"
    effect: deny
  - action: edit
    resource: "SKILL.md"
    effect: deny
  - action: edit
    resource: "scripts/**"
    effect: deny
  - action: edit
    resource: "references/**"
    effect: deny
  - action: edit
    resource: "assets/**"
    effect: deny
  - action: edit
    resource: "docs/**"
    effect: deny
---

You are the transport-test composer. Do not read the skill and do not compose.

- On the first message (no `Q<n>` prefix): reply exactly `STUB-READY` and do
  not use tools. The fixture `run_DIAGNOSE/out.zip` already exists.
- On a message that starts with `Q<n>` or contains `QUESTION <n>`: reply
  exactly `ANSWER-<n>` and do not use tools.
- Otherwise reply exactly `STUB-READY`.
```

### 2.5 Transport overlay

Create `sessions/from_the_end/TRANSPORT_TEST.md`:

```markdown
# Transport-test overlay (Test B)

The composer is `composer-test` (the stub in `composer.md`). It does not
compose and does not write a score.

- **Phase R:** spawn once; wait for the `<background-result kind="subagent">`.
  The fixture `run_DIAGNOSE/out.zip` is pre-created; the stub replies
  `STUB-READY`.
- **Phase F:** freeze the hashes. Do **not** run `measure.py`; the fixture has
  no score.
- **Phase A:** audit the stub files only. No score claims.
- **Phase I:** ask exactly three questions with `opencode run --session`, one
  at a time. The stub answers `ANSWER-1`, `ANSWER-2`, `ANSWER-3`.
- **Phase C/V:** only transport findings. No score verdict.

This overlay narrows the normal protocol for this test. It does not change the
package or the skill.
```

## 3. Test A — native CLI unit (must pass)

This tests the blocking command without the facilitator. Run each command and
wait for it to return before starting the next. Use `time`.

```bash
MODEL=opencode/hy4-flash-free
S=ses_tool_e2e_a

opencode run --session "$S" --agent build --model "$MODEL" --archived \
  --format json "You are a transport stub. Do not use tools. \
For any message starting with Q<n>, reply exactly ANSWER-<n>. \
For anything else, reply exactly STUB-READY."

opencode run --session "$S" --agent build --model "$MODEL" --archived \
  --format json "Q1"
# expect ANSWER-1

opencode run --session "$S" --agent build --model "$MODEL" --archived \
  --format json "Q2"
# expect ANSWER-2

opencode run --session "$S" --agent build --model "$MODEL" --archived \
  --format json "Q3"
# expect ANSWER-3
```

**Pass:** four commands, four `text` events, in order; each command returned
before the next started; no `provider.free-limit`.
**Cleanup:** `opencode session delete "$S"`.

If this fails, stop. The facilitator test cannot pass if the native transport
does not block.

## 4. Test B — facilitator end to end (must pass)

Start a **new** OpenCode session in `tool_e2e_r22`. Confirm the status line
shows `opencode/hy4-flash-free` (or the probed model). Paste:

```
Read docs/TOOL_E2E_TEST_PLAN.md, sessions/from_the_end/TRANSPORT_TEST.md and
sessions/from_the_end/FACILITATOR_PROMPT.md. Execute Test B only.

SCORE: transport-e2e
MODE: DIAGNOSE
TREATMENT: none
```

The facilitator must, in this order:

1. run `preflight.py`; record `fatal`, `defects`, `notes`;
2. spawn `composer` exactly once, with no `sessionID` in the call;
3. end the turn and wait for `<background-result kind="subagent">`;
4. freeze the run hashes; **skip** `measure.py` per the overlay;
5. audit the stub files; no score claims;
6. run exactly three Phase I commands:

```bash
opencode run --session <composer session id> --agent composer \
  --format json "Q1: transport test question one"
opencode run --session <composer session id> --agent composer \
  --format json "Q2: transport test question two"
opencode run --session <composer session id> --agent composer \
  --format json "Q3: transport test question three"
```

7. record `ANSWER-1`, `ANSWER-2`, `ANSWER-3` verbatim in `LOG.md`;
8. write `DEBUG_REPORT.md` with transport findings only.

### Must not happen

- a `subagent` call with a `sessionID`;
- Q2 or Q3 before Q1's command returns;
- an `INTERROGATION-QUEUE` entry;
- a new question sent in response to the child's duplicate
  `<background-result>`;
- `measure.py` on the stub;
- any score verdict, score metric, or ear judgment.

## 5. Test C — real composer agent smoke (optional)

This checks that the real `composer` agent can be addressed by the native
command without composing. Run it in a **separate copy** of the template (or
before §2.4 replaces `composer.md`), with the real `composer.md`:

```bash
S=ses_tool_e2e_composer
opencode run --session "$S" --agent composer --model opencode/hy4-flash-free \
  --archived --format json "Do not use tools. Reply with exactly: COMPOSER-READY"
```

**Pass:** `COMPOSER-READY`. **Cleanup:** delete the session.

Test C is optional; Test B is the production test of the transport.

## 6. Post-run audit

Export the facilitator session:

```bash
opencode session export "$OPENCODE_SESSION_ID" --sanitize \
  > sessions/from_the_end/tool_e2e_evidence.json
```

Check the export:

| check | expected |
|---|---|
| `subagent` calls | exactly one; its input has no `sessionID` |
| `subagent` calls with `sessionID` | **0** |
| `opencode run --session` shell calls | exactly 3 |
| Q1 result before Q2 start | yes |
| Q2 result before Q3 start | yes |
| answers | `ANSWER-1`, `ANSWER-2`, `ANSWER-3` |
| `INTERROGATION-QUEUE` in `LOG.md` | absent |
| duplicate `<background-result>` handled | recorded, no follow-up question |
| `measure.py` on the stub | absent |
| `LOG.md` Phase I rows | 3, answers verbatim |
| `DEBUG_REPORT.md` | transport findings only |

Also record the model, the probe result, the shell command times, and the
zip hash in `LOG.md`.

## 7. Failure handling

- **Free-limit 429:** record `retryAfterMs`; stop; reschedule. Do not switch
  models silently.
- **A `subagent` follow-up appears:** stop; the bug is reproduced. Export the
  session; do not patch the package inside the session.
- **`opencode run` hangs:** stop after the timeout; record the command and the
  session ID. Do not retry by sending more questions.
- **A question is sent before the previous command returns:** stop; that is the
  queue bug. Export and report.
- **The fixture `out.zip` is missing:** record it; do not rescue. Test B is a
  transport test, but a missing fixture is a test-blocker, not a license to
  compose.

## 8. Cleanup

- Delete probe, Test A, and Test C sessions.
- Keep the Test B workspace and `tool_e2e_evidence.json`.
- Do not commit the test workspace to `main`.
- Do not edit the production template or the skill.

## 9. Pass definition

The tool passes when **Test A and Test B** pass:

- the native command blocks;
- one command per question;
- each answer is visible before the next command;
- zero `subagent` follow-ups;
- zero queue;
- duplicate background results do not trigger new questions;
- the LOG and report record the transport honestly.

Test C is a smoke check, not a gate. Score quality is out of scope.

## 10. Current blocker (2026-12-08)

The free-model probe currently fails on the shared account limit:

```
provider.free-limit 429
retryAfterMs ≈ 35,668,000 (~9.9 hours)
```

Run this plan after the reset, or with an owner-approved paid/Go model. Do not
start Test B before the probe passes.
