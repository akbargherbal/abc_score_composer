"""Read and validate the small YAML subset used by the OpenCode agents.

The project scripts are stdlib-only.  The agent files use only top-level scalar
keys and one list of permission objects, so a tiny parser is enough and avoids a
PyYAML dependency in the extracted release.
"""

from __future__ import annotations

import re

MODES = ("primary", "subagent", "all")
EFFECTS = ("allow", "ask", "deny")


class AgentError(ValueError):
    pass


def _scalar(text: str):
    text = text.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return text[1:-1]
    if text in ("true", "false"):
        return text == "true"
    if text.isdigit():
        return int(text)
    return text


def parse(text: str) -> tuple[dict, str]:
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", text, re.S)
    if not match:
        raise AgentError("missing YAML frontmatter")
    raw, body = match.group(1), match.group(2)
    meta: dict = {"permissions": []}
    current = None
    for line in raw.splitlines():
        if not line.strip():
            continue
        if line.startswith("  - "):
            key, sep, value = line[4:].partition(":")
            if not sep:
                raise AgentError(f"bad permission entry: {line!r}")
            current = {key.strip(): _scalar(value)}
            meta["permissions"].append(current)
        elif line.startswith("    ") and current is not None:
            key, sep, value = line.strip().partition(":")
            if not sep:
                raise AgentError(f"bad permission field: {line!r}")
            current[key.strip()] = _scalar(value)
        elif not line.startswith(" "):
            key, sep, value = line.partition(":")
            if not sep:
                raise AgentError(f"bad frontmatter line: {line!r}")
            key = key.strip()
            value = value.strip()
            if key == "permissions" and not value:
                meta[key] = []
                current = None
            else:
                meta[key] = _scalar(value)
                current = None
        else:
            raise AgentError(f"unexpected indentation: {line!r}")
    return meta, body


def load(path: str) -> tuple[dict, str]:
    with open(path, encoding="utf-8") as f:
        return parse(f.read())


def validate(meta: dict) -> list[str]:
    problems = []
    if not isinstance(meta.get("description"), str) or not meta["description"].strip():
        problems.append("description is required")
    mode = meta.get("mode")
    if mode not in MODES:
        problems.append(f"mode must be one of: {', '.join(MODES)}")
    permissions = meta.get("permissions")
    if not isinstance(permissions, list) or not permissions:
        problems.append("permissions must be a non-empty list")
    else:
        for item in permissions:
            if not isinstance(item, dict):
                problems.append("permission entry must be an object")
                continue
            for key in ("action", "resource", "effect"):
                if not item.get(key):
                    problems.append(f"permission is missing {key}")
            if item.get("effect") not in EFFECTS:
                problems.append(
                    f"permission effect must be one of: {', '.join(EFFECTS)}")
    if "steps" in meta and (not isinstance(meta["steps"], int)
                            or meta["steps"] <= 0):
        problems.append("steps must be a positive integer")
    return problems


def rules(meta: dict) -> set[tuple[str, str, str]]:
    return {(item.get("action"), item.get("resource"), item.get("effect"))
            for item in meta.get("permissions") or []
            if isinstance(item, dict)}
