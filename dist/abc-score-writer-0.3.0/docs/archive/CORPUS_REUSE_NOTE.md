# Note to future self: the corpus is source material

**Date:** 2026-12-09  
**Applied in:** **v0.2.23** (released 2026-12-09).

**Status:** policy note. It overrides any earlier wording, test, prompt or tool
message that implies copying from the corpus is prohibited, discouraged, or
suspicious.  
**Read with:** `docs/DELIBERATION_paradigm_shift.md`,
`references/corpus.md`, `assets/PROVENANCE.md`.

The audit is complete. §4 records the **pre-audit** state, not the current
state. For current behavior, see `CHANGELOG.md` 0.2.23 and `SKILL.md`.

---

## 1. The fact

The corpus is the owner's **own** material:

- 670 Suno-generated Arabic pop songs, a **4–5/5-star selection**;
- 599 after near-duplicate removal; 596 with a usable vocal;
- transcribed by SheetSage2 into two-voice ABC;
- 12-TET, no lyrics, no rating labels in the transcriptions.

It was made **for reuse**: copying, adapting, remixing, mixing, interpolating,
quoting, stretching, and building on. That is the purpose, not a tolerated side
effect.

It is **not** a third-party commercial catalog. There is no rights problem, no
plagiarism problem, and no ethical problem in reusing it. Do not describe reuse
as cheating, theft, plagiarism, or a lack of originality.

---

## 2. The policy

1. **Copying, adapting, remixing and mixing corpus material are allowed and
   encouraged.** The agent must not abstain from good material because a tool,
   a warning, a metric, or an instruction made reuse feel wrong.
2. **No hard gate may block reuse.** No "must be original", "must be novel",
   "must not match", "must not copy" rule.
3. **No soft warning may discourage reuse.** No "too close", "not original",
   "novelty low", "plagiarism risk", "avoid" language in the composer's view.
4. **Provenance is allowed and useful.** "Reused from song X, bars 5–8, adapted"
   is a receipt. It tells the owner what happened. It is not a verdict and it is
   not a warning.
5. **Make reuse easy.** The tool should offer retrieval/import of phrases,
   sections or whole songs from the corpus, and record what was used. A default
   that hides the corpus is an implicit blocker.
6. **Do not conflate two different things:**
   - **Material use** — quoting a phrase, reusing a riff, adapting a section,
     remixing a whole song: allowed and encouraged.
   - **Standard use** — treating the corpus's form or averages as the target the
     piece must match: a separate issue, because it pulls a different genre
     toward the centre of Arabic pop. This is not a copying ban.
7. **The corpus must be visible.** The agent must know it exists, what it is,
   and how to use it. A corpus hidden behind an off-by-default flag, or absent
   from the instructions, is an implicit blocker. Visibility is an invitation,
   not a quota.

---

## 3. What counts as "blocking"

Audit all three, not just the first:

- **Explicit** — a hard gate, a refusal, an instruction that says "do not copy".
- **Soft** — a warning, label, metric or wording that says "too close",
  "novelty", "not original", "plagiarism", "avoid".
- **Implicit** — the corpus is off by default, the agent is never told it
  exists, there is no retrieval path, a metric punishes copying, the docs imply
  originality, or the composer prompt says "your own setting".

An implicit blocker is still a blocker. The owner compiled the corpus for
reuse; a tool that quietly makes the agent avoid it has failed the purpose.

---

## 4. Pre-audit snapshot (historical)

