# Workflow trace: abc-score-writer 0.3.13 default loop

Status: baseline trace only. This is the reference we will walk through step by
step. It is not a plan, not a review, and it changes no skill or tool.
Last updated: 2026-12-18.

Source of truth: `dist/abc-score-writer-0.3.13.zip` — `SKILL.md`,
`agents/song.md`, `agents/interpreter.md`, `agents/composer.md` and
`references/`. The two Baghdad-run packages under
`research/compare_v0.3.13/samples/y-telda/` show the slots of the retracted run;
the matching Antara/Kurd packages under `research/redo_982e3dca/samples/` show
the matching delivery.
The quality comparison `research/CEILING_v0.3.13.md` is **retracted**
(2026-12-18: wrong-song reference); quality effects now use the matching redo
in `research/redo_982e3dca/FINDINGS.md` and its two diff reports. Never cite
the retracted ceiling.

Baseline owner prompt this trace follows:

```text
@abc-score-writer
Given:
@04_lyrics_and_style.txt
BPM 90-110 - max. track duration 5 minutes
Write the abc score.
```

The owner then waits. No question is asked during a normal run. `full_review`
is opt-in and is not part of this trace.

---

## 1. Who does what

| Actor | Job | Writes music? |
|---|---|---|
| `song` (primary agent) | Owns one folder, starts the interpreter, checks the brief, starts the composer, verifies delivery, writes the return files | No |
| `interpreter` (subagent) | Reads the paste, saves the words, runs the scan and budget, writes `brief.json` | No |
| `composer` (subagent) | Reads the brief and skill, writes the three creative files, runs the tools, fixes mechanical errors, packages | Yes |
| Python scripts | Count, compute, expand, check, format and package | No; they contain no pattern library or hidden default in a creative cell |

The composer never reads the raw paste (`input.txt`) or `style.txt`. The
interpreter never writes notes. The brief is final once the song agent gates
it.

---

## 2. The steps, in order

### A. Song orchestrator starts the run

1. **Make the song folder.** Create
   `songs/<slug>-<timestamp>/` from the first lyric line or the style. Write
   the owner's paste verbatim to `input.txt`.
2. **Start state.** `song_state.py start <song-dir>` writes `status.json`
   (`state: running`, `stage: interpreter`).
3. **Spawn the interpreter.** Pass only the absolute folder path. Wait for the
   background result; do not poll and do not ask the owner.

### B. Interpreter reads the paste and writes the brief

4. **Save the words verbatim.** `save_lyrics.py <song-dir> --from
   <song-dir>/input.txt` splits `style.txt` from `lyrics.txt` at the single
   `---` line, writes `lyrics.txt`, the working copy `lyrics_working.txt`
   (byte-identical), and `source.json` (sha256 and byte count). The words are
   never retyped or edited here.
5. **Scan the lyric lines.** `intake_lyrics.py --scan lyrics_working.txt -o
   lyrics_scan.json` produces line ids, syllable tokens and counts, estimated
   flags (unvocalized Arabic or fallback), and advice cards for prosody, metre /
   foot cuts and rhythm settings.
6. **Compute the room table.** `song_budget.py --lyrics lyrics.txt --scan
   lyrics_scan.json --tempo <chosen> --meter 4/4 --tempo-min 90 --tempo-max
   110 --step 1 --out budget.json` turns the lyric letters into a natural
   length, a ceiling (a corpus quantile, not a tune target), the bar need, and
   a table of tempos, bars, seconds, syllables per bar and beats per syllable.
   The interpreter chooses a fitting tempo from that table, or widens the
   range with a recorded reason.
7. **Write `brief.json`.** The interpreter writes `parameters` (`key`,
   `maqam`, `meter`, `tempo`), copies `duration` values (`ceiling_seconds`,
   `natural_seconds`, `bar_budget`), records every assumed value and its
   reason, writes the `lines` list and the one-sentence `spine`, fills the
   `style_terms` ledger (each style word becomes `kept`, `adapted`,
   `scheduled` or `dropped` with a target or reason), writes `targets`, and
   optional `waivers` and `style_decisions`. No notes are written.

### C. Song orchestrator gates the brief

8. **Check the brief.** `paper.py check-brief <song-dir> --require-parameters
   --require-duration --require-style`. This checks schema, presence and
   duration/copy rules. If it fails, record an attempt with `song_state.py
   attempt ... interpreter` and retry the interpreter once with the one-line
   error; if it fails again, mark the run failed and stop.

### D. Composer writes the music

The composer reads only the song folder and installed skill, plus
`SKILL.md` and `references/arrangement.md`. It does not read `input.txt` or
`style.txt`.

9. **Re-scan and re-run the room table.** `intake_lyrics.py --scan` and
   `song_budget.py` as in steps 5–6. The composer sees the scan line ids and
   the room card; if a `TRADE` card appears, it sends the brief back to the
   interpreter for a recorded trade (in the normal path it does not raise
   tempo or cut line bars here).
10. **Choose the form and tempo, then build the skeleton.**
    `arrange.py options --song-dir <song-dir> --tempo-min 90 --tempo-max 110
    --max-seconds <limit>` computes and writes `arrangement_options.json`: fit
    options with sections, line bars/floors, fitting tempos and priced
    shorter-line trades. It picks no default. The composer writes
    `arrangement.json`: `sections` (`id`, `name`, `kind`, `cue`, `lines` +
    `line_bars` or `bars`), `meter`, `tempo`, `tempo_min`, `tempo_max`, `step`,
    `max_seconds`, and if any line is below the scan floor, `trade: {"kind":
    "shorter_line", "reason": "..."}`. `arrange.py apply` validates the choice,
    re-tags only `lyrics_working.txt`, runs the word check and writes
    `form_plan.json`, `budget.json`, `intake.json` and
    `blueprint_skeleton.json`, and updates `brief.json` parameters/tempo/trade.
    The composer then updates the brief's `style_terms` and `targets` so
    scheduled/adapted rows name the arranged sections.
