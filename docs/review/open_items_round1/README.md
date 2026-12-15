# Open items, round 1 — 2026-12-14 (after dc5f811)

Scope (handoff task 3): surah 39 narrations 9181 (JSON row 9199) and 9257 (JSON row 9263), and every
al-Burhan narration of vol. 9 still without a translation in surahs 89, 110, 111, 113, 114
(the «89/2, 89/4, 110/5, 111/8–11, 113 ×7, 114 ×1» of earlier notes). In the DB of main these are:
89: 11648, 11651, 11652, 11658; 110: 11941; 111: 11949 (111/7), 11950–11953 (111/8–11);
113: 11992, 11993, 11995–11999; 114: 12011. One neighbour found on the way (9258) is listed too.

Baseline: `extract_burhan_fa.py` re-run on Qaemiyeh HTML V2–V9 + ThaqalaynTafsirData cache;
JSON and log `cmp`-identical to the committed files; `build_db --offline` = main (al-Burhan 8,641).

## Method
For every item the Persian was located in the source HTML (line numbers = `html_to_lines` index
of the volume), the candidate text was built **only from whole source lines** (page-break
continuation lines joined with a space and `clean_fa`, exactly as the extractor does; footnote
lines skipped), or, in one case, from a split at a footnote reference marker «(n)» of the book.
Each candidate was judged by the unchanged strict `docs/review/owner_delegated/review.py check()`
against its narration and neighbours, then start and end were read by hand against the Arabic.
Only candidates that pass are added, as `tools/data/manual_pairs.json` rows (id, surah and both
SHA-256 prefixes locked). Nothing in build_db, its content check or `_content_tokens` changed;
8459 untouched; no existing row changed.

Why the extractor missed them:
* **Glued verse heading** (9181, 11648, 11652): an abridged heading line «…...…» followed by the full
  heading (not by «[…]») is not recognised by `is_verse_heading`, so it was appended to the
  narration. The candidate ends exactly where that heading line starts.
* **Never paired** (9257): the V2 item exists, but narration 9257 already has an old (wrong,
  rejected) JSON row, so V2 skipped it.
* **Unnumbered paragraphs inside one item** (111 «9)»): four narrations written as paragraphs,
  each closed by its own footnote reference (3), (4), (1), (2).
* **Missing number** (113): the book has 1) 2) 3) [no number] 5) 6) 7) 8); the run broke at «5)».

## Result
Added 7: **9181, 9257, 11648, 11652, 11951, 11952, 11999** (`items.tsv`, outcome «added»).
Not added 14 (reasons per row in `items.tsv`):
* strict check fails although the paragraph is the right one (1-name chain «علی بن ابراهیم» or
  no chain, equal to a neighbour; or too few shared body words): 9258, 11651, 11949, 11950, 11953,
  11995, 11997 — would need a whitelist-style owner decision, not a strict pair;
* Arabic data has no body («… قال:») so the check cannot measure it: 11941, 11996, 12011;
* Arabic data abridged / Persian much longer, no verbatim pair: 11658, 11993, 11998;
* 11992 is a chapter title, not a narration.

DB diff (`diff_db.py`, base = main): narration_translation +7, 0 changed, 0 removed; all other
tables identical except `translation_source.narration_count` (8,641 → 8,648). test_build_db:
ALL CHECKS PASSED. `tools/` = the read-only scripts used (paths are the worker's sandbox).
