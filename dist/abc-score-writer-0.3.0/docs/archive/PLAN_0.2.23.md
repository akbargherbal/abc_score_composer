# Implementation Plan — 0.2.23 corpus reuse audit

**Date:** 2026-12-09  
**Status:** ready to execute  
**Base:** `main` at `9ccfc82` (VERSION 0.2.22)  
**Policy source:** `docs/CORPUS_REUSE_NOTE.md` — especially §3 (what counts as a
blocker) and §5 (the audit plan)  
**Read with:** `docs/DELIBERATION_paradigm_shift.md` §3.5 and §6.3

---

## 0. Decisions locked

- **The corpus is the owner's material.** Copying, adapting, remixing, mixing,
  interpolating and quoting it are allowed and encouraged. This release removes
  the barriers; it does not add a permission system.
- **Material use is not standard use.** Reusing a phrase, section or whole song
  is the point. Using the corpus's form or averages as the target the piece must
  match stays out of the composer's decision path. That distinction is the
  whole audit.
- **No hard gate may test originality.** No gate, refusal, error tag or
  `--strict` rule may block a score because it is close to, or copied from, the
  corpus.
- **No soft warning may discourage reuse.** The composer's card, stdout, JSON
  and prompts must not say "novelty", "close", "not original", "plagiarism",
  "too close" or "avoid" about source material.
- **Provenance is a receipt, not a verdict.** `meta.provenance` records what was
  used, where it came from and how it was adapted. It is optional and never
  blocks delivery.
- **Could the corpus be reused?** Yes, and the agent must be able to see it.
  `SKILL.md` names it; intake offers seeds by default; `corpus_use.py` retrieves
  and imports phrases; provenance is packaged. Use remains optional, not a quota.
- **Keep the source matcher, demote its judgment.** `novelty_check.py` becomes a
  neutral reviewer-only source matcher. It reports the closest source and
  containment; it no longer reports `status=close` or `status=ok`, and it is
  absent from the default and `--verbose` composer output.
- **`--seeds` defaults to 3.** The current off-by-default seed path is an
  implicit blocker. `--seeds 0` opts out. The block stays under 400 bytes.
- **The corpus itself is not re-shipped.** The 670 ABC files are external. The
  shipped phrase bank, fingerprints and profile remain the retrieval material.
  Whole-song and section reuse are recorded through the provenance ledger.
- **This is not the full paradigm shift.** No brief/shape/contract pipeline in
  this release. This is §5 of the policy note, nothing more.
- **Rebuild the debug template and the dist pair.** 0.2.23 ships with
  `docs/templates/abc-debug-template-0.2.23.zip`, `dist/*.zip` and `.skill`.

### Charter alignment (`docs/ai_tools_principles.md`)

| Item | Class | Why |
|---|---|---|
| Source matcher, renamed and neutral | Reviewer-only context | It is a measurement of similarity, not a composition rule. |
| `meta.provenance` | Optional record | It answers "what did you use?"; it is not a gate and has no target. |
| Default seeds | Invitation, not quota | Visibility is required; using a seed is not. |
| Target-form print removal | Order/default change | Form statistics belong to the reviewer; the composer decides form. |
| No new musical threshold | — | This release changes vocabulary, access and records, not music. |

**What the composer loses:** nothing musical. The same fill produces the same
score. The composer gains a visible source, seeded phrases, a retrieval command
and a place to record reuse.

---

## 1. Baseline

Verified on `main` at `9ccfc82`:

- `python3 -m pytest -q` → **259 passed, 3 skipped** with `abc2midi` present
  (the release environment; this sandbox may lack it).
- `VERSION` = `0.2.22`; `SKILL.md` frontmatter = `0.2.22`.
- `SKILL.md` is **1,077 words** against a **1,150-word** contract budget.
- `dist/abc-score-writer-0.2.22.zip` and `.skill` exist.
- Working tree clean.

Before each commit: run the focused tests, then the full suite.

### The current blockers