11. **Print the melody card and write the melody.** `sketch_melody.py
    --song-dir <song-dir>` prints an options card only (maqam degrees, line
    syllable counts and bar boxes, cell format, register/cadence choices); it
    writes no `melody.json`. The composer writes `melody.json` (`schema:
    "melody/2"`): named `rhythm_cells` (durations, `|` bar separators,
    explicit `r:<beats>` rests/breaths), and per line its `rhythm` cell name
    plus one pitch per scanned syllable (a nested list is a melisma). A
    one-bar cell repeats across a line when it fits.
12. **Fill the vocal bars.** `author_fill.py --skeleton
    blueprint_skeleton.json --melody melody.json --intake intake.json --out
    fill.json` expands the model's cells into exact vocal note/rest units,
    checks pitch-group counts against syllables and every bar sum, writes
    `@line:a-b` range markers, and inserts no breath, ending rest or note
    length of its own.
13. **Write the second voice.** The composer writes `ins.json` (`schema:
    "ins/1"`): one `motif` cell, one `answer` cell, and one rule per skeleton
    section (`cell`, `on`, `density`, optional `rest_bars`). `write_ins.py
    --song-dir <song-dir>` reads it, validates maqam degrees, exact bar sums,
    section coverage and the final outro rest, and writes only the `ins` cells
    of `fill.json`; there is no built-in pattern library and no default. Missing
    or invalid fields stop with the section/bar named.
14. **Compile.** `compile_abc.py --skeleton ... --fill fill.json --intake
    intake.json -o song.abc --report song.report.json --validation-out
    song.validation.abc --strict` writes `song.abc` (runtime score, no `w:`
    lyric rows), `song.report.json` and `song.validation.abc` (validation copy
    with `w:` rows and per-section meter changes).
15. **Inspect and audit.** `validate_and_inspect.py song.abc --report
    song.report.json --validation song.validation.abc --strict` writes compact
    `report.json` and checks the mechanical gates. `audit_score.py song.abc
    --max-seconds <limit> --maqam <maqam> --brief brief.json` prints HARD and
    FEEL rows from `assets/benchmark_profile.json`. The composer fixes any HARD
    or mechanical error (`references/gates.md`) and may revise the smallest
    named bar or phrase up to three passes. FEEL, craft and style rows are
    reports, never repair orders. No step ranks musical quality.
16. **Package.** `package_out.py --song-dir <song-dir> -o <song-dir>/out.zip`
    writes the default delivery zip: the numbered slots (`00_lyrics.txt` …
    `12_report.json`, `14_provenance.json`, `15_trace.jsonl`) plus the other
    agent-written files under `16_work/` (for example
    `16_work/arrangement_options.json`, `16_work/arrangement.json`,
    `16_work/ins.json`, and any kept `input.txt` or `style.txt`). The composer
    reports the absolute `out.zip` path and a short compact summary. No owner
    pages or formal plan.

### E. Song orchestrator verifies and closes

17. **Check the delivery outside the composer.** Run
    `validate_and_inspect.py <song-dir>/song.abc --report
    <song-dir>/song.report.json --validation <song-dir>/song.validation.abc
    --compact-out <song-dir>/report.json --strict`, then `song_state.py verify
    <song-dir>` (mode-aware checks of `out.zip`, `song.abc`, `report.json`, and
    the zip copies; delivery also checks `09_song.abc` and `12_report.json`).
    If it fails, record an attempt with `song_state.py attempt ... composer`,
    retry the composer once, then fail and stop.
18. **Finish.** `song_state.py done <song-dir> --out-zip <song-dir>/out.zip`
    writes final `status.json` (`state: done`, `stage: done`, absolute path)
    and `RUN.md`. The song answers the owner in one short paragraph with the
    absolute `out.zip` path and any assumptions.

Optional for machines with `abc2midi`: notation is checked by the strict
compile/validate when the binary is present; if it is missing the card says
`NOTATION not checked (abc2midi missing)`. It is not required.

---

## 3. File origin at a glance

| File (delivery name) | Written by | What it carries |
|---|---|---|
| `00_lyrics.txt`, `01_lyrics_working.txt`, `00_source.json`, `style.txt` | `save_lyrics.py` | Saved words, hash, working copy, style audit copy (style/input stay in the folder and go under `16_work/` if present) |
| `05_lyrics_scan.json` | `intake_lyrics.py --scan` | Tokens, counts, estimated flags, advice cards |
| `02_budget.json` | `song_budget.py` | Ceiling, natural length, tempo/room table |
| `02_brief.json` | interpreter | Parameters, duration, assumptions, lines, spine, style ledger, targets |
| `16_work/arrangement_options.json` | `arrange.py options` | Fit table only |
| `16_work/arrangement.json` | composer | Chosen form, sections, tempo, trade |
| `04_form_plan.json`, `06_intake.json`, `07_blueprint_skeleton.json` | `arrange.py apply` | Arranged skeleton and line boxes |
| `08_melody.json` | composer | `melody/2` rhythm cells and pitches |
| `08_fill.json` | `author_fill.py` + `write_ins.py` | Vocal and instrument bar fills |
| `16_work/ins.json` | composer | `ins/1` motif, answer, section rules |
| `09_song.abc` | `compile_abc.py` | Runtime score |
| `11_song.validation.abc` | `compile_abc.py` | Validation copy with `w:` lyrics |
| `10_song.report.json`, `12_report.json` | compiler/inspector | Technical report and compact report |
| `14_provenance.json`, `15_trace.jsonl` | tools/pkg | Trace and reuse receipts |
| `out.zip`, `status.json`, `RUN.md` | packager, `song_state.py` | Delivery, state and return note |

---

## 4. Walkthrough log (to fill one step at a time)

For each step, the later discussion explains in plain language:
**what the agent does**, **why the step is needed**, **how efficient it is**,
and **how it affected the final quality** using the matching redo in
`research/redo_982e3dca/FINDINGS.md` (available 2026-12-18). Do not use the
retracted `research/CEILING_v0.3.13.md` (wrong-song reference).

**Next session:** trace the matching DeepSeek package
`research/redo_982e3dca/samples/deepseek/out.zip` step by step (the stronger
matching package by default; `samples/nvidia_ultra/out.zip` is available for
comparison), against reference `y` at
`research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`. Record each row below
in plain Arabic, judge where useful with `abc-score-judge`, and test every
proposed cause against `docs/ai_tools_principles.md`.

