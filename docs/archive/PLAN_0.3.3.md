# Plan: put the why where it acts — 0.3.3

**Date:** 2026-12-12
**Status:** implemented on `release/0.3.3` on 2026-12-12. Tag `v0.3.3` waits for
the owner's real run from the extracted skill.
**Base:** `release/0.3.2` at `ace0853`; `VERSION` 0.3.2
**Source:** this session's comparison of `suno_ss2.abc`, `ai_agent.abc` and the
0.3.2 run; the charter `docs/ai_tools_principles.md`.
**One sentence:** every rule the composer needs gets one home and one reason,
and the two diagnosis docs stay out of the loop.

## 0. In plain words

The last run was 7:00 and sounded regular. The text told the agent what to do,
but not why. So the agent did the action and missed the point. This release
rewrites the instructions so each rule carries its reason in one clause. It
adds no new musical rule or target. The one exception is C2(a): the brief gains
a validated `duration` range, which is the time range the owner asked for, not
a taste threshold.

The rewrite also removes duplicates: the composer file repeats the loop, and
the craft reference repeats the rules. One home each.

**Scope:** `SKILL.md`, `agents/*.md`, `docs/ROLES.md`, `docs/CONTEXT.md`,
`docs/DECISIONS.md`, `references/vocal_craft.md`.

---

## 1. What we found

Two problems in the music: length, and monotony. Three gaps in the text that
let them through. One cause behind all three gaps.

| # | Gap | Evidence |
|---|---|---|
| 1 | The length rule is arithmetic, and it is not in the composer's loop. | `SKILL.md` never says time = bars × beats ÷ tempo. The last run made 147 bars at 84 BPM = 7:00. No current page states the target rule; the nearest one sits in an archived plan. |
| 2 | The phrasing rule is in the loop as a noun, not a reason. | `SKILL.md:144`: "Write the line, the breath and the answer between voices." The last run had 0% vocal rest and one 231 s run. |
| 3 | The why lives where the composer never looks. | 311 + 161 lines of diagnosis in `references/v0223_docs.zip`; a decision log with no why column. |

The cause is the same for all three: **the skill has two readers and writes
for neither.** The composer needs the next action. The maintainer needs the
reason it exists. One text tries to do both and does neither.

The charter (`docs/ai_tools_principles.md`) already forbids the obvious wrong
fix: no corpus statistics as targets, no taste gates, no defaults that seize
the choice.

---

## 2. The rule: one audience per sentence

Every sentence gets exactly one reader. If a sentence serves two, split it.

| Sentence kind | Reader | Home |
|---|---|---|
| Changes a note, a bar or a file | composer | `SKILL.md` (loop and craft); `agents/composer.md` (boundaries only) |
| Changes how the owner's words are read | interpreter | `agents/interpreter.md` |
| Changes the run state | song | `agents/song.md` |
| Explains why a rule exists | composer, at the point of use | one clause on that rule |
| Evidence, history, a number from a past run | maintainer | `docs/DECISIONS.md` |
| A statistic from liked work | human reviewer | reviewer view only |
| A definition or a theory | nobody in the loop | `references/` |

**The inclusion test.** A sentence enters the composer's loop only if it
changes what the composer writes *in this song*. A reason may not add a verb.
If it needs a new verb, it is a new rule and waits for approval.

**No numeric length cap.** On 2026-12-12 the owner removed `MAX_WORDS` and its
test. The number was a ratchet (1050 → 1150 → 1180), not a measured limit.
There is no word target and no imperative target. The guards are qualitative:

- one home per rule;
- a reason may not add a verb;
- subtract first, then add, because duplicates are the real bloat.

Length is read, not counted. If a page feels long, the cause is a duplicate or
a sentence that does not change an action.

---

## 3. The content map

This is what each source holds, and what we do with it.

