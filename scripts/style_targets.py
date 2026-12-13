#!/usr/bin/env python3
"""The one table of style words and their checkable targets.

`references/style_targets.md` prints this table for the reader; this module is
the source the validator and the intake copy use.  A target without a direction
is not a target: "0.5" alone cannot say whether the score is too high or too
low.
"""

from __future__ import annotations

TESTS = ("phrasing", "tessitura", "variation", "counterpoint", "climax")

TARGETS = {
    "melisma": {
        "default": 1.4,
        "direction": "min",
        "low": 1.0,
        "high": 6.0,
        "measures": "vocal notes per syllable over the whole song",
    },
    "chorus_lift": {
        "default": 3.0,
        "direction": "min",
        "low": 0.0,
        "high": 12.0,
        "measures": "chorus mean minus verse mean, in semitones",
    },
    "call_response": {
        "default": 0.5,
        "direction": "min",
        "low": 0.0,
        "high": 1.0,
        "measures": "share of vocal gaps the instrument answers",
    },
    "ins_under_vocal": {
        "default": 0.5,
        "direction": "max",
        "low": 0.0,
        "high": 1.0,
        "measures": "share of sung bars where the instrument also plays",
    },
}

STATUSES = ("kept", "adapted", "scheduled", "dropped")


def direction(key: str) -> str | None:
    return (TARGETS.get(key) or {}).get("direction")


def default(key: str) -> float | None:
    return (TARGETS.get(key) or {}).get("default")


def in_range(key: str, value: float) -> bool:
    row = TARGETS.get(key)
    if row is None:
        return False
    return row["low"] <= float(value) <= row["high"]
