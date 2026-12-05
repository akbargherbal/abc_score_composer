# TODO for 0.2.17 (outline only; the full plan comes next session)

Status: **outline, not approved item by item.** Next step: write `docs/PLAN_v0.2.17.md`,
checking every item against the code and tests before the implementing agent starts.
Prerequisite: tag `v0.2.16-rc1` (still pending).

## Governing principles
- Build a tool or give information only for what costs a model many tokens or where it errs
  (arithmetic, placement, extraction). Never for what an average model knows.
- Information reaches the agent small and at the moment of need (error message, compact
  table), not as a big file up front.
- Never isolate a part of the song from its context. A summary shows all lines, in order,
  and does not replace its source until verified.
- SKILL.md has 387 B of headroom: replace existing text, do not add.

## 1. Install (most important)
- `install.sh --project <path>` copies only what the agent needs (allowlist, not exclude list).
- Not shipped to the agent's project: tests, docs, CHANGELOG, PROGRESS, README,
  `investigation/`, dev-only scripts.
- Smoke test from the deployed folder: intake -> compile -> validate.
- Fix the README path (both runs failed to load the skill from it).
- Verify whether directory name must equal skill name (still a guess).

## 2. Stop rule and delivery
- After the validator's hard gates pass: package once and deliver.
- State the outputs folder path explicitly (Ajam spent 3 turns hunting for it).
- Replace existing SKILL.md text; add nothing.
- No info card by default; drop the "TARGET matches profile" line from default output.

## 3. Less reading of big runtime scripts
- **Line table:** `intake` prints a table of ALL song lines, in order, none dropped: line number,
  role, line text split into syllables, syllable count, plus section boundaries
  (verse/chorus). It is an **addition** to reading `intake.json`, not a replacement; the file
  stays available. Do not adopt it as a substitute until verified that everything the agents
  extracted from `intake.json` is in the table.
- `bad_fill` error lists the accepted forms of the field.
- Bad-chord error lists the accepted chords.
- **Error tags (for tracing):** every runtime error message starts with a fixed bracketed tag
  naming its kind, e.g. `[bad_fill]`, `[bad_chord]`. Tags appear on failure only; normal output
  gets no markers. This gives the agent the error kind at a glance and lets session analysis
  count errors by regex. Apply it in the same edit that rewrites the two messages above, to all
  error paths of the runtime scripts. The plan must check existing tests that match error text.
- Remove the SKILL.md pointer to `target_profile.json` (replace text, no growth).

## 4. Per-maqam default chords (low priority)
- Small table, a few chords per maqam; Ajam from the run's final chords: `Bb Eb F Gm Cm Dm Bb/F F7`.
- Early notice when the default is used.
- Must not become a template that constrains the melody. Cost it addresses: <=10% of one run (n=1).

## 5. Duration window floor (user decision, session 14; separate CHANGELOG entry)
- Minimum becomes **15% under cap** instead of 10% (553 letters: 230-275 s instead of 250-275 s).
  Max stays cap - 5 s.
- Change `WINDOW_FLOOR_FRACTION` in `lyric_duration.py`; replace the 0.9 formula in SKILL.md
  line 49 (replace, not add); update the worked example in `references/metrics.md` (min 250 s);
  regenerate the golden tests (window bounds feed the skeleton).
- Note: 230 s is below the user's liked 4:10-4:40 audio; accepted by the user.
- This changes 0.2.15 behaviour, so log it separately from the other 0.2.17 items.

## 6. Needs the user's approval
- Line-length range (`docs/design_line_length_range.md`): changes default skeleton bytes.

## Will not do
- Script the chasing of advisory numbers (no evidence it improves the sound).
- Add a tool for what an average model already knows.
- Isolate part of the song from its context.
- Print the tool or script name in every output for tracing (the command is already in the
  session; the marker would cost context on every call and miss agent-written scripts).
