# Research progress: retract wrong reference and redo on Antara (982e3dca)

Branch: `research`
Plan: `research/PLAN_reference_error.md`
Last updated: 2026-12-19 (repair plan written)
Tests: 642 passed, 7 skipped, 33 subtests passed in 155.52 s (no code changes)
Last finished: workflow trace steps 1–18 (docs-only); walkthrough complete
Next: review the self-contained repair plan at `docs/PLAN_0.3.14.md` (written docs-only on this branch; its content does not refer to this branch and needs no other file from it). Resume protocol: `git fetch`, read `research/PROGRESS.md`, `research/NOTES_ARRANGEMENT_0.3.13.md` and the trace summary.

## Workstreams

- [x] W0 — freeze source identity and baseline
- [x] W1 — retract the study and add the identity guard
- [x] W2 — rebuild the matching paste input
- [x] W3 — matching candidate packages received (DeepSeek, Nvidia Ultra)
- [x] W4 — judged matching packages and published findings
- [x] W5 — closed session and handed off

Owner decisions: reference stays at
`research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`; both matching model
runs (DeepSeek low and Nvidia Ultra) are delivered and judged.

W4 note: `research/redo_982e3dca/diff_deepseek.md`, `diff_nvidia.md` and `FINDINGS.md` now judge both matching packages against `y`; `research/CONTEXT.md`, `OPEN_QUESTIONS.md`, `PREP_0.3.14.md`, `WORKFLOW_0.3.13.md` and `compare_v0.3.13/RETRACTION.md` point to them, never to the retracted ceiling.

W3 note: owner delivered `/content/case_study/{ds_l_02,nultra_02}.zip`. Copied to `research/redo_982e3dca/samples/{deepseek,nvidia_ultra}/out.zip`; both carry the unchanged 28-line lyrics (sha256 `f9195e58...`) and strict-validate clean. Owner corrected the Nvidia model label to Ultra (not Super).

W5 note: dated addendum added to `research/sessions/2026-12-18.md`; suite re-run `642 passed, 7 skipped, 33 subtests passed in 155.52 s`; W5 checkpoint tag pushed.

Next-session record: owner set the next session to trace one matching package through `research/WORKFLOW_0.3.13.md` against `y`, using the matching case study `research/redo_982e3dca/` (not the retracted reports now archived under `research/archive/retracted_compare_v0.3.13/`), explaining in plain Arabic, judging with `abc-score-judge` where useful, and respecting `docs/ai_tools_principles.md`.

Walkthrough note: steps 1–7 recorded in `research/WORKFLOW_0.3.13.md`; input adds `---` (words unchanged). State/spawn logs are not in out.zip delivery slots (artifact limit), and interpreter outputs exist with a passing DeepSeek brief. Step 4 saved the lyrics verbatim (2508 B, sha `f9195e58...`; style 396 B). Step 5 scan is fast (0.21 s) and accurate (28 lines / 385 syllables / 136 bars); the packaged scan is the composer's later re-scan. Step 6 room table is cheap (0.24 s): natural 206 s, card ceiling 275 s vs owner 300 s; at 108 BPM and 136 bars = 302 s, so brief uses 300 s limit and a shorter_line trade to 130 total bars / 110 sung bars (1.14 bps; 136 bars at 110 BPM = 297 s would fit without a trade). Step 7 brief (5,711 B) passes check-brief (0.14 s): 22 style rows (2 kept, 4 scheduled, 16 adapted, 0 dropped), 4 targets later all met in the matching report (melisma 1.382, chorus +5 st, call_response 1.0, ins_under_vocal 0.291), 2 anchor lines.

Owner clarification (2026-12-18): 5 minutes is a maximum, not a target; a shorter score is fine. The 108 BPM / 4-bar trade is judged on musical room (1.14 vs 1.41 beats per syllable), not on the 289 s length.

Step 8 gate brief: re-run on the packaged brief passes in 0.14 s; structural checks only (no style.txt/input.txt, no budget ceiling compare), and the gate invocation itself is not logged in out.zip. Next row: 9 Re-scan + budget.

Step 9 re-scan + budget: reproduced (~0.4 s) same 28 lines / 385 syllables / 136 bars and same TRADE; packaged scan/budget are post-arrange (step 10) files, and the brief trade was written by arrange.py apply. Next row: 10 Form/tempo + skeleton.

Step 10 form/tempo + skeleton: reproduced in ~1.1 s (options 0.42 s, apply 0.72 s); composer wrote a custom epic_arc arrangement (8 sections, 130 bars = 289 s at 108 BPM, 110 sung + 20 instrumental, 4-bar lines, 4-line chorus); skeleton 130 boxes / 110 syllable ranges, no notes. Ceilings still disagree (275/280/284/300). Next row: 11 Melody card + melody.

