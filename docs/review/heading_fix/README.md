# Glued abridged verse headings — applied 2026-12-15

Owner: «اصلاح سرآیه را اعمال کن» (2026-12-15 00:00). Diagnosis: `docs/review/heading_fix_diag/`.

## Change (tools/extract_burhan_fa.py)
`abridged_heading` / `glued_headings` / `cut_glued_headings`: a line «…...…» with ≥3 Arabic marks whose next
non-footnote line is a verse heading is an abridged verse heading. The parser and the alignment are NOT changed
(the diag showed that changing the parser re-aligns runs and gives wrong pairs, e.g. 7113, 7689, 11394).
Instead a last tail pass cuts such a heading only where it ends a row's text. Result in burhan_fa.json:
same 9,650 rows, same keys, same order; 683 rows shortened, each new text a prefix of the old (cut 68–185 chars,
all checked to be verse headings). Known leftover: one surah-18 row keeps a stray «1)» before the cut (old artifact).

## Lists
* review_blacklist.tsv: 7113 and 10332 re-hashed (same wrong rows, shortened); 84 new rows held back
  (pass build_db's check only after the cut, but fail the strict review.py check; not read by hand): `held_back.tsv`.
* review_whitelist.tsv: 2517, 9838, 10072 (passed build_db only with the glued heading; cut text passes the
  strict check; start/end read by hand).

## DB effect (base = main, fa.burhan 8,667)
fa.burhan **8,714** (+55 new, all passing the strict check; 3 sampled by hand: 2612, 4373, 5399).
409 rows changed, every one a tail cut of the old text. 8 removed: 979, 1034, 7131, 7272, 7533, 7544, 9865,
11394 — each passed build_db only because of the next verse's glued heading and fails the strict check
(chain names do not match, or text longer than the Arabic): not reliable pairs.
narration, tafsir_block, ayah, surah tables identical. test_build_db: ALL CHECKS PASSED.

## Round 2 (2026-12-15, owner: «برو»): the 84 held-back rows read by hand
Arabic and Persian start and end of all 84 were read. 70 are the right narration and were taken off the
blacklist (they pass build_db's own check). 14 stay blacklisted with a reason: 224, 2948, 3308, 7148, 7709,
8166, 8555, 8804, 9711, 10408, 10459, 10793, 10918, 11317 (wrong narration, footnote text inside, partial,
or Arabic data without a body / cut before a verse so the Persian cannot be checked). Decisions per row:
`held_back.tsv`. DB diff vs 68c43bb: +70, 0 changed, 0 removed; fa.burhan 8,714 → **8,784**; test_build_db ALL CHECKS PASSED.
