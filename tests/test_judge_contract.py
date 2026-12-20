#!/usr/bin/env python3
"""0.3.16 W6: the judge page is read-only, owner-only and non-gating."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
STATE = os.path.join(SCRIPTS, "song_state.py")
sys.path.insert(0, os.path.join(BASE, "tests"))
sys.path.insert(0, SCRIPTS)
from test_package_out import make_delivery_song, run as run_pkg  # noqa: E402


def state(*args):
    return subprocess.run([sys.executable, STATE, *args], cwd=BASE,
                          capture_output=True, text=True)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


GOOD_PAGE = """# Judge: test song

**Review mode:** self-review (same agent)

**Verdict:** The line breathes and the second voice answers; the ear still
needs to check the pronunciation.

## Compliance

- Brief promises a 2/4 melody and a spoken second voice; both are present [score fact, bars 1-8].
- `16_work/craft_decisions.json` answers the breath and return cards and gives one departure reason [score fact, bars 1-8].

## Craft / generic tells

- Each sung bar changes its rhythm, so this looks chosen rather than a default [score fact, bars 1-4].
- A full-bar vocal rest is answered by a short instrument phrase [score fact, bars 5-6].

## Ear / render

- Pronunciation, tuning and timbre cannot be settled from the score [needs ear, bars 1-8].

## Listen for yourself

1. Bars 5-6 — does the instrument answer the singer or just hold a note?
2. Bars 1-4 — does each line feel like it takes a small breath?

## Confidence

- Score, report and card record are present; no render has been heard yet.
"""

WEAK_PAGE = """# Judge: weak song

**Review mode:** self-review (same agent)

**Verdict:** The score is valid but the vocal line walks by small steps and
the chorus returns unchanged.

## Compliance

- Brief promises breath and a changed return; the score stops only at line ends [score fact, bars 1-12].
- `16_work/craft_decisions.json` records no departure reason for the copied chorus [score fact, bars 9-12].

## Craft / generic tells

- The verse mostly walks up and down the scale without a leap or repeat [score fact, bars 1-4].
- The chorus repeats the verse rhythm and ending unchanged; looks like a default, not a choice [score fact, bars 9-12].
- The instrument holds a pedal under every sung bar [score fact, bars 1-12].

## Ear / render

- Whether the held pedal sounds warm or muddy needs a listen [needs ear, bars 1-12].

## Listen for yourself

1. Bars 1-4 — does the melody ever jump or surprise you?
2. Bars 9-12 — does the returning chorus feel bigger than the verse?

## Confidence

- One short fixture; no card answers for the return, so the default is likely.
"""

NO_CARD_PAGE = """# Judge: song without a card record

**Review mode:** self-review (same agent)

**Verdict:** A clean short melody; card choices cannot be checked because the
record is missing.

## Compliance

- Brief and mechanical report are okay [score fact, bars 1-4].
- `16_work/craft_decisions.json` is missing, so card answers and departure reasons cannot be checked [score fact, no bar range].

## Craft / generic tells

- The second voice answers during the rest and rests under the voice [score fact, bars 3-4].

## Ear / render

- Tuning and pronunciation need the owner's ear [needs ear, bars 1-4].

## Listen for yourself

1. Bars 3-4 — does the answer sound like a separate voice?

## Confidence

- The card record is absent; other package files are present.
"""

MISSING_OPTIONAL_PAGE = """# Judge: song with missing optional files

**Review mode:** self-review (same agent)

**Verdict:** The delivery still reads clearly; optional reports are absent.

## Compliance

- Brief promises and mechanical facts are present [score fact, bars 1-4].

## Craft / generic tells

- The line uses two short rhythmic shapes and a rest inside the line [score fact, bars 1-4].

## Ear / render

- Render details cannot be checked from the score [needs ear, bars 1-4].

## Listen for yourself

1. Bars 1-4 — is there room to breathe before the second shape?

## Confidence

