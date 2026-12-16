# Decisions

Live decisions for 0.3.x. The 0.2.x deliberation is archived at
`docs/archive/DELIBERATION_paradigm_shift.md`; this page is the current log.
The **Why** column starts empty for old rows. Fill it when a row changes, not
as a backfill.

| Date | Decision | Why | Status |
|---|---|---|---|
| 2026-12-16 | **The scan's `est_bars` is each line's floor; extra bars are allowed, fewer are not.** `form_plan.line_bars` carries the per-line count into intake and the skeleton | The v0.3.7 run cut every line from 5 bars to 4 before the words were written; the leftover proved the box was set by the clock | accepted |
| 2026-12-16 | **The room table always uses the scan's `bars_needed`**; `--bars` is removed | A table shown a planned form only reports the cost of the already-made cut; it cannot catch the cut | accepted |
| 2026-12-16 | **The clock is paid with tempo, not line length.** Choose the slowest tempo in range that fits the ceiling; no fit widens the range with a recorded assumption | 120 bars fit at 105 BPM with a 275 s ceiling; cutting to 96 bars made the words stop short and sounded hurried | accepted |
| 2026-12-16 | **`form-plan --keep-bars` cannot accept a shortfall** and writes no `keep_bars` block; **`intake --allow-dense` is removed**; density shortfall is a hard error | "To fit the ceiling" is not a reason to under-budget the words; the old pair let the short form through as warnings turned into an allowance | accepted; supersedes the 2026-12-12 `--keep-bars` row and the 0.3.6 keep-bars decision |
| 2026-12-16 | **One box owner: scan → form_plan.line_bars → intake.line_bars → skeleton → `author_fill.py`.** The composer's generator may not hardcode 4 bars | The box lived in the form plan, intake share and `gen2.py`; changing one did not change the others | accepted |
| 2026-12-16 | **`line_plan` is consumed by `author_fill.py`** (inner breaths and `rest:<b>` endings) or not claimed; `compile_abc` reports what is actually present | The score had 0 inner breaths while intake reported a breath on 24 of 24 lines; a plan nobody reads looks like work done | accepted |
| 2026-12-16 | **Read-back reports per line syllables, sung beats, box beats and leftover beats; it is a mirror, not a gate or target, and does not call leftover a breath** | "24 of 24 lines end with a rest" read as breathing when it was leftover from a pre-sized box | accepted |
| 2026-12-16 | **The 3-plus-1 answer-bar recipe is not a 0.3.10 fit path**; an explicit answer-bar reservation is deferred to 0.4.0 | The recipe exists only by taking a bar from the line, which D1 and D7 forbid | accepted |
| 2026-12-16 | **The ceiling default stays 0.95 and its charter conflict waits for the owner** | Raising the ceiling would hide this order bug; a shorter ceiling or longer poem would hit the same order | accepted |
| 2026-12-13 | **`install.sh --project DIR` creates `DIR` when it is missing**; there is no bare default to the current directory | A fresh VM should not need `mkdir`; project versus global stays explicit | accepted |
| 2026-12-13 | **Project scaffolding is a managed `AGENTS.md` block**, never a whole-file write | A project may already have instructions; markers let a reinstall update only its own text | accepted |
| 2026-12-13 | **`--scaffold` has two natures and an off switch** (`usage`, `dev`, `none`) | A song workspace and a skill-debug workspace need different instructions | accepted |
| 2026-12-13 | **The scaffold is project-only**; `--global` never writes `AGENTS.md` or a command | A global file would tell every project it is a song workspace | accepted |
| 2026-12-13 | **`--command` is opt-in and writes `.opencode/commands/song.md`** | A command pins the `song` agent for a weak model; it is off by default so it cannot shadow a user's global `/song` | accepted |
| 2026-12-13 | **`AGENTS.md` points at `SKILL.md` and does not copy the loop** | Always-loaded text costs tokens and a second copy rots | accepted |
| 2026-12-13 | **No `CLAUDE.md` is written**; Claude Code reads `AGENTS.md` when no `CLAUDE.md` exists | A `CLAUDE.md` suppresses `AGENTS.md` by default; one instruction file is enough | accepted |
| 2026-12-13 | **claude.ai does not read `AGENTS.md`**; the upload stays unchanged | The upload is one skill folder, not a project; the trigger is the `SKILL.md` description and the `/` menu | accepted |
| 2026-12-13 | **The `.skill` and claude bundles carry no scaffold**; the template workspace keeps the usage block | A scaffold inside the bundle would sit at the skill's own root and give the wrong instruction | accepted |
| 2026-12-13 | **`--project` on the source checkout is refused** | The repo's `AGENTS.md` is for developing the skill; copying the skill over itself would pollute the checkout | accepted |
| 2026-12-12 | **0.3.7 is a truth release**; no gate, target or score shape moves | The 0.3.6 feedback found pages that promise what the tools do not do, not gates that are wrong | accepted |
| 2026-12-12 | **The 3+1 line is a hand step until 0.4.0**; intake spreads a section's bars by syllable share | The intake option changes skeleton output, so it waits; the page must say what to do today | superseded: 2026-12-16 rows above |
| 2026-12-12 | **`lyrics_working.txt` is created by copying, not by a fallback**; the check keeps its hard requirement | The file is a required package slot; a fallback only moves the failure to packaging | accepted |
| 2026-12-12 | **`song_budget.py --bars N` changes the room table only**; `bars_needed` and `bar_budget` stay measured | The agent needs the compressed room without changing the ceiling arithmetic | superseded: 2026-12-16 rows above |
| 2026-12-12 | **The room warning below 1.0 beat per syllable is report-only** | The threshold is a judgement call, not a measured band, and it must not fail a score | accepted |
| 2026-12-12 | **The read-back counts a full-bar vocal rest after a line as the line ending with a rest**; the phrasing gate is unchanged | The owner sentence contradicted the gate; the gate was right | superseded: 2026-12-16 rows above |
| 2026-12-12 | **The plan hook check is rhythm-only; the variation gate accepts a changed tail or pitch** | They are two checks with two jobs; the pages used the same words for both | accepted |
| 2026-12-12 | **The suite must pass without `abc2midi`**; the tests accept the soft line | A missing binary is soft in the skill, so it must be soft in the suite | accepted |
| 2026-12-12 | **The mandatory-reading budget moves to 15,300 B**; no craft gate or threshold moves | The 0.3.7 pages add 1,363 B of truth to `SKILL.md`; the budget already sat 90 B under its old 14,000 B growth limit. The budget is a reading-cost guard with a per-release ledger, not a song quality gate | accepted |
| 2026-12-12 | **In one conversation the agent is also the interpreter**; it may choose the tempo before the brief and records the reason in `assumptions`, then the tempo is fixed | There is no separate interpreter in an unattended or claude.ai run, so "return the brief to the interpreter" was a dead end | accepted |
| 2026-12-12 | **Variation is a hard gate at 0.28 with a return check**; it supersedes the 0.3.5 row that kept 0.28 as information only | The 0.75 gate was above every real song; 0.28 is the measured band, and the return check makes the rule and the gate the same | accepted |
| 2026-12-12 | **`form-plan --keep-bars "why"` is the legal door for a too-long lyric**; the reason lives in `form_plan.keep_bars`, and intake needs `--allow-dense` with the same reason | A required file must not need a hand edit, and the ceiling check stays on the written shape | superseded: 2026-12-16 rows above |
| 2026-12-12 | **A missing `abc2midi` is soft**; a present binary that reports an error or warning is hard | A host without the tool must not fail a clean score: the card says `NOTATION not checked (abc2midi missing)` | accepted |
| 2026-12-11 | **The run has a primary `song` agent**; it owns the folder and the handoff, and never composes | — | accepted |
| 2026-12-11 | **Interpreter and composer are subagents** with `mode: subagent`, descriptions and permissions | — | accepted |
| 2026-12-11 | **In an unattended run the interpreter chooses and records assumptions**; it never asks and never leaves a parameter to a silent default | — | accepted |
| 2026-12-11 | **The interpreter splits the paste into `lyrics.txt` and `style.txt`**; the composer reads neither raw file | — | accepted |
| 2026-12-11 | **`status.json` and `RUN.md` are the return contract**; the chat is not | — | accepted |
| 2026-12-11 | **0.3.1 installs OpenCode agents; `--claude` remains skill-only** | — | accepted |
| 2026-12-11 | **`.skill` is the runtime bundle; `.zip` is the source archive**; they are not byte-identical | — | accepted |
| 2026-12-11 | **A real Antara run is the release test**; the input is extracted from `references/v0223_docs.zip` and its nested scores archive | — | accepted |
| 2026-12-11 | **`fill.json` v1 stays in 0.3.2**; a pitch-only fill and `rhythm_skeleton.py` wait for 0.4.0 | — | accepted |
| 2026-12-11 | **One degree string per lyric line is the default**; `author_fill.py` cuts it into bars | — | accepted |
| 2026-12-11 | **Intake warns when a line has fewer bars than `est_bars`**; `--strict-density` fails and `--allow-dense "reason"` records an exception | — | superseded: 2026-12-16 rows above |
| 2026-12-11 | **The lyric scan owns the bar budget**; `form-plan` re-scans before writing, grows a short section, and mirrors the correction into `shape.json` | — | accepted |
| 2026-12-11 | **Strict intake is the backstop, not the first guard**; the plan must fit the words before a skeleton exists | — | accepted |
| 2026-12-11 | **The scaffold emits only legal `rest` bars**; `same_as` sections stay out of `fill.json` | — | accepted |
| 2026-12-11 | **No musicality or form-label gate in 0.3.2**; those wait for the review stage | — | accepted |
| 2026-12-12 | **The `SKILL.md` word cap is removed**; length is governed by the one-home rule, not by a word number | The cap was an arbitrary 1050 → 1150 → 1180 ratchet, not a measured limit | accepted |
| 2026-12-12 | **The interpreter writes a spine and a style ledger**; every style word is kept, adapted, scheduled or dropped with its price | The 0.3.4 brief named the style but did not prove the score kept it | accepted |
| 2026-12-12 | **The tempo is chosen from the room table before the brief**; the composer cannot raise it later, and the ceiling is not inflated for melisma | 120 bars at 104 BPM need 277 s against a 265 s ceiling; 109 BPM fits | accepted |
| 2026-12-12 | **The five ear tests are hard by default, each waivable in the brief** | The owner heard phrasing and counterpoint fail while every notation gate passed | accepted |
| 2026-12-12 | **`plan.json` precedes the fill**; the score is measured against its committed section means, line ends, hook, climax and second voice | A score that promises nothing cannot be checked for keeping the promise | accepted |
| 2026-12-12 | **The read-back is computed, not asserted**; the model adds an explanation only to a failed answer | The 0.3.4 read-back claimed a lift it did not measure | accepted |
| 2026-12-12 | **The interpreter sets the tempo and a duration range; the composer fits the exact length inside it** | Time is arithmetic, not taste; a composer who can change the tempo can dodge the length target | amended: the range became a derived ceiling, with no floor (rows below) |
| 2026-12-12 | **`brief.json` carries an optional `duration` block**; `check-brief` validates `min_seconds` and `max_seconds` | The range has nowhere else to live; a range in prose is not checkable | accepted |
| 2026-12-12 | **Rhythm variety is information, not a target**; the 0.28 floor stays a report | The good fixture has more uniform note lengths than the bad run; the cheap way to raise the number is random short notes | accepted |
| 2026-12-12 | **`est_bars` is a budget, not a floor**; a wide line may take an extra bar | The scan estimates from syllables; it cannot hear a line that needs room | superseded: 2026-12-16 rows above |
| 2026-12-12 | **The pack is the unit of evaluation; no chat export is read** | A log says what the agent saw, not what the pipeline did; 98% of the 0.3.3 log was files echoed back, and the file that explained the failure was never packaged | accepted |
| 2026-12-12 | **Rhythm is code-owned from 0.3.4; the model writes pitch only** | The 0.3.3 run chose every duration by hand from a four-item table (0.08 variety, 70% long notes) while passing every gate; research §5 puts the rhythm skeleton in code. Reverses the 0.4.0 deferral, on the owner's instruction | superseded |
| 2026-12-12 | **Rhythm is offered, not assigned**; the corpus shapes are material the composer may use, bend or ignore | The 0.3.3 failure was a vocabulary gap, not a freedom gap: 62 real bar rhythms were in the repo and never shown. Choosing `1 1 2` over `1 2 1` is phrasing, which the owner's charter keeps with the model. Supersedes the code-owned row above | accepted |
| 2026-12-12 | **Duration is a derived ceiling, with no floor**; letters × pace sets the maximum, and an overrun is a hard error | The 0.3.3 lyric holds 188 s naturally and 265 s at the evidence envelope; the song is 379 s, and `duration.over` was typed as 0 rather than measured. A ceiling is arithmetic, like a bar sum, so it can fail | accepted |
| 2026-12-12 | **The interpreter may use counting tools; "no tools" means no note writing** | It must not write ABC, but it must not count letters by hand either; the duration ceiling is the number it needs to price a wish. Broadens the interpreter document's rule, not its intent | accepted |
| 2026-12-12 | **The run record lives in `trace.jsonl`; `provenance.json` stays the reuse ledger** | The ledger already means "corpus material reused" in `SKILL.md`, `references/corpus.md` and `references/blueprint_schema.md`; adding version and hashes would give one file two meanings. The pack carries both: the ledger in slot 14, the manifest in slot 15, the agent files in `work/` | accepted |
| 2026-12-13 | **A declared target can be waived with `kind: "target"` and a reason**; it stays measured and printed | A number the music cannot reach pushes an agent to decorate; the promise must be able to fail honestly instead | accepted |
| 2026-12-13 | **A target waiver must name a declared target, and cannot coexist with a `kept` row for it** | A waiver for an undeclared number is fiction; `kept` plus waived is a contradiction | accepted |
| 2026-12-13 | **Waivers are carried in `song.report.json`** | The inspector already read them there; the compiler was not writing them, so the tamper check was dormant | accepted |
| 2026-12-13 | **An `adapted` style term may have no numeric target**; the `why` names what is delivered | The style table already lists words with no measurable target; forcing a number invents one | accepted |
| 2026-12-13 | **`plan.json` `mean_pitch` is optional**; the peak, hook, cadence, form and order remain the commitment | An agent cannot predict a section mean before writing; a plan written after the fill is not a commitment | accepted |
| 2026-12-13 | **The plan check uses the arithmetic mean; the chorus-lift check uses section medians** | Two checks, two statistics; "unweighted" did not say which | accepted |
| 2026-12-13 | **Optional helpers stay optional and unremoved**; `SKILL.md` lists required files from `package_out.py` | All three reports skipped them with no harm; the folder list read like a requirement | accepted |
| 2026-12-13 | **`--check-fill` counts timed rests and names a bare `r`** | It skipped `r:<beats>` while `--check` counted them, so the two dry runs disagreed | accepted |
| 2026-12-13 | **No advisory-by-default target mode in 0.3.9** | It changes the "a promise is a promise" rule; needs an owner decision and a minor release | deferred: 0.4.0 candidate |
