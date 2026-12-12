# OpenCode concept -> claude.ai equivalent

The `SKILL.md` format is shared (it follows the Agent Skills layout), so the
skill itself mostly carries over. The problems are everything around it.

| OpenCode piece | On claude.ai | Action |
|---|---|---|
| `.opencode/skills/<name>/SKILL.md` + `scripts/`, `references/`, `assets/` | Same folder shape | Keep. Fix name/folder match, description length, extra frontmatter keys |
| `.opencode/agents/*.md` (frontmatter: `description`, `mode`, `model`, `temperature`, `permission`/`permissions`, `tools`, `steps`) | No subagents | Strip config, keep the prompt text as `references/agents/<name>.md`, fold the role into SKILL.md's workflow |
| An "orchestrator" agent that spawns others (`task`, "run the interpreter, then the composer", poll status, retry) | No spawning | Delete the spawn/poll/retry logic. Keep the commands, gates and delivery contract it enforces |
| `.opencode/command/*.md` (slash commands) | None | Fold the useful prompt into a section of SKILL.md, or a reference file; put the trigger phrasing in the description |
| `opencode.json` (models, permissions, MCP servers) | Not shipped | Drop. If the workflow needs an MCP tool, say so in `compatibility` and degrade gracefully |
| `.opencode/plugin/*.{js,ts}` | None | Port logic to a script under `scripts/` or drop it |
| `AGENTS.md` (project rules, tone) | Not read | Fold anything still relevant into SKILL.md ("Talking to the person", "Ground rules"); drop project housekeeping |
| `skill` tool that loads a skill by name | Automatic via `available_skills` | Remove "load the X skill" instructions |
| Agent permissions (`ask` / `allow` / `deny`) | Not applicable | Drop |
| Paths like `.opencode/skills/<name>/scripts/x.py`, `~/.config/opencode/...` | Skill lives under `/mnt/skills/...` | Use `$SKILL/scripts/x.py` and define `SKILL` in the environment section |
| Unattended or headless runs ("owner is away, never ask") | Interactive chat | Decide: ask at most once up front, or choose-and-record assumptions and report them at the end |
| Session logs, `status.json`, run state files for resumable runs | Single conversation | Keep only if a script needs them; otherwise make them optional |

Frontmatter keys seen in OpenCode agents that the converter drops (and lists in
a comment at the top of each moved prompt): `mode`, `model`, `temperature`,
`permission`, `permissions`, `tools`, `steps`. If an agent used a key that is
not in this list, check whether it changed behavior (for example a tool
allow-list) and say so in the workflow.