Step-10 notes file: owner asked to store the arrangement cause analysis before a repair plan; written to `research/NOTES_ARRANGEMENT_0.3.13.md` (schema `line_bars` per section is the root cause; 130 of 135 available bars used at 108 BPM; 136 bars at 110 BPM fits 300 s with no trade; 24 lines cut from floor 5 to 4; ceiling disagreement 275/280/284/300; repair candidates only).

Step 11 melody card + melody: card 0.08 s, writes nothing; packaged 08_melody.json 9,612 B: 8 rhythm cells, only 4 duration values, A-D same frame, A used 11 lines; 532 notes = 1.382/syllable (142 melisma groups, 137 two-note, 123 neighbor turns); rests only line-end (5x r:3/2, 3x r:1); chorus +5 st but L1/L3 17/18 identical pitches, L2/L4 16/19; verse_2.L7 = verse_3.L6. Octave-marker slips: 44 intervals >=8 st (b7->1 = -10 st, 1->b7 = +10 st, b2-->1 = +11 st; ABC c2D2c4 = C5-D4-C5), inflating range to Eb3-Eb5 (24 st); no error/warning. Craft phrasing 0, variation 0.182 (target 0.28; y 0.629), climax below. Next row: 12 Fill vocal bars.

Cascading note (2026-12-18): added §7 to `research/NOTES_ARRANGEMENT_0.3.13.md` classifying step-10 box as cascading (written into 7 files and later boxes) and step-11 octave slips as local (44 tokens in 13 lines, copied to fill/ABC, only measured; no later decision reads them; corrected lift ~+4.5 st still above +3).

Step 12 fill vocal bars: author_fill.py reproduced in 0.28 s / 23 MB, 11,623 B: 130 bars, 110 vocal bars / 532 notes, 20 rest bars (4 intro lead + 16 interlude/outro), 28 line-end rests only (no inner breath; --breath not passed), markers on 110 vocal bars. Zip 08_fill.json (13,362 B) is step-13 merged copy; vocal column/markers identical to fresh fill. No pitch-leap check, so the 44 octave slips pass through. Next row: 13 Second voice.

Step 13 second voice: reproduced write_ins.py (0.06 s, 14 MB) to a fill dict-equal to packaged 08_fill.json. motif = 2 ascending-scale bars, answer = 1 five-note bar; rules give 51/130 instrument bars (23 motif + 28 answer), 324 notes, range D3-D5 (24 st, 7 pitch classes), 29.1% under vocal (target <=55% met; y 5.6%), 19/20 vocal-silent bars active. call_response 1.0 counts only fully silent bars; answer actually plays inside the last sung bar. Interlude_2 = first half of interlude_1; chorus line-heads cycle motif[0]/motif[1] across the 4 lines (corrected: not always motif[0]). Responsibility: motif pitches + answer timing = composer; uniform reuse, 1-bar answer, whole-bar line_ends, 2-cell cap, no melody read = write_ins.py + ins/1 schema; call_response definition = measure_targets.py; 29.1% overlap target cap = brief. Next row: 14 Compile.

SKILL.md role in step 13 (2026-12-18): line 15 forbids a scale walk; docs example (arrangement.md 131-143) anchors the copied rule pattern and the answer cell equals the example motif exactly; line_ends whole-bar meaning undocumented; vocal_craft gap-answer example (inline ins) cannot be expressed by ins/1; audit FEEL rows pass on the repeated scale run; skill says craft/reference rows are reports, never gates.

Example rule (owner, 2026-12-18): examples are either correct or removed, never kept wrong. Added §8 to `research/NOTES_ARRANGEMENT_0.3.13.md` auditing the three step-13 examples: arrangement.md ins.json snippet (partial map + answer on whole line-end bar; agent answer = example motif), vocal_craft gap example (right idea, old inline format not expressible in ins/1), assets craft model (passes 5 craft checks but fails HARD maqam and 6/8 FEEL on fresh audit). Repair plan must regenerate examples and check them with the same commands.

Session closed 2026-12-18: workflow trace steps 1–13 recorded and pushed; stopped before step 14. Evidence and repair notes in `research/NOTES_ARRANGEMENT_0.3.13.md` §1–§8. No code/skill/gate/release changed; last suite result 642 passed, 7 skipped, 33 subtests passed in 155.52 s (unchanged). Next session: step 14 — Compile.

Step 14 compile: reproduced compile_abc.py in 0.18 s / 23 MB; 09_song.abc, 10_song.report.json and 11_song.validation.abc byte-identical to package. ok true, 0 errors, 0 warnings, strict passes. 130 bars both voices, 532 vocal + 324 ins notes, melisma 1.382, range Eb3-Eb5 (24 st), 385/385 syllables, 28/28 lines. Runtime ABC has no word rows (words in validation copy). line_map again shows 26x4-bar + 2x3-bar boxes, leftover 1.5/1.0 beats each line; 44 within-line octave-marker leaps (>=8 st) pass strict because no tool checks intervals; `% verse` collapses verse_1/2/3 labels; inspector will trim the final full-rest bar (130 file bars -> 129 metric bars). Next row: 15 Inspect + audit.

