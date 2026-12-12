# `SKILL.md` rot audit — before P0

**Date:** 2026-12-07. **File:** `SKILL.md`, v0.2.20: 201 lines, **1,271 words**.
**Why this exists:** P0 removes taste constraints from the code. If it is
patched into the current text, it will add a fourth layer of caveats to an
already duplicated document. The file must be consolidated first, in the same
change set as P0, with no net growth.

## Diagnosis

The rot is not "too many words" alone. It is **three copies of the same rules**
and **three descriptions of the duration window**, plus numbers that P0 will
make false. A patch-by-patch P0 would leave the old sentences in place and add
"but now..." after them. That is how the file rots.

| rot type | evidence | count |
|---|---|---:|
| Contradiction | "You write the Blueprint" (L17-18) vs "One compact file, not a full Blueprint" (L76) | 1 |
| Stale after P0 | DURATION as a fix order (L23, L127, L141); 66/110 + down-walk + ≤20% (L46-47); `TARGET edited` (L25, L127, L144) | 3 blocks |
| Duplication | the duration window is described at L42-50, L125-127, L141-142; the four craft rules at L178-191 duplicate `references/vocal_craft.md`'s four rules | 2 clusters |
| Taste numbers | 66/110, 20%, 1-1.3 notes/syllable, 4/5 bars as a rule | 4 |
| Bloat | 18-line form-plan JSON (L56-66); delivery section repeats the path rule (L165-176) | 2 |
| Unclear/stale | "`target form` is one-file evidence (n=1)" (L71-72) | 1 |

## Line-by-line findings

| lines | text / issue | type | action |
|---|---|---|---|
| 17-20 | "You write the Blueprint" — but section 2 says fill, not Blueprint | contradiction | "You write the fill (and a form plan when needed); intake writes the skeleton." |
| 22-26 | "Fix hard-gate errors and the lyric `DURATION` window until they pass … A target the owner edited is reported" | stale after P0 | "Fix hard gates. Everything else is a report; only an owner-declared target can fail." |
| 40 | "sections, bars, `syl` and `meta.targets` are defaults" | taste targets | remove `meta.targets`; keep sections/bars/syl as starting points |
| 42-50 | the full duration paragraph: p95 formula, 66/110, down-walk, ≤20%, form-plan escape | stale + taste + duplication | replace with 3 lines: intake counts letters and reports a window; it does not choose tempo or cap the share; the composer sets tempo/form, the tool reports |
| 46-47 | "Tempo starts at 66 … walks down … non-vocal bars stay ≤20%" | charter violation | delete |
| 48-50 | "A tempo in the brief wins … A form plan wins (window reported, not enforced)" | stale after P0 | "A tempo in the brief is used as given. A form plan sets the form. Both are choices, not gates." |
| 52-72 | 18-line form-plan JSON | bloat | trim to one 5-line example; point to `tests/fixtures/form/goldfish_form.json` |
| 71-72 | "`target form` is one-file evidence (n=1)" | unclear/stale | remove or explain in the fixture |
| 83-90 | fill instructions; L89-90 duplicate `vocal_craft.md` rule 4 | duplication | keep one line; move the detail to `vocal_craft.md` |
| 120-124 | hard-gate list | mostly keep | keep; make `range` owner-configurable; separate `bad_duration` (representation) from the lyric window |
| 125-129 | "Fix only a hard gate, `TARGET edited` or `DURATION` … `--strict` fails a declared hard target" | stale/taste | "Fix hard gates only. Measurements are reports. `--strict` applies only to targets the owner declared." |
| 139-146 | Release: "the lyric `DURATION` window passes … `TARGET edited` means …" | stale | "Release when the hard gates are clean and `syl` covers the vocal bars." |
| 178-191 | "Four rules" — duplicates `vocal_craft.md`'s four rules, including 4/5 bars and 1-1.3 notes/syllable | duplication + taste | remove the section from SKILL.md; keep one pointer to `vocal_craft.md` |
| 189-190 | "Use mostly short notes (1-1.3 per syllable)" | taste number | move to `vocal_craft.md` as information; no number in the contract |
| 193-194 | Maqam note — duplicates `maqam.md` | duplication | one-line pointer |
| 196-201 | "Rules" — good, but conflicts with the "Four rules" heading | structure | rename to "Ground rules"; keep |

## One home per rule

After consolidation, each rule has exactly one home. `SKILL.md` links; it does
not repeat.

| topic | single home | `SKILL.md` role |
|---|---|---|
| loop, file names, delivery | `SKILL.md` | full |
| hard gates (closed/technical) | `SKILL.md` + `compile_abc.py` | list + pointer |
| craft (line shape, breath, motif, arc, examples) | `references/vocal_craft.md` | one pointer |
| measurements and definitions | `references/metrics.md` | one pointer |
| fill/skeleton/form schema | `references/blueprint_schema.md` | one pointer |
| maqam degrees | `references/maqam.md` | one pointer |
| corpus/target statistics | `docs/` (human review) | none |
| charter rationale | `docs/ai_tools_principles.md` | none |

## Target structure

1. **What this is** (2 lines) + the loop.
2. **Intake** — files, line table, form plan (short example), duration/tempo:
   the composer chooses; the tool reports.
3. **Write the fill** — compact row, rests, motif pointer, schema pointer.
4. **Compile and inspect** — hard gates only; reports vs targets.
5. **Patch the Blueprint** — one small unit.
6. **Deliver `out.zip`** — prefixes, one command, one path rule.
7. **Ground rules** — model composes / tools measure; stdlib; abc2midi.

No "Four rules" section (moved), no duration formula (point to metrics),
no 66/110/20%/1-1.3 anywhere.

## Budget and anti-rot guard

- **Word budget:** ≤ 1,050 words (currently 1,271). P0 must **reduce** the
  count, never increase it.
- **New test:** `tests/test_skill_md_contract.py`:
  - word count ≤ 1,050;
  - no banned tokens/phrases: `66`, `110`, `20%`, `non-vocal bars stay`,
    `walks down`, `1-1.3`, `1–1.3`, `TARGET edited`, `DURATION window until`;
  - required sections present: Intake, Write, Compile, Deliver, Ground rules;
  - exactly one pointer to `references/vocal_craft.md`.
- **Rule:** a future patch that adds a taste number or a second copy of a rule
  fails the test before it reaches `SKILL.md`.

## What this changes about P0

P0 is no longer "patch the code, then update the text". It is one change set:

1. P0 code (remove the share cap, the tempo walk, the default targets).
2. `SKILL.md` consolidation (delete the old window/tempo text, move the four
   rules to `vocal_craft.md`, add the "composer chooses" paragraph).
3. `tests/test_skill_md_contract.py`.
4. The existing tests that encode 20%/66/window behavior.
5. One measurement on the same poem, composer free.

If the text is consolidated after the code, the old sentences survive and the
file rots. If it is consolidated before the code, the text describes behavior
that does not exist yet. They must land together.

## Second-order rot (session docs)

The session folder has grown: `LOG.md`, `VERDICT.md`, `MAP.md`, `round1/`,
`blind/`, `blind_preset_c/`, `audio/`, `listen/`, `measure.py`. That is
appropriate for an experiment, but it is not the skill. Keep the boundary:

- `docs/` — durable rationale and playbooks (`charter_audit.md`,
  `suno_upload_playbook.md`).
- `sessions/from_the_end/` — evidence and run artifacts.
- `SKILL.md` + `references/` — the agent-facing contract.

Do not move experiment history into the skill package. Do not let a session
doc become a second source of truth for a rule.
