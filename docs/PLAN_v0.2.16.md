# Implementation plan: abc-score-writer 0.2.14 → 0.2.15 (duration) → 0.2.16 (line plan)

> **STATUS: FINAL. All decisions are taken (section 5): non-vocal share cap 20%, line-plan mode default-on, order 0.2.15 = duration (workstream A), 0.2.16 = line plan (workstream E), 0.2.17 = line-length range (reserved, not part of this plan).** This plan is self-contained: you need only it, the repository and the `plan_input/` folder listed in section 7. You have no other documents.

Audience: the implementing agent. Evidence labels: `[computed]` = arithmetic, not observed behaviour; `[observed]` = read in the 0.2.14 tree (file, line) or measured; `[inferred]` = deduced, reason given. Line numbers refer to 0.2.14 and may have moved: grep before editing. Terms: **favourites** = the four user-liked Suno song packages in the measurement package (`data/fav_songs/*`); **master** = the Hijaz favourite `Amin_Almanoon_Hijaz` (its score is the reference melody, N = 553 Arabic letters); **liked fixtures** = the 16 liked scores in the repo tests (`test_must_pass_set`); **N** = count of Arabic `Lo` letters U+0600–06FF in the lyric; **S** = sung bars (bars with a vocal note); **share** = bars without a vocal note ÷ total bars.

---

## 0. Ground rules