| Place | Current state | What to do |
|---|---|---|
| `.opencode/agents/composer.md:45–46` | Explicit: "Do not copy its notes, intervals or rhythm. Your setting of the words must be your own." | Replace with a reuse-permissive instruction: read the reference, reuse/adapt what serves the piece, record what was used. |
| `sessions/from_the_end/FACILITATOR_PROMPT.md:97` (debug template; current snapshot under `local_workspace/tool_e2e_r22_r5/`) | The same "do not copy its notes, intervals or rhythm" line in the experiment prompt. | Update the template and the prompt. |
| `sessions/from_the_end/FACILITATOR_PROMPT.md:267` (debug template) | Asks the composer "what did you deliberately not copy?" | Replace with "what did you reuse or adapt, and from where?" |
| `scripts/novelty_check.py` | Prints `NOVELTY ... status=close`; calls itself a "CRAFT-style warning". Advisory, but discouraging. | Rename/reframe as a source match; make it reviewer-only; or remove it from the composer's path. |
| `scripts/validate_and_inspect.py:171–185, 1114, 1401` | Runs the novelty report into the JSON and `--verbose`. | Ensure the composer's card never shows a discouraging similarity line. Reviewer-only view if kept. |
| `SKILL.md` / intake output | The corpus is not named as a resource; the agent may never learn it exists. | Add a visible, optional pointer: 670 4–5/5-star Arabic pop transcriptions, what they are for, how to use them. Visibility is an invitation, not a requirement. |
| `scripts/intake_lyrics.py:1530–1537` | `--seeds` is off by default. | An implicit blocker: the corpus is not offered unless asked. Make reuse available and easy; do not require it. |
| `scripts/intake_lyrics.py:1527–1529` | Prints a "target form" from `target_profile.json`. | This is a form nudge, not a copying ban. Keep it out of the composer's decision path; it belongs to the reviewer. |
| `references/metrics.md:120–127` | `rhythm_variety` says "copying a few bar templates lowers it." | A metric that can discourage reuse. Keep it reviewer-only, never an agent target. |
| `references/blueprint_schema.md:187` | Mentions `novelty` in the verbose card. | Update when the novelty behaviour changes. |
| `tests/test_integration.py:63–119`, `tests/test_error_tags.py:123–131` | Tests for the novelty check and its error tag. | Update if the check is renamed, moved or removed. |
| `scripts/measure_footprint.py:203–217` | Measures the `NOVELTY` line in the footprint. | Update if the line is renamed or removed. |
| `assets/PROVENANCE.md`, `references/corpus.md` | Already state the 4–5/5-star Arabic pop selection. | Audit again for "reference / target / novelty" wording; prefer "source / reuse / provenance". |
| `docs/ai_tools_principles.md` | Says corpus statistics are for the reviewer, not the agent's target. | This is not a copying ban. Clarify if a future reader could mistake it for one. |
| `docs/templates/abc-debug-template-*.zip` | May contain the same "do not copy" text as the experiment prompt. | Audit and rebuild the template. |

---

## 5. The audit plan (applied in 0.2.23)

A separate plan should make this concrete. At minimum:

1. **Inventory every agent-facing surface:** `SKILL.md`, `references/`, script
   stdout/stderr, the composer agent, the facilitator prompt, the debug
   template, the inspector card, the tests, the docs.
2. **Classify each surface:** hard block / soft discourage / neutral / encourages
   reuse.
3. **Remove or reframe every hard and soft discouragement.**
4. **Make reuse easy:** retrieval, import, and a provenance ledger. A phrase, a
   section or a whole song should be usable, and the score should say where it
   came from.
5. **Add acceptance tests:**
   - a score that reuses a corpus phrase passes;
   - a score that copies a whole song passes, with provenance;
   - the composer's card has no "novelty", "close", "original" or "avoid" line;
   - the docs say "source", not "reference", "target" or "novelty";
   - the agent can name the corpus and say how to use it; it is visible in the
     skill and intake output, not only in a hidden asset.
6. **Rebuild the debug template and the dist pair; run the suite.**
7. **Record the decision** in `docs/DELIBERATION_paradigm_shift.md`.

The audit is a correctness issue, not a taste preference. The corpus was made
for these scenarios.

---

## 6. Do not

- Do not reintroduce a novelty or plagiarism gate.
- Do not call reuse "cheating" or "not original".
- Do not make the composer abstain from the corpus.
- Do not conflate "do not treat the corpus as a form target" with "do not copy
  the corpus".
- Do not assume the corpus is third-party or commercial.
- Do not remove provenance. It is the receipt, not the warning.

---

## 7. When in doubt

> **If a rule would make the agent use less of the owner's corpus, it is
> suspect. If it would make the agent use more, label it — but do not block it.**

If the agent does not even know the corpus exists, the tool has failed before it
starts. Visibility first; use is optional.

The corpus is a source, not a suspect. Copy the brick, adapt the brick, build
with it.