| Source | What it holds | Keep in the loop | Leave out |
|---|---|---|---|
| `music_terms_for_abc_evaluation.md` (311) | 15 named terms, each with a listener effect and an LLM trap | §4 Phrasing, §2 Register, §9 Climax, §10 Variation, §1 Texture, §8 Counterpoint — as one-line rules | definitions, examples, the "terms describe" essay, the per-term trap paragraphs |
| `good_music_vs_mediocre_music.md` (161) | 7 named failures, 3 images, a listening test | the 7 failures as a checklist | the clock/spreadsheet/movie essays, the waveform explanation, the closing essay |
| `the_interpreter_role.md` (309) | role, 4 traps, 2 lint tests, negotiation | traps, tests, negotiation | the dramaturg analogy, "why this layer", the payoff section |
| `references/vocal_craft.md` (192) | 4 craft rules, each with a reason, plus one worked bayt | the four rules, folded into the five questions and the bar budget | its separate rule list; the worked bayt stays as the example |
| `references/gates.md` (58) | the closed gate list | all of it | — |
| `references/metrics.md` (146) | definitions of measurements | nothing; reference only | — |
| `docs/ROLES.md` (177) | org chart, folder contract, handoff | all of it, minus restated agent text | — |
| `docs/DECISIONS.md` (22) | choices, no reasons | all of it, plus a Why column | — |
| `docs/ai_tools_principles.md` (68) | the four tests | maintainer only | never paste into an agent card |

**The two docs are diagnosis, not instruction.** They answer "why is the
agent's score dead?" They do not answer "what do I write in bar 7?" Their
stable ideas become rules. Their evidence becomes a decision-log row. The
archive itself stays frozen; the e2e test reads it.

**What the two docs actually contain, compressed:** seven failures.

1. the clock — every bar weighs the same
2. the spreadsheet — no gaps
3. the flat line — no height change
4. the endless first act — no escalation
5. the amnesiac — nothing returns
6. the photocopy — literal repeat
7. the drone — the accompaniment never rests

Plus one missing idea in both: **total length**. That is arithmetic, and it
belongs in the loop, not in the diagnosis.

---

## 4. The spine: five questions, not twenty rules

The composer already answers five questions in `read_back.json`: `stop`,
`height`, `return`, `second_line`, `peak`. The diagnosis docs ask nearly the
same five. So use one list for both.

| Key | Question | Rule while writing | Why, in one clause |
|---|---|---|---|
| `stop` | Does the voice stop? | End each line with a rest or a hold. | The ear hears a line end only when the voice stops. |
| `height` | Does the height change? | Give the sections different medians, peaks or density. | If nothing is higher, nothing is a chorus. |
| `return` | Does anything return, changed? | State a cell, then change its tail. | A repeated opening is recognition; an identical repeat is a photocopy. |
| `second_line` | Does the oud answer the voice? | Leave bars where the instrument speaks alone. | An instrument under every syllable is a carpet, not a conversation. |
| `peak` | Can you point at the peak? | Put the peak where the shape says. | A peak the listener cannot find is not a peak. |

Two arithmetic rules sit beside the five:

| Rule | Why |
|---|---|
| Total time = bars × beats ÷ tempo. Check it before the first note. | A form that cannot fit the range cannot be rescued later. |
| The scan sets each line's bar budget. | Guess the bars and the words get squeezed or the song grows. |

And one ownership rule, settled in §7:

| Rule | Why |
|---|---|
| The interpreter sets the pace and the range; the composer spends it. | Time is arithmetic, not taste. |

That is eight rules. The current `SKILL.md` has twenty rule lines. The rewrite
is a subtraction that carries a reason, not an addition.

---

## 5. Per-file rewrite

### 5.1 `SKILL.md`

- Keep the eight sections and the loop. Do not restructure.
- Add the length formula to §5, before the fill. One line.
- Replace "the breath" in §5 with the stop rule and its clause.
- Put the five questions together once, as the writing order. The read-back in
  `SKILL.md` §7 cites them; it does not repeat them.