| Surface | Current state | Class | Action |
|---|---|---|---|
| `.opencode/agents/composer.md` in the debug template (lines 47–48) | "Do not copy its notes, intervals or rhythm. Your setting of the words must be your own." | Explicit | Replace with a reuse-permissive instruction and provenance. |
| `FACILITATOR_PROMPT.md` in the debug template (lines 99 and 288; line numbers drift) | The same "do not copy" line; asks "what did you deliberately not copy?" | Explicit | Replace both with "reuse/adapt" and "what did you reuse, and from where?" |
| `scripts/novelty_check.py` | Prints `NOVELTY ... status=close`; docstring calls itself a warning. | Soft | Neutral `SOURCE MATCH`; no status; reviewer-only. |
| `scripts/validate_and_inspect.py` (171–193, 1114, 1401) | Runs the novelty report into JSON and `--verbose`. | Soft | Remove from composer card/JSON; add `--sources` reviewer view. |
| `scripts/intake_lyrics.py` (1527–1537) | `--seeds` is off by default; prints a "target form". | Implicit | Seeds on by default; target form behind `--reviewer`. |
| `SKILL.md` | The corpus is not named as a resource. | Implicit | Add a short visible pointer with the numbers and the optional seed path. |
| `references/corpus.md` | "Target profile" heading; no reuse section. | Soft / implicit | "Source profile"; reuse and provenance instructions. |
| `references/metrics.md` (120–127) | "copying a few bar templates lowers it." | Soft | Reframe as a pitch-blind description; never a target. |
| `references/blueprint_schema.md` (187) | Mentions `novelty` in the verbose card. | Implicit | Update; add `meta.provenance` schema. |
| `assets/PROVENANCE.md` | Calls the assets "advisory aids" and the check a "novelty check". | Soft | Source language; receipt language; refresh hashes. |
| `docs/ai_tools_principles.md` | Reviewer-only statistics could be mistaken for a copying ban. | Implicit | Add the material-use vs standard-use clarification. |
| `tests/test_integration.py`, `tests/test_error_tags.py`, `tests/test_skill_md_contract.py`, `scripts/measure_footprint.py` | Assert the old novelty/seed behaviour. | Support | Rewrite around source match, default seeds and visibility. |
| `sessions/from_the_end/LOG.md`, `MAP.md`, `round1/LOG.md` | Historical runs quote the old instruction. | Evidence | Do not rewrite history; add a superseded note where needed. |

---

## 2. Workstream A — docs, prompts and visibility

### A1. `SKILL.md`: name the corpus

Add a short **Corpus** paragraph, roughly 45–60 words, no new threshold:

- the owner's 4–5/5-star Arabic pop selection: 670 Suno-generated songs, 599
  after dedup, 596 with a usable vocal, transcribed by SheetSage2;
- it is **source material**: copy, adapt, remix, reuse;
- intake prints optional `SEED` phrases from `assets/phrase_bank.json` by
  default (`--seeds 0` opts out);
- record reuse with `corpus_use.py` / `meta.provenance`; provenance is a
  receipt, not a warning;
- point to `references/corpus.md` and `assets/PROVENANCE.md`.

Update the References line and the frontmatter version. Keep the addition small:
`tests/test_skill_md_contract.py` has only 73 words of headroom. If the final
text exceeds 1,150 words, trim elsewhere first; raise `MAX_WORDS` only with a
note in the test explaining the 0.2.23 policy addition, and update
`measure_footprint.py` / its baseline comment in the same commit.

Required words in `SKILL.md`: `corpus`, `source`, `SEED` or `phrase_bank`,
`provenance`. Forbidden phrases: `do not copy`, `not original`, `novelty`,
`plagiarism`, `too close`, `your own setting`.

### A2. `references/corpus.md`: source profile and reuse

- Rename "Target profile (0.2.6)" to **"Source profile (0.2.6)"**. Keep the
  measured numbers and their provenance; change the framing: these describe the
  owner's source material, not a standard the piece must match.
- Add a **"Reuse"** section: copying, adapting and remixing are allowed; the
  phrase bank is a library; `corpus_use.py` is the retrieval path; provenance
  examples for a phrase, a section and a whole song.
- Keep the distinction explicit: **source statistics for the reviewer** vs
  **source material for the composer**. The first is context; the second is
  allowed and encouraged.
- State the limits plainly: 12-TET, no lyrics, one transcriber, one broad genre.

