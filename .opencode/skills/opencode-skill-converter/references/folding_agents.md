# Folding agents into one claude.ai workflow

OpenCode splits work across agents so each has a clean context and a narrow
permission set. claude.ai gives you one Claude with one context. The goal is to
keep what the split was *for* (order of work, hand-off artifacts, gates) and
drop the machinery (spawning, permissions, polling).

## 1. Read every agent prompt and fill this table

| Agent | Job in one line | Reads | Writes | Runs when |
|---|---|---|---|---|
| interpreter | turn the paste into a brief | `input.txt` | `brief.json` | first |
| composer | write the music | `brief.json` | `fill.json` | after the brief is final |
| song (orchestrator) | run the others, gates, deliver | everything | `out.zip` | wraps the run |

The order and the hand-off files become the phases of the workflow.

## 2. Decide what happens to each agent

- **Worker agent** (does a bounded job): becomes a numbered phase in SKILL.md.
  If its prompt is long, keep it as `references/agents/<name>.md` and have the
  phase say "read `references/agents/<name>.md` before this step". Once it no
  longer reads like an agent prompt, give it a plainer file name that says the
  job (for example a brief-writing guide under references/).
- **Orchestrator agent**: delete its spawn/poll/retry text. Keep its gate
  commands, its ordering and its definition of "done". That content usually
  already exists in the worker prompts or SKILL.md; keep one copy.
- **Duplicates**: if an agent prompt repeats SKILL.md (common: the composer
  prompt restates the skill), delete the agent file. One source of truth.

## 3. Replace isolation with a rule

A separate agent could not see the raw input; one Claude can. If the isolation
mattered (for example the composer must follow the brief, not re-read the
paste), say so as a rule with its reason: "After the brief is final, work from
`brief.json` and `lyrics.txt` only; going back to the raw paste reintroduces
choices the brief already made."

## 4. Replace unattended wording

OpenCode runs are often headless. In claude.ai the person is in the chat. Pick
one policy and state it in the "Start" section:

- *Assume and record*: do not stop for details that have a defensible default;
  list the assumptions in the final message. Use when questions would stall a
  long, tool-heavy run.
- *Ask once*: if essential input is missing (for example no lyrics), ask one
  short question before starting, then do not ask again.

## 5. Environment block to add near the top of SKILL.md

Adapt the bracketed parts.

```markdown
## Environment (claude.ai)

- `SKILL` is this skill's folder (the path in `available_skills`, usually
  `/mnt/skills/user/<name>`). It is read-only; never write into it.
- Work in `/home/claude/<work-name>/<slug>/`. Run tools as
  `python3 $SKILL/scripts/<tool>.py ...` [stdlib only / needs X].
- [Bundled binary, if any: `$SKILL/scripts/bin/<tool>`; found automatically.]
- Deliver by copying the result to `/mnt/user-data/outputs/` and calling
  `present_files`. Files left in `/home/claude` are invisible to the person.
- There are no subagents. You do [role A], then [role B], in this order.
```

## 6. Check the result

- No remaining "spawn", "subagent", "Task tool", "@agent" or "unattended".
- Every file under `references/agents/` is named in SKILL.md, or deleted.
- Each phase names its input file, its output file and its gate command.
- SKILL.md is under about 500 lines; long prompts live in `references/`.
- Run the commands from a read-only copy of the skill (SKILL.md step 4 of the
  converter) before you trust it; doc/CLI mismatches and writes into the skill
  folder only show up when you run it.
