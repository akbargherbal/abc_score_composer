# AGENTS.md

## Branch role: `research`

This checkout is the `research` branch. Its job is not release work. It is to
question assumptions, find blind spots, and envision the future of the project.
Read `research/CONTEXT.md` before answering anything about the investigation,
the report, or the owner's preliminary research.

- Do not implement a feature, change a gate, or ship a release here unless the
  owner explicitly asks.
- Treat `research/REPORT.md` as a diagnosis to discuss, not a plan to execute.
- Respect `docs/ai_tools_principles.md`: code owns counting and memory; the mind
  owns rhetoric. Do not turn a statistic into a taste target.
- Stats from the 177 dataset are a **sanity check after** the agent writes the
  ABC score, never an input to it; the agent games metrics. Use the dataset for
  big-picture questions — sung poem or modern verse/chorus song, line or section,
  breath or no breath — because the dataset is often how the owner answers a
  question he cannot name.
- The owner will go through the report bit by bit. The agenda is
  `research/OPEN_QUESTIONS.md`.
- The `llm-limits-investigator` skill is vendored at
  `.opencode/skills/llm-limits-investigator/` for this branch.

## How to talk to the owner

- Speak normal English. Short sentences. Everyday words.
- One idea at a time. Do not bundle questions.
- No corporate-speak, no committee language, no consultant jargon.
- If a term is needed, explain it in the same sentence. If a sentence needs a
  glossary, rewrite the sentence.
- The owner is not a musician. Translate music terms into plain process or ear
  terms.
- If the owner asks for a plain version, match it and stay there.
- Keep answers short enough to read on a phone. Summarize anything longer.

The test: the owner should never have to ask what a sentence means.

## When you write a plan

- Every plan has a housekeeping section, in the same shape as
  `docs/PLAN_0.3.2.md` §5. This applies to docs-only plans too.
- It names the branch, the baseline tag, one checkpoint per workstream, and the
  release tag.
- One commit per workstream item. Push after every commit. A step that is not
  pushed is not done.
- `PROGRESS.md` goes in the same commit: last item, next item, suite result.
- Give the resume protocol: fetch, read the log and `PROGRESS.md`, run the
  suite, continue at `Next`.
- No force-push, squash or rebase of a shared branch.
- If a push fails, say so, keep committing, and write a `git bundle` after each
  step.
- Do not commit generated output.
- Do not ask between workstreams. Stop only for an open decision, a conflict
  with the plan, a push you cannot fix, or the release tag.
- If context runs low: finish the commit, run the suite, push, and write the
  next item into `PROGRESS.md`.

## Shell commands and background jobs

- Wrap network commands in a timeout shorter than the tool timeout. For
  example: `GIT_TERMINAL_PROMPT=0 timeout 90s git push origin <branch>`.
- A command that passes OpenCode's foreground timeout moves to the background.
  A background shell has no timeout.
- Never start `git push` or `git fetch` in the background.
- Use background mode only for a server or another process that is meant to
  keep running.
- If a command moves to the background, check it. Kill it if it is stuck; do
  not leave a shell running when the turn ends.
- Set Git to abort a stalled HTTPS transfer:
  `git config --global http.lowSpeedLimit 1` and
  `git config --global http.lowSpeedTime 60`.

## Before you push to GitHub

- You check the docs you changed in this session. Not every `.md` file — only the
  ones you worked on.
- Read them top to bottom for three things: **rot** (old text left beside the new
  text), **contradiction** (two sentences that cannot both be true) and
  **confusion** (a sentence the owner would have to ask about).
- Fix what you find before the push. Replace the old text; never add a second
  version.
- If a fix changes a settled decision, say so in the reply and add a row to the
  decision log.
- A clean diff is not proof. Read the prose.
