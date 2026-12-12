"""Tiny stdlib-only frontmatter reader/writer for SKILL.md files.

Handles what real skills use: plain/quoted scalars, `>`/`|` block scalars,
one level of nested mapping (metadata:), and simple lists. It is not a full
YAML parser; anything stranger is returned as a raw string.
"""
from __future__ import annotations
import re

ALLOWED_KEYS = ("name", "description", "license", "allowed-tools", "metadata", "compatibility")


def split_frontmatter(text: str):
    """Return (fm_text, body) or (None, text) when there is no frontmatter."""
    text = text.lstrip("\ufeff")
    m = re.match(r"^---\r?\n(.*?)\r?\n---[ \t]*\r?\n?(.*)\Z", text, re.S)
    if not m:
        return None, text
    return m.group(1), m.group(2)


def _unquote(v: str):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        inner = v[1:-1]
        if v[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        else:
            inner = inner.replace("''", "'")
        return inner
    if v.startswith("[") and v.endswith("]"):
        items = [x.strip() for x in v[1:-1].split(",") if x.strip()]
        return [_unquote(x) for x in items]
    low = v.lower()
    if low in ("true", "false"):
        return low == "true"
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def parse(fm_text: str) -> dict:
    lines = fm_text.splitlines()
    out: dict = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([A-Za-z0-9_.\-]+)\s*:\s*(.*)$", line)
        if not m or line[0] in " \t":
            i += 1
            continue
        key, rest = m.group(1), m.group(2).rstrip()
        block: list[str] = []
        j = i + 1
        while j < len(lines) and (not lines[j].strip() or lines[j][0] in " \t"):
            block.append(lines[j])
            j += 1
        if rest in (">", ">-", ">+", "|", "|-", "|+"):
            body = [b.strip() for b in block]
            if rest.startswith(">"):
                val = " ".join(x for x in body if x)
            else:
                val = "\n".join(body).strip("\n")
            out[key] = val.strip()
        elif rest == "" and block:
            nonblank = [b for b in block if b.strip()]
            if nonblank and nonblank[0].lstrip().startswith("- "):
                out[key] = [_unquote(b.lstrip()[2:]) for b in nonblank if b.lstrip().startswith("- ")]
            else:
                sub: dict = {}
                for b in nonblank:
                    mm = re.match(r"^\s+([A-Za-z0-9_.\-]+)\s*:\s*(.*)$", b)
                    if mm:
                        sub[mm.group(1)] = _unquote(mm.group(2))
                out[key] = sub
        else:
            out[key] = _unquote(rest)
        i = j
    return out


def _q(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def dump(fm: dict) -> str:
    """Write frontmatter in a conservative, always-valid shape."""
    order = [k for k in ALLOWED_KEYS if k in fm]
    lines = ["---"]
    for k in order:
        v = fm[k]
        if k == "metadata" and isinstance(v, dict):
            lines.append("metadata:")
            for mk, mv in v.items():
                lines.append(f"  {mk}: {_q(str(mv))}")
        elif isinstance(v, list):
            lines.append(f"{k}:")
            lines.extend(f"  - {x}" for x in v)
        elif k in ("name", "license"):
            lines.append(f"{k}: {v}")
        else:
            s = str(v)
            plain = re.fullmatch(r"[A-Za-z0-9 ,.;()/'\-+_&%]+", s) and not s.startswith(("-", "'")) and ": " not in s and " #" not in s
            lines.append(f"{k}: {s if plain else _q(s)}")
    lines.append("---")
    return "\n".join(lines) + "\n"


def read_skill_md(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    fm_text, body = split_frontmatter(text)
    return (parse(fm_text) if fm_text is not None else None), body, text
