#!/usr/bin/env python3
"""Lyric-driven duration ceiling, ported from the arabmaqamrock project.

The score length is bounded by the words, not by a fixed form.  `N` is the
number of Arabic letters in the lyrics: consonants and long vowels, excluding
diacritics, punctuation, spaces, section headers and Latin text.

Two limits come from the maqamrock work:

* **Natural cap** -- ``0.371 s`` of sung vocal per Arabic letter.  This is the
  pace of the control take whose score matched its lyrics.  It is the legacy
  path, kept byte-identical outside the measured letter range.
* **p95 window** -- from 0.2.15 the p95 fit ``111.1 + 0.3126 * N`` rounded to
  ten seconds is the cap; the accepted score sits between 85% of the cap
  (rounded down to ten seconds) and five seconds under it.

The bar ceiling converts a duration at the score's tempo and meter, rounded to
a four-bar phrase.  `arabmaqamrock` states the 4/4 form as
``bars = seconds * BPM / 240``; the beat form below is the same rule for any
meter.
"""
from __future__ import annotations

import re
import unicodedata

# Maximum sung seconds per Arabic letter (arabmaqamrock control take, 0.371).
NATURAL_SECONDS_PER_LETTER = 0.371

# p95 fit from arabmaqamrock/duration_cap.py: seconds = a + b * N_letters.
CAP_COEFFS = {
    0.90: (105.1, 0.3059),
    0.95: (111.1, 0.3126),
    0.975: (122.9, 0.3081),
}
DEFAULT_CAP_QUANTILE = 0.95
BARS_PER_PHRASE = 4

# 0.2.20 line grid (user decision).  A hemistich is four bars, and two when it
# is very short.  A bayt whose two lines average WIDE_LINE_SYLLABLES or more
# takes five bars per line instead: with 14 syllables in four bars every
# syllable lands on an eighth note, which is the measured cause of the
# mechanical, one-template melody.  The extra bar lengthens the notes and makes
# room for an inner breath without touching the tempo.
SHORT_LINE_BARS = 2
SHORT_LINE_SYLLABLES = 8
WIDE_LINE_BARS = 5
WIDE_LINE_SYLLABLES = 13

# 0.2.20 instrumental furniture.  A lead-in and a tail are what the form needs,
# not a duration target: the window only decides whether *more* non-vocal bars
# are required.  See ``instrumental_bars_for``.
MIN_INTRO_BARS = 4
MIN_OUTRO_BARS = 4

# 0.2.15 duration window (user decision).  The cap is the p95 fit rounded to
# ten seconds; the accepted score may sit five seconds below it and no lower
# than 85% of it, rounded down to ten seconds.  `SHARE_MAX` is the largest
# share of bars allowed to have no vocal note.
CAP_ROUND_SECONDS = 10
WINDOW_MARGIN_SECONDS = 5
WINDOW_FLOOR_FRACTION = 0.20
SHARE_MAX = 0.20
WINDOW_LETTERS = (400, 800)          # full-confidence range
WINDOW_NOTICE_LETTERS = (328, 829)   # window applies, with a notice
TEMPO_DEFAULTS = {"2/4": 66, "4/4": 110}
TEMPO_FLOORS = {"2/4": 60, "4/4": 100}


def window_status(n_letters: int) -> str:
    """`window`, `few` (window with a thin-data notice) or `legacy`."""
    n = int(n_letters)
    lo, hi = WINDOW_LETTERS
    if lo <= n <= hi:
        return "window"
    nlo, nhi = WINDOW_NOTICE_LETTERS
    if nlo <= n <= nhi:
        return "few"
    return "legacy"


