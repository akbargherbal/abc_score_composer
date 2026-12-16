# abc-score-writer 0.3.10: progress

Branch: `release/0.3.10`
Plan: `docs/archive/PLAN_0.3.10.md`
Last updated: 2026-12-16   Tests: 575 passed, 7 skipped without `abc2midi`;
578 passed, 4 skipped with `abc2midi` 4.88; extracted source zip 568 passed,
14 skipped; 20 subtests passed in each run
Last: W5 docs, release build, E2E, artifacts.
Next: owner live run, then tag `v0.3.10`.

The 0.3.9 page is `docs/archive/PROGRESS_0.3.9.md`.

## 0.3.10 — the words own the line

- [x] W0 baseline: `pre-0.3.10`, branch, bug report, suite
- [x] W1 the room table owns the clock
- [x] W2 the scan owns the form plan and intake
- [x] W3 the line plan and fill use the same box
- [x] W4 the read-back shows the leftover
- [x] W5 docs, release build, E2E, artifacts
- [ ] owner run
- [ ] tag `v0.3.10`

## Why this release exists

The v0.3.7 run fixed the tempo, found the lyric too long for the ceiling, and
cut every line from 5 bars to 4. The words then stopped short of a box set
before they were written. The leftover was counted as breathing and the owner
heard hurried and stretched words.

0.3.10 makes the scan's bar need the line's floor. The form plan, intake
skeleton and fill helper carry the same per-line bars. The clock is paid with
tempo: the slowest fitting tempo in range is chosen, or the range is widened
with a recorded reason. A short line is refused. The line plan is consumed by
the fill helper. Read-back reports per line syllables, sung beats, box beats
and leftover beats as a mirror, not a gate.
