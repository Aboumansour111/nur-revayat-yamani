# «n)» numbering in surahs 21, 37, 38, 39 — review (2026-12-14)

The translation numbers the narrations of these surahs «n)» (like vol 9), while the parser
only knew «n.» there, so most narrations were glued into one item (surah 21: 52 Persian
items for 127 Arabic; 39: 43 for 149).

Plain switch (NUM_PAREN for these surahs, tested earlier and again now): +304 JSON rows but
18 earlier rows changed and 4 removed. Read one by one (`paren_21_37_39_rows.tsv`):
- 12 changed rows are a strict prefix of the old text: the old item = this narration + the
  following «n)» narration(s). The cut falls exactly before the next «n)». Correct → applied.
- 6 other changes and 4 removals: 3 removals dropped correct rows (7181, 7182 in the DB;
  7216), 2 changes were wrong too (7213, 9263), 4 changes were right (7132, 9182, 9199, 9228)
  but replace rows of another kind. Not all "more correct" → the plain switch was NOT applied.

Applied instead (`merge_paren_rows` in tools/extract_burhan_fa.py): the «n)» parse runs in
addition to the old one for these 4 surahs; every earlier row stays byte for byte and in
order, except the 12 strict-prefix cuts; rows with a new (block, number) are appended after
the surah's earlier rows. build_db's content check is unchanged and judges every row.

Result: JSON 8,842 → 9,146 rows (+304, 12 cut, 0 removed). DB (local, --offline):
al-Burhan matched 7,347 → 7,602 (+255 added, 5 changed = the cuts that were in the DB,
0 removed; `paren_21_37_39_db_diff.tsv`). Surahs 21/37/38/39 in DB: 11/12/11/0 → 43/76/65/105.
Blacklist (7113) and manual pairs (7079, 7080, 7113) still apply unchanged; whitelist 304.

Manual check: the 5 changed DB rows (end of Persian = end of Arabic; the dropped part starts
with the next «n)»), and a random sample of 12 added rows (seed 20261214: ids 7029, 7046,
7048, 7051, 8954, 8983, 9015, 9028, 9164, 9241, 9248, 9277) — all correct; 8983 ends with an
attached verse (accepted class), 8954's Arabic has no body («… قال:»).

Open (owner): 7132, 9182, 9199 have a correct «n)» translation that was not applied because
the earlier (wrong, rejected) row is kept; could be added later as explicit manual pairs.

## 2026-12-14 (after the owner's «همه رو انجام بده», 21:44)
- 7132 (id 7018) and 9182 (id 9160): their «n)» text added verbatim as manual pairs in
  tools/data/manual_pairs.json (id, surah and both hashes pinned). DB +2, 0 changed/removed.
- 9199 (id 9181): NOT added. Its «n)» text ends with the next verse heading
  («أَفَمَن شَرَحَ اللَّهُ صَدْرَهُ …»), a trailing verse the delegated review always rejects;
  manual pairs are verbatim, so it cannot be cut.
