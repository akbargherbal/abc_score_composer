#!/usr/bin/env python3
"""Validate the four installed OpenCode agent files.

Usage:
    python3 tests/check_agents.py /path/to/.opencode/agents

Checks the YAML frontmatter, the required descriptions, and the mode of each
agent.  Exit status is non-zero on the first bad file.
"""

from __future__ import annotations

import os
import sys

from support.agent_meta import AgentError, load, validate

EXPECTED = {
    "song.md": "primary",
    "interpreter.md": "subagent",
    "composer.md": "subagent",
    "judge.md": "subagent",
}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    agents_dir = os.path.abspath(argv[1])
    if not os.path.isdir(agents_dir):
        print(f"[agents] not a directory: {agents_dir}", file=sys.stderr)
        return 1
    for name, mode in EXPECTED.items():
        path = os.path.join(agents_dir, name)
        if not os.path.isfile(path):
            print(f"[agents] missing {path}", file=sys.stderr)
            return 1
        try:
            meta, _body = load(path)
        except (AgentError, OSError) as exc:
            print(f"[agents] {path}: {exc}", file=sys.stderr)
            return 1
        problems = validate(meta)
        if meta.get("mode") != mode:
            problems.append(f"mode must be {mode}, got {meta.get('mode')!r}")
        if problems:
            print(f"[agents] {path}: " + "; ".join(problems), file=sys.stderr)
            return 1
    print("AGENTS OK  " + agents_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