### A3. `references/metrics.md`: remove the discouraging sentence

At the `rhythm_variety` definition (~120–127), replace:

> "A copied chorus counts once, so a verbatim repeat neither raises nor lowers
> it. ... copying a few bar templates lowers it."

with a neutral description: the metric is pitch-blind, counts distinct
`(type, duration)` bar patterns, is a reviewer statistic, and never asks the
composer to avoid reuse. Keep the existing "verbose/JSON only; no order" rule.
Do not remove the metric; it is not a gate and the reviewer still uses it.

### A4. `references/blueprint_schema.md`: provenance and source match

- Replace the `--verbose` novelty sentence with: `--verbose` adds the full
  measurement card and `LOCATIONS`; the source match is reviewer-only and
  available with `--sources`.
- Add `meta.provenance` to the `meta` section:

```json
{"meta": {"provenance": [
  {"line": "verse_1.L1", "kind": "phrase",
   "phrase_id": "P001", "source_id": "suno-0031.abc",
   "source_bars": [63, 64], "adaptation": "kept rhythm; new ending"}
]}}
```

- Accepted `kind` values: `phrase`, `section`, `whole-song`. Fields are
  descriptive; the compiler copies them to the report and package and does not
  judge them.
- Add the `corpus_use.py` commands to the examples.

### A5. `assets/PROVENANCE.md` and `docs/ai_tools_principles.md`

- `assets/PROVENANCE.md`: replace "advisory composition aids ... and not a
  plagiarism verdict" with source/receipt language; rename the novelty check to
  the source matcher; keep the license and commit pin; refresh every changed
  hash and byte count at release.
- `docs/ai_tools_principles.md`: add one short paragraph after the
  reviewer-statistics rule: statistics from liked works are for the reviewer and
  must not become the agent's target; **this is not a ban on reusing the
  material itself**. Copying, adapting and remixing the owner's corpus are
  allowed. This closes the one place a future reader could mistake the charter
  for a copying ban.

### A6. Composer and facilitator prompts

Edit the debug template's `.opencode/agents/composer.md` (lines 47–48):

> If a reference or corpus score is attached, read it for shape, delivery and
> material you can reuse. Copy, adapt or remix what serves the piece; record
> what you used with `corpus_use.py record` or `meta.provenance`. Provenance is
> a receipt, not a warning.

Edit `FACILITATOR_PROMPT.md` in the same template:

- line ~99: replace "do not copy its notes, intervals or rhythm. Your setting
  of the words must be your own." with the reuse-permissive version above.
- line ~288: replace "what did you deliberately not copy?" with "what did you
  reuse or adapt, and from where?".
- Add one line to the interrogation list: ask for the provenance entry for each
  reused phrase/section.

Do not rewrite historical `sessions/from_the_end/` logs. Add a one-line
"superseded by 0.2.23" note in `MAP.md` or the relevant log header if a reader
could take the old instruction as current policy.

---

## 3. Workstream B — tools

### B1. `scripts/novelty_check.py`: neutral source match

Keep the filename for compatibility and the library arithmetic; change the
surface:

- Docstring: "source matcher" not "novelty check"; no "warning", no
  "plagiarism verdict".
- Output: `SOURCE MATCH closest=<id> containment=0.423 matched=18.5 beats`
  (no `status=close` / `status=ok`). No match:
  `SOURCE MATCH closest=none containment=0.000 matched=0.0 beats`.
- Too-short: `SOURCE MATCH too-short-to-fingerprint`.
- `--json` (new, optional): `{"closest": ..., "containment": ..., "matched_beats": ...}`
  with no status/verdict field.
- Keep the threshold only as an internal ranking/tie-break detail; do not print
  a "close" label. The reviewer can sort by containment.

### B2. `scripts/validate_and_inspect.py`: reviewer-only view

- Remove `novelty_report()` from the default and `--verbose` card.
- Remove `metrics["novelty"]` from the default JSON. The composer's JSON must
  not contain a similarity verdict.
- Add `--sources` (reviewer flag): run the source matcher and print neutral
  `SOURCE MATCH` lines under a `SOURCES` heading; add `source_match` to the JSON
  only with `--sources`. Keep `--novelty-bank` as an alias for
  `--source-bank` (or deprecate it in the help text) so old commands do not
  break.
