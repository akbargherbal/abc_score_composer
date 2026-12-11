# Decisions

Live decisions for 0.3.x. The 0.2.x deliberation is archived at
`docs/archive/DELIBERATION_paradigm_shift.md`; this page is the current log.

| Date | Decision | Status |
|---|---|---|
| 2026-12-11 | **The run has a primary `song` agent**; it owns the folder and the handoff, and never composes | accepted |
| 2026-12-11 | **Interpreter and composer are subagents** with `mode: subagent`, descriptions and permissions | accepted |
| 2026-12-11 | **In an unattended run the interpreter chooses and records assumptions**; it never asks and never leaves a parameter to a silent default | accepted |
| 2026-12-11 | **The interpreter splits the paste into `lyrics.txt` and `style.txt`**; the composer reads neither raw file | accepted |
| 2026-12-11 | **`status.json` and `RUN.md` are the return contract**; the chat is not | accepted |
| 2026-12-11 | **0.3.1 installs OpenCode agents; `--claude` remains skill-only** | accepted |
| 2026-12-11 | **`.skill` is the runtime bundle; `.zip` is the source archive**; they are not byte-identical | accepted |
| 2026-12-11 | **A real Antara run is the release test**; the input is extracted from `references/v0223_docs.zip` and its nested scores archive | accepted |
