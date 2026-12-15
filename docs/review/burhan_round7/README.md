# al-Burhan round 7: gaps with unequal counts (2026-12-15, owner: «اره»)

Run against the build of 52172f8 (fa.burhan 9,083). Rows added only through `tools/data/manual_pairs.json`.
`extract_*`, `build_db` and its content check unchanged.

- `dump.py` (round 5 gap finder, all surahs): 1,841 rowless al-Burhan narrations. 1,398 sit in gaps
  with equal counts (rounds 5 and 6; mostly already reviewed). 130 gaps (397 narrations) have unequal
  counts between paired neighbours: 196 narrations where the book has fewer Persian items (merges),
  201 where it has more (splits, extra notes). 46 have no unused Persian item at all.
- `r7.py`: inside each of the 130 gaps, every Arabic narration against every unused Persian item with the
  strict `owner_delegated/review.py` check (3,168 pairs, 34 pass).
- `sel.py`: a pair is a candidate only if it passes, or fails on weak signals alone with a distinctive
  chain (at least one shared chain name and more than any neighbour); and only if it is the single
  candidate for that narration AND for that Persian item inside the gap, with gap order kept.
  67 candidates; 20 already decided in earlier reviews skipped; 47 new.
- One-to-one only: a Persian item that covers two narrations, or two Persian items for one narration,
  is never used (no merging or cutting of Persian paragraphs).
- All 47 read by hand (whole Arabic and Persian): 39 accepted, 8 rejected. See `decisions.tsv`.
  Rejected: the Arabic holds a second narration or a glued heading with its gloss (2692, 3567, 8109, 8867),
  the Persian has text missing from the Arabic (2000, 2435, 7364), another narration (8594).
  Kept verbatim as in the book: name slips (3423, 7014, 7786), translator glosses (4497, 9002).

Result: fa.burhan 9,083 → 9,122. DB diff: narration_translation +39, 0 changed, 0 removed (meta built_utc and
translation_source narration_count only otherwise). test_build_db: ALL CHECKS PASSED.

## Reproduction note (found this round, nothing changed)
A fresh `extract_burhan_fa.py` run gives 9,634 rows, not the committed 9,650: 16 unnumbered V2 rows
(surah 4: 15, surah 6: 1) are missing. Cause: `merge_v2_rows` skips narrations and texts that already have a
manual pair, and rounds 5/6 added manual pairs for exactly those 16 (same Persian text; all 16 are in the
DB). With `manual_pairs.json` of 0934570 the run reproduces `burhan_fa.json` byte for byte (`cmp`).
So reproduce the extractor against the manual pairs of the commit that last wrote `burhan_fa.json`.

## Part 2 (2026-12-15 08:40, owner: «ادامه بده»)
The candidates part 1 left out: 9 non-unique pairs and one gap whose unique picks broke the order
(surah 21, gap of 28 Arabic / 24 Persian). Two (6129, 6683) were decided in earlier reviews and skipped.
All the rest read by hand, pair by pair, with whole texts: 13 accepted (5183, 7087, 7089, 7091, 7097,
7098, 7103, 7104, 7105, 7106, 7107, 7109, 7111), each Persian item used once. Rejected: 2670 (the Arabic
holds two narrations, the Persian has them as two items), 7082 (another narration), and the cross pairs
listed in `decisions.tsv`.
Result: fa.burhan 9,122 → 9,135. DB diff: narration_translation +13, 0 changed, 0 removed.
