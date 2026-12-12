#!/usr/bin/env python3
"""Mechanical first pass: OpenCode skill -> claude.ai-shaped skill folder.

Usage:
    convert_skill.py <src> [-o OUTDIR] [--skill NAME] [--name NEW_NAME]
                     [--description TEXT] [--keep PATH ...] [--drop-script FILE ...]
                     [--dry-run]

<src> is a .zip/.skill, a skill folder, or a project root with
.opencode/skills/<name>/ and .opencode/agents/.

What it does (everything a script can decide safely):
  * names the output folder after the frontmatter `name` (version suffixes go)
  * moves unsupported frontmatter keys into `metadata:`
  * trims an over-long description to 200 chars (flagged for rewriting)
  * drops dev-only files/folders (tests, docs, sessions, README, CHANGELOG, ...)
    unless SKILL.md mentions them
  * moves agent prompts to references/agents/<name>.md, frontmatter stripped
  * rewrites `.opencode/skills/<name>/` paths in markdown to `$SKILL/`
  * restores executable bits on scripts/bin/* and shebang scripts

What it does NOT do (Claude's job, see SKILL.md step 3): rewrite the
description well, fold agent roles into the workflow, add the claude.ai
environment section, bundle binaries, fix doc/CLI mismatches.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # never leave __pycache__ inside a skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _fm  # noqa: E402
import audit_skill as A  # noqa: E402

MAX_DESC = A.MAX_DESC


def kebab(s: str) -> str:
    s = re.sub(r"[-_ ]v?\d+(?:\.\d+)*$", "", s.strip())     # drop -0.3.2 / _v2
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s[:64].strip("-") or "converted-skill"


def trim_description(d: str, limit: int = MAX_DESC) -> str:
    d = " ".join(d.split())
    if len(d) <= limit:
        return d
    sentences = re.split(r"(?<=[.!?])\s+", d)
    out = ""
    for i, s in enumerate(sentences):
        cand = (out + " " + s).strip()
        # keep the first sentence, then only sentences that say when to use / not use it
        if len(cand) <= limit and (i == 0 or re.match(r"(?:Use|Do not|Don't|Not for|Trigger)", s, re.I)):
            out = cand
    if not out:
        out = d[:limit].rsplit(" ", 1)[0].rstrip(",;:- ")
        if not out.endswith("."):
            out = out[: limit - 1].rstrip() + "."
    return out


def referenced(text: str, rel: str) -> bool:
    return rel in text or rel.rstrip("/") + "/" in text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("-o", "--outdir", default="/home/claude/converted")
    ap.add_argument("--skill")
    ap.add_argument("--name", help="override the output skill name/folder")
    ap.add_argument("--description", help="use this description instead of the original (must be <=200 chars)")
    ap.add_argument("--keep", nargs="*", default=[], help="paths (relative to the skill) to keep even if they look dev-only")
    ap.add_argument("--drop-script", nargs="*", default=[], help="script files under scripts/ to drop")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    root, skill_dir, agents, tmp = A.locate(Path(a.src), a.skill)
    fm, body, raw = _fm.read_skill_md(skill_dir / "SKILL.md")
    fm = fm or {}
    notes: list[str] = []
    todo: list[str] = []

    # ---- name / folder ----------------------------------------------------
    name = a.name or fm.get("name") or kebab(skill_dir.name)
    name = kebab(name) if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) else name
    if name != skill_dir.name:
        notes.append(f"folder `{skill_dir.name}` -> `{name}`")
    out_root = Path(a.outdir)
    dest = out_root / name

    # ---- frontmatter ------------------------------------------------------
    new_fm: dict = {"name": name}
    desc = a.description or str(fm.get("description", "")).strip()
    if not desc:
        todo.append("description is missing: write one (what it does + when to use it, <=200 chars).")
        desc = f"TODO: describe {name}."
    if len(desc) > MAX_DESC:
        trimmed = trim_description(desc)
        notes.append(f"description {len(desc)} -> {len(trimmed)} chars (mechanical trim)")
        todo.append(f"REWRITE the description (it was auto-trimmed). Original: {desc!r}")
        desc = trimmed
    new_fm["description"] = desc
    for k in ("license", "allowed-tools", "compatibility"):
        if k in fm:
            new_fm[k] = fm[k]
    meta = dict(fm.get("metadata") or {}) if isinstance(fm.get("metadata"), dict) else {}
    moved = []
    for k, v in fm.items():
        if k in _fm.ALLOWED_KEYS or k == "metadata":
            continue
        meta[k] = ", ".join(map(str, v)) if isinstance(v, list) else str(v)
        moved.append(k)
    if moved:
        notes.append(f"frontmatter keys moved to metadata: {', '.join(moved)}")
    if meta:
        new_fm["metadata"] = meta

    # ---- what to copy ------------------------------------------------------
    keep = set(a.keep)
    skill_text = body
    plan_drop: list[str] = []

    def should_drop(rel: Path) -> bool:
        s = str(rel)
        if s in keep or any(s.startswith(k.rstrip("/") + "/") for k in keep):
            return False
        if "__pycache__" in rel.parts or rel.suffix == ".pyc" or rel.name == ".DS_Store":
            return True
        top = rel.parts[0]
        if top in A.JUNK_DIRS and top not in ("agents", "agent"):
            return not referenced(skill_text, top + "/")
        if len(rel.parts) == 1 and rel.name in A.JUNK_FILES and rel.name != "SKILL.md":
            return not referenced(skill_text, rel.name)
        if rel.parts[0] == "references" and rel.suffix.lower() == ".zip":
            return True
        if rel.parts[0] == "scripts" and len(rel.parts) == 2 and rel.name in set(a.drop_script):
            return True
        if rel.parts[0] in ("agents", "agent"):
            return True            # moved separately
        return False

    files = [p for p in sorted(skill_dir.rglob("*")) if p.is_file()]
    kept: list[Path] = []
    dropped_dirs: dict[str, int] = {}
    for p in files:
        rel = p.relative_to(skill_dir)
        if should_drop(rel):
            key = rel.parts[0] if (len(rel.parts) > 1 and (rel.parts[0] in A.JUNK_DIRS or rel.parts[0] in ("agents", "agent"))) else str(rel)
            dropped_dirs[key] = dropped_dirs.get(key, 0) + p.stat().st_size
        else:
            kept.append(p)
    for k, size in sorted(dropped_dirs.items()):
        notes.append(f"dropped `{k}` ({size/1024:.0f} KB)")

    before = sum(p.stat().st_size for p in files)
    after = sum(p.stat().st_size for p in kept)

    if a.dry_run:
        print("DRY RUN - nothing written")
        print(f"would create: {dest}")
        for n in notes:
            print(" -", n)
        print(f" - agents to fold: {[x.name for x in agents]}")
        print(f" - size {before/1e6:.2f} MB -> {after/1e6:.2f} MB")
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
        return

    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)

    rewrites = 0
    for p in kept:
        rel = p.relative_to(skill_dir)
        tgt = dest / rel
        tgt.parent.mkdir(parents=True, exist_ok=True)
        if rel == Path("SKILL.md"):
            continue
        if p.suffix.lower() == ".md":
            t = p.read_text(encoding="utf-8", errors="replace")
            t2, n = A.PATH_REWRITE_RE.subn("$SKILL/", t)
            rewrites += n
            tgt.write_text(t2, encoding="utf-8")
            shutil.copymode(p, tgt)
        else:
            shutil.copy2(p, tgt)

    # SKILL.md = new frontmatter + original body (paths rewritten)
    new_body, n = A.PATH_REWRITE_RE.subn("$SKILL/", body)
    rewrites += n
    (dest / "SKILL.md").write_text(_fm.dump(new_fm) + "\n" + new_body.lstrip("\n"), encoding="utf-8")
    if rewrites:
        notes.append(f"{rewrites} `.opencode/skills/<name>/` path(s) rewritten to `$SKILL/` in markdown "
                     "(SKILL.md must define SKILL in its environment section)")

    # ---- agents -> references/agents ----------------------------------------
    if agents:
        adir = dest / "references" / "agents"
        adir.mkdir(parents=True, exist_ok=True)
        index = ["# Role prompts from the original agents", "",
                 "claude.ai skills have no subagents. These prompts are kept as role notes: SKILL.md says "
                 "when to read each one and how its job is done by Claude itself, in order.", ""]
        seen = set()
        for ag in agents:
            if ag.name in seen:
                continue
            seen.add(ag.name)
            afm, abody, _ = _fm.read_skill_md(ag)
            afm = afm or {}
            text = A.PATH_REWRITE_RE.sub("$SKILL/", abody.lstrip("\n"))
            adesc = str(afm.get("description", "")).strip()
            head = f"<!-- converted from agent `{ag.stem}`"
            dropped_keys = sorted(k for k in afm if k != "description")
            if dropped_keys:
                head += f"; dropped config keys: {', '.join(dropped_keys)}"
            head += " -->\n"
            if adesc:
                head += f"> Role: {adesc}\n\n"
            (adir / ag.name).write_text(head + text, encoding="utf-8")
            index.append(f"- `{ag.name}`: {adesc or '(no description)'}")
        (adir / "INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8")
        notes.append(f"{len(seen)} agent prompt(s) moved to references/agents/ (frontmatter stripped)")
        todo.append("FOLD the agents into SKILL.md: one workflow, roles in order, no spawning "
                    "(see references/folding_agents.md). Then decide which agent files to keep, merge or delete.")

    # ---- permissions --------------------------------------------------------
    for p in (dest / "scripts").rglob("*") if (dest / "scripts").is_dir() else []:
        if not p.is_file():
            continue
        head = p.read_bytes()[:2]
        if p.parent.name == "bin" or head == b"#!":
            p.chmod(p.stat().st_mode | 0o111)

    # ---- re-audit the output --------------------------------------------------
    A_findings = A.audit(dest, [])
    rest = [f for f in A_findings if f["severity"] in ("ERROR", "JUDGMENT")]
    for f in rest:
        if f["code"] in ("desc-long",):
            continue
        todo.append(f"[{f['code']}] {f['message']}")
    todo.append("ADD the claude.ai environment section to SKILL.md (work dir, $SKILL, delivery to "
                "/mnt/user-data/outputs + present_files, no subagents).")
    todo.append("SMOKE TEST from a read-only copy (SKILL.md step 4), then run validate_and_package.py.")

    report = [f"# Conversion report: {name}", "",
              f"Source: `{a.src}` (skill `{skill_dir.name}`)  ",
              f"Size: {before/1e6:.2f} MB -> {after/1e6:.2f} MB", "", "## Done mechanically", ""]
    report += [f"- {n}" for n in notes] or ["- nothing to change"]
    report += ["", "## Still to do (judgment)", ""] + [f"- {t}" for t in todo]
    rp = out_root / f"{name}.conversion-report.md"
    rp.write_text("\n".join(report) + "\n", encoding="utf-8")

    print(f"created {dest}")
    print(f"report  {rp}\n")
    print("\n".join(report))
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
