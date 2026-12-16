"""The live tree tells one story: no retired phrase, no dead pointer."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent

RETIRED = [
    "intake -> fill -> compile",
    "silent default progression",
    "plan_lint",
    "freeze when green",
    "3, 4, or 2",
    "255/64",
    "128/64",
    "do not write scripts",
]

PREFIXES = ("docs/", "references/", "assets/", "scripts/", "tests/")
ROOT_FILES = {"README.md", "PROGRESS.md", "SKILL.md", "CHANGELOG.md",
              "VERSION", "install.sh", "AGENTS.md"}


def live_pages():
    pages = [ROOT / "README.md", ROOT / "PROGRESS.md", ROOT / "SKILL.md",
             ROOT / "AGENTS.md"]
    pages.extend(sorted((ROOT / "references").glob("*.md")))
    pages.extend(sorted((ROOT / "docs").glob("*.md")))
    return [p for p in pages
            if p.exists() and not p.name.startswith("PLAN_")]


def pointers(text):
    found = set()
    for match in re.finditer(r"`([A-Za-z0-9_./-]+)`", text):
        found.add(match.group(1))
    for match in re.finditer(r"\]\(([^)]+)\)", text):
        token = match.group(1).strip()
        if token.startswith(("http://", "https://", "#")):
            continue
        found.add(token.split("#", 1)[0])
    return sorted(token.rstrip(".,;:)") for token in found if token)


def is_repo_pointer(token):
    return token in ROOT_FILES or token.startswith(PREFIXES)


def test_no_retired_phrases_in_live_pages():
    problems = []
    for path in live_pages():
        text = path.read_text(encoding="utf-8").lower()
        for phrase in RETIRED:
            if phrase.lower() in text:
                problems.append(f"{path.relative_to(ROOT)}: {phrase!r}")
    assert not problems, "retired 0.2.x phrases in the live tree:\n" + "\n".join(problems)


def test_no_live_pointer_to_a_missing_file():
    problems = []
    for path in live_pages():
        text = path.read_text(encoding="utf-8")
        for token in pointers(text):
            if not is_repo_pointer(token):
                continue
            if "<" in token or ">" in token or "*" in token:
                continue
            target = ROOT / token.rstrip("/")
            if not target.exists():
                problems.append(f"{path.relative_to(ROOT)}: {token}")
    assert not problems, "live pages point at missing files:\n" + "\n".join(problems)


def test_no_ceiling_cut_recipe_in_authoring_pages():
    pages = [ROOT / "README.md", ROOT / "SKILL.md",
             *sorted((ROOT / "agents").glob("*.md")),
             *sorted((ROOT / "references").glob("*.md"))]
    banned = ("--allow-dense", "--keep-bars", "3-plus-1", "3 sung bars",
              "table_bars", "bars_source", "change the bar count",
              "cut about the named bars")
    problems = []
    for path in pages:
        text = path.read_text(encoding="utf-8").lower()
        for phrase in banned:
            if phrase in text:
                problems.append(f"{path.relative_to(ROOT)}: {phrase!r}")
    assert not problems, "old ceiling-cut wording in live pages:\n" + "\n".join(problems)


def test_authoring_pages_name_the_single_line_box():
    for name in ("SKILL.md", "references/paper.md", "references/inputs.md",
                 "agents/composer.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert "line_bars" in text, name


def test_authoring_pages_name_the_0310_contract():
    pages = [ROOT / "README.md", ROOT / "SKILL.md",
             *sorted((ROOT / "agents").glob("*.md")),
             *sorted((ROOT / "references").glob("*.md"))]
    text = "\n".join(path.read_text(encoding="utf-8") for path in pages)
    for name in ("line_bars", "recommended_tempo", "leftover_beats"):
        assert name in text, name
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    interpreter = (ROOT / "agents" / "interpreter.md").read_text(
        encoding="utf-8")
    for page in (skill, interpreter):
        low = page.lower()
        assert "widen" in low
        assert "assumptions" in low
        assert "old range" in low and "new range" in low
    assert "author_fill.py" in skill and "line_plan" in skill
    low = skill.lower()
    assert "mirror" in low and "leftover" in low
    assert "never a gate" in low or "not a gate" in low