- The matcher must remain non-fatal: missing/corrupt bank, short song or any
  exception prints nothing and changes no exit code.
- No `actionable` flag, no band, no `status` on the source match.

### B3. `scripts/intake_lyrics.py`: visible seeds, reviewer form

- Change `--seeds` default from `0` to `3`; keep `--seeds 0` as the opt-out.
  Enforce the existing 400-byte / 3-phrase cap.
- Add provenance fields to the `SEED` line:
  `SEED P001 source=suno-0031.abc bars=63-64 sadr 8b <phrase>`.
  Keep the line compact; update the byte budget test.
- Add the optional `--reviewer` flag. Move the "target form" print behind it.
  Default intake stdout must not print a target form. `--reviewer` may print it
  for the human/reviewer.
- Seed lines remain suggestions: they do not touch `intake.json` or the
  skeleton. `corpus_use.py` is the import path.
- Update the intake tests and `measure_footprint.seed_block_B`.

### B4. New `scripts/corpus_use.py`: retrieval, import, record

Small stdlib-only CLI over `assets/phrase_bank.json`:

```bash
# Browse the shipped source phrases.
python3 scripts/corpus_use.py list --mode kurd-like --beats 8
python3 scripts/corpus_use.py show P001

# Print the degree string for one line, plus a provenance stub.
python3 scripts/corpus_use.py import P001 --line verse_1.L1 \
  --adaptation "kept rhythm; new ending" --out provenance.json

# Record a section or whole-song reuse from an external corpus ABC.
python3 scripts/corpus_use.py record --kind whole-song \
  --source-id suno-0100.abc --source-bars 1-194 \
  --line song --adaptation "copied and re-barred" --out provenance.json
```

Behaviour:

- `list` filters by `mode_hint`, `beats`, `cadence_class`, `register`; prints id,
  source id, source bars, mode, cadence and phrase.
- `show` prints the phrase, source id/bars/key, and the grammar reminder.
- `import` prints a paste-ready `degree:beats` string. Degrees are already
  tonic-relative, so no key transposition is needed; the target key comes from
  the fill. It writes/merges a provenance stub with `line`, `kind`, `phrase_id`,
  `source_id`, `source_bars`, `adaptation`.
- `record` writes the same ledger for a phrase, section or whole song; it does
  not parse or judge the external ABC.
- All messages use "source", "reuse", "provenance"; none says "novelty",
  "original", "close" or "avoid".
- No network, no corpus checkout, no required args beyond the shipped bank.

### B5. Provenance through the pipeline

- `scripts/compile_abc.py`: copy `fill.meta.provenance` (and, if present,
  `skeleton.meta.provenance`) into the compile report top-level as
  `"provenance": [...]`. Do not validate it as a gate; if it is absent, omit the
  key. If it is malformed, copy what is there and add a non-blocking
  `provenance_note` to the report; never block the score.
- `scripts/package_out.py`: add an optional `07_provenance.json` slot
  (`--provenance`, optional; a gap, not a renumber, when absent).
- `SKILL.md` step 5: show the optional `--provenance provenance.json` argument
  and say that a run with reused material should include it; a run without it is
  still valid.
- A whole-song copy is representable as `kind: "whole-song"`, `source_id`, and
  `source_bars` (or `"all"`). It passes every gate; provenance is the receipt.

---

## 4. Workstream C — tests

### C1. New `tests/test_corpus_reuse.py`

At minimum:

1. **Visibility.** `SKILL.md` names the corpus, the phrase bank and provenance;
   `references/corpus.md` says 4–5/5-star and "source". Default intake prints a
   corpus pointer and `SEED` lines; `--seeds 0` suppresses the seeds.
2. **Seed provenance.** Every `SEED` line carries `source=` and `bars=`; the
   seed block stays ≤400 bytes; `--seeds 0` leaves the intake JSON unchanged.
3. **Reviewer form.** Default intake has no "target form" line; `--reviewer`
   prints it.
4. **Retrieval.** `corpus_use.py list/show/import` return the right phrase and
   provenance stub; import output is parseable by `author_fill.py` /
   `compile_abc.py`.
