#!/usr/bin/env python3
"""Expand the model's second voice (``ins.json``) into ``fill.json``.

The model writes ``ins.json`` (schema ``ins/1``): a short motif, a short
answer, and one explicit rule for every skeleton section.  This script only
expands those small cells into the section's bars and checks the mechanical
facts: maqam degrees, exact bar sums, known section ids, and the final outro
rest bar.  It never chooses a pattern or fills a missing creative cell.

Schema::

    {
      "schema": "ins/1",
      "motif": ["5:1 b6:.5 5:.5 4:1 b3:1", "4:.5 b3:.5 2:1 1:2"],
      "answer": ["b3:.5 4:.5 5:1 4:.5 b3:.5 b3:1"],
      "sections": {
        "intro": [
          {"cell": "motif", "on": "instrumental", "density": 4},
          {"cell": "answer", "on": "line_ends", "density": 1}
        ],
        "verse_1": {"cell": "answer", "on": "line_ends", "density": 1},
        "interlude_1": {"cell": "motif", "on": "all", "density": 4},
        "outro": {"cell": "motif", "on": "all", "density": 4,
                  "rest_bars": [12]}
      }
    }

A cell is one or more bars (a list of strings, or ``|``-separated).  Every bar
must sum to the meter's bar length.  Degree tokens use the engine notation
(``1``, ``b3``, ``5-``); rest tokens are ``r:beats``.  A section rule picks a
cell (``motif`` or ``answer``), where it plays (``all``, ``instrumental``,
``line_ends``, ``line_heads`` or ``none``), and its density (1-4): how many
eligible bars in each four-bar block (``all``/``instrumental``) or consecutive
bars at each line edge (``line_ends``/``line_heads``).  Optional ``rest_bars``
are 1-based bar numbers inside that section to leave as full-bar rests.

Run after ``author_fill.py`` and before ``compile_abc.py``.  Idempotent.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(__file__))
from sketch_melody import MAQAM  # noqa: E402

TOKEN_LINE = re.compile(r"^@([^:\s]+):")


class InsError(Exception):
    pass


def parse_meter(text):
    m = re.match(r"^(\d+)/(\d+)$", str(text or "").strip())
    if not m or int(m.group(1)) <= 0 or int(m.group(2)) <= 0:
        raise InsError("bad meter %r; accepted: N/D, for example 4/4" % text)
    return int(m.group(1)) * 4 / int(m.group(2))


def bar_beats(meter):
    beats = Fraction(meter).limit_denominator(64) if isinstance(meter, str) else Fraction(str(meter)).limit_denominator(64)
    return beats


def parse_cell(value, name, maqam, meter_beats):
    if isinstance(value, str):
        raw_bars = value.split("|")
    elif isinstance(value, list) and value:
        raw_bars = []
        for item in value:
            if not isinstance(item, str):
                raise InsError("cell %r must be a list of bar strings" % name)
            raw_bars.extend(item.split("|"))
    else:
        raise InsError(
            "cell %r must be one or more bar strings (list or '|'-separated)" % name)
    bars = [b.strip() for b in raw_bars]
    if not bars or any(not b for b in bars):
        raise InsError("cell %r has an empty bar" % name)
    allowed = set(MAQAM.get(maqam, []))
    out = []
    for bi, text in enumerate(bars, 1):
        tokens = text.split()
        total = Fraction(0)
        for token in tokens:
            if token == "rest":
                raise InsError(
                    "cell %r bar %d: use r:<beats> for a partial rest, not "
                    "'rest' inside a cell" % (name, bi))
            if ":" not in token:
                raise InsError(
                    "cell %r bar %d: token %r needs degree:beats"
                    % (name, bi, token))
            degree, dur_text = token.split(":", 1)
            try:
                dur = Fraction(dur_text)
            except (ValueError, ZeroDivisionError):
                raise InsError(
                    "cell %r bar %d: bad duration %r in %r"
                    % (name, bi, dur_text, token))
            if dur <= 0:
                raise InsError(
                    "cell %r bar %d: duration must be positive in %r"
                    % (name, bi, token))
            if degree != "r":
                base = degree.rstrip("+-")
                if not base or base not in allowed:
                    raise InsError(
                        "cell %r bar %d: degree %r is outside maqam %s "
                        "(allowed: %s)" % (
                            name, bi, degree, maqam,
                            ", ".join(MAQAM.get(maqam, []))))
            total += dur
        if total != meter_beats:
            raise InsError(
                "cell %r bar %d sums to %s beats, meter needs %s"
                % (name, bi, total, meter_beats))
        out.append(" ".join(tokens))
    return out


def line_groups(bars):
    groups = {}
    order = []
    for i, bar in enumerate(bars):
        syl = str(bar.get("syl") or "")
        m = TOKEN_LINE.match(syl)
        if not m:
            continue
        lid = m.group(1)
        if lid not in groups:
            groups[lid] = []
            order.append(lid)
        groups[lid].append(i)
    return [groups[lid] for lid in order]


def select_bars(rule, bars):
    on = rule["on"]
    density = int(rule["density"])
    n = len(bars)
    if on == "none":
        return []
    if on == "all":
        eligible = list(range(n))
        blocks = {}
        for i in eligible:
            blocks.setdefault(i // 4, []).append(i)
        chosen = []
        for key in sorted(blocks):
            chosen.extend(blocks[key][:density])
        return chosen
    if on == "instrumental":
        eligible = [i for i, b in enumerate(bars)
                    if not TOKEN_LINE.match(str(b.get("syl") or ""))]
        blocks = {}
        for i in eligible:
            blocks.setdefault(i // 4, []).append(i)
        chosen = []
        for key in sorted(blocks):
            chosen.extend(blocks[key][:density])
        return chosen
    if on == "line_ends":
        chosen = []
        for group in line_groups(bars):
            chosen.extend(group[-density:])
        return chosen
    if on == "line_heads":
        chosen = []
        for group in line_groups(bars):
            chosen.extend(group[:density])
        return chosen
    raise InsError("unknown 'on' %r; accepted: all, instrumental, line_ends, "
                   "line_heads, none" % on)


def section_rules(entry, sid):
    if isinstance(entry, dict):
        rules = [entry]
    elif isinstance(entry, list) and entry and all(isinstance(x, dict) for x in entry):
        rules = entry
    else:
        raise InsError(
            "section %r needs a rule object or a non-empty list of rule "
            "objects with cell, on and density" % sid)
    return rules


def validate_spec(spec, sk, maqam, meter_beats):
    if not isinstance(spec, dict):
        raise InsError("ins.json must be a JSON object")
    if spec.get("schema") != "ins/1":
        raise InsError(
            "ins.json schema must be 'ins/1', got %r" % spec.get("schema"))
    if "motif" not in spec:
        raise InsError("ins.json is missing required cell 'motif'")
    if "answer" not in spec:
        raise InsError("ins.json is missing required cell 'answer'")
    cells = {
        "motif": parse_cell(spec["motif"], "motif", maqam, meter_beats),
        "answer": parse_cell(spec["answer"], "answer", maqam, meter_beats),
    }
    smap = spec.get("sections")
    if not isinstance(smap, dict):
        raise InsError("ins.json needs a 'sections' object with one entry per "
                       "skeleton section")
    known = [s.get("id") for s in sk.get("sections") or []]
    for sid in known:
        if sid not in smap:
            raise InsError(
                "ins.json is missing a choice for section %r; add its cell, "
                "on and density" % sid)
    extra = sorted(set(smap) - set(known))
    if extra:
        raise InsError(
            "ins.json names unknown section(s): %s; skeleton sections are %s"
            % (", ".join(extra), ", ".join(str(x) for x in known)))

    resolved = {}
    for sec in sk.get("sections") or []:
        sid = sec.get("id")
        bars = sec.get("bars") or []
        n = len(bars)
        ins = ["rest"] * n
        for rule in section_rules(smap[sid], sid):
            unknown = sorted(set(rule) - {"cell", "on", "density", "rest_bars"})
            if unknown:
                raise InsError(
                    "section %r rule has unknown key(s): %s; accepted keys: "
                    "cell, on, density, rest_bars"
                    % (sid, ", ".join(unknown)))
            if "cell" not in rule:
                raise InsError("section %r rule is missing 'cell'" % sid)
            if rule["cell"] not in cells:
                raise InsError(
                    "section %r cell %r is unknown; use 'motif' or 'answer'"
                    % (sid, rule["cell"]))
            if "on" not in rule:
                raise InsError(
                    "section %r rule is missing 'on'; accepted: all, "
                    "instrumental, line_ends, line_heads, none" % sid)
            if "density" not in rule:
                raise InsError("section %r rule is missing 'density'" % sid)
            if isinstance(rule["density"], bool) or not isinstance(rule["density"], int) \
                    or not 1 <= rule["density"] <= 4:
                raise InsError(
                    "section %r density must be an integer 1-4" % sid)
            try:
                selected = select_bars(rule, bars)
            except InsError as exc:
                raise InsError("section %r: %s" % (sid, exc))
            cell = cells[rule["cell"]]
            for k, bi in enumerate(selected):
                if 0 <= bi < n:
                    ins[bi] = cell[k % len(cell)]
            rest_bars = rule.get("rest_bars") or []
            if not isinstance(rest_bars, list):
                raise InsError("section %r rest_bars must be a list" % sid)
            for rb in rest_bars:
                if isinstance(rb, bool) or not isinstance(rb, int):
                    raise InsError(
                        "section %r rest_bars must be 1-based bar numbers"
                        % sid)
                if not 1 <= rb <= n:
                    raise InsError(
                        "section %r rest bar %r is outside 1..%d"
                        % (sid, rb, n))
                ins[rb - 1] = "rest"
        if sec.get("kind") == "outro" and n and ins[-1] != "rest":
            raise InsError(
                "section %r final bar %d must be a rest; add %d to rest_bars "
                "or choose 'on': 'none'" % (sid, n, n))
        resolved[sid] = ins
    return resolved


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--song-dir", required=True)
    a = ap.parse_args()
    sd = a.song_dir
    sk_path = os.path.join(sd, "blueprint_skeleton.json")
    fill_path = os.path.join(sd, "fill.json")
    brief_path = os.path.join(sd, "brief.json")
    ins_path = os.path.join(sd, "ins.json")
    if not os.path.isfile(ins_path):
        sys.exit("[ins] missing %s; write the model's motif, answer and "
                 "section map there (schema ins/1), then rerun" % ins_path)
    try:
        sk = json.load(open(sk_path, encoding="utf-8"))
        fill = json.load(open(fill_path, encoding="utf-8"))
        brief = json.load(open(brief_path, encoding="utf-8"))
        spec = json.load(open(ins_path, encoding="utf-8"))
        m = (brief["parameters"].get("maqam") or "kurd").lower()
        if m not in MAQAM:
            raise InsError("unknown maqam %s" % m)
        meter = str(brief["parameters"].get("meter") or "4/4")
        resolved = validate_spec(spec, sk, m, bar_beats(parse_meter(meter)))
    except (OSError, json.JSONDecodeError, KeyError, InsError) as exc:
        sys.exit("[ins] %s" % exc)

    stats = {}
    for sec in sk.get("sections") or []:
        sid = sec.get("id")
        rows = fill.get("fill", {}).get(sid)
        if rows is None:
            continue
        if len(rows) != len(sec.get("bars") or []):
            sys.exit("[ins] section %r fill has %d rows but skeleton has %d "
                     "bars" % (sid, len(rows), len(sec.get("bars") or [])))
        ins = resolved[sid]
        for i, row in enumerate(rows):
            row[1] = ins[i]
        stats[sid] = sum(1 for x in ins if x != "rest")

    json.dump(fill, open(fill_path, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[ins] wrote instrument bars: " + ", ".join(
        "%s %d/%d" % (k, v, len(fill["fill"][k])) for k, v in stats.items()))


if __name__ == "__main__":
    main()
