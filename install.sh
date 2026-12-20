#!/usr/bin/env bash
# Install the abc-score-writer skill and its OpenCode agents from this checkout.
#
# The repository root is the skill folder.  Only an explicit allowlist of
# runtime files is copied: tests, docs, release notes and development scripts
# never reach a user's project.  The destination directory name is the skill
# ID, so it is always "abc-score-writer".
#
# The four agents live beside the skill:
#   .opencode/agents/{song,interpreter,composer,judge}.md
# They are copied one file at a time.  The installer never removes the agents
# folder; other agents may live there.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ID="abc-score-writer"

# Runtime files only.  Keep this list in sync with tests/test_install.py;
# `--list` is the single source the test reads.
ALLOWLIST=(
  SKILL.md
  references/blueprint_schema.md
  references/inputs.md
  references/metrics.md
  references/vocal_craft.md
  references/maqam.md
  references/corpus.md
  references/package.md
  references/paper.md
  references/gates.md
  references/judge.md
  references/style_targets.md
  references/arrangement.md
  assets/benchmark_profile.json
  assets/craft_cards.json
  assets/craft_thresholds.json
  assets/target_profile.json
  assets/line_plan_profile.json
  assets/corpus_profile.json
  assets/corpus_fingerprints.bin
  assets/phrase_bank.json
  assets/rhythm_vocab.json
  assets/prosody_meters.json
  assets/example_prompt.txt
  assets/example_intake.json
  assets/example_blueprint_skeleton.json
  assets/example_fill.json
  assets/example_blueprint.json
  assets/example_song.abc
  assets/example_craft_blueprint_skeleton.json
  assets/example_craft_fill.json
  assets/example_craft_intake.json
  scripts/abc_common.py
  scripts/arrange.py
  scripts/audit_score.py
  scripts/check_lyrics.py
  scripts/save_lyrics.py
  scripts/sketch_melody.py
  scripts/write_ins.py
  scripts/author_fill.py
  scripts/build_rhythm_vocab.py
  scripts/compile_abc.py
  scripts/corpus_use.py
  scripts/craft_cards.py
  scripts/craft_checks.py
  scripts/intake_lyrics.py
  scripts/line_plan.py
  scripts/lyric_duration.py
  scripts/mirror.py
  scripts/novelty_check.py
  scripts/paper.py
  scripts/package_out.py
  scripts/prosody.py
  scripts/prosody_weight.py
  scripts/rhythm_menu.py
  scripts/scaffold_fill.py
  scripts/score_metrics.py
  scripts/song_budget.py
  scripts/song_state.py
  scripts/style_targets.py
  scripts/validate_and_inspect.py
)

AGENT_FILES=(
  song.md
  interpreter.md
  composer.md
  judge.md
)

AGENTS_BEGIN='<!-- abc-score-writer:begin (managed by install.sh; edits inside are replaced) -->'
AGENTS_END='<!-- abc-score-writer:end -->'

sed_replacement() {
  printf '%s' "$1" | sed -e 's/[\\&|]/\\&/g'
}

render_scaffold() {
  # $1 template, $2 skill path relative to the project, $3 source checkout
  sed -e "s|@SKILL_DIR@|$(sed_replacement "$2")|g" \
      -e "s|@SOURCE@|$(sed_replacement "$3")|g" "$1"
}

write_agents_block() {
  # $1 target AGENTS.md, $2 rendered block file
  local target="$1" block="$2" tmp
  tmp="$(mktemp "${TMPDIR:-/tmp}/abc-agents.XXXXXX")"
  if [ ! -e "$target" ]; then
    cp "$block" "$target"
  elif [ "$(grep -cF "$AGENTS_BEGIN" "$target" || true)" -eq 1 ] && \
       [ "$(grep -cF "$AGENTS_END" "$target" || true)" -eq 1 ]; then
    awk -v begin="$AGENTS_BEGIN" -v end="$AGENTS_END" -v blockfile="$block" '
      $0 == begin {
        while ((getline line < blockfile) > 0) print line
        close(blockfile)
        inside = 1
        next
      }
      inside && $0 == end { inside = 0; next }
      !inside { print }
    ' "$target" > "$tmp"
    mv "$tmp" "$target"
  else
    if [ -s "$target" ]; then
      printf '\n' >> "$target"
    fi
    cat "$block" >> "$target"
  fi
  rm -f "$tmp"
}