5. **Provenance.** A fill with `meta.provenance` compiles; the report contains
   the entries; `package_out.py` writes `07_provenance.json` when passed and
   leaves a gap when not; absent provenance is not an error.
6. **A reused phrase passes.** A score built from a phrase-bank import compiles
   and inspects with `--strict`, with provenance, and no hard error.
7. **A copied whole song passes.** `tests/fixtures/suno-0100.abc` with
   `kind: "whole-song"` provenance is accepted by the validator; no gate rejects
   it because of similarity.
8. **No discouraging line.** Default and `--verbose` output contain no
   `NOVELTY`, `novelty`, `SOURCE MATCH`, `status=close`, `not original`,
   `plagiarism`, `too close` or `avoid`. `--sources` prints a neutral
   `SOURCE MATCH` with no status.
9. **Docs/prompt contract.** The banned phrases above are absent from
   `SKILL.md`, `references/`, the template composer prompt and the template
   facilitator prompt; `source`/`reuse`/`provenance` are present.
10. **History untouched.** The test does not require old session logs to change;
    it only checks that the current template and docs are clean.

### C2. Update existing tests

- `tests/test_integration.py`: `NoveltyTests` → `SourceMatchTests`; positive
  control still `suno-0100.abc` but asserts `containment=1.000` and
  `source=suno-0100.abc`, never `status=close`; `--verbose` is silent;
  `--json` has no `novelty`; `--json --sources` has `source_match`.
  `SeedTests.test_seed_off_by_default` → `test_seeds_on_by_default` plus
  `--seeds 0` opt-out; `test_new_assets_are_not_mandatory` keeps the bank and
  matcher out of mandatory reading.
- `tests/test_error_tags.py`: rename the tag to `[source_match]` (or keep the
  `[novelty]` tag only if the script is still named that; prefer
  `[source_match]` in the error text and update the test).
- `tests/test_skill_md_contract.py`: add the banned/required reuse phrases;
  adjust `MAX_WORDS` only if the final text requires it.
- `scripts/measure_footprint.py`: rename `novelty_line_B` to
  `source_match_B`, measure the `--sources` line, and keep the seed block
  default-on. Update `test_footprint_rows`.
- `tests/test_release_versions.py`: no change beyond 0.2.23 in `VERSION` and
  frontmatter.

---

## 5. Workstream D — release

1. **Version.** `VERSION` and `SKILL.md` frontmatter → `0.2.23`.
2. **Changelog.** Add a 0.2.23 section: the policy, the visible corpus, seeds on
   by default, `corpus_use.py`, `meta.provenance`, the source-matcher rename,
   the template rebuild and the tests. Record what was removed as well as what
   was added.
3. **Docs.** Update `PROGRESS.md` (mark the 0.2.23 checklist and record the
   suite), `docs/DEBUG_SESSION_TEMPLATE.md` (0.2.23, r2.4 or r2.5) and the
   template hashes/sizes.
4. **Template.** Unpack the 0.2.22 template, edit the prompts, copy the 0.2.23
   skill into it, repack as
   `docs/templates/abc-debug-template-0.2.23.zip`, and verify the extracted
   template passes the prompt-contract tests.
5. **Dist.** Build `dist/abc-score-writer-0.2.23.zip` and `.skill`; byte-identical
   pair; extract both and run the suite once from the extracted tree.
6. **Decision log.** Add the 0.2.23 decision to
   `docs/DELIBERATION_paradigm_shift.md` §12.2: the corpus is a visible source;
   provenance is a receipt; the source matcher is reviewer-only; no originality
   gate.
7. **Archive.** Move this plan to `docs/archive/PLAN_0.2.23.md` after release and
   leave a pointer in `PROGRESS.md`.
8. **Tag.** `v0.2.23`.

### Acceptance checklist (must all pass)

- [ ] `python3 -m pytest -q` with `abc2midi`: all tests pass, including the new
      reuse tests; no skipped test hides a reuse failure.
- [ ] A score that reuses a phrase-bank phrase compiles and passes `--strict`.
- [ ] A score that copies `suno-0100.abc` as a whole song passes, with
      provenance.
- [ ] Default and `--verbose` composer output have no "novelty", "close",
      "original", "plagiarism" or "avoid" line.
