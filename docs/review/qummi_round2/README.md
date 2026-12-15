# fa.qummi — verbatim search for blocks without a row, round 2 (2026-12-14, after ff23ad4)

Owner's permission (2026-12-14 22:18 Tehran): whitelist / manual pairs may be used for al-Qummi.
Baseline: `extract_qummi_fa.py` output reproduced byte for byte (`cmp`) from the Ghaemiyeh HTML of
vols 1–5 (`library/download/6008699, 6008744, 6008794, 6008839, 6008889`); local DB: fa.qummi
matched 1,876.

Search (`search_qummi.py`, read-only): candidates are spans of 1–6 consecutive paragraphs of the
translation sections of the same surah (joined exactly as `section_text` joins them) none of whose
paragraphs is in an existing `qummi_fa.json` row: 11,601 spans. Each is tested against every
al-Qummi block of that surah without a translation using the unchanged strict `check()` of
`docs/review/owner_delegated/review.py` (Arabic = the whole block, neighbours = 3 blocks before and
after, ayahs = the block's range). 154 blocks have at least one passing span (`passes.tsv`); 53
have exactly one, and that span passes for no other block.

**The strict check is weak for al-Qummi** (short commentary without chains; shared Quran words are
enough): of the 53, only 16 survive a full hand read. Every one of the 53 was read whole (Arabic and
Persian): `decisions.tsv`. Typical rejections: the span runs on into the next verse's commentary
(belongs to the next block), misses a part of the Arabic, or is a different passage.

Accepted (16, added to `tools/data/manual_pairs.json` as source `qummi`, verbatim span):
12075 (2:184), 12493 (7:24), 12563 (7:201), 12603 (8:73), 12604 (8:75), 13027 (17:102),
13029 (17:106), 13084 (19:90), 13277 (25:25), 13760 (41:3), 13764 (41:8), 14101 (55:31),
14254 (69:32), 14298 (72:21), 14427 (84:6), 14517 (94:8). Two of them (12075, 14517) begin with the
verse line in Arabic script as the book prints it inside the section (not a heading line the
extractor removes); kept, since the span is verbatim and that is how the existing rows quote verses.

Result: DB narration_translation +16 (all fa.qummi), 0 changed, 0 removed; fa.qummi 1,876 →
**1,892** of 2,565; `test_build_db.py`: ALL CHECKS PASSED. extract_qummi_fa, build_db and its
content check are unchanged.

Not done: the 101 blocks with several passing spans (or a span passing for several blocks) — a
choice between nested spans is a judgment call; listed in `passes.tsv` (unique = no).