- Settle tempo ownership. Delete "Change the skeleton's tempo … freely"
  (`SKILL.md:119`) and replace it with the interpreter/composer split.
- Keep the gate list as a pointer to `references/gates.md`. No gate text here.
- Keep `Do not invent a target`. It is the charter in one line.
- Do not add a `docs/` pointer: `tests/test_skill_md_contract.py` bans it.
- Do not use the words "Four rules": the same test bans them.

### 5.2 `agents/composer.md`

Cut from 100 lines to about 45. Today it repeats the seven-step loop that
`SKILL.md` already owns (`composer.md:53-72`). Two copies are where rot starts.

Keep only:

- what the composer reads and never reads;
- the folder and the tool boundaries;
- the hard-gate pointer;
- the stop condition for the run.

The loop, the five questions and the reasons live in `SKILL.md`. One home.

Keep the seven step labels (`**Brief.**`, `**Shape.**`, …) in order, one line
each. `tests/test_roles_contract.py` pins them; the detail can still live in
`SKILL.md`.

### 5.3 `agents/interpreter.md`

This file is already the model: role, four named traps, two lint tests,
negotiation. Do not rewrite it.

Add one duty and one clause:

> You also set the pace. Choose the tempo and a duration range that fits the
> words. Time is bars × beats ÷ tempo; the composer fits the exact length
> inside your range, but cannot change the arithmetic.

Keep the four traps. They are why the file works.

This duty assumes the interpreter can see how many bars the words need. Today
it cannot: `agents/interpreter.md:18-23` denies shell and skill. Either it gets
the scan, or the composer derives the range from the tempo. See §8.

### 5.4 `agents/song.md`

Change nothing except one cross-reference if the brief gains a range. Its
reasons are about not stalling, not about music. Leave them.

### 5.5 `docs/ROLES.md`

- Keep the org chart, folder contract and handoff table.
- Remove any sentence that restates an agent card. Point instead.
- Add tempo and duration-range ownership to the interpreter row. `ROLES.md:91`
  already says the interpreter names the tempo; make the range explicit.

### 5.6 `references/vocal_craft.md`

Its four rules are the same ideas as the five questions. Keeping both is the
duplication this plan exists to remove.

- Move the rules' wording into `SKILL.md` as the five questions.
- Keep the worked bayt: it is the example, not a second rule list.
- Keep "sanctioned overrides" and "what the inspector shows" as reference.

### 5.7 `docs/DECISIONS.md` and `docs/CONTEXT.md`

- Add a **Why** column to `DECISIONS.md`. One line per row, the case that
  proved it. Do not backfill all 22 rows; fill as rows change.
- Add a short section to `CONTEXT.md`: "The two failures this skill is
  fixing." Six to eight lines. A fresh session reads `CONTEXT.md` after
  `PROGRESS.md`; that is where the memory belongs.
- No new file. Three homes are enough: rules in `SKILL.md`, choices with
  reasons in `DECISIONS.md`, the fresh-session summary in `CONTEXT.md`.

### 5.8 The two diagnosis docs

Leave the archive frozen. If the owner still wants the length problem written
into `music_terms` or `good_music`, that is a separate edit to the archive and
a separate decision. The plan does not assume it.

---

## 6. What we will not add

Each of these is a real temptation. Each one fails the charter.

- **The last run's numbers as targets.** 42% long notes, 231 s, 0.05 variety:
  evidence, not goals.
- **Corpus p50s or bands in the composer card.** Charter test 4: reviewer
  only.
- **A rhythm-variety target.** The code flags 0.28 today. It does not separate
  good from bad cleanly, and the cheapest way to raise it is random short
  notes. Report it; do not chase it.
- **A tempo map.** `suno_ss2` proves one tempo is enough. BPM changes are a
  later, optional choice.
