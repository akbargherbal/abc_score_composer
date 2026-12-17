# Evidence: the v0.3.10 workflow review

This folder holds the post-mortem artifacts behind
`docs/BUG_REPORTS/REVIEW_0.3.10_WORKFLOW.md`, extracted from the two archives.
They are kept so a reader can check every value the review cites.

- **Transcript:** `conversations.json` — the Claude session from 2026-12-17
  05:00:54 to 05:34:21 UTC (12 messages), extracted from `conversations-000.zip`.
  It holds both runs, including the tool results and craft cards.
- **Run 1:** `1_skill_run/` — the working files from the v0.3.10 skill run.
  `song.abc` is 152 bars, 108 BPM, 5:38. `out.zip` is the delivered 26-file
  package (31,760 bytes). There is no `budget.json` in the folder.
- **Run 2:** `2_own_method/` — the agent's own run. `song.abc` is 132 bars,
  110 BPM, 4:48. The folder holds `build.py`, `blueprint.json`, `fill.json`,
  `report.json`, `song.abc` and `val.abc`.
- **Feedback:** `feedback_and_proposal.md` — the agent's feedback and proposed
  changes, included in the package archive.
- **Standalone score:** `muhallim_v2.abc` — the Run 2 score from
  `Claude_v0310_Final.zip`; it is byte-identical to `2_own_method/song.abc`.
- **Archive note:** `Archives_changed.txt` — the note that came with
  `Claude_v0310_Final.zip`.

The archive `conversations-000.zip` is not copied here; its sha256 was
`b2025d539e675cc3a080c096cceb7a2dd2c870bb0af3371c237c70343f30f3ab`.
The archive `Claude_v0310_Final.zip` is not copied here; its sha256 was
`5ced4c4c99098bf74b777d732c6283f6140b1df41d478488127fb23d2da30a89`. It held
`muhallim_v2.abc`, `Archives changed.txt` (saved here as `Archives_changed.txt`)
and `_unchecked_muhallim_package.zip` (sha256
`b39fbb8cad32380ef6c6e591523ef8d26da75639597fbf27efd2d50ee0930694`). The files
under `1_skill_run/`, `2_own_method/` and `feedback_and_proposal.md` are the
extracted contents of that inner archive.

**Note:** these are generated outputs and one conversation transcript. They
are kept here as evidence only, not as a template or a fixture. The v0.3.10
skill source itself is not copied here; the review quotes it from the 0.3.10
skill tree.
