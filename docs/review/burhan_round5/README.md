# al-Burhan round 5: surahs 4, 12, 18, 28, 33 (2026-12-15)

Owner asked (2026-12-15 01:06, «همه رو انجام بده»; 01:09 «هر چی صلاح دیدی با احتیاط انجام بده»)
to pair the remaining narrations of these surahs. Nothing existing was changed; rows are added
only through `tools/data/manual_pairs.json` (id, surah and both hashes checked by build_db).

Method (`dump.py`, `classify.py`, `strict.py`, run against the post-0934570 build):
1. Persian items: the v2 parse of Qaemiyeh vols 2–9 (`extract_burhan_fa.persian_runs(v2=True)`, `clean_fa`).
2. For each run of rowless Arabic narrations, the gap between the Persian items of its paired
   neighbours; only gaps with the same number of unused Persian items as rowless narrations,
   paired in order. 323 candidates.
3. 138 of those are rows already in `burhan_fa.json` that build_db or earlier reviews kept out:
   skipped (earlier decisions stand). 185 new candidates.
4. Strict `owner_delegated/review.py` check: 20 pass, 165 fail (left out).
5. The 20 were read by hand: 19 accepted, 1 rejected (8577: the Arabic source text is cut at
   «الرجس:», the Persian goes on). See `decisions.tsv`.

Result: fa.burhan 8,784 → 8,803. DB diff +19 narration_translation, 0 changed, 0 removed.
test_build_db: ALL CHECKS PASSED.

## Part 2 (2026-12-15 06:57, owner: «اره»)
Of the 165 strict-check failures, 92 fail only on weak signals (chain names not matched or shared
with a neighbour, few shared body words after translation, Arabic body cut at «:»). All 92 read by
hand: 89 accepted, 3 rejected (1990, 5276: Persian has an answer or exchange missing from the Arabic;
8531: start and end disagree). Notes in `decisions.tsv` (5168 keeps the book's own number error
verbatim; 2023, 2531, 8508: the Arabic also holds the next glued verse heading). The other 73 fail on
strong signals (verse quote absent from the Arabic, neighbour words, ratio > 3, glued trailing verse)
and stay out.
Result: fa.burhan 8,803 → 8,892. DB diff +89, 0 changed, 0 removed. test_build_db: ALL CHECKS PASSED.
