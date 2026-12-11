#!/usr/bin/env python3
"""Write an explicit form plan that matches the old header form.

The 0.3.0 intake no longer derives a form from lyric headers.  These older
tests keep their bar-count expectations by handing intake an explicit plan
built from the same header grouping.  This is test support only; the code path
is gone.
"""

from __future__ import annotations

import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
SCRIPTS = os.path.join(BASE, "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

from intake_lyrics import (  # noqa: E402
    _section_total_bars, assign_roles, read_lyrics,
)
from lyric_duration import PLACEHOLDER_TEMPO, window_status  # noqa: E402


def plan_from_text(text: str, tempo: int | None = None) -> dict:
    tempo = int(tempo or PLACEHOLDER_TEMPO)
    sections, lines = read_lyrics(text, tempo)
    letters = sum(int(r.get("letters") or 0) for r in lines)
    wide = bool(window_status(letters) != "legacy")
    assign_roles(sections, lines, tempo, wide)

    out = []
    first_by_name: dict[tuple, dict] = {}
    for sec in sections:
        entry = {
            "id": sec["key"],
            "kind": sec["kind"],
            "source": sec["key"],
            "bars": _section_total_bars(sec),
        }
        if sec.get("instrumental_before"):
            entry["instrumental_before"] = int(sec["instrumental_before"])
        if sec.get("instrumental_after"):
            entry["instrumental_after"] = int(sec["instrumental_after"])
        key = (sec["name"].strip().lower(), sec["kind"], len(sec["lines"]))
        first = first_by_name.get(key)
        if first and sec["key"] not in (first.get("id"),):
            entry["copy_from"] = first["id"]
        else:
            first_by_name.setdefault(key, entry)
        out.append(entry)
    return {"schema": "form_plan/1", "sections": out}


def write_plan_from_text(text: str, path: str,
                         tempo: int | None = None) -> str:
    plan = plan_from_text(text, tempo)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
    return path


def write_plan_from_path(prompt: str, path: str,
                         tempo: int | None = None) -> str:
    with open(prompt, encoding="utf-8") as f:
        return write_plan_from_text(f.read(), path, tempo)