def window(n_letters: int, quantile: float = DEFAULT_CAP_QUANTILE,
           margin_s: float = WINDOW_MARGIN_SECONDS,
           floor_frac: float = WINDOW_FLOOR_FRACTION) -> dict:
    """Return the 0.2.15 duration window for a lyric letter count.

    The coefficients are the existing p95 fit.  ``cap_s`` is that fit rounded
    to ten seconds, ``max_s`` is five seconds under it and ``min_s`` is 85% of
    the cap rounded down to ten seconds.  N=553 gives 283.97 -> 280 / 275 / 230.
    """
    n = max(0, int(n_letters))
    raw_s = p95_seconds(n, quantile)
    cap_s = int(round(raw_s / CAP_ROUND_SECONDS) * CAP_ROUND_SECONDS)
    max_s = cap_s - int(margin_s)
    min_s = int(((1.0 - float(floor_frac)) * cap_s
                 / CAP_ROUND_SECONDS) // 1) * CAP_ROUND_SECONDS
    return {
        "letters": n,
        "raw_s": round(raw_s, 2),
        "cap_s": cap_s,
        "max_s": max_s,
        "min_s": min_s,
        "quantile": float(quantile),
        "margin_s": int(margin_s),
        "floor_frac": float(floor_frac),
    }


def arabic_letters(text: str) -> int:
    """Count Arabic letters: Unicode category Lo in the Arabic block.

    Diacritics (Mn), Arabic-Indic digits (Nd), tatweel (Lm) and punctuation are
    not letters.  This is the same rule as arabmaqamrock/duration_cap.py.
    """
    return sum(
        1 for ch in text
        if 0x0600 <= ord(ch) <= 0x06FF
        and unicodedata.category(ch) == "Lo"
    )


def cap_seconds(n_letters: int) -> float:
    """Maximum song seconds at the maqamrock natural pace (0.371 s/letter)."""
    return NATURAL_SECONDS_PER_LETTER * max(0, int(n_letters))


def p95_seconds(n_letters: int,
                quantile: float = DEFAULT_CAP_QUANTILE) -> float:
    """Looser upper bound from the arabmaqamrock quantile fit."""
    a, b = CAP_COEFFS[float(quantile)]
    return a + b * max(0, int(n_letters))


def beats_per_bar(meter: str) -> float:
    """Quarter-note beats in one bar, e.g. 2/4 -> 2, 4/4 -> 4, 6/8 -> 3."""
    m = re.match(r"\s*(\d+)\s*/\s*(\d+)\s*$", str(meter or ""))
    if not m:
        return 4.0
    num, den = int(m.group(1)), int(m.group(2))
    return num * 4.0 / den if den else 4.0


def bars_for_seconds(seconds: float, tempo: float, meter: str,
                     round_to: int = BARS_PER_PHRASE) -> int:
    """Convert a duration to bars at a tempo/meter, rounded to a phrase."""
    bpb = beats_per_bar(meter)
    raw = max(0.0, float(seconds)) * max(1.0, float(tempo)) / 60.0 / bpb
    step = max(1, int(round_to))
    return max(step, int(round(raw / step)) * step)


def duration_budget(n_letters: int, tempo: float, meter: str,
                    quantile: float = DEFAULT_CAP_QUANTILE) -> dict:
    """Return the natural cap and the looser p95 bound for a lyric letter count."""
    n = max(0, int(n_letters))
    limit_s = cap_seconds(n)
    p95_s = p95_seconds(n, quantile)
    return {
        "letters": n,
        "cap_seconds": round(limit_s, 2),
        "cap_minutes": round(limit_s / 60.0, 2),
        "cap_bars": bars_for_seconds(limit_s, tempo, meter),
        "p95_seconds": round(p95_s, 2),
        "p95_minutes": round(p95_s / 60.0, 2),
        "p95_bars": bars_for_seconds(p95_s, tempo, meter),
        "p95_quantile": float(quantile),
        "tempo": int(tempo),
        "meter": str(meter),
        "seconds_per_letter": NATURAL_SECONDS_PER_LETTER,
        "source": (
            "arabmaqamrock: natural cap 0.371 s/letter (maximum); "
            "p95 upper bound 111.1 + 0.3126*N"
        ),
    }
