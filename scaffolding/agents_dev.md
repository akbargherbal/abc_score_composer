<!-- abc-score-writer:begin (managed by install.sh; edits inside are replaced) -->
# This is a debug workspace for the skill

This project exists to test the `abc-score-writer` skill. It is not a normal
song workspace, and it is not the skill's source checkout.

- Source checkout: `@SOURCE@`
- Installed copy: `@SKILL_DIR@`
- Source suite: `cd "@SOURCE@" && python3 -m pytest -q`

## Rules

- The installed copy is a build output. A reinstall replaces it. Fix the
  source, then reinstall before testing again.
- Reproduce with a real run. Read the song folder's `trace.jsonl`,
  `status.json` and report files before changing code.
- Do not change a rule to make one fixture pass. Fix the page or the tool, then
  add a test.
- This workspace's `AGENTS.md` is not the template for a user install.
<!-- abc-score-writer:end -->
