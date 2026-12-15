# Round 2 of the delegated review of rejected al-Burhan rows — 2026-12-14

Owner (21:44): «همه رو انجام بده». Same method as the first delegated review (owner_delegated/,
owner: «نمیخواد، خودت همه رو تست کن»); `build_db` content check NOT changed.

- Input: every fa.burhan JSON row (after 1297c8d) that maps to a narration but is left out by the
  content check and is not on the whitelist/blacklist: **1,591** narrations (first mapped row each).
- Step 1, automatic: `docs/review/owner_delegated/review.py` `check()` unchanged (chain names, body
  words, neighbour words at start/end, Arabic quotes, numbers, length ratio 0.5–3, Arabic without body,
  trailing/cut verse). Pass: 328.
- Step 2, manual: start and end of Arabic and Persian read side by side for all 328.
  Rejected: the 4 rows already rejected by hand in round 1 (1733, 5246, 9669, 9992) and 13 new ones
  whose end does not match (2349, 2813, 3346, 4420, 4767, 5435, 6226, 6677, 8582, 8871, 8991, 9533, 10164).
- Accepted: **311**, appended to `tools/data/review_whitelist.tsv` (id, surah, SHA-256 prefix of both texts).
  No text edited or cut. Decisions and reasons for all 1,591: `rejected_round2_review.tsv`.
- DB diff (local offline build vs. 1297c8d): narration_translation +311, 0 changed, 0 removed, all in the
  whitelist; every other table identical. fa.burhan matched 7,724 → 8,035. test_build_db: ALL CHECKS PASSED.
