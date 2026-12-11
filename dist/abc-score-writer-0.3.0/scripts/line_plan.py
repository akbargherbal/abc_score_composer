#!/usr/bin/env python3
"""A deterministic line plan from the lyric's own words.

The script decides *where*: whether a line starts on the beat or after a pickup
rest, which word boundary may take an inner breath, and how the line ends.  The
agent decides *what*: the notes.  Every choice is a function of the tokens and
their weights, so the same lyric always gives the same plan and two different
lyrics give different plans.

Rules and their measured ranges live in ``assets/line_plan_profile.json``.  The
ranges are defaults from the owner's four favourites, not validated targets.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from intake_lyrics import WORD_RE, _section_total_bars, syllabify_word  # noqa: E402
from prosody_weight import weights  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_PROFILE = os.path.join(BASE, "assets", "line_plan_profile.json")

FALLBACK = {
    "pickup_first_word_syllables": 2,
    "pickup_requires_second_heavy": True,
    "pickup_beats": {"2/4": 0.5, "4/4": 1.0},
    "inner_breath_min_syllables": 9,
    "inner_breath_max_beats": {"2/4": 1.0, "4/4": 1.0},
    "ending_rest_every_n_bayts": 3,
    "ending_rest_beats": {"2/4": 1.0, "4/4": 1.0},
    "hold_when_final_heavy": True,
}


def load_profile(path: str | None = None) -> dict:
    """Read the line-plan rules, falling back to the 0.2.16 defaults."""
    path = path or DEFAULT_PROFILE
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        rules = dict(FALLBACK)
        rules.update(data.get("rules") or {})
        return {"path": path, "rules": rules, "raw": data}
    except (OSError, ValueError):
        return {"path": path, "rules": dict(FALLBACK), "raw": {}}


def _beat(value: float) -> str:
    return f"{float(value):.1f}"


def _meter_beats(table: dict, meter: str) -> float:
    return float(table.get(str(meter), table.get("4/4", 1.0)))


def _word_indices(text: str, token_count: int) -> list[int]:
    """Word index for every syllable token, in reading order."""
    indices: list[int] = []
    for word_index, word in enumerate(WORD_RE.findall(text)):
        chunks, _estimated = syllabify_word(word)
        indices.extend([word_index] * len(chunks))
    if len(indices) != token_count:
        # A Latin-only fallback has no Arabic words; keep the array aligned.
        indices = [0] * token_count
    return indices


def _pickup(rules: dict, meter: str, first_word_syllables: int,
            first_heavy: bool, second_heavy: bool) -> str:
    if (first_word_syllables == int(rules["pickup_first_word_syllables"])
            and not first_heavy
            and (not rules.get("pickup_requires_second_heavy")
                 or second_heavy)):
        return "pickup:" + _beat(_meter_beats(rules["pickup_beats"], meter))
    return "on_beat"


def _inner_breath(rules: dict, meter: str, tokens: list[str],
                  heavy: list[bool], words: list[int]) -> list[dict]:
    if len(tokens) < int(rules["inner_breath_min_syllables"]):
        return []
    boundaries = []
    position = 0
    for word_index in range(max(0, len(set(words)) - 1)):
        position += words.count(word_index)
        if position <= 0 or position >= len(tokens):
            continue
        if heavy[position - 1]:
            boundaries.append(position)
    if not boundaries:
        return []
    middle = len(tokens) / 2.0
    after = min(boundaries, key=lambda pos: (abs(pos - middle), pos))
    return [{
        "after_syl": int(after),
        "max_beats": _meter_beats(rules["inner_breath_max_beats"], meter),
    }]


def _ending(rules: dict, meter: str, heavy: list[bool], role: str,
            bayt: int) -> str:
    if heavy and heavy[-1] and rules.get("hold_when_final_heavy", True):
        return "hold"
    every = max(1, int(rules["ending_rest_every_n_bayts"]))
    if role == "ajuz" and bayt % every == 0:
        return "rest:" + _beat(_meter_beats(rules["ending_rest_beats"], meter))
    return "run"


def build_line_plan(text: str, tokens: list[str], heavy: list[bool],
                    role: str, bayt: int, meter: str,
                    rules: dict) -> dict:
    """Plan one line.  ``tokens``/``heavy`` come from the skill's syllabifier."""
    if len(heavy) != len(tokens):
        _tokens, heavy = weights(text)
        heavy = (list(heavy) + [False] * len(tokens))[:len(tokens)]
    words = _word_indices(text, len(tokens))
    first_word_syllables = words.count(0) if words else 0
    first_heavy = bool(heavy and heavy[0])
    second_heavy = bool(len(heavy) > 1 and heavy[1])
    return {
        "weights": "".join("H" if value else "L" for value in heavy),
        "words": words,
        "start": _pickup(rules, meter, first_word_syllables, first_heavy,
                         second_heavy),
        "inner_breaths": _inner_breath(rules, meter, tokens, heavy, words),
        "ending": _ending(rules, meter, heavy, role, bayt),
    }


