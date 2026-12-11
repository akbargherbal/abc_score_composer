"""The live tree tells one story: no retired 0.2.x phrase in a live page."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RETIRED = [
    "intake -> fill -> compile",
    "silent default progression",
    "plan_lint",
    "freeze when green",
]


def live_pages():
    pages = [ROOT / "README.md", ROOT / "PROGRESS.md"]
    pages.extend(sorted((ROOT / "references").glob("*.md")))
    # SKILL.md joins the scan in W6, once it is rewritten.
    return [p for p in pages if p.exists()]


def test_no_retired_phrases_in_live_pages():
    problems = []
    for path in live_pages():
        text = path.read_text(encoding="utf-8").lower()
        for phrase in RETIRED:
            if phrase.lower() in text:
                problems.append(f"{path.relative_to(ROOT)}: {phrase!r}")
    assert not problems, "retired 0.2.x phrases in the live tree:\n" + "\n".join(problems)
