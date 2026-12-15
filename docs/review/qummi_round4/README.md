# fa.qummi round 4: gap check (2026-12-15, read-only, nothing added)

`gap.py` (run with QURAN_DB = the post-fdc6657 build): translation sections whose unused paragraphs form
exactly one run and that hold exactly one al-Qummi block without a row. Only 12 such sections
(most sections with a rowless block hold two or more, or have no unused paragraph). None passes the
strict check, and all 12 were read by hand: in every one the run starts with the verse translations
(«29 - …», «101 - …») or the commentary sits in the same paragraph as other verses, so no verbatim
paragraph span equals the Arabic alone. 0 accepted. Splitting a paragraph would change the Persian
text and is not done.

Fadail: all 168 extractor rejects were already decided in docs/review/owner_delegated_review.tsv; no new
method applies without changing the extractor.
