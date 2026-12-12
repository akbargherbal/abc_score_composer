# abc-score-writer 0.3.4: progress

Branch: `release/0.3.4`
Plan: `docs/PLAN_0.3.4.md`
Last updated: 2026-12-12   Tests: 350 passed, 7 skipped, 39 failed
Next: W2 — `author_fill.py --rhythm --pitch`, then `compile_abc.py
--check-rhythm`.

Suite: source 350 passed, 7 skipped, 39 failed. Every failure names
`abc2midi: NOT FOUND`; the VM has no `abcmidi`. Same red set as 0.3.3, plus 10
new passing tests.

## 0.3.4 — the rhythm plan

- [x] W0 baseline: branch `release/0.3.4`, tag `pre-0.3.4`
- [x] W1 `assets/rhythm_cells.json`, `scripts/rhythm_plan.py`, 10 tests
- [ ] W2 pitch-only authoring: `author_fill.py --rhythm --pitch`, `--check-rhythm`
- [ ] W3 `rhythm_diff.py`: plan versus fill, slot by slot
- [ ] W4 the pack: `trace.jsonl`, real `provenance.json`, `work/` in `zip`
- [ ] W5 docs and contract tests
- [ ] W6 release, owner run, tag

## Why this release exists

The 0.3.3 run passed every gate and still sounded dull. The model chose every
duration by hand from a four-item table: 8% distinct bar rhythms, 70% of notes
held a second or more. The research in `references/v0223_docs.zip` puts the
rhythm in code and the pitch in the model. This release does that.

The 0.3.3 page is archived at `docs/archive/PROGRESS_0.3.3.md`.

## W1 result on the 0.3.3 skeleton

Same skeleton, same lyrics, same 96 sung bars:

| | 0.3.3 hand-written fill | rhythm plan |
|---|---|---|
| distinct bar rhythms | 8 (0.08) | 20 (0.21) |
| notes held ≥1 s at 69 BPM | 70% | 30% |
| held line ends | part | 24 of 24 |

The plan is deterministic and covers every sung bar. `x:…` templates carry one
pitch hole per syllable.

## The trade-off this exposes (open, do not "fix" by noise)

At 69 BPM, a note of a beat or more lasts ≥1 s. A bar holds 3 or 4 syllables
over 4 beats, so a 3-syllable bar cannot avoid one long note: three notes of one
beat sum to 3, not 4. The arithmetic floor is about one long note per
3-syllable bar, near 12% of the song. The 10% ceiling in `metrics.md` is
unreachable at this density without melisma.

Variety and long notes pull against each other on this grid: four slots that all
hold a beat must all be `1` — the bar that produced the 0.3.3 monotony. Every
dotted or syncopated cell buys variety with a longer note.

So 30% long buys 20 distinct cells. Tightening to ~15% would leave one usable
cell for a 4-syllable bar and undo the fix. The owner's ear decides; the numbers
are reports, not gates (`docs/DECISIONS.md`, 2026-12-12).

## Housekeeping

Branch `release/0.3.4`, baseline tag `pre-0.3.4`, release tag `v0.3.4`.
Checkpoints: C1 W1, C2 W2+W3, C3 W4, C4 W6. One commit per item, pushed.
`PROGRESS.md` in the same commit. Resume: fetch, read the git log and this page,
run the suite, continue at `Next`. No force-push, squash or rebase.
