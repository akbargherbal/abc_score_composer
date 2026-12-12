#!/usr/bin/env python3
"""Audit an OpenCode skill for claude.ai compatibility.

Usage:
    audit_skill.py <path> [--skill NAME] [--json]

<path> may be a .zip/.skill, a skill folder, or a project root that holds
.opencode/skills/<name>/ (and .opencode/agents/). Read-only: nothing is
modified. Exit code 1 when any ERROR is found.

Severity:
    ERROR     claude.ai would reject the upload, or the skill cannot run.
    FIX       mechanical; convert_skill.py handles it.
    JUDGMENT  needs a decision from Claude (see SKILL.md step 3).
    INFO      worth knowing.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True   # never leave __pycache__ inside a skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _fm  # noqa: E402

MAX_DESC = 200          # claude.ai upload limit (Agent Skills spec allows 1024)
JUNK_DIRS = {".git", "__pycache__", "node_modules", "tests", "test", "sessions",
             "docs", ".venv", "venv", ".pytest_cache", ".idea", ".vscode", "evals",
             "dist", "build"}
JUNK_FILES = {".gitignore", ".DS_Store", ".env", "install.sh", "uninstall.sh",
              "Makefile", "package-lock.json", "PROGRESS.md", "CHANGELOG.md",
              "README.md", "AGENTS.md", "VERSION", "opencode.json"}
TEXT_EXT = {".md", ".txt", ".py", ".sh", ".json", ".yaml", ".yml", ".toml", ".js", ".ts", ".mjs", ".html", ".cfg"}

# (regex, label, why it matters on claude.ai)
CONTENT_PATTERNS = [
    (r"\.opencode\b|~/\.config/opencode|\bopencode\b", "opencode path/name",
     "path or product name that does not exist on claude.ai"),
    (r"\bsub-?agents?\b|\bspawn(?:s|ed|ing)?\b.{0,30}\bagent|\bTask\s*\(|\btask tool\b|@[a-z][\w-]*\s+agent",
     "subagent orchestration", "claude.ai skills cannot spawn subagents; fold the roles into one workflow"),
    (r"\bunattended\b|\bowner is away\b|\bnever ask\b|\bheadless\b",
     "unattended-run wording", "chat runs are interactive; reword the stop/ask rules"),
    (r"\bAGENTS\.md\b|\bopencode\.json\b|\bpermission:\s*$", "agent config reference",
     "config file that is not shipped in a skill upload"),
    (r"(?<![\w/.])/(?:home|Users)/[\w.-]+/", "absolute home path",
     "hard-coded user path; use the skill's own location instead"),
    (r"(?<![\w.])~/(?!\.local/bin)", "tilde path", "home directory differs in the claude.ai sandbox"),
    (r"\bapt(?:-get)? install\b|\bbrew install\b|\bnpm (?:i|install) -g\b|\bpip3? install\b|\bcargo install\b",
     "install step", "needs network + package access at run time; bundle or degrade gracefully"),
]
PATH_REWRITE_RE = re.compile(r"(?:\.?/?\.opencode/skills|~/\.config/opencode/skills|\.claude/skills)/([A-Za-z0-9_.-]+)/")

STDLIB = set(getattr(sys, "stdlib_module_names", ())) or {
    "os", "sys", "re", "json", "math", "random", "pathlib", "argparse", "zipfile", "hashlib",
    "itertools", "functools", "collections", "dataclasses", "typing", "subprocess", "shutil",
    "tempfile", "struct", "datetime", "time", "textwrap", "csv", "io", "copy", "statistics",
    "fractions", "heapq", "bisect", "unicodedata", "logging", "glob", "fnmatch", "string", "enum",
    "base64", "gzip", "zlib", "pickle", "contextlib", "traceback", "warnings", "abc", "operator",
    "__future__", "ast", "inspect", "importlib", "platform", "secrets", "uuid", "html", "http", "urllib"}


def locate(path: Path, skill_name: str | None):
    """Return (workdir, skill_dir, agent_files, extra_files)."""
    tmp = None
    if path.is_file() and path.suffix.lower() in (".zip", ".skill"):
        tmp = Path(tempfile.mkdtemp(prefix="oc_audit_"))
        with zipfile.ZipFile(path) as z:
            z.extractall(tmp)
        root = tmp
    elif path.is_dir():
        root = path
    else:
        sys.exit(f"not a directory or zip: {path}")

    cands = [p.parent for p in root.rglob("SKILL.md")
             if not any(part in ("node_modules", ".git") for part in p.parts)]
    if skill_name:
        cands = [c for c in cands if c.name == skill_name or _name_of(c) == skill_name]
    if not cands:
        sys.exit("no SKILL.md found" + (f" for skill {skill_name!r}" if skill_name else ""))
    # prefer the shallowest one; a project root may hold several skills
    cands.sort(key=lambda p: len(p.parts))
    if len(cands) > 1 and not skill_name:
        names = ", ".join(str(c.relative_to(root)) for c in cands)
        print(f"[audit] several skills found ({names}); auditing the first. Use --skill NAME.", file=sys.stderr)
    skill_dir = cands[0]

    agents: list[Path] = []
    for d in (skill_dir / "agents", skill_dir / "agent"):
        if d.is_dir():
            agents += sorted(d.glob("*.md"))
    # agents next to the skills folder: <proj>/.opencode/agents
    for anc in [skill_dir.parent, skill_dir.parent.parent, skill_dir.parent.parent.parent]:
        try:
            anc.relative_to(root)
        except ValueError:
            continue  # never look above the input
        for nm in ("agents", "agent"):
            d = anc / nm
            if d.is_dir() and d != skill_dir / nm:
                agents += sorted(d.glob("*.md"))
    return root, skill_dir, agents, tmp


def _name_of(d: Path):
    fm, _, _ = _fm.read_skill_md(d / "SKILL.md")
    return (fm or {}).get("name")


def is_dev_only(rel: Path) -> bool:
    """Files the converter will drop (or move) anyway; auditing them is noise."""
    if rel.parts[0] in JUNK_DIRS or rel.parts[0] in ("agents", "agent"):
        return True
    return len(rel.parts) == 1 and rel.name in JUNK_FILES


def text_files(skill_dir: Path):
    for p in sorted(skill_dir.rglob("*")):
        if p.is_file() and p.suffix.lower() in TEXT_EXT and "__pycache__" not in p.parts:
            if p.stat().st_size < 2_000_000 and not is_dev_only(p.relative_to(skill_dir)):
                yield p


def audit(skill_dir: Path, agents: list[Path]):
    F: list[dict] = []

    def add(sev, code, msg, where=""):
        F.append({"severity": sev, "code": code, "message": msg, "where": where})

    skill_md = skill_dir / "SKILL.md"
    fm, body, raw = _fm.read_skill_md(skill_md)

    # ---- frontmatter ----------------------------------------------------
    if fm is None:
        add("ERROR", "fm-missing", "SKILL.md has no YAML frontmatter (needs name + description).", "SKILL.md")
        fm = {}
    name = fm.get("name")
    desc = fm.get("description")
    if not name:
        add("ERROR", "name-missing", "frontmatter has no `name`.", "SKILL.md")
    else:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(name)) or len(str(name)) > 64:
            add("ERROR", "name-format", f"name {name!r} must be kebab-case (a-z, 0-9, hyphens), at most 64 chars.", "SKILL.md")
        if skill_dir.name != name:
            add("FIX", "dir-name", f"folder is {skill_dir.name!r} but name is {name!r}; "
                "claude.ai expects the top-level folder to match `name`.", str(skill_dir.name))
    if not desc:
        add("ERROR", "desc-missing", "frontmatter has no `description`.", "SKILL.md")
    else:
        d = str(desc).strip()
        if len(d) > MAX_DESC:
            add("JUDGMENT", "desc-long", f"description is {len(d)} chars; claude.ai allows {MAX_DESC}. "
                "Rewrite it (keep what it does + when to use it).", "SKILL.md")
        if "<" in d or ">" in d:
            add("ERROR", "desc-brackets", "description contains < or >.", "SKILL.md")
        if not re.search(r"\b(use|when|whenever|trigger)", d, re.I):
            add("INFO", "desc-trigger", "description never says when to use the skill; Claude may undertrigger it.", "SKILL.md")
    extra = sorted(set(fm) - set(_fm.ALLOWED_KEYS))
    if extra:
        add("FIX", "fm-keys", f"unsupported frontmatter keys {extra}; move into `metadata:`.", "SKILL.md")
    if isinstance(fm.get("compatibility"), str) and len(fm["compatibility"]) > 500:
        add("ERROR", "compat-long", "`compatibility` is over 500 chars.", "SKILL.md")
    n_lines = raw.count("\n")
    if n_lines > 500:
        add("INFO", "skill-long", f"SKILL.md is {n_lines} lines; keep under ~500 and push detail into references/.", "SKILL.md")

    # ---- junk / layout --------------------------------------------------
    total = 0
    for p in sorted(skill_dir.rglob("*")):
        rel = p.relative_to(skill_dir)
        if p.is_file():
            total += p.stat().st_size
        parts = set(rel.parts[:-1]) if p.is_file() else set()
        if p.is_dir() and p.name in JUNK_DIRS and len(rel.parts) <= 2:
            size = sum(f.stat().st_size for f in p.rglob("*") if f.is_file())
            add("FIX", "junk-dir", f"dev-only folder `{rel}/` ({size/1024:.0f} KB); not needed to run the skill.", str(rel))
        elif p.is_file() and p.name in JUNK_FILES and len(rel.parts) == 1:
            add("FIX", "junk-file", f"dev/project file `{rel}` is not part of a skill.", str(rel))
        elif p.is_file() and p.suffix in (".pyc",):
            pass
        if p.is_file() and p.stat().st_size > 5_000_000:
            add("INFO", "big-file", f"`{rel}` is {p.stat().st_size/1e6:.1f} MB.", str(rel))
        if p.is_file() and re.search(r"(candidate|draft|backup|\.bak$|\.orig$|[-_.]old\b|~$)", p.name, re.I):
            add("JUDGMENT", "stale-file", f"`{rel}` looks like a draft/backup/candidate file; drop it unless the workflow reads it.", str(rel))
        if p.is_file() and p.suffix.lower() == ".zip" and "references" in rel.parts:
            add("FIX", "nested-zip", f"nested archive `{rel}`; unpack what is needed or drop it.", str(rel))
    add("INFO", "size", f"skill folder is {total/1e6:.2f} MB before cleanup.", "")

    # ---- agents ----------------------------------------------------------
    for a in agents:
        afm, abody, _ = _fm.read_skill_md(a)
        keys = sorted((afm or {}).keys())
        add("JUDGMENT", "agent", f"agent `{a.name}` (frontmatter keys: {keys or 'none'}). claude.ai skills have no "
            "subagents: fold this role into SKILL.md's workflow and keep the prompt under references/.", str(a))

    # ---- content scan ----------------------------------------------------
    counts: dict[str, list[str]] = {}
    for p in text_files(skill_dir):
        rel = str(p.relative_to(skill_dir))
        if rel.startswith("assets/"):
            continue
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for ln, line in enumerate(lines, 1):
            for rx, label, _why in CONTENT_PATTERNS:
                if re.search(rx, line, re.I):
                    counts.setdefault(label, []).append(f"{rel}:{ln}")
    for rx, label, why in CONTENT_PATTERNS:
        hits = counts.get(label, [])
        if hits:
            sev = "FIX" if label == "opencode path/name" and all(
                PATH_REWRITE_RE.search(_line_at(skill_dir, h)) for h in hits[:20]) else "JUDGMENT"
            add(sev, "content", f"{label}: {len(hits)} hit(s) - {why}. First: {', '.join(hits[:5])}", hits[0])

    # ---- python scripts: deps, binaries, writes --------------------------
    third_party: dict[str, str] = {}
    binaries: dict[str, str] = {}
    writes_near_file: list[str] = []
    for p in text_files(skill_dir):
        rel = str(p.relative_to(skill_dir))
        if p.suffix == ".py":
            src = p.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"^\s*(?:from|import)\s+([A-Za-z_][\w]*)", src, re.M):
                mod = m.group(1)
                if mod in STDLIB or mod.startswith("_"):
                    continue
                local = (skill_dir / "scripts" / f"{mod}.py").exists() or (p.parent / f"{mod}.py").exists() \
                    or (p.parent / mod).is_dir()
                if not local:
                    third_party.setdefault(mod, rel)
            for m in re.finditer(r"""(?:shutil\.which|which)\(\s*["']([\w.+-]+)["']""", src):
                binaries.setdefault(m.group(1), rel)
            for m in re.finditer(r"""subprocess\.(?:run|Popen|check_output|call)\(\s*\[\s*["']([\w./+-]+)["']""", src):
                b = m.group(1)
                if b not in ("python", "python3", sys.executable):
                    binaries.setdefault(os.path.basename(b), rel)
            if "__file__" in src and re.search(r"open\([^)]*[\"'][wa]b?[\"']|write_text|write_bytes", src):
                writes_near_file.append(rel)
        elif p.suffix == ".sh":
            src = p.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"^\s*(?:sudo\s+)?(?:apt(?:-get)?|brew|npm|pip3?)\s+install\b.*$", src, re.M):
                add("JUDGMENT", "install-step", f"install command in `{rel}`: {m.group(0).strip()[:80]}", rel)
    for mod, where in sorted(third_party.items()):
        add("JUDGMENT", "dependency", f"third-party import `{mod}` (first in {where}). Check it is preinstalled on "
            "claude.ai; if not, vendor it or fall back to the stdlib.", where)
    for b, where in sorted(binaries.items()):
        here = shutil.which(b)
        add("JUDGMENT", "binary", f"external program `{b}` used by {where}; "
            + (f"present in this sandbox at {here}, but claude.ai's may differ." if here else
               "NOT found in this sandbox. Bundle a static/libc-only build under scripts/bin/, or make the script degrade."), where)
    if writes_near_file:
        add("INFO", "writes", "scripts use __file__ and also write files. The installed skill folder is read-only on "
            "claude.ai, so prove it: run the smoke test from a read-only copy (SKILL.md step 4). "
            f"Candidates: {', '.join(sorted(set(writes_near_file))[:6])}", writes_near_file[0])

    # ---- scripts nothing refers to: probably dev-only --------------------
    sdir = skill_dir / "scripts"
    if sdir.is_dir():
        docs = skill_md.read_text(encoding="utf-8", errors="replace")
        if (skill_dir / "references").is_dir():
            for r in (skill_dir / "references").rglob("*.md"):
                docs += r.read_text(encoding="utf-8", errors="replace")
        code = {q: q.read_text(encoding="utf-8", errors="replace") for q in sdir.glob("*.py")}
        for q in sorted(code):
            stem = q.stem
            used_in_docs = stem in docs
            imported = any(re.search(rf"^\s*(?:from|import)\s+{re.escape(stem)}\b", t, re.M)
                           for o, t in code.items() if o != q)
            if not used_in_docs and not imported:
                add("JUDGMENT", "unused-script", f"`scripts/{q.name}` is never mentioned in SKILL.md/references and not "
                    "imported by another script; likely a maintainer tool. Drop it unless the workflow needs it.", str(q.relative_to(skill_dir)))

    # ---- doc links to files that do not exist ----------------------------
    for p in [skill_md] + sorted((skill_dir / "references").glob("*.md")) if (skill_dir / "references").is_dir() else [skill_md]:
        txt = p.read_text(encoding="utf-8", errors="replace")
        for m in set(re.findall(r"`((?:references|scripts|assets)/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+)`", txt)):
            if not (skill_dir / m).exists():
                add("FIX", "broken-ref", f"{p.name} mentions `{m}` which does not exist.", p.name)

    # ---- executables -------------------------------------------------------
    for p in (skill_dir / "scripts").rglob("*") if (skill_dir / "scripts").is_dir() else []:
        if p.is_file() and p.parent.name == "bin" and not os.access(p, os.X_OK):
            add("FIX", "exec-bit", f"`{p.relative_to(skill_dir)}` is not executable; uploads may drop modes, so code must cope.", str(p))
    return F


def _line_at(skill_dir: Path, where: str) -> str:
    try:
        rel, ln = where.rsplit(":", 1)
        return (skill_dir / rel).read_text(encoding="utf-8", errors="replace").splitlines()[int(ln) - 1]
    except Exception:
        return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--skill", help="skill name/folder when the input holds several")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    root, skill_dir, agents, tmp = locate(Path(a.path), a.skill)
    try:
        findings = audit(skill_dir, agents)
    finally:
        pass
    order = {"ERROR": 0, "FIX": 1, "JUDGMENT": 2, "INFO": 3}
    findings.sort(key=lambda f: (order[f["severity"]], f["code"]))
    if a.json:
        print(json.dumps({"skill_dir": str(skill_dir), "agents": [str(x) for x in agents], "findings": findings}, indent=1))
    else:
        print(f"skill: {skill_dir}")
        print(f"agents found: {len(agents)}" + ("".join(f"\n  - {x}" for x in agents)))
        print()
        for sev in ("ERROR", "FIX", "JUDGMENT", "INFO"):
            group = [f for f in findings if f["severity"] == sev]
            if not group:
                continue
            print(f"{sev} ({len(group)})")
            for f in group:
                print(f"  [{f['code']}] {f['message']}")
            print()
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(1 if any(f["severity"] == "ERROR" for f in findings) else 0)


if __name__ == "__main__":
    main()
