# Open items, round 2 — 2026-12-14 (owner-delegated decision)

The seven al-Burhan narrations left «not added» in `docs/review/open_items_round1/` because the strict
`review.py check()` failed although the Persian paragraph was the right one:
**9258, 11651, 11949, 11950, 11953, 11995, 11997**.

Owner's decision, 2026-12-14 23:43: «فرق نمیکنه، خودت تصمیم بگیر» (decision delegated).
Decision: add all seven as `tools/data/manual_pairs.json` rows (id, surah and both SHA-256 prefixes locked).

Why the check fails (the check itself is unchanged):
* 9258, 11651: chain is only «علی بن ابراهیم», which a neighbour shares (1 vs 1);
* 11995, 11997: no chain names (only the Imam), equal to a neighbour;
* 11949, 11950, 11953: few shared body words, because the body is translated and the names sit in
  the source references (tafsir al-Khargushi, al-Tha'labi, Tarikh al-Tabari, Abu Rafi').

Method: the candidate texts are exactly the round-1 candidates (`open_items_round1/tools/cands.py`,
re-run against Qaemiyeh HTML V7 and V9; 9181, 9257, 11951 reproduce the committed rows byte for byte).
Each Arabic narration and its Persian were read in full by hand: same narration, start and end agree,
nothing missing. One note: 11995's Persian ends with the book's own «سپس همان حدیث را تا به آخر ذکر
کرده است», which the Arabic data does not carry; kept verbatim.

Not touched: build_db, its content check, `_content_tokens`, 8459, the parser heading fix, any existing row.

DB diff (base = main): narration_translation +7, 0 changed, 0 removed; prior rows identical and in order;
`translation_source.narration_count` fa.burhan 8,660 → 8,667; only other change `meta.built_utc`.
`test_build_db`: ALL CHECKS PASSED.
