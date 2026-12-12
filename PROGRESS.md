# abc-score-writer 0.3.4: progress

Branch: `release/0.3.4`
Plan: `docs/PLAN_0.3.4.md`
Last updated: 2026-12-12   Tests: 350 passed, 7 skipped, 39 failed
Next: W7 — docs, tests, `VERSION` 0.3.4, the release build, and one owner run on the same lyric.

Suite: source 350 passed, 7 skipped, 39 failed. Every failure names
`abc2midi: NOT FOUND`; the VM has no `abcmidi`. Same red set as 0.3.3.

## 0.3.4 — words, time, a vocabulary of rhythms

- [x] W0 baseline: branch `release/0.3.4`, tag `pre-0.3.4`
- [x] W1 `song_budget.py`: letters → natural → ceiling → bars
- [x] W2 the brief carries the ceiling; `check-brief` enforces the inequality
- [x] W3 rhythm vocabulary built from the phrase bank; `rhythm_menu.py`
- [x] W4 `duration_over` at compile; intake reports the real overrun
- [x] W5 one long-note definition; one report for the eyes
- [x] W6 the pack: `15_trace.jsonl`, `16_work/`, ledger checked
- [ ] W7 docs, tests, release, owner run, tag

## Why this release exists

The 0.3.3 run passed every gate and still sounded boring. Three causes:

1. **Words spread thin.** 342 syllables over 379 s is one syllable every 1.1 s.
2. **Nothing knew the limit.** 507 Arabic letters give a natural length of 188 s
   and a ceiling of 265 s. The brief asked 270–420 s. No step compared them, and
   `duration.over` was typed as `0` rather than measured.
3. **No rhythm examples.** 63 real bar rhythms sit in `assets/phrase_bank.json`
   and were never offered. The model invented four shapes and used them 108
   times.

The archived 0.3.3 page is `docs/archive/PROGRESS_0.3.3.md`.

## Built, measured, then dropped

An earlier 0.3.4 attempt had code assign a duration to every bar, from a
hand-made cell library. Measured on the 0.3.3 skeleton: 20 distinct bar rhythms
(was 8), and 30% of notes over a second (was 5%). It bought variety with longer
notes, and it took phrasing away from the composer. Both the cell library and
the assign-every-duration mode are dropped; the vocabulary will come from the
corpus instead. Commits `46b3b7f` and `0565462` are superseded.

## Finding worth keeping: two meanings of "long note"

- `measure_targets.py` counts long at **one beat**.
- `craft_checks.py` counts long at **one second**, scaled by tempo.
- `references/metrics.md` describes the seconds one.

At 69 BPM these differ widely: the 0.3.3 score is 70% long by beats and 5% by
seconds. W5 keeps one definition.

## Housekeeping

Branch `release/0.3.4`, baseline tag `pre-0.3.4`, release tag `v0.3.4`.
Checkpoints: C1 W1+W2, C2 W3, C3 W4+W5, C4 W6, C5 W7. One commit per item,
pushed. `PROGRESS.md` in the same commit. Resume: fetch, read the git log and
this page, run the suite, continue at `Next`. No force-push, squash or rebase.