usage() {
  cat <<'EOF'
Usage:
  ./install.sh --project DIR [--scaffold usage|dev|none] [--command]
               [--claude] [--force] [--smoke]
  ./install.sh --global  [--claude] [--force] [--smoke]
  ./install.sh --list

  --project DIR   Create DIR when it is missing, then install
                  DIR/.opencode/skills/abc-score-writer and DIR/.opencode/agents
                  (or DIR/.claude/skills/abc-score-writer with --claude).
  --global        Install into ~/.config/opencode/skills/abc-score-writer and
                  ~/.config/opencode/agents (or ~/.claude/skills/abc-score-writer
                  with --claude).  No project instructions are written.
  --scaffold MODE Write a managed AGENTS.md in the project: usage (default),
                  dev (a skill-debug workspace), or none.  Project mode only.
  --command       Add .opencode/commands/song.md, so /song selects the song
                  agent.  OpenCode project installs only; off by default.
  --claude        Use the Claude Code skills folder instead of OpenCode's.
                  Agent files are OpenCode-only; this prints a warning.  The
                  claude.ai website uses the -claude.skill upload, not this.
  --force         Replace a non-empty skill destination and overwrite the four
                  named agent files.  Other agents are never removed.
  --smoke         Run the deployed-folder smoke check after copying, then
                  validate the four agent files.
  --list          Print the skill files and the agent files, and copy nothing.
EOF
}

list_only=0
project=""
global_mode=0
claude=0
force=0
smoke=0
scaffold="usage"
scaffold_set=0
command_mode=0

while [ "$#" -gt 0 ]; do
  case "$1" in
    --project)
      [ "$#" -ge 2 ] || { echo "install.sh: --project needs a directory" >&2; exit 2; }
      project="$2"
      shift 2
      ;;
    --scaffold)
      [ "$#" -ge 2 ] || { echo "install.sh: --scaffold needs a mode" >&2; exit 2; }
      scaffold="$2"
      scaffold_set=1
      shift 2
      ;;
    --command)
      command_mode=1
      shift
      ;;
    --global)
      global_mode=1
      shift
      ;;
    --claude)
      claude=1
      shift
      ;;
    --force)
      force=1
      shift
      ;;
    --smoke)
      smoke=1
      shift
      ;;
    --list)
      list_only=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "install.sh: unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [ "$list_only" -eq 1 ]; then
  echo "[skill]"
  printf '%s\n' "${ALLOWLIST[@]}"
  echo "[agents]"
  printf '%s\n' "${AGENT_FILES[@]}"
  exit 0
fi

case "$scaffold" in
  usage|dev|none) ;;
  *)
    echo "install.sh: --scaffold must be usage, dev or none" >&2
    exit 2
    ;;
esac

if [ "$command_mode" -eq 1 ] && [ -z "$project" ]; then
  echo "install.sh: --command needs --project (an OpenCode project install)" >&2
  exit 2
fi

if [ "$command_mode" -eq 1 ] && [ "$claude" -eq 1 ]; then
  echo "install.sh: --command is OpenCode-only; Claude Code already has /abc-score-writer" >&2
  exit 2
fi

if [ -n "$project" ] && [ "$global_mode" -eq 1 ]; then
  echo "install.sh: choose --project or --global, not both" >&2
  exit 2
fi

if [ -n "$project" ]; then
  if [ -e "$project" ] && [ ! -d "$project" ]; then
    echo "install.sh: [project] not a directory: $project" >&2
    exit 2
  fi
  if [ ! -d "$project" ]; then
    mkdir -p "$project"
    echo "Created $(cd "$project" && pwd)"
  fi
  project="$(cd "$project" && pwd)"
  if [ "$claude" -eq 1 ]; then
    dest="$project/.claude/skills/$SKILL_ID"
    agents_dest=""
  else
    dest="$project/.opencode/skills/$SKILL_ID"
    agents_dest="$project/.opencode/agents"
  fi
elif [ "$global_mode" -eq 1 ]; then
  if [ "$claude" -eq 1 ]; then
    dest="$HOME/.claude/skills/$SKILL_ID"
    agents_dest=""
  else
    dest="$HOME/.config/opencode/skills/$SKILL_ID"
    agents_dest="$HOME/.config/opencode/agents"
  fi
else
  echo "install.sh: pass --project DIR or --global" >&2
  usage >&2
  exit 2
fi