- [ ] `--sources` prints a neutral `SOURCE MATCH`; no status and no action flag.
- [ ] Default intake names the corpus, prints optional seeds and no target form.
- [ ] `corpus_use.py list/show/import/record` work; the import output compiles.
- [ ] `meta.provenance` survives compile → report → `07_provenance.json`.
- [ ] `SKILL.md` stays within its word budget; footprint is within the guard.
- [ ] The debug template contains no "do not copy" instruction and asks "what
      did you reuse?".
- [ ] The extracted dist and template pass their suites.
- [ ] `CHANGELOG.md`, `VERSION`, `PROGRESS.md`, `docs/DEBUG_SESSION_TEMPLATE.md`
      and the decision log agree on 0.2.23.

### Verification commands

```bash
python3 -m pytest -q
python3 scripts/measure_footprint.py
grep -RInE "do not copy|not original|novelty|plagiarism|too close|your own setting" \
  SKILL.md references docs/templates 2>/dev/null
python3 scripts/intake_lyrics.py --in assets/example_prompt.txt \
  -o /tmp/i.json --skeleton /tmp/s.json | head -30
python3 scripts/corpus_use.py list --mode kurd-like --beats 8
```

(The grep is a discovery step; historical `sessions/` logs are expected to
match and must not be rewritten.)

---

## 6. Commit sequence

1. `docs(policy): name the corpus as a visible source` — `SKILL.md`,
   `references/*.md`, `assets/PROVENANCE.md`, `docs/ai_tools_principles.md`.
2. `feat(corpus): default seeds, retrieval and provenance` —
   `intake_lyrics.py`, `corpus_use.py`, `compile_abc.py`, `package_out.py`,
   `references/blueprint_schema.md`.
3. `refactor(inspect): make source matching reviewer-only` —
   `novelty_check.py`, `validate_and_inspect.py`.
4. `test(reuse): acceptance tests and prompt contract` — `tests/`,
   `measure_footprint.py`.
5. `release: 0.2.23 corpus reuse audit` — VERSION, CHANGELOG, PROGRESS,
   template, dist, decision log, tag.

---

## 7. Out of scope

- The full brief → shape → contract → read-back pipeline. That is the
  paradigm-shift work, not this audit.
- Re-mining or re-shipping the 670 ABC files.
- Changing `target_profile.json` values or the reviewer's measurement bands.
- Renaming every JSON schema key (`target_profile`, `reference_deltas`) for
  vocabulary purity. Prose changes; keys stay compatible.
- Any downstream arabmaqamrock runtime change.
- Rewriting historical session logs or run artifacts.
- Adding a "reuse quota", a minimum corpus share, or any new musical target.

---

## 8. Risks and mitigations

| Risk | Signal | Mitigation |
|---|---|---|
| The source matcher becomes a de facto gate | A future `--strict` uses `source_match` | Reviewer-only, no status, no action flag; test that it cannot fail a run. |
| Default seeds become a quota | Docs say "use three seeds" | Say "optional" in SKILL and corpus.md; `--seeds 0` tested; no measurement counts seed use. |
| Provenance is treated as a requirement | Missing provenance fails package | `07_provenance.json` is optional; absent provenance is tested as valid. |
| The old wording returns | A later release re-adds "novelty" to the card | Contract tests scan the agent-facing surfaces for banned phrases. |
| The corpus reasserts as a form target | Target form returns to default intake | `--reviewer` only; test default has no target-form line. |
| Footprint creep | `SKILL.md` over 1,150 words | Short pointer only; detail in `references/corpus.md`; measure before release. |
| Test churn hides a real failure | Old novelty tests deleted rather than rewritten | Rewrite the positive control; keep `suno-0100.abc` and `containment=1.000`. |
| Historical evidence is lost | Logs rewritten to remove "do not copy" | Leave `sessions/` verbatim; mark superseded in the current docs only. |

---

## 9. When in doubt

Apply the policy note's rule:

> **If a rule would make the agent use less of the owner's corpus, it is
> suspect. If it would make the agent use more, label it — but do not block it.**

Visibility first; use is optional; provenance is the receipt. The corpus is a
source, not a suspect.