1. **Baseline.** `apt-get update && apt-get install -y abcmidi`, `pip install pytest --break-system-packages`, `python3 -m pytest -q tests -p no:cacheprovider`. All green with 2 skipped (178 tests, 2 skipped on 0.2.14). Record it before touching anything. Without `abc2midi` ~34 tests fail.
2. **One behaviour change per release.** 0.2.15 = duration (A). 0.2.16 = line plan (E). Do not bundle.
3. **What the goldens really compare** (`tests/test_defaults_golden.py`): intake is run, but only the **skeleton** bytes are compared (bayati, kurd, form plan); compile output (`song.abc`, `report.json`, `validation.abc`) is compared for `example` and `form` using the **stored** `intake.json` fixtures. Consequences: (a) a new key in a freshly written `intake.json` is invisible to the goldens; (b) the compiler must behave byte-for-byte as today when the intake has no new key; (c) the skeleton must not change by default; (d) the compile report may gain a new key only in the new mode.
4. **New checks are info-only.** `tests/test_must_pass_set.py` requires the 16 liked scores to show no flag. A new check may never flag them and is skipped without an intake or report.
5. **No fix-me flag without a validated target.** Only duration (user-decided) is decisive.
6. **Docs and numbers move together.** `test_metrics_doc` (metrics.md ↔ `assets/*.json`) and `test_release_versions` (SKILL.md frontmatter = `VERSION`).
7. **Replace, never append** (user requirement): an edited rule is rewritten once, in one place; no old sentence stays next to a new one that contradicts it.
8. **`SKILL.md` size test `[observed]`.** `scripts/measure_footprint.py` (enforced in `tests/test_integration.py`) caps the total size of the files the agent must read first; on 0.2.14 about 175 bytes of headroom remain. It is the project's own guard and its limit (`MANDATORY_GROWTH_LIMIT`) has been raised in earlier releases. Keep every rule clear; put long explanations and worked examples in `references/vocal_craft.md` (not counted) or in a card a script prints. If a clear rule needs more room, raise the limit in its own commit and say so in the final report.
9. **Repo conventions `[observed]`.** The repository root is the skill folder (all paths here are relative to it). One plan file per release in `docs/`, a stage list in `PROGRESS.md`, and a matching `.zip` and `.skill` per release. Put this plan in the first commit as `docs/PLAN_v0.2.15.md`. The tags `v0.2.13` and `v0.2.14` do not exist: do **not** tag old commits; ask the user first.
10. **Reserved work (S3B).** The repository reserves 0.2.15 for the line-length range (`docs/design_line_length_range.md`; `PROGRESS.md` lines 15 and 24: variable lines of 3–6 bars; it changes default skeleton bytes; awaits the user's approval). The user decided it moves to **0.2.17**. In the first commit update those `PROGRESS.md` lines and the design document's header to say 0.2.17. Do **not** implement it. It is complementary (not conflicting) with this plan.

---

## 1. Evidence you can re-check

### 1a. Two facts about 0.2.14 `[observed]`
- **Flags:** `SKILL.md:141` says only a hard gate, `TARGET edited` or `DURATION` need fixing. But `validate_and_inspect.py:1064` and `:1094` still print the target deltas as a bare `TARGET <delta>` line, while CRAFT/VARIETY/PACE print as `(info)`. Still true in 0.2.14.
- **Intake defaults:** `progression_by_maqam` still has only `kurd` (`assets/target_profile.json:67`); `resolve_progression` (`intake_lyrics.py:~585-625`) gives every other maqam the transposed default loop; `est_bars_for` (`:300-310`) is still 2 bars if ≤ 8 syllables else 4. (The tempo default value 74 was not re-read; the code path `:238-246` takes `target_defaults["tempo"]` when the brief has none.)

### 1b. How a previous agent run used the skill (0.2.14, form plan, N = 553; its log is not provided and not needed) `[observed in that run unless marked]`
- It read `SKILL.md` and `vocal_craft.md` completely and skipped `author_fill.py`.
- **Notes per bar:** it printed every skeleton `syl` range and made each bar's sung groups equal the range size: 411 notes for 398 syllables (ratio 1.03).
- **Line end:** it wrote a one-beat rest itself in bar 4 of all 28 lines because Rule 3 tells it to, knowing the compiler would insert one otherwise. It never considered a line without a rest.
- **Inner rests:** first rejected as "stuttery"; later added a half-beat rest at the start of bar 2 of the 16 verse lines **only to clear a bare `TARGET rest` delta**. That is a second template, produced by chasing a metric (see E0).
- **Composition unit:** whole lines, in its own helper scripts (a mini language of four bar strings per line). It already wrote by line.
- **Repairs:** two global scripts; never a bar from the printed list.
- **Cost:** 7.1M tokens, 95.8% of them cache re-reads; an earlier run used 2.6M. The agent estimated that 65–75% went to scriptable work (reading, debugging its fill builder, re-running intake/compile/inspect) `[inferred by that agent, unverified]`. Not a quality finding.
- **What it changed itself:** form plan (twice), chords, `--cadence-reserve 1`, tempo 74 → 73. So the macro frame is the agent's; the frame **inside a line** is not.

### 1c. New code finding: a line cannot end without a rest `[observed, code]`
`compile_abc.py:~724-762` gives the last bar of every line a trailing breath: sadr `min(1.5, beats/2)`, ajuz `min(2.0, beats/2)`; `meta.breath_beats` is clamped to `[0.5, beats/2]` (never 0). `ensure_breath` (`:287-327`) shortens the last notes to make room, and **raises `breath_space` (a hard gate)** if it cannot. There is no setting that ends a line on a note or runs it into the next line. The favourites do this in 59% of lines (master), so those scores are **unreachable** by the skill whatever the prose says. Conversely the compiler only inserts the breath when the agent left it out; an agent that writes `r:1` itself changes nothing.

### 1d. The prose that repeats the same template `[observed]`
`SKILL.md:192` (Rule 3 breath), `:198` (Rule 5 "1–1.3 per syllable; hold only a cadence word"), §2 "one `[voc, ins]` row per skeleton bar"; `references/vocal_craft.md:77-78`, `:126-143` (worked example "every line ends on a half-bar breath"), `:160`, `:240`. Two locks (compiler and prose) say the same thing, so changing one does nothing.

---

## 2. Release 0.2.15: Workstream A (duration window)

### Requirement (user decisions)
- Cap = the p95 fit `111.1 + 0.3126 × N`, rounded to 10 s (N=553 → 283.97 → 280 s). The coefficients are already in the repo (`lyric_duration.py`, `CAP_COEFFS[0.95]`); use those.
- **max = cap − 5 s** (275 s); **min = floor(0.9 × cap / 10) × 10** (250 s).
- Valid N (Arabic `Lo` letters, as `arabic_letters`): **400–800** window applies; **328–399 and 801–829** window applies with a "few data points" notice; **outside 328–829** legacy behaviour (cap 0.371 × N, default tempo 74) plus a notice.
- Tempo defaults **66 (2/4), 110 (4/4)**; a tempo in the brief wins; non-vocal bars **≤ 20%** (`share_max`; user decision, replacing an earlier 15%; the favourites show 12–19%).
- No stretching every letter; instrumental bars as blocks, not filler.

### The earlier numbers collided at 2/4, resolved by `share_max` = 20% `[computed]`
Seconds per bar = 120/T at 2/4. With the skill's usual 112 sung bars (28 lines × 4) the window needs 250–275 s. Instrumental bars `I` added in 4-bar units:

| T (bpm) | share ≤ 15% (S=112, rejected) | **share ≤ 20% (S=112, chosen)** |
|---:|---|---|
| 66 | none (needs 138–151 bars → I = 26–39 = 19–26%) | I = 28 → 140 bars, 254.5 s, 20.0% ✓ |
| 64 | none | I = 24 → 136 bars, 255 s, 17.6% ✓ |
| 62 | none in 4-bar units (I = 16 gives 247.7 s) | ✓ |
| 61 | I = 16 → 128 bars, 251.8 s, 12.5% ✓ | ✓ |
| 60 | I = 16 → 256 s, 12.5% ✓ (any I 13–19) | ✓ |

With S = 119 sung bars (the Hijaz favourite) 66 works at 15% (I = 20, 253 s, 14.4%). At **4/4, 110**, S = 112: I = 4–12 gives 253–271 s with 3–10% non-vocal, so 4/4 is unaffected.
The old 15% could not hold with 66 bpm for 112 sung bars (the walk-down ended near 61 bpm). **Decision: `share_max` = 20%**, so 66 stays and N=553 at 2/4 gives I = 28, 140 bars, 254.5 s, 20.0%. Keep `share_max` as one named constant. The 15% column is kept only to show why it was changed.

### Where it collides with 0.2.14 `[observed]`
| # | Current behaviour | Location |
|---|---|---|
| A1 | Enforced cap `0.371 × N` = 205.16 s; p95 (283.97) only printed | `lyric_duration.py` `cap_seconds`, `duration_budget`; `intake_lyrics.py:1116-1122` passes `cap_bars` |
| A2 | Fit only trims | `fit_sections_to_bars` (`intake_lyrics.py:377`) |
| A3 | Validator flags only `actual/cap − 1 > 0.10`; message "trim the form, not the tempo"; no lower bound | `validate_and_inspect.py:~572-592` |
| A4 | Default tempo 74 when the brief has none | `intake_lyrics.py:238-246` |
| A5 | Bars come from `est_bars_for` independent of tempo | `intake_lyrics.py:300, 1001, 1066, 1094` |
| A6 | Form plan: "cap reported, not enforced" | `SKILL.md:52` |
| A7 | Short test prompts (N ≈ 10–24) | `tests/prompts/short_*.txt`, goldens |
| A8 | PACE counts interludes between sections, not intro/outro | `validate_and_inspect.py:114, ~530`; band 6.52–8.57 s/line |
| A9 | Tempo changed after intake leaves instrumental bars stale | `SKILL.md` loop |
| A10 | Tempo reaches intake only via the brief regex `\d{2,3} bpm` | `intake_lyrics.py:195-205` |
| A11 | Goldens contain tempo 74 | `tests/fixtures/golden_0_2_8/*` |

### Design
1. **Single source.** `lyric_duration.py` gets `window(n_letters, quantile=0.95, margin_s=5, floor_frac=0.10)` → `{cap_s, max_s, min_s}` from `CAP_COEFFS` plus round-to-10. `0.371` stays only for the legacy path.
2. **Gate by N** (ranges above). Outside 328–829 the legacy path stays byte-identical (A7, A11).
3. **Tempo rule (window path).** `S` (sung bars) is **read from the skeleton, never assumed 112** (it changes when line lengths change in 0.2.17). Brief tempo wins. Else start from the meter default and walk down **one bpm at a time** (2/4: to 60). At each tempo, look for instrumental bars `I` in 4-bar units such that the total duration is inside `[min_s, max_s]` **and** `I / (S + I)` ≤ `share_max`; take the first tempo that has one (take the largest `I` that fits `max_s`). If none: keep the lowest tempo, honour the window, print a warning (never exceed silently). A brief tempo that needs a larger share than `share_max` gets the warning, not a silent change. 4/4: default 110, same rule inside 100–119 `[proposal]`.
4. **Where the extra bars go:** intro and outro first (outside the PACE span), then interludes, keeping `(S + interlude bars) × bar_s / lines` ≤ ~8.4 s. Never lengthen a verse/chorus line (shatr 4, bayt 8). The favourites show blocks: intro 6–11, one 7-bar interlude, a short tail.
5. **Two-sided fit.** Add `grow_sections_to_bars` beside `fit_sections_to_bars` (growth = instrumental bars in 4-bar units).
6. **Validator.** In window mode flag `DURATION` when `actual_s > max_s` (no 10% slack) or `< min_s` (fix-me). New message: adjust the instrumental bars, or the tempo inside the range. Bare ABC without a report still has no cap.
7. **Tempo change after intake (A9).** SKILL.md rule: re-run intake with `NN bpm` in the brief or adjust the instrumental bars; the validator message says so. No new CLI flag unless asked.
8. **Docs/numbers.** `SKILL.md:23, 47, 52, 140-141`; `README.md:~68`; `lyric_duration.py` docstring; `intake_lyrics.py:~381`; window and tempo defaults into `references/metrics.md` and `assets/*.json` in the same commit.

### Regression map for A
| Test | Expected | Action |
|---|---|---|
| `test_defaults_golden` (all) | must stay green | N-gate; form-plan path unchanged |
| `test_lyric_duration`: `test_cap_and_p95`, `test_budget_fixture`, `test_auto_fit_fixture`, `test_compiled_score_reports_under_cap`, `test_over_cap_is_flagged` | **fail by design** | rewrite for the window; keep a legacy test for out-of-range N |
| `test_pace`, `test_breath`, `test_form_plan` | must stay green | do not touch the PACE band or `bar_syllable_ranges` |
| `test_must_pass_set`, `test_separation`, `test_target_fixtures`, `test_metrics_doc` | must stay green | no band changes |
| **New** | add | N=553 → 283.97 / 280 / 275 / 250; coefficients equal `CAP_COEFFS[0.95]`; the table above (66, 64, 62, 61, 60 at each share cap); brief tempo path; meter defaults; the warning; out-of-range N returns the legacy skeleton; PACE does not flag a window skeleton |

### Acceptance for A
N=553, auto tempo: total inside 250–275 s, tempo inside the range, share ≤ cap or a printed warning, no PACE flag; brief tempo 70 lands inside (with the warning if needed); validator flags 276 s and 249 s; goldens unchanged; suite green except the rewritten cases.

---

## 3. Release 0.2.16: Workstream E (a line plan from the words)

### Principle
**The script decides *where*, from the lyric's own words; the agent decides *what*, the notes.** The script keeps notation arithmetic (bar sums, grid, syllable-count gate, range, spelling, `abc2midi`); it stops fixing musical placement (how a line starts, where it breathes, how it ends, how syllables fall on bars). The plan varies from line to line because the words do; no random numbers.

### E0. Make the flags honest (small, separable; may ship earlier)
Print the bare target deltas as `TARGET (info) <delta>` (`validate_and_inspect.py:1064, :1094`); fix `SKILL.md:144`. Safe for tests `[checked]`: `test_target_compare.py:46` asserts `"TARGET "` (still present) and the `test_must_pass_set` regex already allows `TARGET (info)`. Reason: run 5 treated the bare delta as an order (e104, e108).

### E1. Syllable weights (parallel array, tokens unchanged)
`scripts/prosody_weight.py` (stdlib), promoted from `weights()` in `plan_input/prosody.py`: sukun, tanween, long-vowel letter, shadda closes the previous syllable. Do **not** change `syllabify_word` tokens, `syl`, `@line:range` or the even split (goldens, `test_zero_matches_the_frozen_0_2_8_split`). Hand-labelled tests including `نُ`+`ونِ` and `قَ`+`الَتْ`. Weight is a hint, not a validated target (word-level evidence on one poem; Hijaz 1.53, Kurd 1.11, Nahawand 1.38 not significant).

### E2. `line_plan` in `intake.json` (not in the skeleton)
Per line: `weights` (H/L per syllable), `words` (token → word index), `start` (`on_beat` or a pickup rest in beats), `inner_breaths` (list of `{after_syl, max_beats}` at word boundaries only, each ≤ 1 beat at 2/4), `ending` (`rest:<beats>`, `hold` or `run`). Rules live in `assets/line_plan_profile.json`; their ranges are taken from the four favourites by the implementer from the favourites in `plan_input/` (`fav_packages.py`, `arc.py`, and `scripts/measure_targets.py` in the repo) (bar-level: starts with a rest 18–23%, inner rest 21–40%, ends with a rest 11–20%; master line level: ends in rest/hold 41%, repeat 0.38, leap 0.09). They are defaults, **not validated targets**. Deterministic: same lyric → same plan. Intake prints the plan as a **line card** (words grouped, heavy marked, start / breaths / ending) at ~0 agent tokens.

### E3. Fill unit = the line; syllables per bar derive from the notes
`author_fill.py` already turns `{line: voc string}` into one row per bar (`--merge`), but the previous run never read it and built its own mini language. Add `--derive-syl`: count the sung groups per bar the agent actually wrote and write the per-bar `syl` ranges from them; the total must equal the intake syllable count (the existing `syl_mismatch` gate stays). Drop `--breath` as a default. SKILL.md §2: write each line as one string; the script cuts it into bars and writes `syl`. Row-per-bar stays for hand edits. Known limits (unchanged): a note crossing a bar line is an error (use ties), two lines in one bar are out of scope.

### E4. Compiler takes the line ending from the plan
In `compile_abc.py:~724-762`: if the intake has `line_plan[lid]`, `ending = rest:<b>` → `ensure_breath(b)` with `b ≥ 0.5`; `hold` / `run` → no breath is forced and `breath_space` is not raised for that line. **No `line_plan` in the intake (every golden fixture, `--line-plan legacy`) → today's code path, unchanged.** The report gains `line_plan_applied: true` **only** in plan mode. Check that `craft_checks.py` (`breath_misses`, `phrase_break_beats`, `max_phrase_seconds`) stay info-only for run-on lines and that no hard gate fires.

### E5. Prose: replace, never append
Rewrite once each: `SKILL.md` Rule 3 (`:192`), Rule 5 (`:198`), §2 "one row per skeleton bar" and the `author_fill` sentence; `references/vocal_craft.md:77-78`, `:126-143`, `:160`, `:240`; `references/metrics.md` where it states these traits. New wording: the line card decides start, breaths and ending, you may override with a reason; note length follows syllable weight, mostly short, a hold may sit on a heavy syllable; keep "do not loop one template". Add one **new** worked line (pickup, inner rest, run-on ending, a repeated note; target repeat ≈ 0.3–0.35, step ≈ 0.5, measured with `measure_abc` before shipping) and mark the old worked bayt as a notation demo. **Do not edit `assets/example_fill.json` or the golden fixtures** (golden bytes). Grep must come back empty or consistent for: `rare`, `only a cadence`, `every line ends`, `half-bar breath`, `one row per`. Examples: synthetic lines only; master's lines are not used (user decision).

### E6. Default and escape hatch
Plan mode is the **default** for new runs (user decision); `--line-plan legacy` restores 0.2.15 behaviour (precedent: `--generic-progression`, 0.2.10). Record it in `CHANGELOG.md` as a **sanctioned exception**. This keeps one prose with no "mode A / mode B" paragraph; `README.md` carries the one-line legacy note.

### E7. One info card
`validate_and_inspect.py` prints once a five-line shape card (starts with rest, inner rest, ends with rest, repeat, leap) next to the favourites' range. Info only: never in `ok`, `--strict` or the fix-me list; skipped without a report; the 16 liked fixtures stay clean.

### Regression map for E
| Test | Expected | Action |
|---|---|---|
| `test_defaults_golden` | green | skeleton unchanged; stored-intake compiles unchanged |
| `test_breath` | green | the legacy path is untouched; add plan-mode cases (rest / hold / run, `breath_space` only for `rest`) |
| `test_author_fill` | green | add `--derive-syl` cases |
| `test_must_pass_set`, `test_separation`, `test_target_fixtures`, `test_metrics_doc`, `test_release_versions` | green | numbers and `VERSION` move together |
| `test_integration`, `test_roundtrip`, `test_form_plan`, `test_recompose`, `test_intake_kinds`, `test_representable` (intake → compile end to end) | **unknown** | run first, list failures in a table, and change a test only when its assertion is about the old breath/line end |
| **New** | add | weights on hand-labelled words; plan is deterministic; two different lyrics give different plans; `ending=run` compiles; `--line-plan legacy` equals the 0.2.15 output byte for byte |

### Acceptance for E (no listening tests)
1. Suite green; changed tests only where listed.
2. Stub check: for the 553-letter Hijaz lyric, generate the plan, fill it with a deterministic stub that obeys it, compile: all hard gates clean (no `breath_space`), and the plan's five numbers reported against the four favourites' range (reported, not gated).
3. Determinism and variation as in the new tests.
4. Record the token total of your own first real run (info) against the 2.6M and 7.1M above.

**What this plan does not promise:** that the rating rises. No link between any measured gap and the user's rating is proven, and the user will not run listening tests: acceptance is duration (decisive) plus measurements reported against the favourites (info).

---

## 4. Order of work and housekeeping
0.2.15: A. 0.2.16: E0 (may go first), E1 → E2 → E3 → E4 → E5 → E7, then E6 last. Every release: `VERSION`, SKILL.md frontmatter, `CHANGELOG.md`, `PROGRESS.md`, the `.zip` and `.skill` in `dist/` (identical pair) and `docs/PLAN_v<version>.md`; run the suite twice (with and without `-p no:cacheprovider`) to catch order dependence.

### Checkpoints: never lose work to a full context window
A session can run out of tokens mid-task (a previous run used 7.1M tokens). Work is only safe once it is pushed, so the implementing agent treats a push as part of finishing a step, not as an extra.

0. **Push access (user): the VM is already authenticated with `GH_TOKEN`.** Pre-flight, once: `gh auth status` (or `git ls-remote origin`) must succeed and `git remote -v` must show the project repository. Use the token as configured; never print it, never write it into a file, a commit message, `PROGRESS.md` or a log, and never put it in a remote URL that ends up in `.git/config`. If the pre-flight fails, see item 8.
1. **Branch and baseline first.** Before any edit: `git switch -c release/0.2.15` (later `release/0.2.16`), commit the untouched tree as `baseline: 0.2.14, suite green`, and push. The baseline is the point to return to.
2. **One commit per numbered step** (A1…A8, E0…E7), never one big commit at the end. Message: `<step>: <what changed> [suite: green|red:<n>]`, for example `A3: window() in lyric_duration.py [suite: red:5 expected, test_lyric_duration]`.
3. **Push after every commit.** `git push -u origin <branch>`. A step that is not pushed is not done.
4. **Green before a milestone, WIP allowed in between.** Intermediate commits may have a red suite only if the message names the expected failures (the "fail by design" rows in sections 2 and 3). The last commit of each workstream must be green (zero unexpected failures, run twice); tag it: `git tag v0.2.15-rc1 && git push --tags`.
5. **Write the checkpoint into `PROGRESS.md` in the same commit:** the last finished step, the next step, the suite result, open questions. Three lines are enough. This file is what a fresh session reads first.
6. **Resume protocol (new session or new agent):** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, then continue from the next step. Do not redo finished steps and do not start from the baseline.
7. **Never rewrite pushed history** (no force-push, no squash of pushed commits) until the user asks; the log is the audit trail.
8. **Fallback only if the pre-flight or a push fails** (expired token, no network, wrong remote): tell the user at once that GitHub is not reachable, keep committing locally, and after every step run `git bundle create ../abc-score-writer-<step>.bundle --all` and save the bundle (or a zip of the working tree) in the shared outputs folder. Do not continue for many steps without an off-machine copy.
9. **Do not commit** generated run output (`out.zip`, scratch fills, `__pycache__`); keep `.gitignore` as it is.

## 5. Decisions (taken by the user; do not reopen)
1. **Share vs tempo (2/4):** `share_max` = **20%**; 66 bpm stays.
2. **Plan mode:** **default-on** (sanctioned exception), `--line-plan legacy` as the escape.
3. **Examples:** synthetic only; master's lines stay out of the repository.
4. **E0:** relabel bare target deltas as `TARGET (info)`: **yes**.
5. **Order:** A = 0.2.15, E = 0.2.16, line-length range (S3B) = **0.2.17**.

## 6. Out of scope
Changing step/repeat/long-note bands; changing `bar_syllable_ranges` defaults or syllable tokens; a "pair tie" check; any fix-me flag for words or line shape; touching `melody_audit`; changing the legacy default tempo (74) outside the window path without regenerated goldens; implementing the line-length range (S3B, 0.2.17); committing the session-9 song package (the user's private songs; only computed numbers enter the repository); editing `assets/example_fill.json` or any golden fixture.

## 7. What you need

### Inputs
| Input | Why | Notes |
|---|---|---|
| This plan | the work order | put it in the first commit as `docs/PLAN_v0.2.15.md` |
| The repository (`https://github.com/akbargherbal/abc_score_composer.git`, branch `main` = 0.2.14) | the code; the root is the skill folder | work on `release/0.2.15`, then `release/0.2.16`; push after every step |
| **`plan_input/` folder** (the user gives you its path in the first message; use that path wherever this plan says `plan_input`): `data/fav_songs/<Song>/{score/*.abc, karaoke/*.words.json, lyrics/lyrics_ar.txt}` for the four favourites, plus `fav_packages.py`, `prosody.py`, `arc.py` | to compute the line-plan ranges (E2) and the shape numbers (E7); master's lyric is `data/fav_songs/Amin_Almanoon_Hijaz/lyrics/lyrics_ar.txt` (N = 553) | **private songs of the user: never commit them**; only computed numbers enter the repository. `fav_packages.py` reads each song folder and needs `SKILL_SCRIPTS=<repo>/scripts` and `abc2midi`. For line-shape numbers use the repo's own `scripts/measure_targets.py` (`measure_abc`) on the favourites' `.abc` files. `prosody.py` imports the skill's `intake_lyrics`: lift only its `weights()` function (E1) |
| Environment | tests | `abcmidi` (`abc2midi`), `pytest`, `git`, `gh`; `GH_TOKEN` is already set (never print or store it) |

You do **not** need the older helper scripts, the old runs, the 0.2.14 zip (the repo is the same content), any agent logs, or the 438-poem dataset (its numbers are in this plan).
