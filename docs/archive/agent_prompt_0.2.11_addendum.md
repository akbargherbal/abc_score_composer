# Tracked addendum to the frozen 0.2.9 prompt (0.2.11)

Do not edit `docs/agent_prompt_0.2.9.md`; append this block for any 0.2.11-or-later
arm and label that arm `B1+P11`.

- Leave taste parameters unset unless the brief asks for them. If it does,
  `meta.breath_beats` and `meta.hold_band` belong in the fill/skeleton meta;
  `--cadence-reserve` and `--ins-under-vocal` belong on the intake command.
- A shorter breath is still a real rest: never set `breath_beats` below 0.5,
  and do not shorten a note just to clear a `breath_space` error.
- A reviewer asking for 6-8% held notes needs no edit to the hold ceiling;
  it already sits under the shipped 0.10.
- The long-note flag names its active ceiling. A flagged 12% under the default
  is not a reason to rewrite a bar the reviewer accepts.
