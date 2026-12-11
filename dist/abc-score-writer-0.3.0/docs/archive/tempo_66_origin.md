# Origin of the 66 / 110 tempo defaults

Research note. No code or behaviour was changed. The question is where
`TEMPO_DEFAULTS = {"2/4": 66, "4/4": 110}` and `TEMPO_FLOORS = {"2/4": 60,
"4/4": 100}` (`scripts/lyric_duration.py:49-50`) came from, and why 66 was
chosen over the previous default 74 or another value.

Sources searched: the full git history of this repository (`git log -S`,
`git blame`, `git log --follow`), the archived plans, the 0.2.18 audit, the
available Claude export (`claude_chat_session.md`), and the available
`arabmaqamrock` data. The 0.2.15 planning conversation itself is not in the
repository, so the plan is the earliest written record.

## 1. First appearance, and the value before it

As a tempo default, 66 first appears in commit `d33c4c6` ("Kick start
v0215", 2026-12-03) in `docs/PLAN_abc-score-writer_session10.md`, now
`docs/archive/PLAN_v0.2.16.md:54`:

> Tempo defaults **66 (2/4), 110 (4/4)**; a tempo in the brief wins; non-vocal
> bars **≤ 20%** (`share_max`; user decision, replacing an earlier 15%; the
> favourites show 12–19%).

The same day, commit `5ab62d8` ("A1: window() and window constants in
lyric_duration.py") added the constants at `scripts/lyric_duration.py:49-50`:

> `TEMPO_DEFAULTS = {"2/4": 66, "4/4": 110}`
>
> `TEMPO_FLOORS = {"2/4": 60, "4/4": 100}`

Before that, the default was 74 for every meter:
`5ab62d8^:scripts/intake_lyrics.py:239-246` uses `target_defaults["tempo"]`,
and `assets/target_profile.json:112` has `"tempo": 74`. The plan calls it
"the legacy default tempo (74)" (`docs/archive/PLAN_v0.2.16.md:184`). The old
74 had a written basis: "Three of four LoRA files are 2/4 at 70 to 77 BPM"
(`docs/archive/fix_plan_v0.2.5.md:50`) and "2/4, 74 BPM (LoRA median)"
(`docs/archive/progress_v0.2.5.md:34`).

A literal `Q:1/4=66` already existed in the liked fixture `g06.abc` (commit
`6734e62`, 2026-11-30), but nothing links that fixture to the default.

## 2. Stated reason for 66

The only written reason is that the user fixed it. The plan is headed
"STATUS: FINAL. All decisions are taken (section 5)"
(`docs/archive/PLAN_v0.2.16.md:3`), and under "Requirement (user decisions)"
it says:

> Tempo defaults **66 (2/4), 110 (4/4)** ... (`:50-54`)

Later, in section 5:

> 1. **Share vs tempo (2/4):** `share_max` = **20%**; 66 bpm stays. (`:177`)

No derivation is given. The plan's own table shows that 66, 64, 62, 61 and 60
all fit the N=553/112-sung-bar window at 20% share (`:60-69`), so 66 is not
the unique arithmetic solution. Its only tie to a concrete song is the check:

> With S = 119 sung bars (the Hijaz favourite) 66 works at 15% (I = 20, 253 s,
> 14.4%). (`:68`)

The plan never states that the master's score is at 66 BPM. For the specific
choice of 66 over 74, 64, 62, 61 or 60: **no evidence** beyond "user
decision".

## 3. Other numbers and the 60/100 floors

The plan explicitly computes 64, 62, 61 and 60 as alternatives and records
that at the earlier 15% cap "the walk-down ended near 61 bpm"; the resolution
was:

> **Decision: `share_max` = 20%**, so 66 stays ... (`:69`)

It did not adopt 61–64. 74 was not rejected globally: it remains the legacy
default outside the window (`:184`; `assets/target_profile.json:112`), and
`tests/test_lyric_duration.py:120-131`
(`test_brief_tempo_70_fits_and_74_warns`) expects a 74 BPM brief to warn in the
N=553/112-bar window. There is no written record of 74 being tried as the
window default and rejected.

For the floors, the only written basis is the design line:

> Else start from the meter default and walk down **one bpm at a time** (2/4:
> to 60). ... 4/4: default 110, same rule inside 100–119 `[proposal]`. (`:89`)

The plan does not explain why 60 or 100. For 110 there is a corpus
coincidence: "110 BPM on all 177"
(`/content/arabmaqamrock/docs/plans/five-stars-abc-corpus.md:60`), but the
skill documents only call it a user decision.

## 4. Later notes and the keep decision

The only explicit "keep" is in the same plan: "`share_max` = **20%**; 66 bpm
stays" (`docs/archive/PLAN_v0.2.16.md:177`).

0.2.17 changed the window floor fraction, not the tempo values; its plan notes
that the 571-letter auto skeleton's tempo moves 64 → 66 as a side effect
(`docs/archive/PLAN_v0.2.17.md:13,58`). `CHANGELOG.md:178-180` and
`README.md:75` still document 66, and no commit through 0.2.18 changes it.

The later problem notes are in the 0.2.18 audit:

> Feeding the same lyrics to intake produces a **120-bar, 65 BPM, 221.5 s**
> plan ... The brief contains no BPM. Tempo, sections, bar growth and the
> chord vocabulary are tool defaults, not explicit orders to the agent.
> (`docs/archive/audit_0.2.18_explicit_instructions.md:28-31`)

> The session confirms the default was accepted without evaluation ... it
> never considered another tempo. That is a default being mistaken for a
> brief, not a prohibition. (`:165-167`)

`claude_chat_session.md:507` likewise says "التيمبو يبدأ بطيئاً: يبدأ من 66..."
("the tempo starts slow: it starts at 66..."). But the audit says "Do not edit
the text; the tool default is the issue" (`:162`), and no later commit changes
66 or the 60/100 floors.

## Summary

| Question | Finding |
|---|---|
| First default appearance | `d33c4c6` plan (`docs/archive/PLAN_v0.2.16.md:54`); code in `5ab62d8` (`scripts/lyric_duration.py:49-50`) |
| Previous default | 74 for every meter (`assets/target_profile.json:112`; `5ab62d8^:scripts/intake_lyrics.py:239-246`) |
| Reason for 66 | Recorded only as a user decision; no derivation |
| 74 tried and rejected? | Not as a global default; retained as the legacy path; a 74 brief warns in the window |
| 60 / 100 floors | Stated in the plan's walk-down rule; no derivation |
| Later slow-tempo note | 0.2.18 audit and `claude_chat_session.md:507`; no change made |