- **A meter-change mandate.** A short 2/4 bar is a good option, not a rule.
- **A "why" essay at the top of `SKILL.md`.** The agent skips it; the rule it
  was meant to explain still gets done mechanically.
- **Theory definitions.** They belong in `references/`.
- **The history of 0.2.x.** It belongs in `CHANGELOG.md` and `docs/archive/`.

---

## 7. Contradictions to settle first

These are live conflicts. The rewrite cannot be clean until each has one answer.

| # | Conflict | Plan's recommendation | Status |
|---|---|---|---|
| C1 | `ROLES.md:91` says the interpreter names the tempo; `SKILL.md:119` says the composer changes tempo freely. | Interpreter sets tempo and range; composer fits the exact length inside it. | accepted 2026-12-12 |
| C2 | The brief schema has no duration field (`references/paper.md:51-71`), so the interpreter's range has nowhere to live. | **(a) accepted:** a `duration` block in `brief.json`, validated by `check-brief`, with `--require-duration` for a live run, a render line and a test. | accepted 2026-12-12 |
| C3 | `docs/ai_tools_principles.md` forbids taste thresholds; `rhythm_variety_min` 0.28 is a number from a small sample. | Demote rhythm variety to information on the default card. Keep the measurement. | accepted 2026-12-12 |
| C4 | `SKILL.md:116` calls `est_bars` the budget; the scan's `bar_range` allows one bar either side. | Say "budget, not a floor." A wide line may take four bars. | accepted 2026-12-12 |
| C5 | `composer.md:53-72` and `SKILL.md:106-150` both own the loop. | `SKILL.md` owns it; `composer.md` points. | plan only |

C1–C4 change settled or half-settled behaviour. If approved, each gets a row
in `DECISIONS.md` with its reason.

---

## 8. What this may demand from the tools — decide after the rewrite

The user's rule: clarify the roles and the why first; then it is obvious
whether a tool is needed. These are the candidates, not commitments.

| Candidate | Current behaviour | What the doc will say | Decide after |
|---|---|---|---|
| Range in the brief | `validate_and_inspect.py` reports over/under and `report.ok` stays true; `brief.json` has no range field. | The interpreter sets a range; the composer fits it. | Does `check-brief` need a `duration` block and a gate? |
| Interpreter's tools | `agents/interpreter.md:18-23` denies shell and skill. | The interpreter sets a range that fits the words. | Can it run the scan, or does the composer derive the range from the tempo? |
| Breath on the default card | The breath misses appear in `--reviewer` only. | The stop rule is one of five. | Is a report enough, or does the composer need it in the default card? |
| Rhythm variety | Flagged at 0.28, buried in craft flags. | A symptom, not a rule. | Should it move to information? |
| Wide line at four bars | `bar_range` allows 4–6; strict density treats `est_bars` as a floor. | "Budget, not a floor." | Is `--strict-density` too strict for wide lines? |

No script is edited unless C2(a) is chosen. Any other tool change needs its
own plan and test.

---

## 9. Verification

Before any push, run these checks.

1. **Contradiction audit.** `grep` every tempo, duration, variety and bar
   claim across `SKILL.md`, `agents/`, `docs/ROLES.md`. One answer per claim.
2. **Duplicate audit.** No command sequence, folder name or rule appears in
   two files except as a pointer.
3. **No new verb.** Every reason explains an existing rule; none adds an action.
4. **Number audit.** `grep -nE '[0-9]+%|p50|p90|band'` in the agent-facing
   files. Every hit must be a technical constant or a report, never a target.
5. **Command audit.** Every `python3 ...` line names a script that exists and
   a flag the script accepts.
6. **Read-aloud test.** Read each touched page top to bottom. Fix any sentence
   the owner would have to ask about. This is the `AGENTS.md` test.
7. **One-page test.** The composer's rule set must fit on one screen.

### 9.1 What the tests already pin

