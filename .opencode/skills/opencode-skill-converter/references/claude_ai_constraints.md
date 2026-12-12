# What claude.ai needs from a skill

Know where each fact comes from. Hard rules come from Anthropic's skill docs
or are enforced by the upload; the rest was observed in the claude.ai sandbox.
Re-check anything marked "observed" if behavior looks different.

## Upload rules (docs / enforced)

- A skill is a folder with `SKILL.md` at its top. It is uploaded as a ZIP (or
  `.skill`, which is the same ZIP) whose top-level entry is that folder.
- The top-level folder name must equal the `name` in the frontmatter. A
  `-0.3.2` suffix on the folder breaks this.
- `name`: kebab-case, at most 64 characters.
- `description`: required, **at most 200 characters on claude.ai** (the open
  Agent Skills spec allows 1024, so OpenCode skills often exceed it), no `<`
  or `>`. It is the only thing Claude sees when deciding to load the skill, so
  it must say both what the skill does and when to use it.
- Allowed frontmatter keys: `name`, `description`, `license`, `allowed-tools`,
  `metadata`, `compatibility` (at most 500 chars). Anything else, such as
  `version`, `author` or `tags`, belongs under `metadata:`.
- Skills need a plan with code execution enabled. Scripts in the folder are
  copied into the code-execution sandbox, so bundled Python can run.

## Sandbox behavior (observed)

- The installed skill is **read-only**, mounted under `/mnt/skills/` (user
  skills typically at `/mnt/skills/user/<name>/`). Take the real path from the
  `<location>` entry in `available_skills` rather than hard-coding it.
- Scratch work goes in `/home/claude`. Anything the person should receive must
  be copied to `/mnt/user-data/outputs/` and shown with `present_files`; a file
  left elsewhere is invisible to them.
- Tools are `bash_tool`, `view`, `create_file`, `str_replace`, `present_files`
  (plus search/fetch when enabled). There is no subagent or `Task` tool, no
  slash commands, no MCP servers bundled with a skill.
- The OS is Ubuntu on x86-64 with Python 3 and common libraries. Do not
  assume other binaries exist (`abc2midi`, `ffmpeg`, `jq` ...). Network access
  depends on the person's settings and may be limited to package hosts, so do
  not make a skill's core path depend on `apt` or `pip`.
- Uploads can drop the executable bit. Code that runs a bundled binary should
  copy it to a temp dir and `chmod +x` when `os.access(path, os.X_OK)` fails.

## Practical limits

- Keep `SKILL.md` under about 500 lines; put detail in `references/` and say
  when to read each file. References load only when Claude opens them.
- Smaller is better: every file in a skill is something a person uploads and
  a model may read. Dev folders (`tests/`, `docs/`, `sessions/`, `.git`),
  changelogs and nested archives add size and no capability.
- Binary data files are fine if scripts read them (a few MB is OK); a hard
  upload-size limit was not verified, so keep skills well under 10 MB.