Notes 2026-12-19: added §9 subsections on how the octave-marker slips arose (degree octave table, b7 1 vs b7 1+, b2- = Eb3, verse_3.L5 11 slips) and detection options (interval report row, suspicion check, compile warning, readable pitch listing, audit/judge). Next row: 15 Inspect + audit.

Step 15 inspect + audit: validate_and_inspect reproduced in 0.65 s / 26.8 MB, 12_report.json byte-identical, exit 0, errors/warnings empty, 28/28 lines, 385/385 syllables; 4/4 targets met; craft 6 pass / 3 below (phrasing 0, variation 0.182, climax +1 st) with strict still 0. audit_score 0.08 s / 13.6 MB: HARD 3/3, FEEL 8/8 (range 24 st, 7 pcs, 96 interlude notes, under vocal 29%). Duration window note (287 s > 275 window, ceiling 300) advisory. No leap row, call_response still blind. Next row: 16 Package.

Step 16 package: reproduced package_out.py (0.32 s / 19.2 MB, exit 0); 45,744 B same size as package, 22/22 members same order, 21 byte-identical, only 15_trace.jsonl timestamp line differs. Gates check_lyrics + report_reason pass; provenance [] accepted; craft never blocks (no-ops). Delivered ABC has no words (words only in validation copy), no audio/MIDI, no paper slots. Next row: 17 Verify delivery.

Step 17 verify delivery: validate rerun 0.44 s / 26.7 MB exit 0, report.json byte-identical to packaged 12_report; song_state.py verify 0.07 s / 14.3 MB exit 0 "[run] verified". Verify is presence-only: checks song.abc/report.json exist, out.zip valid, has 09_song.abc and 12_report.json; no report ok check, no hash compare against 15_trace.jsonl (tampered zip member copy still verified exit 0). status.json/RUN.md absence expected. Repair candidate: verify hashes + report ok. Next row: 18 Finish.

Step 18 finish: done requires status.json from step 2 (zip-restored folder exits 1 "missing status.json; run start first"); after rebuilding start/stage/attempt, done exits 0 in 0.07 s / 14.3 MB, writes status.json (372 B: state done, stage done, absolute out_zip, error null) and RUN.md (440 B: key Dm, maqam kurd, meter 4/4, tempo 108, assumed key/maqam/tempo lines). out.zip unchanged (45,744 B), status/RUN.md not in zip. All 18 trace rows done; walkthrough complete 2026-12-19. Next: owner repair plan from NOTES_ARRANGEMENT_0.3.13.md §1–§9.

Defect classification added 2026-12-19: NOTES_ARRANGEMENT_0.3.13.md §10, 18 defects D01-D18 with importance (1 Critical, 6 High, 8 Medium, 3 Low), urgency (1 P0, 8 P1, 6 P2, 3 P3), pipeline origin/seen, primary cause, scope, and fix type. Rollups by urgency/importance/scope/cause. Read first for the repair plan: D01 (P0), then P1 cluster D08/D05/D10/D09/D04/D07/D02/D03.

Coverage check added 2026-12-19: §11 maps FINDINGS.md obstacles to D01-D20. Added D19 (no selection/feedback loop, High/P2/Process) and D20 (no rest mechanism, High/P1/Tooling); D14 now notes package_out never runs check-brief. Counts now 20 defects: P0 1, P1 9, P2 7, P3 3; Critical 1, High 8, Medium 8, Low 3. Answer: fixing all raises the floor (room, reports, slips, schema, docs, gates) but does not guarantee a y-like score; remaining gaps are agent taste, feedback/selection (D19), breath-writing, and ear/render/reference unknowns. Next: owner repair plan.

Archive action (2026-12-19): owner asked to archive the retracted comparison files first. Moved via `git mv` to `research/archive/retracted_compare_v0.3.13/`: CEILING_v0.3.13.md, diff_deepseek.md, diff_nvidia.md (+ README). Valid reference y and Baghdad samples stay at `research/compare_v0.3.13/samples/`; RETRACTION.md updated; archive/retraction pointers updated in CONTEXT, PREP_0.3.14, FINDINGS, WORKFLOW_0.3.13, OPEN_QUESTIONS, PLAN_reference_error, session note, PROGRESS. This changes the earlier PLAN_reference_error decision "keep in place" (2026-12-18). Suite after archive (docs-only): 642 passed, 7 skipped, 33 subtests passed in 167.21 s. Next: owner repair plan.

Repair plan written 2026-12-19: `docs/PLAN_0.3.14.md` (docs-only, self-contained, no references to this branch/research paths; embeds the matching evidence, D01-D20 register, decisions, W0-W9 workstreams with files/tests/checkpoints and main AGENTS §5 housekeeping). Covers D01-D20 including D19 review pass and D20 breath advice; respects docs/ai_tools_principles.md (no taste gates, no corpus/reference targets). Not executed. Suite after writing plan (docs-only): 642 passed, 7 skipped, 33 subtests passed in 175.03 s. Next: owner review/transfer to execution branch.
