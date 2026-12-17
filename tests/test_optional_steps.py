#!/usr/bin/env python3
"""Optional helpers stay optional, and the gates page stays the gate home."""

from __future__ import annotations

import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))

from package_out import DELIVERY_REQUIRED, FULL_REVIEW_REQUIRED, SLOTS  # noqa: E402

with open(os.path.join(BASE, "SKILL.md"), encoding="utf-8") as f:
    SKILL = f.read()
with open(os.path.join(BASE, "references", "package.md"),
          encoding="utf-8") as f:
    PACKAGE = f.read()


def test_optional_helpers_are_not_required_slots():
    names = {name for _prefix, name, _arc, _required in SLOTS}
    for name in ("song.report.json", "craft.json", "lines.json"):
        assert name in names
        assert name not in DELIVERY_REQUIRED
        assert f"`{name}`" in PACKAGE or name in PACKAGE
    assert "helper files" in PACKAGE


def test_paper_slots_are_full_review_only():
    for name in ("brief.md", "shape.json", "shape.md", "plan.json",
                 "record.json", "record.md", "read_back.json",
                 "read_back.md"):
        assert name not in DELIVERY_REQUIRED
    assert {"brief.md", "shape.json", "plan.json", "record.json",
            "read_back.json", "craft.json",
            "song.report.json"} <= FULL_REVIEW_REQUIRED
    assert "owner pages" in PACKAGE.lower()


def test_default_package_lives_in_package_reference():
    for name in ("lyrics.txt", "source.json", "budget.json", "melody.json",
                 "report.json", "provenance.json"):
        assert name in PACKAGE
        assert name in DELIVERY_REQUIRED


def test_skill_points_to_one_gate_page():
    assert SKILL.count("references/gates.md") == 1
    with open(os.path.join(BASE, "references", "gates.md"),
              encoding="utf-8") as f:
        gates = f.read()
    assert "Mechanical facts block delivery" in gates
    assert "Reports, not gates" in gates
    assert "Craft rows use `pass` / `below`" in gates
    low = gates.lower()
    assert "a craft result is a gate" not in low
    assert "any `fail` row closes the gate" not in low