These are contracts, not suggestions. The rewrite must keep them or change the
test in the same commit.

| Test | It pins |
|---|---|
| `tests/test_skill_md_contract.py` | the eight section headings; `references/paper.md`, `gates.md`, `vocal_craft.md`; no `docs/` pointer; no "Four rules"; fill helper names; frontmatter version = `VERSION` |
| `tests/test_roles_contract.py` | composer keeps the seven step labels in order; interpreter keeps the four traps and the two tests; interpreter text has no script name or `python` |
| `tests/test_live_docs.py` | no retired 0.2.x phrase; no live pointer to a missing file |
| `tests/test_agents.py` | modes, permissions and step counts |

---

## 10. Workstreams

### W0 — baseline and branch

**Files:** none (git only).

- `git switch -c release/0.3.3` from `release/0.3.2`; tag `pre-0.3.3`; push the
  branch and tag.
- Archive the 0.3.2 page and start a 0.3.3 page in `PROGRESS.md`.
- Record the baseline suite. `abc2midi` is missing on this VM; name it in the
  result rather than calling the red run green.

**Done when:** the branch and tag are pushed; `PROGRESS.md` names 0.3.3, the
last item and the next one.

### W1 — subtract

**Files:** `SKILL.md`, `agents/composer.md`, `references/vocal_craft.md`.

- Remove the repeated loop from `composer.md`; keep the seven labels as one-line
  pointers.
- Remove `vocal_craft`'s separate rule list; keep the worked bayt.
- Remove the vague text the reasons will replace.
- Add no new sentence in this workstream.

**Done when:** no rule has two homes, the prose is shorter than it was, and the
suite is green.

### W2 — the eight rules

**Files:** `SKILL.md`, `references/vocal_craft.md`, `agents/interpreter.md`.

- Add the five questions, the two arithmetic rules and the ownership rule.
- Point the read-back at the same five keys.
- Add the interpreter's pace duty. It must not name a script or `python`, per
  `tests/test_roles_contract.py`.

**Done when:** the skill tests are green, no rule has two homes, and the five
rules fit on one screen.

### W3 — roles and memory

**Files:** `docs/ROLES.md`, `docs/DECISIONS.md`, `docs/CONTEXT.md`.

- Make the interpreter own the tempo; remove the contradiction at
  `SKILL.md:119`.
- If C2(a): add the `duration` block, its render line and its `check-brief`
  test. If C2(b): say the composer derives the range from the scan.
- Add the Why column and the rows for C1–C4.
- Add "The two failures this skill is fixing" to `CONTEXT.md`.

**Done when:** no role text contradicts an agent card, and a fresh session can
read `CONTEXT.md` and know why.

### W4 — release

**Files:** `VERSION`, `CHANGELOG.md`, `dist/`, `PROGRESS.md`.

- `VERSION` → 0.3.3; `SKILL.md` frontmatter follows (pinned by a test).
- CHANGELOG entry in the 0.3.2 voice: what changed for the composer.
- Rebuild `dist/abc-score-writer-0.3.3.zip` and `.skill`; extract and run the
  suite from the extracted tree.
- The owner runs one real session from the extracted skill. Tag `v0.3.3` only
  after that run passes.

**Done when:** the suite is green twice in the source tree and in the extracted
tree, the plan is archived, and the tag is the only thing left.

---

## 11. Housekeeping: checkpoints, pushes, resume

This is a docs-first release, but the VM can still drop. A step is done only
when it is pushed. The protocol is the same as `docs/PLAN_0.3.2.md` §5.

**0. Push access, once.** `gh auth status` or `git ls-remote origin` must pass.
Never print the token, write it into a file, a commit message, `PROGRESS.md` or
a remote URL.

**1. Branch and baseline first.** `git switch -c release/0.3.3` from
`release/0.3.2`; tag the base `pre-0.3.3`; push the branch and tag. If the tree
is dirty, commit it first as `baseline: 0.3.2`.