def build_plan(line_records: list[dict], meter: str,
               profile: dict | None = None) -> dict:
    """Build the whole ``line_plan`` block for intake.json."""
    loaded = profile or load_profile()
    rules = loaded["rules"]
    lines: dict[str, dict] = {}
    for rec in line_records:
        text = rec.get("text") or ""
        _tokens, heavy = weights(text)
        lines[rec["id"]] = build_line_plan(
            text, list(rec.get("syllables") or []), heavy,
            rec.get("role") or "sadr", int(rec.get("bayt") or 1),
            meter, rules)
    starts = sum(1 for item in lines.values()
                 if item["start"].startswith("pickup"))
    inner = sum(1 for item in lines.values() if item["inner_breaths"])
    ends = [item["ending"] for item in lines.values()]
    total = max(1, len(lines))
    return {
        "schema": "line_plan/1",
        "meter": meter,
        "profile": "assets/line_plan_profile.json",
        "lines": lines,
        "summary": {
            "lines": len(lines),
            "start_with_rest": starts,
            "start_with_rest_share": round(starts / total, 3),
            "inner_breath_lines": inner,
            "inner_breath_share": round(inner / total, 3),
            "ending_rest": sum(1 for end in ends if end.startswith("rest")),
            "ending_hold": ends.count("hold"),
            "ending_run": ends.count("run"),
            "ending_rest_share": round(
                sum(1 for end in ends if end.startswith("rest")) / total, 3),
        },
    }


def _line_tokens(rec: dict, item: dict) -> str:
    """Full syllable text for one line, words separated by ``|``."""
    tokens = list(rec.get("syllables") or [])
    words = item.get("words") or []
    heavy = item.get("weights") or ""
    chunks: list[str] = []
    current: list[str] = []
    last_word = None
    for index, token in enumerate(tokens):
        word_index = words[index] if index < len(words) else 0
        if last_word is not None and word_index != last_word:
            chunks.append(" ".join(current))
            current = []
        mark = "*" if index < len(heavy) and heavy[index] == "H" else ""
        current.append(token + mark)
        last_word = word_index
    if current:
        chunks.append(" ".join(current))
    return " | ".join(chunks)


def _section_row(sec: dict) -> str:
    total_bars = _section_total_bars(sec)
    pad = total_bars - int(sec.get("est_bars") or 0)
    pad_text = f" (+{pad} inst)" if pad else ""
    bayts = int(sec.get("bayts") or 0)
    return (f"[{sec.get('name') or sec.get('key')} | {sec.get('kind')} | "
            f"{int(sec.get('line_count') or 0)} lines | {bayts} bayt"
            f"{'s' if bayts != 1 else ''} | {int(sec.get('syllables') or 0)} syl"
            f" | {total_bars} bars{pad_text}]")


def card_lines(line_plan: dict, line_records: list[dict],
               sections: list[dict] | None = None) -> list[str]:
    """One table of every line, with section boundaries.

    The table is additive: ``intake.json`` stays the source for any field that
    is not printed here.  Line numbers are global, in ``line_records`` order.
    """
    out = ["LINE PLAN  (all lines; | word, * heavy; beats)"]
    by_id = {rec["id"]: rec for rec in line_records}
    items = line_plan.get("lines") or {}

    groups: list[tuple[dict | None, list[dict]]] = []
    if sections:
        seen: set[str] = set()
        for sec in sections:
            recs = [by_id[lid] for lid in sec.get("lines") or []
                    if lid in by_id]
            seen.update(rec["id"] for rec in recs)
            groups.append((sec, recs))
        leftovers = [rec for rec in line_records if rec["id"] not in seen]
        if leftovers:
            groups.append((None, leftovers))
    else:
        groups.append((None, list(line_records)))

    number = 0
    for sec, recs in groups:
        if sec is not None:
            out.append(_section_row(sec))
            if sec.get("cues"):
                out.append(f"  cues: {sec['cues']}")
        for rec in recs:
            lid = rec["id"]
            item = items.get(lid) or {}
            number += 1
            tokens = _line_tokens(rec, item)
            start = item.get("start") or "on_beat"
            if start.startswith("pickup:"):
                start = "pickup " + start.split(":", 1)[1]
            breaths = item.get("inner_breaths") or []
            breath = ("after " + ", ".join(
                f"{b['after_syl']} ({_beat(b['max_beats'])})" for b in breaths)
                if breaths else "none")
            est = " estimated" if rec.get("estimated") else ""
            out.append(
                f"  {number:3d}  {lid:18s} {str(rec.get('role') or ''):5s} "
                f"bayt {int(rec.get('bayt') or 1):<2d} "
                f"{int(rec.get('count') or 0):3d} syl  "
                f"~{int(rec.get('est_bars') or 0)} bars{est}  {tokens}  "
                f"start {start} | breath {breath} | end {item.get('ending')}")
    return out
