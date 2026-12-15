# al-Burhan round 6: all other surahs (2026-12-15, owner: «اره»)

Same method as round 5 (`docs/review/burhan_round5/`) for every surah except 4, 12, 18, 28, 33,
run against the post-8cc6388 build. Rows added only through `tools/data/manual_pairs.json`.

- Gap candidates (same count of rowless narrations and unused Persian items between paired
  neighbours): 1,374. 976 are rows already in `burhan_fa.json` kept out by build_db or earlier
  reviews: skipped. 398 new.
- Strict `owner_delegated/review.py` check: 40 pass; 168 fail only on weak signals; 190 fail on
  strong signals and stay out.
- The 208 were read by hand: 191 accepted, 17 rejected (Persian carries text missing from the
  Arabic, or start/end disagree, or full coverage not certain). See `decisions.tsv`.
- Arabic cut at «:» (body or poem missing in the source data) with the Persian going on is
  accepted, as the extractor itself allows (RATIO_TRUNCATED_MAX). Book translation slips
  (an Imam's name, a number) are kept verbatim.

Result: fa.burhan 8,892 → 9,083. DB diff +191, 0 changed, 0 removed. test_build_db: ALL CHECKS PASSED.
