#!/usr/bin/env python3
"""Validate a skill folder against claude.ai's upload rules, then zip it.

Usage:
    validate_and_package.py <skill-dir> [-o OUTDIR] [--check-only] [--also-zip]

Checks (ERROR blocks packaging, WARN does not):
  ERROR  SKILL.md present, frontmatter parses, only allowed keys
  ERROR  name is kebab-case, <=64 chars, equals the folder name
  ERROR  description present, <=200 chars, no < or >
  ERROR  files named in SKILL.md/references (`scripts/x.py` ...) exist
  ERROR  leftover pyc / __pycache__ / .git / node_modules
  WARN   OpenCode-only wording still in SKILL.md (subagent, .opencode, AGENTS.md)
  WARN   SKILL.md over 500 lines, skill over 10 MB, scripts/bin file not executable

Writes <OUTDIR>/<name>.skill (a zip with the skill folder at the top level).
Stdlib only.
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True   # never leave __pycache__ inside a skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _fm  # noqa: E402

MAX_DESC = 200
SKIP_DIRS = {"__pycache__", "node_modules", ".git"}
SKIP_FILES = {".DS_Store"}


def validate(skill: Path):
    errors: list[str] = []
    warns: list[str] = []
    md = skill / "SKILL.md"
    if not md.is_file():
        return ["SKILL.md not found at the top of the skill folder"], warns
    fm, body, raw = _fm.read_skill_md(md)
    if fm is None:
        return ["SKILL.md has no `---` frontmatter block"], warns

    bad = sorted(set(fm) - set(_fm.ALLOWED_KEYS))
    if bad:
        errors.append(f"unsupported frontmatter keys {bad}; allowed: {', '.join(_fm.ALLOWED_KEYS)}")
    name = fm.get("name")
    if not isinstance(name, str) or not name:
        errors.append("missing `name`")
    else:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
            errors.append(f"name {name!r} must be kebab-case, at most 64 chars")
        if name != skill.name:
            errors.append(f"folder is {skill.name!r} but name is {name!r}; they must match")
    d = fm.get("description")
    if not isinstance(d, str) or not d.strip():
        errors.append("missing `description`")
    else:
        d = d.strip()
        if len(d) > MAX_DESC:
            errors.append(f"description is {len(d)} chars; claude.ai allows {MAX_DESC}")
        if "<" in d or ">" in d:
            errors.append("description contains < or >")
        if d.startswith("TODO"):
            errors.append("description is still a TODO placeholder")
    comp = fm.get("compatibility")
    if isinstance(comp, str) and len(comp) > 500:
        errors.append("`compatibility` is over 500 chars")

    # referenced files must exist
    texts = {md: raw}
    for r in (skill / "references").rglob("*.md") if (skill / "references").is_dir() else []:
        texts[r] = r.read_text(encoding="utf-8", errors="replace")
    missing = set()
    for p, t in texts.items():
        for m in re.findall(r"`((?:references|scripts|assets)/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+)`", t):
            if not (skill / m).exists():
                missing.add(f"{m} (mentioned in {p.relative_to(skill)})")
    for m in sorted(missing):
        errors.append(f"broken reference: {m}")

    total = 0
    for p in skill.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(skill)
        total += p.stat().st_size
        if SKIP_DIRS & set(rel.parts) or p.suffix == ".pyc":
            errors.append(f"leftover build/dev artifact: {rel}")
        if rel.parts[:2] == ("scripts", "bin") and not p.suffix and not (p.stat().st_mode & 0o111):
            warns.append(f"{rel} is not executable (code should cope, or chmod +x before packaging)")
    if total > 10_000_000:
        warns.append(f"skill is {total/1e6:.1f} MB")
    if raw.count("\n") > 500:
        warns.append(f"SKILL.md is {raw.count(chr(10))} lines; consider moving detail to references/")
    for rx, label in [(r"\.opencode|\bopencode\b", "OpenCode path/name"),
                      (r"\bsub-?agents?\b", "the word subagent"),
                      (r"\bAGENTS\.md\b", "AGENTS.md")]:
        hits = [i + 1 for i, line in enumerate(raw.splitlines()) if re.search(rx, line, re.I)]
        if hits:
            warns.append(f"SKILL.md still mentions {label} (lines {hits[:6]}); check it is intentional")
    if (skill / "references" / "agents").is_dir() and "references/agents" not in raw:
        warns.append("references/agents/ exists but SKILL.md never points at it (orphaned role prompts); "
                     "fold the roles into the workflow or delete the folder")
    return errors, warns


def package(skill: Path, outdir: Path, also_zip: bool) -> list[Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    made = []
    exts = [".skill"] + ([".zip"] if also_zip else [])
    for ext in exts:
        target = outdir / f"{skill.name}{ext}"
        if target.exists():
            target.unlink()
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(skill.rglob("*")):
                if not p.is_file():
                    continue
                rel = p.relative_to(skill.parent)
                if SKIP_DIRS & set(rel.parts) or p.name in SKIP_FILES or p.suffix == ".pyc":
                    continue
                z.write(p, rel.as_posix())
        with zipfile.ZipFile(target) as z:
            assert z.testzip() is None
            tops = {n.split("/")[0] for n in z.namelist()}
            assert tops == {skill.name}, f"unexpected top-level entries: {tops}"
            assert f"{skill.name}/SKILL.md" in z.namelist()
        made.append(target)
    return made


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skill_dir")
    ap.add_argument("-o", "--outdir", default="/mnt/user-data/outputs")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--also-zip", action="store_true", help="also write a .zip copy")
    a = ap.parse_args()

    skill = Path(a.skill_dir).resolve()
    errors, warns = validate(skill)
    for w in warns:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    if errors:
        print(f"\nNOT packaged: {len(errors)} error(s).")
        sys.exit(1)
    print("valid for claude.ai upload" + (f" ({len(warns)} warning(s))" if warns else ""))
    if a.check_only:
        return
    for t in package(skill, Path(a.outdir), a.also_zip):
        print(f"wrote {t} ({t.stat().st_size/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
