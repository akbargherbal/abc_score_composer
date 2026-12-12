---
name: opencode-skill-converter
description: Convert an OpenCode skill (.opencode/skills, agents/, zip) into a claude.ai-uploadable .skill file. Use whenever the user mentions OpenCode skills or subagents, or wants a skill on claude.ai.
---

# OpenCode skill to claude.ai skill

OpenCode and claude.ai share the `SKILL.md` format, so the skill's content
mostly carries over. What breaks is the packaging (folder name, description
length, frontmatter keys), the OpenCode-only machinery around it (agents,
commands, config, paths), and the assumptions about the environment (writable
skill folder, installed binaries, unattended runs). Scripts handle the first
group; you handle the second and third, because they need judgment.

A `.skill` file is a ZIP with the skill folder at its top level. That is what
claude.ai's Customize > Skills upload takes. (It is a skill, not a marketplace
plugin; claude.ai has no plugin bundle for this.)

## Setup

```bash
CONV=/mnt/skills/user/opencode-skill-converter   # use the path in available_skills
mkdir -p /home/claude/convert
```

Scripts are stdlib-only. Never write into `$CONV`; it is read-only.

## 1. Get the input

Accept any of: an uploaded `.zip`/`.skill`, an uploaded folder, or a project
root that contains `.opencode/skills/<name>/` and `.opencode/agents/`. If the
person only pasted a `tree` listing or file contents, ask for the zip: agents
may live outside the skill folder and cannot be converted from a listing.
Uploads are under `/mnt/user-data/uploads/`.

## 2. Audit

```bash
python3 $CONV/scripts/audit_skill.py <input> [--skill NAME]
```

Findings come in four kinds. ERROR blocks upload or running. FIX is handled by
the converter. JUDGMENT is yours (step 4). INFO is context. Read the whole
report before converting; it tells you whether this is a ten-minute job or
involves binaries, dependencies and orchestration agents.

## 3. Convert mechanically

```bash
python3 $CONV/scripts/convert_skill.py <input> -o /home/claude/convert [--skill NAME]
```

This builds `/home/claude/convert/<name>/` and a
`<name>.conversion-report.md` beside it. It renames the folder to the
frontmatter `name`, moves unsupported frontmatter keys into `metadata:`,
trims an over-long description, drops dev-only files (tests, docs, sessions,
README, CHANGELOG, nested archives, pyc), moves agent prompts to
`references/agents/`, rewrites `.opencode/skills/<name>/` paths to `$SKILL/`
and restores executable bits. Use `--dry-run` first on a large skill. If it
dropped something SKILL.md or a script actually needs, rerun with
`--keep <path>`; to drop maintainer-only scripts the audit flagged as
`unused-script`, use `--drop-script file.py`.

Open the conversion report. Its "Still to do" list is your work order.

## 4. Judgment pass

Work in `/home/claude/convert/<name>/`, editing SKILL.md and references.

1. **Description.** Rewrite to at most 200 characters: what it does, then
   "Use when ..." with the phrases a person would actually type (file types,
   verbs, the domain word). Claude undertriggers skills, so be a little
   pushy; add a "Not for ..." clause only if a near-miss is likely.
   Do not use `<` or `>`.
2. **Agents.** Read `references/folding_agents.md`, then fold each agent into
   one workflow with phases, no spawning. Delete duplicates, keep one source
   of truth, make every file left in `references/agents/` reachable from
   SKILL.md or remove it.
3. **Environment section.** Add the block from `folding_agents.md` section 5:
   `SKILL` path, work dir, delivery to `/mnt/user-data/outputs/` with
   `present_files`, "no subagents".
4. **Unattended wording.** Replace "owner is away / never ask / headless"
   with an explicit assume-and-record or ask-once policy.
5. **Binaries and dependencies.** For each `binary` finding: if it is a small
   libc-only program, bundle it under `scripts/bin/` (for Ubuntu x86-64:
   `apt-get download <pkg>`, `dpkg-deb -x`, check with `ldd`; keep its
   license file and note it in the skill's provenance) and make the script look
   there last, copying to a temp dir and `chmod +x` if the exec bit is
   missing. Otherwise make the script degrade with a clear message. For
   third-party Python imports, check they import in this sandbox; if not,
   vendor or replace.
6. **Writes into the skill folder.** Scripts must write to a work dir passed
   on the command line, never next to `__file__`.
7. **Leftovers.** Remove references to `opencode`, `AGENTS.md`, `opencode.json`,
   installers and release scripts. Keep project rules that still matter by
   folding them into a "Ground rules" section. See
   `references/opencode_mapping.md` for what each OpenCode piece becomes.

If a decision depends on the person's intent (drop this maintainer script?
keep the unattended mode?), choose the conservative default, apply it, and list
it in the final message instead of stopping.

## 5. Smoke test from a read-only copy

A skill that works in the author's repo can fail where it is installed:
read-only folder, no exec bit, no network, different cwd. Reproduce that.

```bash
rm -rf /tmp/skilltest && mkdir /tmp/skilltest
cp -r /home/claude/convert/<name> /tmp/skilltest/
find /tmp/skilltest/<name>/scripts/bin -type f ! -name '*.*' -exec chmod -x {} + 2>/dev/null
chmod -R a-w /tmp/skilltest/<name>
export SKILL=/tmp/skilltest/<name>
mkdir -p /tmp/songtest && cd /tmp/songtest      # a scratch work dir, not the skill
```

Then run the skill's own workflow from SKILL.md using its bundled examples
(`assets/example_*`): at least one script from each phase, plus the final
packaging or validation step. You are testing three things: scripts run with
the skill folder read-only, every command in SKILL.md and references matches
the real CLI (flags, subcommands, file names), and optional state files do not
block the end of the run. Fix what breaks in `/home/claude/convert/<name>/`
and rerun. Run `chmod -R u+w /tmp/skilltest` before deleting it.

Be honest about coverage: say which phases you ran and which you could not.

## 6. Validate, package, deliver

```bash
find /home/claude/convert/<name> -name __pycache__ -prune -exec rm -rf {} +
python3 $CONV/scripts/validate_and_package.py /home/claude/convert/<name> -o /mnt/user-data/outputs
```

The validator enforces the upload rules (name equals folder, description at
most 200 characters, allowed keys, no broken file references, no leftover
artifacts) and writes `<name>.skill`. Add `--also-zip` if the person might
need a `.zip`. Fix every ERROR; read every WARN. Then call `present_files` with
the `.skill` path.

## 7. Report

Reply briefly, in plain language, with three parts: what changed (folder,
description, agents folded, files dropped, size before/after), what was tested
and what was not, and decisions you made on their behalf that they may want to
reverse. Mention that behaviors that depended on real subagents (isolated
context, parallel work) are now ordinary steps in one conversation. If the
original is staying in OpenCode, say the converted copy is separate; do not
overwrite their source.

## References

- `references/claude_ai_constraints.md` - upload rules and sandbox facts, with
  which are documented and which were observed.
- `references/opencode_mapping.md` - what each OpenCode piece becomes.
- `references/folding_agents.md` - the agent-to-workflow pattern, the
  environment block and the final checklist.