| Step | Name | Status | Plain what / why / efficiency / quality effect |
|---|---|---|---|
| 1 | Make song folder | done | **What:** orchestrator should create `songs/<slug>-<timestamp>/` and write the owner paste verbatim to `input.txt`. **Evidence:** `00_source.json` records `songs/kurd_982e3dca/input.txt`; packaged `16_work/input.txt` (2908 B, sha `e6b9662e...`) adds a `---` separator after the style line vs pinned owner file `research/redo_982e3dca/input.txt` (2904 B, sha `4e9643d8...`). Words are unchanged: 28 lines / 385 syllables, `00_lyrics.txt` sha `f9195e58...`. **Why/effect:** folder creation is trivial and cheap; editing the input before saving breaks the verbatim promise (risk of wording drift), though no word harm occurred here. Who inserted `---` is not visible in the zip (hypothesis: runner/interpreter workaround because `save_lyrics.py` expects a separator). `status.json`/`RUN.md` are outside the zip. |
| 2 | Start state | unverifiable from out.zip | **What:** `song_state.py start <song-dir>` should write `status.json` (`state: running`, `stage: interpreter`) and `RUN.md`; `agents/song.md` lines 57–58 says so. **Evidence:** the owner supplied only `out.zip` (renamed), and `out.zip` carries delivery slots only; `references/package.md` does not list `status.json` or `RUN.md` as slots, so their absence is expected, not a run failure. `14_provenance.json` is `[]` and `15_trace.jsonl` is `package_out.py` packaging only. **Why/effect:** no direct music effect; artifact limitation only. This step cannot be checked from the supplied zip. |
| 3 | Spawn interpreter | done (indirect from out.zip) | **What:** `agents/song.md` lines 59–61 spawns the `interpreter` with the song folder and "The owner is away. Read `input.txt` and write the brief. Do not ask.", then waits; `song_state.py session` is intended to record the session id. **Evidence:** interpreter outputs are inside `out.zip`: `00_source.json`, `00_lyrics.txt`, `05_lyrics_scan.json`, `02_budget.json`, `02_brief.json`, `16_work/style.txt`. The DeepSeek brief passes `paper.py check-brief --require-parameters --require-duration --require-style` (22 style rows, 4 targets, spine, key/maqam, duration trade). **Why/effect:** session/status logs are not delivery slots, so the zip cannot show whether the subagent or direct skill loop wrote the brief; that is an artifact limit, not a defect. Cost is not measurable from the zip (no token log); the brief itself is strong on paper and contrasts with Nvidia Ultra later. |
| 4 | Save words | done | **What:** `save_lyrics.py --from input.txt` splits style at the single `---`, writes `lyrics.txt`/`lyrics_working.txt` byte-identically, and writes `source.json` with sha256/bytes; `style.txt` is an audit copy. **Evidence:** `00_lyrics.txt` is 2508 B, sha `f9195e58...`, byte-identical to the owner lyrics after line 1 (28 lines / 385 syllables; fixture match). `00_source.json` records the same sha/bytes and source `songs/kurd_982e3dca/input.txt`; `16_work/style.txt` is 396 B = owner line 1 + newline. **Why/effect:** trivial cost; this step is clean and protects the words. The initial working copy was later re-tagged by `arrange.py` (`01_lyrics_working.txt` no longer byte-identical), so the original copy is inferred from `00_lyrics.txt`/`00_source.json`, not directly preserved. |
| 5 | Scan lyrics | done (file later overwritten) | **What:** `intake_lyrics.py --scan lyrics_working.txt -o lyrics_scan.json` parses the saved words, gives each line an id, counts syllables and letters, estimates bars per line, and writes prosody cards (metre guess, foot cuts, rhythm settings). It writes no notes and changes no word. **Evidence:** a fresh scan of `00_lyrics.txt` gives 28 lines / 385 syllables / 554 letters / 0 estimated lines and `bars_needed` 136 (intro 10, verse_1 40, verse_2 40, verse_3 38, outro 8). The packaged `05_lyrics_scan.json` (328,039 B) is byte-identical to a fresh scan of `01_lyrics_working.txt`, so the composer's later re-scan (step 9, via `arrange.py apply`) overwrote the interpreter's step-5 file; the packaged sections are intro 2 / verse_1 8 / verse_2 8 / verse_3 6 / chorus 4, same 28 lines, 385 syllables and 136 bars. Prosody: 17 lines scanned, 11 free (39%), 13 al-Kāmil, 2 al-Basīṭ, 2 al-Ramal, 12 irregular lines; the log labels the cards "report only". **Cost:** 0.21 s wall, 28.7 MB RSS, 328 KB JSON (130k chars compact), so compute is cheap; reading the whole JSON would cost tokens, but the tool prints a compact card and the docs use the card. **Why/effect:** this is the first measurement of the words and the source of the line ids and bar floors; `check-brief` recomputes fit from `bars_needed`. It does not choose a tune or force a metre, which is right. The 136-bar need left room (the DeepSeek arrangement used 129 bars at 108 BPM), so the scan did not squeeze the melody. Two risks: the original interpreter scan is not in the package, and a later section re-tag changes ids, so a stale plan can fail validation; here the ids stayed consistent. |
| 6 | Room table | done (card ran; ceiling conflict) | **What:** `song_budget.py --lyrics lyrics.txt --scan lyrics_scan.json --tempo 108 --meter 4/4 --tempo-min 90 --tempo-max 110 --step 1 --out budget.json` derives letters -> natural seconds -> ceiling seconds -> tempo table. **Evidence (reproduced on the pinned words + scan):** 554 letters / 385 syllables -> natural `206 s`; card ceiling `275 s` (corpus p95 minus 5 s, not the owner's `300 s`); `bars_needed` 136; table 90-110 BPM at 136 bars: `363 s` at 90, `314 s` at 104, `302 s` at 108, `297 s` at 110, `1.41 beats/syllable`, `2.83 syl/bar`; no row `fits`, `recommended_tempo: null`, bar budget `124` at 108, exit 2. Card prints three TRADE choices: widen 90-119 (119 fits 275), raise ceiling `275 -> 302` at 108, or cut 136 -> 123 bars (cost `1.28 bps`). Packaged `02_budget.json` is the same result (ceiling 275, `chosen_tempo_fits: false`, `recommended_tempo: null`), rewritten by `arrange.py apply`. Packaged `02_brief.json` instead records tempo 108, duration `max_seconds/ceiling_seconds: 300` (owner 5-minute limit), `bar_budget: 130`, and a `shorter_line` trade (assumption) from 136 bars to 110 sung bars (`1.14 bps`), 130 total bars = 289 s. **Cost:** 0.24 s, 19 MB, table JSON 5.3 KB; cheap and deterministic. **Why/effect:** the tempo table is useful and cheap. Two problems visible here: (1) owner limit 300 s vs tool ceiling 275 s never reconciles; the brief uses 300 and passes `check-brief`, while the shipped budget still says no fit / no recommended tempo. (2) at owner 300 s, 136 bars at 110 BPM = 297 s fits without any trade; choosing 108 BPM made 136 bars = 302 s and forced the shorter-line cut (24 lines 5 -> 4 bars, intro 5 -> 3), reducing room to `1.14 bps`. So the room step is where this cost was fixed, but the 108/trade choice is an interpreter assumption, not a forced musical limit. **Owner clarification (2026-12-18):** the 5-minute value is a maximum, not a target; a shorter song is fine. So 289 s is acceptable and the issue is only room per line (1.14 vs 1.41 bps), not the shorter duration. |
| 7 | Write brief | done | **What:** interpreter writes `02_brief.json` (schema `brief/1`), no notes: `parameters` (`key: Dm`, `maqam: kurd`, `meter: 4/4`, `tempo: 108`), `duration` (`max_seconds/ceiling_seconds: 300`, `natural_seconds: 206`, `bar_budget: 130`; packaged file also carries the `shorter_line` trade to 110 sung bars, cost 1.14 bps, `accepted_by: assumption`, but `arrange.py apply` rewrites `duration`/trade at step 10, so the interpreter's original duration is not in the package), one-sentence `spine`, 3 `assumptions` (key, maqam, tempo) with reasons, 2 anchor `lines` (`B1` spine = first bayt, `B2` example = repeated last bayt), 22 `style_terms` rows, 4 `targets`, 1 `style_decisions` entry, no `waivers`. **Evidence:** 5,711 B; `paper.py check-brief --require-parameters --require-duration --require-style` passes in 0.14 s (`[brief] ok`; trade cost 1.14 bps). All 22 style words are accounted: 2 kept (melismatic -> melisma, call and response -> call_response), 4 scheduled (belting -> chorus; symphonic metal / electric oud -> interlude_1; rhythm guitar -> interlude_2), 16 adapted, 0 dropped. `targets`: melisma 1.35, chorus_lift 3.0, call_response 0.5, ins_under_vocal 0.55. The later `12_report.json` records all four met (1.382, +5.0 st, 1.0, 0.291). **Cost:** authoring tokens cannot be measured (no session log in `out.zip`); validation is trivial and the output is small. **Why/effect:** the brief is the design contract and the first place the style request is written down; it is strong on paper and the numbers later land, but the 16 `adapted` rows are prose only, not enforced by code, so the ledger records intent rather than shaping a phrase. Only 2 of 28 lines are anchored (legal and token-light, but the middle lines have no description). Residual: duration 300 s is the owner ceiling (owner clarified it is a maximum; shorter is fine), not the card ceiling 275 s (step 6); `meter: 4/4` is not listed in `assumed`. |
| 8 | Gate brief | done (pass on package; run unverifiable) | **What:** song agent runs `paper.py check-brief <song-dir> --require-parameters --require-duration --require-style`; a failure triggers `song_state.py attempt ... interpreter` and one retry; a second failure should mark the run failed. **Evidence (re-run on the packaged brief in a clean folder):** passes in 0.14 s, 20 MB RAM (`[brief] ok`; trade shorter_line (assumption), cost 1.14 bps). It checked: schema `brief/1`; all 4 parameters present; duration keys/types; shorter_line trade line_bars for all 28 ids and cost recomputed from the scan (1.14); 130 bars at 108 BPM = 289 s ≤ the brief's declared ceiling 300; one-sentence spine; 2 lines B1/B2 with valid spine/example roles; 22 style-term rows structurally valid; 4 targets in range. **What it does not check:** it never reads `style.txt` or `input.txt`, so it cannot prove every style word is listed or that a line text matches the poem; it takes the brief's `ceiling_seconds` (300) and does not compare it to `budget.json`'s 275; `scheduled.where` is only checked as text, not against the future form; prose `why` is not tested for truth. **Cost:** trivial (0.14 s), and catching a bad brief before composing would avoid a whole rejected score. **Why/effect:** useful contract gate (catches missing parameters, empty ledger, bad trade, malformed target), no musical judgment. For this run the package shows a passing brief, but no session log proves the gate was actually invoked. Contrast Nvidia Ultra in the matching redo: its brief lacks key/maqam/spine/style_terms and fails this same check, yet it was packaged and delivered; so the gate is not a delivery blocker unless the orchestrator actually runs it. |
| 9 | Re-scan + budget | done (reproduced; files later rewritten) | **What:** the composer re-runs `intake_lyrics.py --scan lyrics_working.txt -o lyrics_scan.json` and `song_budget.py --lyrics lyrics.txt --scan lyrics_scan.json --tempo 108 --meter 4/4 --tempo-min 90 --tempo-max 110 --step 1 --out budget.json` before arranging. If the card prints `TRADE`, the composer sends the brief back to the interpreter for a recorded trade and does not raise tempo or cut bars here. **Evidence:** reproduced on the untouched working words (`00_lyrics.txt`): scan gives 28 lines / 385 syllables / 554 letters / `bars_needed` 136 with owner tags (intro 2 / verse_1 8 / verse_2 8 / verse_3 8 / outro 2); budget exits 2 with the same 275 s ceiling, no fitting row 90-110 BPM, and the same three TRADE choices. Cost: scan 0.21-0.30 s + budget 0.11 s (~0.4 s total), trivial; outputs are deterministic from the locked words. In the shipped zip, `05_lyrics_scan.json` is not the step-9 file: it exactly matches a fresh scan of the **post-arrange** `01_lyrics_working.txt` (chorus 4 lines, verse_3 6 lines), and `02_budget.json` / `02_brief.json` carry the arrange-time tempo/trade (130 total bars = 289 s at 108; trade written by `arrange.py apply`, lines 476-503, from `arrangement.json`). So step 9 leaves no separately visible file in `out.zip`; the absence of a session log means we cannot tell whether the composer sent the brief back on the TRADE card, or whether the interpreter brief already contained a trade, or whether the composer proceeded and let step 10 record it. **Why/effect:** the freshness check is cheap and catches a stale scan/budget, but here it reproduces the step-6 result and makes no new musical decision; it re-exposes the 275 vs 300 ceiling conflict. Quality is unaffected except through the same recorded trade pressure: the actual arrangement used 110 sung bars (`1.14 bps`) rather than the card suggestion of 123 total bars (`1.28 bps`); the card number prices a total-bar cut, while the arrangement keeps 20 instrumental bars and cuts 26 vocal bars. |
| 10 | Form/tempo + skeleton | done | **What:** composer runs `arrange.py options --song-dir ... --tempo-min 90 --tempo-max 110 --max-seconds 300` (writes a computed fit table, no choice), writes `16_work/arrangement.json` itself, then runs `arrange.py apply --song-dir ... --engine <skill>`, which validates, re-tags `lyrics_working.txt` (words checked unchanged), re-scans, rewrites scan/budget, and writes `04_form_plan.json`, `06_intake.json`, `07_blueprint_skeleton.json` and updates `02_brief.json` tempo/duration/trade; the composer then updates brief style rows to the arranged section names. **Evidence (reproduced; options 0.42 s, apply 0.72 s, ~1.1 s total, ~23 MB):** options prints 10 fitting options (5 `epic_arc`, 5 `plain`), all priced with a `shorter_line` trade because the preset default lines sit below scan floors; it chooses nothing. The written arrangement is a custom `epic_arc`: 8 sections/130 bars — intro 2 lines x 3 bars + 4 lead bars; verse_1 8 x 4; interlude_1 8; verse_2 8 x 4; interlude_2 4; verse_3 6 x 4; chorus 4 x 4; outro 4 — with 110 sung bars + 20 instrumental bars (15%), 130 bars = 289 s at 108 BPM, trade reason "130 bars = 289 s at 108 BPM inside the 5 minute limit; 4-bar lines keep the melisma room and leave bars for two oud/guitar interludes". It keeps the owner's natural 8/8/6-line verses and turns the repeated final bayt into a 4-line chorus; it is not one of the 10 listed presets (those split 6-line verses and use 3-bar lines). Notes: options were only 3-bar-line presets with totals 90-126; composer picked 4-bar lines (more room) and total 130. `04_form_plan.json` (1,609 B), `06_intake.json` (25,313 B), `07_blueprint_skeleton.json` (3,633 B) are written: skeleton has 130 bar boxes, 110 with `syl` ranges covering all 28 lines and 20 empty instrumental bars, no notes or rhythms. `apply` log: `[lyrics] ok`, `STYLE maqam=kurd mood=None tempo=108`, `SECTIONS 8 LINES 28 BAYTS 14 SYLLABLES 385 EST_BARS 130`, `CEILING 300 s; skeleton 289 s (fits)`, `TRADE shorter_line ... cost 1.14`. But the same run prints/records different ceilings: `intake.duration` has `max_seconds: 275`, `cap_seconds: 280`, `p95_seconds: 284.28`, `ceiling_seconds: 300`, `skeleton_seconds: 288.9`, and no density errors/warnings; only brief 300 lets 289 s pass. **Why/effect:** this is the first real musical/structural decision and it is reasoned, not forced: 15% instrumental bars, two contrasting interludes, a real chorus and outro, more room per line than the preset options, all under the owner's 5-minute maximum. Cost is trivial; model authoring time is not measurable in `out.zip`. The cost/risk is baked in: the `shorter_line` trade caps 24 of 28 lines at 4 bars (1.14 beats/syllable), the verses are equal 32/32/24-bar blocks, interlude_2 is only 4 bars, and whether the melody uses the remaining room (rests, varied rhythm, real second voice) is decided in steps 11-14. The multiple ceiling numbers (275/280/284/300) are another audit flaw. |
| 11 | Melody card + melody | done | **What:** composer runs `sketch_melody.py --song-dir <song-dir>` for the options card (prints degrees, boxes, shape and register/cadence options; writes no file, chooses no contour), then writes `16_work/melody.json` (`schema: melody/2`): named `rhythm_cells` (durations for pitch groups, `r:<beats>` rests) and per line one `rhythm` cell name plus `pitches` (one degree per scanned syllable; a nested list is a melisma). **Evidence (packaged 9,612 B):** 8 cells; 28/28 lines filled, all 385 syllables present. 532 vocal notes = 1.382 per syllable; 142 melisma groups (137 two-note, 5 three-note), every line has melisma (avg 5.07 groups). **Shape:** 123 of the 142 groups are a 2-note step-away-and-back neighbor turn; only 4 duration values exist (3/2, 1/2, 1, 3/4); cells A-D are four variants of the same `1 3/2 3/2 | 1/2 1/2 3/2 3/2 | ... | 3/4 3/4 1 r:3/2` frame, used A 11 / B 6 / C 4 / D 2, E/G/H once, F twice. Every rest is at the line end (5 cells `r:3/2`, 3 cells `r:1`; position bar 4 of 4 or bar 3 of 3); zero rests inside a phrase. Chorus starts on 5/1+ and ends 5,5,5,1+ (+5 st lift met) but L1/L3 share `cell_F` and are 17/18 same pitch tokens, L2/L4 share `cell_B` and 16/19 same; `verse_2.L7` and `verse_3.L6` are identical pitch sequences. **Octave slips (new):** 44 intervals of 8+ semitones in the literal degree spelling: `b7 -> 1` reads -10 st (should be `1+`), `1 -> b7` +10 st, `b2- -> 1` +11 st; they occur in intro.L1/L2, verse_1.L4/L6/L8, verse_2.L1/L3/L4/L5/L7, verse_3.L1/L5/L6 (e.g. compiled ABC `c2D2c4` = C5-D4-C5, and verse_3.L5 alternates 10-st jumps every syllable). These inflate the range to Eb3-Eb5 (24 st); they are notation typos the agent wrote, not a compiler bug. **Later report:** craft `phrasing` 0 below (no full-bar rest in verses/chorus), `variation` 0.182 below the 0.28 target, `climax` below; `tessitura` +5 st passes; errors/warnings empty. Matching FINDINGS: step/leap/repeat 0.83/0.14/0.02 (y 0.55/0.15/0.30); rests 0.091 line-end only (y 0.191, 37 bars >=0.5 beat); rhythm variety 0.182 (y 0.629); no natural 2 (Kurd kept). **Cost:** card 0.08 s, 13.5 MB; output 9.6 KB; authoring tokens not measurable. **Why/effect:** this is the step that decides the melody ear-memory and breath. It is cheap and follows the maqam and targets (melisma 1.38, chorus lift +5 st, 7 cadence types >=3), but the targets are met in aggregate: melisma by a neighbor turn almost everywhere (occasionally on almost every syllable), lift by register while repeating the chorus melody, and breath only as a uniform line-end rest. Together with near-zero repeated pitches and one rhythm frame this is the mechanical "scale walk with ornament" the judge criticizes; and the 44 octave-marker slips are a concrete defect that passes every check. |
| 12 | Fill vocal bars | done (reproduced; packaged file later merged) | **What:** composer runs `author_fill.py --skeleton blueprint_skeleton.json --melody melody.json --intake intake.json --out fill.json`. It expands the model's rhythm cells into exact per-bar vocal strings (`degree:duration`, nested `( ... )` for melisma, explicit `r:<beats>` rests), checks pitch-group counts against the scanned syllables and every bar sum, writes `@line:a-b` range markers, and inserts no breath, ending rest or note length of its own; `--breath` exists as an option but the documented composer command does not pass it. **Evidence (fresh run on packaged skeleton/melody/intake):** exit 0 in 0.28 s, 23 MB, output 11,623 B; 130 bars for all 8 sections; 110 vocal bars with notes (532 note tokens = 1.382/syllable), 20 full `rest` bars (4 intro lead + 8 interlude_1 + 4 interlude_2 + 4 outro), 110 bars with `@line:a-b` markers; 28 embedded rests, all `r:` at the end of a line (no full-bar vocal rest in verses/chorus, no inner breath). **Packaging note:** the zip's `08_fill.json` is 13,362 B and already includes the second voice in column 2: its vocal column and markers are byte-identical to the fresh vocal fill (0 mismatches in 130 bars); `write_ins.py` at step 13 overwrote/merged the step-12 file, same overwrite pattern as the scan/budget files. **Cost:** trivial and deterministic. **Why/effect:** a pure arithmetic expander and validator — good separation (code owns counting), it catches a wrong pitch-group count or a bar that does not sum. It makes no musical choice and cannot improve what steps 10-11 decided: it bakes in the 4-bar boxes, the line-end-only rest (28 rests, veil: 0 inner), and copies the 44 octave-marker slips (532 tokens) with no sanity check on them. Later craft report: `phrasing` below (0 full-bar rest in verses/chorus), rest share 0.091 line-end only. |
| 13 | Second voice | done (reproduced exactly; file is final merged fill) | **What:** composer writes `16_work/ins.json` (`schema: ins/1`): one `motif` cell, one `answer` cell, and one rule per skeleton section (`cell`: motif/answer; `on`: all/instrumental/line_ends/line_heads/none; `density` 1-4; optional `rest_bars`). `write_ins.py --song-dir` validates maqam degrees, exact bar sums, section coverage and the final outro rest, cycles the named cell across the selected bars, and writes the instrument column of `fill.json` (its docstring: no built-in pattern library, no default; it reads skeleton, fill, brief and ins.json, not melody.json). **Evidence (fresh run 0.06 s, 14 MB; ins.json 1,040 B):** output fill equals the packaged `08_fill.json` exactly (dict-equal), so the zip file is this step's final merged file. `motif` is two 4-beat bars of a straight ascending scale: `1- b2- b3- 4- 5- b6- b7- 1` and `1 b2 b3 4 5 b6 b7 1+` (8 notes each, one per degree, durations .75/.25/.5/.5/.5/.25/.25/1 then all .5). `answer` is one bar: `5 b6 5 4 b3` (quarter, eighth, eighth, quarter, quarter). Rules: intro motif on instrumental density 4 (4 lead bars = motif twice) + answer on line_ends (2 bars); verse_1/2/3 answer on line_ends only (8/8/6 bars); interlude_1 motif on all (8 bars = motif four times); interlude_2 motif on all (4 bars = motif twice = exactly the first 4 bars of interlude_1); chorus answer on line_ends (4 bars) + motif on line_heads (4 bars, cycling `motif[0]`, `motif[1]`, `motif[0]`, `motif[1]` across the four chorus lines, ie the full 2-bar scale run); outro motif on all with `rest_bars:[4]` (3 motif bars + final rest). Totals: 51 instrument bars of 130 (23 motif + 28 answer), 324 instrument notes, range `-12..+12` (D3-D5, 24 st, 7 pitch classes); instrument active in 19 of the 20 fully vocal-silent bars; instrument and voice share 32 of 110 vocal bars = **29.1% under vocal** (declared target max 0.55 met; matching FINDINGS: y is 5.6%). **Metric nuance:** `call_response` reports 1.0 from the parsed 19 silent bars all having instrument notes (the final outro rest bar is not in the parsed 129-bar runtime). The answer bar actually plays inside the line's last sung bar (over its last 2-3 syllables and the 1.5-beat end rest), not after the voice stops; the metric counts only fully silent bars, so it cannot see that overlap. **Cost:** trivial and deterministic; a fixed-cell expander, not a composer. **Why/effect:** the second voice is two unchanged cells: the opening motif is the literal two-octave scale walk, repeated in all four instrumental spaces (interlude_2 is the first half of interlude_1), and the single answer bar is repeated 28 times at every line end in the vocal's own register. Because `write_ins.py` never reads the melody, it cannot echo or vary the phrase. Matching FINDINGS cause confirmed: "second voice is limited by schema and model choice"; against y (293 notes, 3 varied breaks, 5.6% under voice) this gives uniform, dense accompaniment; every declared numeric target still passes, so the report is green on the wrong thing. **Responsibility:** motif pitches and answer timing = composer choice; the uniform reuse / one-bar answer / whole-bar `line_ends` placement / 2-cell cap / no melody input = `write_ins.py` + `ins/1` schema; `call_response` 1.0 seeing only fully silent bars = `measure_targets.py` definition; 29.1% overlap target max 0.55 = brief (interpreter), loose rather than wrong; no cause from the owner limit. **SKILL.md role:** line 15 says "not a scale walked up and down", so the scale motif is a model failure, not an instruction; but the only concrete `ins.json` example (`references/arrangement.md` lines 131-143) uses the same intro/verse/interlude/outro rule pattern the agent copied, and the agent's answer cell equals the example's `motif` cell exactly (`5 b6 5 4 b3`, .5 = 1/2); the docs never say `line_ends` is a whole bar still containing vocal notes, while `references/vocal_craft.md` line 127 shows the intended texture ("instrument rests under the first bar and answers the one-beat gap", inline `ins: "r:1 5:1"`) that the ins/1 two-cell schema cannot express; audit FEEL rows (range 24 st, 7 pitch classes, >40 interlude notes) are all met by the repeated scale run, and SKILL.md "craft/style/reference rows are reports, never gates" explains why it shipped. |
| 14 | Compile | done (byte-identical reproduction) | **What:** composer runs `compile_abc.py --skeleton blueprint_skeleton.json --fill fill.json --intake intake.json -o song.abc --report song.report.json --validation-out song.validation.abc --strict`. Docstring: "The model composes in scale degrees and beats. This script does the notation math: bar sums, voice alignment, key-signature spelling, chord validation, motif/repeat expansion, syllable alignment, and grid conversion. It never chooses a note." Outputs: `09_song.abc` 2,935 B (runtime score: 130 bars per voice, `M:4/4`, `L:1/16`, `Q:1/4=108`, `K:Dm`, voices `Vocal`/`Ins`, section comments `% intro` `% verse` `% interlude` `% chorus` `% outro`, no `w:` lyric rows); `11_song.validation.abc` 5,281 B (validation copy with `w:` syllable rows and per-section meter, multi-bar rests compressed as `Z4`/`Z2`); `10_song.report.json` 61,921 B (counts, `line_map`, `alignment`, `syllables`, `duration`, `meta`). **Evidence (fresh run exit 0; 0.18 s wall, 23,076 KB; all three outputs byte-identical to the packaged files by `cmp`):** `ok: true`, `errors: []`, `warnings: []`; 130 bars in both voices, 130/130 bar sums ok; 532 vocal notes, 324 instrument notes, melisma 1.382, vocal range MIDI 51-75 = Eb3-Eb5 (24 st); syllables 385/385 used, 28/28 lines, 110 vocal bars, no missing or partial lines; every vocal pitch class is one of the 7 Kurd classes (no stray chromatic). `line_map` records the step-10 boxes again: 28 lines, 26 boxes of 4 bars + 2 intro boxes of 3 bars; `leftover_beats` 1.5 on 26 lines and 1.0 on 4 (every line ends on a rest); line `end_pitch` D 11x, A 8x, G 3x, Eb 3x, and A3/Bb4/D5 once each. **Checks:** bar sums, two-voice alignment, grid/duration fit (strict rejects 1/32 below 0.25 beats unless `allow_1_32`), syllable-to-group count per bar (strict rejects a missing `syl`), key spelling, chord symbols, line refs. No note choice; no maqam filter (only `write_ins.py` checks maqam; this melody happens to use only Kurd classes); no interval/leap check; no repetition or quality check. The inspector later reports 129 bars because it trims the final full-rest bar as the native stop bar; the file itself has 130. **Cost:** 0.18 s / 23 MB, deterministic, no LLM call; cheap and correct as a serializer. **Why/effect:** this is the step that freezes every upstream creative choice into literal ABC; it adds and judges nothing musical. The 44 octave-marker slips from step 11 become literal notation and pass `--strict`: 44 within-line leaps of >=8 st in 13 lines (43 of 10 st, 1 of 11 st; plus 2 cross-line jumps = 46 in 33 bars overall), e.g. `intro.L1` bar 7 has `c2D2c4` = C5-D4-C5 and `verse_1.L4` bars 23-26 include `B2c6D3c3` (C5-D4-C5) followed by the next `D2` (C5-D4). The uniform boxes are now explicit in `line_map` (`leftover_beats` 1.5) but no check acts on them. Cosmetic: unique section ids collapse in the ABC comments (`verse_1/2/3` all print `% verse`, `interlude_1/2` both `% interlude`); the report keeps the ids. The duration block records predicted 288.9 s under the 300 s ceiling but 13.9 s above the 275 s soft window, with no warning. **Responsibility:** compile passes and is faithful to its inputs (no defect in its own job); the octave slips are the composer's degree choice, unnoticed because no tool has an interval check; the uniform boxes come from step 10 `line_bars`; collapsed section labels are compile formatting (cosmetic); words only in the validation copy is by design. |
| 15 | Inspect + audit | done (byte-identical reproduction; no repair pass) | **What:** composer runs `validate_and_inspect.py song.abc --report song.report.json --validation song.validation.abc --compact-out report.json --strict` (mechanical gates plus compact delivery report `12_report.json`) and `audit_score.py song.abc --max-seconds 299 --maqam kurd --brief brief.json` (HARD/FEEL rows from `assets/benchmark_profile.json`). **Evidence (fresh runs, both exit 0):** validate 0.65 s / 26,752 KB; `12_report.json` 65,610 B byte-identical to the package (to fill scan/prosody/source fields the canonical names `brief.json`, `lyrics_scan.json`, `intake.json`, `source.json`, `lyrics.txt` need to sit next to the ABC, as in the run folder; the zip renames them to numbered slots). `NOTATION OK 129 bars 4/4 Dm 108 BPM`, `errors: []`, `warnings: []`, lines 28/28, syllables 385/385, source sha `f9195e58...`; prosody guess al-Kamil 13, al-Basit 2, al-Ramal 2, scanned 17 / free 11 (0.607), 23 flagged lines. **Declared targets (4/4 met):** `call_response` 1.0 (target 0.5), `chorus_lift` +5.0 st (target +3), `ins_under_vocal` 0.291 (target <= 0.55), `melisma` 1.382 (target 1.35). **Craft 6 pass / 3 below / 0 waived:** `phrasing` BELOW 0 (target 1, no full-bar vocal rest in verse_1/2/3/chorus); `tessitura` PASS +5.0 st (target +3; first to last +9.0); `variation` BELOW 0.182 (target 0.28), 7 cadence types (target 3), 520 returning cells, 327 changed tail, and its bar list is nearly every bar 6-126; `counterpoint` PASS 4 eligible sections; `climax` BELOW bar 112, MIDI 75, +1 st over next bar (target 2); targets repeated as craft rows all PASS. `duration`: file 288.9 s, actual 286.67 s, max 275, ceiling 300, over 0, `ok: false`, note "287 s (4.8 min) is above the reference window 220-275 s; the form and tempo are yours" (advisory: top-level `ok: true`, no error, strict exits 0). **Audit (0.08 s / 13,588 KB; abc2midi missing so notation not checked by it):** HARD 3/3 PASS (duration 289 of 299 s; vocal stays in Kurd 100% in set, b2 12.2%, natural 2 0%; ends on tonic); FEEL 8/8 PASS (chorus lift 5.3 st; 2 interludes; instrumental share 15% (15.4%); vocal avg note 0.75 beat; instrument range 50-74 = 24 st; 7 pitch classes; 96 interlude notes; instrument under vocal 29%). **What the report does not check:** no leap/interval row (the 44 octave slips are invisible; range 24 st is printed only as a number), `call_response` counts only fully silent bars (the step-13 overlap stays hidden), no musical ranking. **Cost:** 0.65 s + 0.08 s, under 41 MB total, deterministic, no LLM; cheap. **Why/effect:** this is the quality-dashboard step, and it prints green everywhere (4/4 targets, 3/3 HARD, 8/8 FEEL). The three craft rows that describe the real weakness (no breath in sung sections, variation 0.182, climax only +1 st) say BELOW yet can never fail: `SKILL.md` says craft/style/reference rows are reports, never gates, and `--strict` exits 1 only on a declared target; the composer ran the step once and revised nothing because FEEL/craft are not repair orders. The FEEL passes are won by the same mechanical shapes: the 24 st instrument range is exactly the band boundary from the repeated two-octave scale motif, 96 interlude notes are two identical interludes, chorus lift comes from the register jump with literal repetition, melisma 1.38 from neighbour turns. Matching FINDINGS boundary (y): rhythm variety 0.629, rest share 0.191 with 37 bars >= 0.5 beat, step/leap/repeat 0.55/0.15/0.30, instrument under vocal 5.6%. **Responsibility:** validate/audit execute correctly and reproduce byte-identically (no defect in this step); the BELOW outcomes come from steps 10-13; the gate that lets them ship is the skill design and owner charter (code counts, mind judges); the missing leap row is tool scope (notes §9); `call_response`'s definition is the target counter; the loose FEEL bands come from `benchmark_profile.json`; not revising is what SKILL.md asks. |
| 16 | Package | done (reproduced; only trace timestamp differs) | **What:** composer runs `package_out.py --song-dir <song-dir> -o <song-dir>/out.zip` (delivery mode, the default). The script: checks required delivery slots exist and are non-empty (`missing_files`: lyrics.txt, source.json, lyrics_working.txt, brief.json, budget.json, form_plan.json, lyrics_scan.json, intake.json, blueprint_skeleton.json, melody.json, fill.json, song.abc, song.validation.abc, report.json, provenance.json); runs two mechanical gates (`check_lyrics.py` and `report_reason`, which refuses a `report.json` whose `ok` is false or that has `errors`; craft is never a gate - `craft_reason` returns None and `--allow-craft/--require-craft` are deprecated no-ops); requires `provenance.json` to be a JSON list (`[]` allowed, `{}` refused as an empty non-ledger); writes `15_trace.jsonl` (run record with timestamp and input hashes, then one line per archive member with bytes and sha256); zips in fixed slot order with two-digit prefixes (omitted optional files leave gaps, no renumbering); every non-slot file in the folder goes under `16_work/` with its relative path. **Evidence (fresh run in a rebuilt song folder with the canonical names, exit 0, 0.32 s / 19,200 KB):** output 45,744 B (same size as the packaged zip; 22/22 members, same names and order; uncompressed 583,465 B, compressed 43,288 B, ratio 0.074, deflate). All 21 non-trace members byte-identical to the package; `15_trace.jsonl` 22 lines, only its first-line `at` timestamp differs (`2026-12-18T15:59:58Z` vs fresh), every hash/bytes/role line identical. `14_provenance.json` is `[]` (3 B, nothing reused). Members: 17 numbered slots (`00_lyrics` through `12_report`, `14_provenance`, `15_trace`) plus 5 work files (`16_work/arrangement.json`, `arrangement_options.json`, `input.txt`, `ins.json`, `style.txt`). **What it includes and does not:** the delivered `09_song.abc` has no words and there is no audio or MIDI render; words travel in `11_song.validation.abc`; no paper slots (brief.md, shape, plan, record, read_back, craft.json) in delivery. **Cost:** 0.32 s / 19 MB, deterministic apart from the timestamp; trivial and cheap. **Why/effect:** packaging adds no music and judges no quality; it only checks mechanical completeness and ships every earlier choice, including the step-15 `12_report.json` with its three BELOW craft rows and the 44 octave slips. Because craft never blocks (`--allow-craft/--require-craft` are retained no-ops), nothing at this step changes or stops the score; the zip's trace file does give a full sha256 manifest of all 22 members. **Responsibility:** the step executes correctly and reproduces (no defect in packaging itself); the quality outcome is inherited from steps 10-15; the by-design omissions (no words in the runtime score, no audio, no paper artifacts in delivery) are workflow decisions, not errors. |
| 17 | Verify delivery | pending | |
| 18 | Finish | pending | |

Resume rule: open this file, check the first row marked `pending`, and
continue there. Update the row and `research/CONTEXT.md` in the same commit;
keep the trace itself unchanged unless a code fact is found to be wrong.
