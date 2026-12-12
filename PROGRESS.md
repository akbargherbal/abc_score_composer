# abc-score-writer 0.3.4: progress

Branch: `release/0.3.4`
Plan: `docs/PLAN_0.3.4.md`
Last updated: 2026-12-12   Tests: 350 passed, 7 skipped, 39 failed
Next: W2b — melisma slots in the plan, so variety does not have to be bought
with long notes. Then W3, the diff.

Suite: source 350 passed, 7 skipped, 39 failed. Every failure names
`abc2midi: NOT FOUND`; the VM has no `abcmidi`. Same red set as 0.3.3, plus 10
new passing tests.

## 0.3.4 — the rhythm plan

- [x] W0 baseline: branch `release/0.3.4`, tag `pre-0.3.4`
- [x] W1 `assets/rhythm_cells.json`, `scripts/rhythm_plan.py`, 10 tests
- [x] W2a `author_fill.py --rhythm --pitch`: the plan owns every duration
- [ ] W2b melisma slots in the plan (split long vowels into two notes)
- [ ] W3 `rhythm_diff.py`: plan versus fill, slot by slot
- [ ] W4 the pack: `trace.jsonl`, real `provenance.json`, `work/` in `zip`
- [ ] W5 docs and contract tests; settle the two "long note" definitions
- [ ] W6 release, owner run, tag

## Why this release exists

The 0.3.3 run passed every gate and still sounded dull. The model chose every
duration by hand from a four-item table: 8% distinct bar rhythms. The research in
`references/v0223_docs.zip` puts the rhythm in code and the pitch in the model.
This release does that.

The 0.3.3 page is archived at `docs/archive/PROGRESS_0.3.3.md`.

## W1 result on the 0.3.3 skeleton

Same skeleton, same lyrics, same 96 sung bars:

| | 0.3.3 hand-written fill | rhythm plan |
|---|---|---|
| distinct bar rhythms | 8 (0.08) | 20 (0.21) |
| notes held ≥1 beat | 70% | 81% |
| notes held ≥1 second at 69 BPM | 5% | 30% |
| held line ends | part | 24 of 24 |

The plan is deterministic and covers every sung bar. `x:…` templates carry one
pitch hole per syllable.

**Variety improved; note length got worse.** That is the honest reading, and it
reverses what I first wrote here. The rhythm plan trades a length problem for a
better bar vocabulary at a bad exchange rate, and the reason is arithmetic.

Two definitions of "long note" were mixed up, and this page mixed them too:

- `measure_targets.py` counts a note long at **one beat** (`LONG_NOTE_BEATS`).
- `craft_checks.py` counts a note long at **one second** (tempo-scaled).
- `references/metrics.md` describes the seconds one.

At 69 BPM those are different numbers: the 0.3.3 score is 70% long by the first
definition and 5% by the second. The 0.3.3 evaluation on the archived page quoted
70% as "a second or more". That was wrong; it was one beat. The real 0.3.3
problem was variety, not length.

## The trade-off this exposes (open, do not "fix" by noise)

Four syllables over four beats can only avoid a long note with `1 1 1 1` — the
bar that produced the monotony. Every other cell needs a note of two beats or
more. So on this grid variety and note length pull against each other, and no
cell library can win both.

The 0.3.3 score escaped it with **more notes than syllables**: 401 notes for 342
syllables, from melisma groups. That is where the 5% came from.

So the plan needs a third lever: split some slots into two short notes at long
vowels, which is also the tarab feature the brief asks for. Without it the
choice is dull-and-long or varied-and-longer.

The owner's ear decides. The numbers are reports, not gates
(`docs/DECISIONS.md`, 2026-12-12).

## Housekeeping

Branch `release/0.3.4`, baseline tag `pre-0.3.4`, release tag `v0.3.4`.
Checkpoints: C1 W1, C2 W2+W3, C3 W4, C4 W6. One commit per item, pushed.
`PROGRESS.md` in the same commit. Resume: fetch, read the git log and this page,
run the suite, continue at `Next`. No force-push, squash or rebase.