scaffold_skip=""
if [ -z "$project" ]; then
  if [ "$scaffold_set" -eq 1 ] && [ "$scaffold" != "none" ]; then
    echo "install.sh: --scaffold needs --project; a global AGENTS.md would apply to every project" >&2
    exit 2
  fi
  scaffold_skip="global install"
elif [ "$project" = "$SCRIPT_DIR" ]; then
  echo "install.sh: refusing to install into the source checkout: $project" >&2
  echo "install.sh: pass a separate project folder" >&2
  exit 2
fi

if [ -d "$dest" ] && [ -n "$(ls -A "$dest" 2>/dev/null || true)" ]; then
  if [ "$force" -ne 1 ]; then
    echo "install.sh: destination is not empty: $dest" >&2
    echo "install.sh: pass --force to replace it" >&2
    exit 1
  fi
  rm -rf "$dest"
fi

mkdir -p "$dest"

for rel in "${ALLOWLIST[@]}"; do
  src="$SCRIPT_DIR/$rel"
  if [ ! -f "$src" ]; then
    echo "install.sh: missing source file: $rel" >&2
    exit 1
  fi
  mkdir -p "$dest/$(dirname "$rel")"
  cp -p "$src" "$dest/$rel"
done

agent_count=0
if [ "$claude" -eq 1 ]; then
  echo "[claude] agent files are OpenCode-only"
else
  mkdir -p "$agents_dest"
  for name in "${AGENT_FILES[@]}"; do
    src="$SCRIPT_DIR/agents/$name"
    if [ ! -f "$src" ]; then
      echo "install.sh: missing source file: agents/$name" >&2
      exit 1
    fi
    if [ -e "$agents_dest/$name" ] && [ "$force" -ne 1 ]; then
      echo "  kept: $agents_dest/$name (pass --force to overwrite)"
      continue
    fi
    cp -p "$src" "$agents_dest/$name"
    agent_count=$((agent_count + 1))
  done
fi

dest="$(cd "$dest" && pwd)"
count="$(find "$dest" -type f | wc -l | tr -d ' ')"

scaffold_note="none"
if [ -n "$project" ] && [ "$scaffold" != "none" ] && [ -z "$scaffold_skip" ]; then
  template="$SCRIPT_DIR/scaffolding/agents_$scaffold.md"
  if [ ! -f "$template" ]; then
    echo "install.sh: missing scaffold template: $template" >&2
    exit 1
  fi
  block="$(mktemp "${TMPDIR:-/tmp}/abc-block.XXXXXX")"
  render_scaffold "$template" "${dest#"$project"/}" "$SCRIPT_DIR" > "$block"
  write_agents_block "$project/AGENTS.md" "$block"
  rm -f "$block"
  scaffold_note="$project/AGENTS.md ($scaffold)"
elif [ -n "$scaffold_skip" ]; then
  scaffold_note="skipped ($scaffold_skip)"
fi

command_note="none"
if [ "$command_mode" -eq 1 ]; then
  command_dest="$project/.opencode/commands/song.md"
  mkdir -p "$(dirname "$command_dest")"
  if [ -e "$command_dest" ] && [ "$force" -ne 1 ]; then
    echo "  kept: $command_dest (pass --force to overwrite)"
    command_note="$command_dest (kept)"
  else
    cp -p "$SCRIPT_DIR/scaffolding/command_song.md" "$command_dest"
    command_note="$command_dest"
  fi
fi

echo "Installed $SKILL_ID"
echo "  destination: $dest"
echo "  skill ID: $SKILL_ID"
echo "  files: $count"
if [ "$claude" -eq 1 ]; then
  echo "  agents: skipped (OpenCode-only)"
else
  echo "  agents: $agents_dest ($agent_count copied)"
fi
echo "  scaffold: $scaffold_note"
echo "  command: $command_note"

if [ "$smoke" -eq 1 ]; then
  helper="$SCRIPT_DIR/tests/smoke_deployed.py"
  if [ ! -f "$helper" ]; then
    echo "install.sh: --smoke needs tests/smoke_deployed.py in this checkout" >&2
    exit 1
  fi
  python3 "$helper" "$dest"
  if [ "$claude" -eq 0 ]; then
    checker="$SCRIPT_DIR/tests/check_agents.py"
    if [ ! -f "$checker" ]; then
      echo "install.sh: --smoke needs tests/check_agents.py in this checkout" >&2
      exit 1
    fi
    python3 "$checker" "$agents_dest"
  fi
fi