- `song.report.json` is missing, so verbose report details are weaker.
"""

PAGES = (GOOD_PAGE, WEAK_PAGE, NO_CARD_PAGE, MISSING_OPTIONAL_PAGE)
TAGS = ("score fact", "likely ear", "needs ear")


def _section(text, heading):
    line = text.split(heading, 1)[1]
    return line.split("\n## ", 1)[0]


def check_page(text):
    """The mechanical contract every judge page must satisfy."""
    lines = text.splitlines()
    assert lines and lines[0].startswith("# Judge: "), "missing title"
    assert re.search(r"^\*\*Review mode:\*\* (independent|self-review \(same agent\))$",
                     text, re.M), "missing or bad review mode"
    assert "**Verdict:**" in text, "missing verdict"
    headings = [line.strip() for line in lines if line.startswith("## ")]
    for required in ("## Compliance", "## Craft / generic tells",
                     "## Ear / render", "## Listen for yourself",
                     "## Confidence"):
        assert required in headings, required
    assert headings.index("## Compliance") < headings.index(
        "## Craft / generic tells") < headings.index("## Ear / render")
    # Compliance, craft and ear are separate and all findings carry a tag and
    # a bar/line range (or explicitly say no bar range for a file fact).
    for heading in ("## Compliance", "## Craft / generic tells",
                    "## Ear / render"):
        bullets = [line.strip() for line in _section(text, heading).splitlines()
                   if line.strip().startswith("- ")]
        assert bullets, heading
        for bullet in bullets:
            assert any(tag in bullet.lower() for tag in TAGS), bullet
            if "no bar range" not in bullet.lower():
                assert re.search(r"\b(bars?|lines?)\b", bullet, re.I), bullet
                assert re.search(r"\d", bullet), bullet
    # At most three listening checks, each short with one yes/no question.
    listen = _section(text, "## Listen for yourself")
    checks = [line.strip() for line in listen.splitlines()
              if re.match(r"^\d+\.", line.strip())]
    assert 1 <= len(checks) <= 3, checks
    for check in checks:
        assert check.count("?") == 1, check
        assert re.search(r"\b(bars?|lines?)\b", check, re.I), check
    # No score, grade, gate, target, repair order or composer note.
    low = text.lower()
    for phrase in ("must fix", "must-fix", "fix this", "gate", "target",
                   "grade", "stars", "percent", "next run", "composer should"):
        assert phrase not in low, phrase
    assert not re.search(r"\b\d+\s*/\s*10\b", text)
    assert not re.search(r"\b\d+\s*%", text)
    assert not re.search(r"\b(score|rating)\s*[:=]?\s*\d", low)


def test_the_contract_accepts_the_four_fixture_pages():
    for page in PAGES:
        check_page(page)


def test_the_contract_rejects_each_judge_fault():
    import copy
    # one numeric grade
    bad = GOOD_PAGE + "\nScore: 8/10\n"
    try:
        check_page(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError("numeric grade was accepted")
    # a must-fix list
    bad = GOOD_PAGE.replace(
        "## Confidence", "- must fix bar 2\n\n## Confidence")
    try:
        check_page(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError("must-fix list was accepted")
    # a finding without a tag
    bad = GOOD_PAGE.replace(
        "- Brief promises a 2/4 melody and a spoken second voice; both are present [score fact, bars 1-8].",
        "- Brief promises a 2/4 melody and a spoken second voice; both are present.")
    try:
        check_page(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError("untagged finding was accepted")
    # four listening checks
    bad = GOOD_PAGE.replace(
        "2. Bars 1-4 — does each line feel like it takes a small breath?",
        "2. Bars 1-4 — does each line feel like it takes a small breath?\n"
        "3. Bars 1-4 — is the last note held?\n"
        "4. Bars 1-4 — is the voice clear?")
    try:
        check_page(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError("four listening checks were accepted")
    # missing or wrong review mode
    bad = GOOD_PAGE.replace("**Review mode:** self-review (same agent)\n\n", "")
    try:
        check_page(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError("page without review mode was accepted")
    bad = GOOD_PAGE.replace("**Review mode:** self-review (same agent)",
                            "**Review mode:** unknown")
    try:
        check_page(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError("unknown review mode was accepted")
    # merged ear heading missing
    bad = GOOD_PAGE.replace("## Ear / render", "## Combined")
    try:
        check_page(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError("merged heading was accepted")


def test_instruction_pages_carry_the_judge_rules():
    ref = read(os.path.join(BASE, "references", "judge.md"))
    agent = read(os.path.join(BASE, "agents", "judge.md"))
    for phrase in ("read-only", "judge.md", "beside `out.zip`", "outside",
                   "No overall score", "No gate and no target",
                   "Compliance", "Craft / generic tells", "Ear / render",
                   "score fact", "likely ear", "needs ear",
                   "at most three listening checks", "choice or default?",
                   "16_work/craft_decisions.json", "five lenses",
                   "never goes", "composer", "Review alone is the default",
                   "Compare mode", "same-song reference", "identity",
                   "direction", "not a template", "Review mode",
                   "self-review", "malformed", "style_audit", "void"):
        assert phrase.lower() in ref.lower(), phrase
    for phrase in ("read-only", "judge.md", "beside `out.zip`", "outside",
                   "No overall score", "must fix", "Compliance",
                   "Craft / generic tells", "Ear / render",
                   "score fact", "likely ear", "needs ear",
                   "at most three listening checks", "choice or default?",
                   "16_work/craft_decisions.json", "composer",
                   "reference file", "same-song reference", "Review mode",
                   "independent", "malformed", "style_audit", "void"):
        assert phrase.lower() in agent.lower(), phrase


def _make_package(tmp, decisions=True, optional=True):
    song = make_delivery_song(tmp)
    if decisions:
        work = os.path.join(song, "16_work")
        os.makedirs(work, exist_ok=True)
        with open(os.path.join(work, "craft_decisions.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"answers": [{"card": "breath_and_answer",
                                    "question": "...", "answer": "...",
                                    "where": "bars 1-4"}],
                       "deviations": []}, f)
    if not optional:
        os.remove(os.path.join(song, "song.report.json"))
    out = os.path.join(song, "out.zip")
    p = run_pkg(song, out)
    assert p.returncode == 0, p.stderr
    return song, out


def test_fake_judge_flow_writes_beside_zip_and_never_changes_it():
    with tempfile.TemporaryDirectory() as tmp:
        song, out = _make_package(tmp)
        assert state("start", song).returncode == 0
        assert state("verify", song).returncode == 0
        before = hashlib.sha256(open(out, "rb").read()).hexdigest()
        with zipfile.ZipFile(out) as z:
            names_before = z.namelist()
        with open(os.path.join(song, "judge.md"), "w", encoding="utf-8") as f:
            f.write(GOOD_PAGE)
        p = state("judge", song, "--outcome", "ok",
                  "--path", os.path.join(song, "judge.md"))
        assert p.returncode == 0, p.stderr
        after = hashlib.sha256(open(out, "rb").read()).hexdigest()
        assert before == after
        with zipfile.ZipFile(out) as z:
            assert z.namelist() == names_before
            assert "judge.md" not in z.namelist()
            assert "16_work/judge.md" not in z.namelist()
        status = json.load(open(os.path.join(song, "status.json"),
                                encoding="utf-8"))
        assert status["judge"]["outcome"] == "ok"
        assert status["judge"]["path"] == os.path.abspath(
            os.path.join(song, "judge.md"))
        assert state("verify", song).returncode == 0
        p = state("done", song, "--out-zip", out)
        assert p.returncode == 0, p.stderr
        status = json.load(open(os.path.join(song, "status.json"),
                                encoding="utf-8"))
        assert status["state"] == "done"
        assert os.path.isfile(os.path.join(song, "judge.md"))


def test_judge_failure_or_missing_page_still_finishes_delivery():
    for outcome, page in (("failed", None), ("missing", None),
                          ("ok", GOOD_PAGE)):
        with tempfile.TemporaryDirectory() as tmp:
            song, out = _make_package(tmp)
            assert state("start", song).returncode == 0
            assert state("verify", song).returncode == 0
            if page is not None:
                with open(os.path.join(song, "judge.md"), "w",
                          encoding="utf-8") as f:
                    f.write(page)
            args = ["judge", song, "--outcome", outcome]
            if outcome == "failed":
                args += ["--error", "judge timed out"]
            p = state(*args)
            assert p.returncode == 0, p.stderr
            assert state("verify", song).returncode == 0
            p = state("done", song, "--out-zip", out)
            assert p.returncode == 0, p.stderr
            status = json.load(open(os.path.join(song, "status.json"),
                                    encoding="utf-8"))
            assert status["state"] == "done"
            assert status["judge"]["outcome"] == outcome


def test_good_weak_no_card_and_missing_optional_packages_all_finish():
    cases = ((True, True, GOOD_PAGE), (True, True, WEAK_PAGE),
             (False, True, NO_CARD_PAGE), (True, False,
                                           MISSING_OPTIONAL_PAGE))
    for decisions, optional, page in cases:
        with tempfile.TemporaryDirectory() as tmp:
            song, out = _make_package(tmp, decisions=decisions,
                                      optional=optional)
            check_page(page)
            with open(os.path.join(song, "judge.md"), "w",
                      encoding="utf-8") as f:
                f.write(page)
            assert state("start", song).returncode == 0
            assert state("verify", song).returncode == 0
            assert state("judge", song, "--outcome", "ok").returncode == 0
            assert state("done", song, "--out-zip", out).returncode == 0


def test_no_hard_gate_requires_or_contains_the_judge_page():
    import package_out
    import song_state
    assert "judge.md" not in package_out.slot_names()
    assert "judge.md" not in package_out.DELIVERY_REQUIRED
    assert "judge.md" not in package_out.FULL_REVIEW_REQUIRED
    assert "judge.md" not in package_out.required_archive_names()
    assert "judge.md" not in str(song_state.DELIVERY)
    assert "judge.md" not in str(song_state.FULL_REVIEW)
    # The judge permission set cannot edit anything except judge.md.
    sys.path.insert(0, os.path.join(BASE, "tests"))
    from support.agent_meta import load, rules
    meta, _ = load(os.path.join(BASE, "agents", "judge.md"))
    edits = [r for r in rules(meta) if r[0] == "edit" and r[2] == "allow"]
    assert edits == [("edit", "**/judge.md", "allow")]


def test_composer_contract_never_reads_judge_page():
    composer = read(os.path.join(BASE, "agents", "composer.md")).lower()
    assert "never read `judge.md`" in composer
    assert "not a composer target" in composer
