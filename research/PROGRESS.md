# Research progress: retract wrong reference and redo on Antara (982e3dca)

Branch: `research`
Plan: `research/PLAN_reference_error.md`
Last updated: 2026-12-18
Tests: 642 passed, 7 skipped, 33 subtests passed (160.79 s, no code changes)
Last finished: W3 — stored and verified the two matching packages
Next: W4 — judge the two matching packages against y and publish findings

## Workstreams

- [x] W0 — freeze source identity and baseline
- [x] W1 — retract the study and add the identity guard
- [x] W2 — rebuild the matching paste input
- [x] W3 — matching candidate packages received (DeepSeek, Nvidia Ultra)
- [ ] W4 — judge matching packages and publish findings
- [ ] W5 — close session and hand off

Owner decisions: reference stays at
`research/compare_v0.3.13/samples/y/kurd_982e3dca.abc`; owner reruns both
model sessions on the correct Antara words.

W3 note: owner delivered `/content/case_study/{ds_l_02,nultra_02}.zip`. Copied to `research/redo_982e3dca/samples/{deepseek,nvidia_ultra}/out.zip`; both carry the unchanged 28-line lyrics (sha256 `f9195e58...`) and strict-validate clean. Owner corrected the Nvidia model label to Ultra (not Super).
