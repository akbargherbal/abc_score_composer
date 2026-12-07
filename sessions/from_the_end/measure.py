#!/usr/bin/env python3
"""Facilitator-side measurement for the from_the_end session.

Wraps the skill's own inspector (validate_and_inspect.py --json) and adds the
two bar-level numbers MAP.md reports: whole-song distinct bar rhythms and
non-vocal share.  No thresholds, no repair orders.
"""
import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / ".opencode" / "skills" / "abc-score-writer"
if not SKILL.is_dir():          # repo checkout: the skill lives at the root
    SKILL = ROOT
sys.path.insert(0, str(SKILL / "scripts"))

from abc_common import parse_abc, bar_has_notes  # noqa: E402
from craft_checks import _rhythm  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("abc")
    ap.add_argument("--report")
    ap.add_argument("--validation")
    ap.add_argument("--out")
    args = ap.parse_args()

    cmd = [sys.executable, str(SKILL / "scripts" / "validate_and_inspect.py"),
           args.abc, "--json"]
    if args.report:
        cmd += ["--report", args.report]
    if args.validation:
        cmd += ["--validation", args.validation]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    try:
        insp = json.loads(proc.stdout)
    except json.JSONDecodeError:
        print(proc.stdout, file=sys.stderr)
        print(proc.stderr, file=sys.stderr)
        return 2

    parsed = parse_abc(args.abc)
    v_bars = parsed["voices"].get("Vocal") or []
    sung = [b for b in v_bars if bar_has_notes(b)]
    patterns = [_rhythm(b) for b in sung]
    counts = Counter(patterns)
    dominant, dom_n = counts.most_common(1)[0] if counts else ((), 0)
    distinct = len(counts)
    inst_only = sum(1 for b in v_bars if not bar_has_notes(b))

    m = {
        "abc": args.abc,
        "ok": insp.get("ok"),
        "errors": insp.get("errors"),
        "tempo": insp.get("tempo"),
        "bars": insp.get("bars"),
        "repeat": round(insp.get("repeat_ratio") or 0, 3),
        "step": round(insp.get("step_ratio") or 0, 3),
        "longest_run_s": (insp.get("longest_vocal_run") or {}).get("seconds"),
        "rest": round(insp.get("rest_ratio") or 0, 3),
        "ins_under_vocal": round(insp.get("ins_under_vocal") or 0, 3),
        "ins_active_ratio": round(insp.get("ins_active_ratio") or 0, 3),
        "distinct_bar_rhythms": distinct,
        "dominant_bar_rhythm_n": dom_n,
        "dominant_bar_rhythm_share": round(dom_n / len(sung), 3) if sung else None,
        "vocal_bars": len(sung),
        "non_vocal_bars": inst_only,
        "non_vocal_share": round(inst_only / len(v_bars), 3) if v_bars else None,
        "duration_s": (insp.get("duration") or {}).get("seconds"),
        "notes_per_syllable": (insp.get("melisma") or {}).get("notes_per_syllable"),
        "chorus_lift": insp.get("chorus_lift"),
    }
    text = json.dumps(m, ensure_ascii=False, indent=2)
    print(text)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
