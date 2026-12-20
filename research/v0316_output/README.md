# v0.3.16 run packages

Copied here on 2026-12-20 from `/content/v0316_output.zip` so the evidence
sits on the `research` branch.

- `claude_v0316.zip` — Claude Sonnet package (original
  `v0316_claude_01.zip`; 82,891 bytes; sha256
  `e217a12853cb77ca5ef9b9d33bbcb9a050144c779ceaaaecd10bc4f22ee476e3`; inner
  `out.zip` sha256
  `4f885d3b5537c772e72556dfe5c9654d5183e9b84a421f8c133e5e783d44ebcd`).
- `ds_l_v0316.zip` — DeepSeek 4.1 flash package (original
  `v0316_ds_l_01.zip`; 186,215 bytes; sha256
  `45b54335961e09c8f43f9bd82ecf4df811a9f146a96410c70e41518f46213f3f`; inner
  `out.zip` sha256
  `8d02d7d12e006224284684de56751ae19b1b2c053f5f0a39232bad0501b181a4`).
- `nsuper_v0316.zip` — Nemotron Ultra 550B package (original
  `v0316_nsuper_01.zip`; 164,323 bytes; sha256
  `8780f4c88fe2cb9e6f92df61f861574c1f14f8a2745a24475de3c2815b1c74b0`; inner
  `out.zip` sha256
  `7dd69c0d4b51fa29af0952d90b95cf4541b23a8d72e9e763d984069166141253`).
- Reference `y` is unchanged from v0.3.15 and stays at
  `research/v0315_output/REFERENCE/ajam_f9cb7bf5.abc` (sha256
  `70e3475c48e1df9c9da293da9c1ed77b68780750dddf8fc72c8b22cf5280f3cf`) and
  `.txt` (`43aa2f43d30259e9548fa5059bac26e18269fce8926849440630b158ae1401b9`).
  It is a SheetSage2 transcription of a Suno track from the same prompt, style
  and lyrics. It is a direction, not a template; its key spelling, 68% Ajam
  fit and off-tonic ending are likely transcription artifacts.

Each model zip holds the delivered package (ABC, reports, brief/melody/ins
files, feedback, judge page, revision note where present). The three runs used
`skill_version` 0.3.16 (`origin/release/0.3.16`, commit `f9c088c`).

## Same-song check

- All three packages validate `ok: true`, carry the same 44-line Ajam qasida
  and all 429/429 syllables, and close on tonic F.
- DeepSeek's and Nemotron's `16_work/input.txt` are byte-identical to the
  reference `.txt` (`43aa2f43...`).
- Claude `16_work/input.txt` equals its `00_lyrics.txt` (`a8eab53e...`, 2,936
  bytes) — the same file hash as the v0.3.15 Claude package. Its 153 Arabic
  word tokens match the reference after removing tashkeel (one diacritic
  ordering difference, `أَيُّهَا` / `أَيُّهَا`).
- All three `00_lyrics.txt` Arabic token streams match the reference; tags and
  style text differ as expected.

## Measurement caveat

- Side-by-side numbers in `diff_*.md` come from the v0.3.16
  `validate_and_inspect.py --abc2midi none --json --pretty` ("validator"). It
  trims the final native double-rest stop bar, so its bar counts are one less
  than `audit_score.py` (Claude 134 vs 135, DeepSeek 209 vs 210, Nemotron 204
  vs 205), and one less than the form plan for DeepSeek (209 vs 210; the
  Claude and Nemotron form plans match the validator at 134 and 204).
- `audit_score.py` facts are labelled "audit" wherever they appear in
  `research/FACTS_0.3.16.md`. Its bar, rest and gap definitions differ from the
  validator's; never mix the two in one ratio.
- The three judge pages in the packages were review-alone, self-written, with
  no reference and no audio. The compare reports here are new, against the same
  v0.3.15 reference.

## Related files

- `research/FACTS_0.3.16.md` — measurements, package facts, and causes.
- `research/FEEDBACK_0.3.16.md` — three-model feedback intersection.
- `research/v0316_output/diff_claude.md`, `diff_ds.md`, `diff_nsuper.md` —
  compare-mode judge reports against the same reference.
- `research/v0315_output/` and `research/FACTS_0.3.15.md` — the prior run and
  its facts.