**2. One commit per workstream item.** Message: `W2: eight rules and reasons
[suite: green]`. Never one big commit at the end.

**3. Push after every commit.** `git push -u origin release/0.3.3`. A step that
is not pushed is not done.

**4. Green at every checkpoint.** Intermediate commits may be red only when the
message names the expected failures and why. The last commit of each workstream
is green, run twice.

**5. `PROGRESS.md` in the same commit.** Three lines: last finished item, next
item, suite result and any open question. Keep `Branch`, `Plan`, `Last updated`,
`Tests` and `Next` accurate.

**6. Resume protocol.** New session or agent: `git fetch`; read
`git log --oneline -20` and `PROGRESS.md`; run the suite; continue at `Next`. Do
not redo finished items.

**7. Never rewrite pushed history.** No force-push, no squash, no rebase of the
shared branch. A wrong commit is fixed by a new commit.

**8. If a push fails.** Say so at once, keep committing locally, and after every
step run
`git bundle create ../abc-score-writer-<item>.bundle --all` and save it in the
shared outputs folder.

**9. Do not commit generated output.** No song folders, `out.zip`, scratch
fills, `__pycache__`, `local_workspace/`, audio. The binaries that belong are
`docs/templates/*.zip` and `dist/*.zip`.

**10. No signature between steps.** The plan is approved once §7 is settled and
the workstreams are approved. Run W0 to W4 without asking between workstreams or
commits. Stop only for:

1. a decision this plan leaves open that the code cannot settle;
2. a conflict with a decision in §7;
3. a push you cannot fix;
4. the release tag.

A question answerable from the plan or the code is answered there, written into
`PROGRESS.md`, and the work continues.

**Stop rule for a session.** If the context is nearly used, finish the current
commit, run the suite, push, and write the next item into `PROGRESS.md`. Never
stop with a half-edited file and no commit.

**Checkpoints.**

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | branch from `release/0.3.2`, baseline suite | `pre-0.3.3` |
| C1 subtract | W1 | — |
| C2 rules | W2 | `v0.3.3-rc1` |
| C3 roles and memory | W3 | `v0.3.3-rc2` |
| C4 release | W4 build | `v0.3.3` after the owner's run |

---

## 12. Acceptance

- Two problems are named in one place: length is arithmetic, monotony is
  composition.
- Every craft rule has one clause of why, at the point of use.
- No rule appears twice.
- The composer's loop is five questions plus two arithmetic rules.
- No new taste target, band or statistic enters the agent's loop; the duration
  range is the owner's, not a corpus number.
- A fresh session can read `CONTEXT.md` and `DECISIONS.md` and know why the
  skill is shaped this way.
- Nothing in the agent-facing text contradicts the code.

## 13. Outcome

Shipped as planned, with one code change that the owner's rule required and
that C2 allowed:

- C1 accepted: the interpreter sets tempo and a duration range; the composer
  spends it by choosing bars.
- C2 **(a)** accepted: `brief.json` gained an optional `duration` block,
  `check-brief` validates it, `--require-duration` makes it mandatory in the
  unattended gate, `brief.md` renders it, and `tests/test_brief_contract.py`
  covers it.
- C3 accepted: rhythm variety stays a report; the 0.28 number is not a goal.
- C4 accepted: `est_bars` is a budget, not a floor.
- The `SKILL.md` word cap was removed before W0, at the owner's request. There
  is no word target in the tests or the plan.

Suite: source tree 336 passed, 7 skipped, 39 failed; extracted `dist/` tree 332
passed, 11 skipped, 39 failed. Every failure names `abc2midi: NOT FOUND`; the
VM has no `abcmidi`. The deployed smoke test stops on the same missing binary.

Open: the owner runs one real session from the extracted 0.3.3 skill. Tag
`v0.3.3` only after that run passes.
