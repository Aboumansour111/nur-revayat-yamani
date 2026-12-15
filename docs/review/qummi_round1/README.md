# fa.qummi — explicit whitelist, round 1 (2026-12-14)

Owner's permission (2026-12-14 22:18 Tehran): the explicit `review_whitelist.tsv` /
`manual_pairs.json` mechanism may be used for Tafsir al-Qummi too. build_db change: 9b98518
(source `qummi`; id = the narration row of the al-Qummi block; same id + surah + SHA-256 prefix of
both texts lock as for al-Burhan; the content check itself is unchanged). Tests: 54cb445.

Review: `review_qummi.py` runs the unchanged strict `check()` of `docs/review/owner_delegated/review.py`
on every fa.qummi JSON row that build_db's content check rejects (138). Arabic = the whole block,
neighbours = 3 blocks before/after in the same surah, ayahs = the block's range.
Result (`qummi_rejected_review.tsv`): 131 fail the strict check; 7 pass, all 7 read by hand
(Arabic and Persian, start, end and paragraph order):

| narration id | surah:ayah | decision | why |
|---|---|---|---|
| 13071 | 19:56–57 | accept | start (angel with cut wing, Idris) and end («سمي إدريس لكثرة دراسته الكتب») match |
| 13198 | 23:1–2 | accept | verse translation + al-Sadiq narration; start and end match |
| 13871 | 44:9 | accept | one sentence, matches |
| 13795 | 42:7 | reject | contains the Abu al-Jarud narration on 42:5 («يتفطرن») of block 2 |
| 14009 | 51:7 | reject | ends with the Abu Hamza narration on 51:5–6 of block 1 |
| 14116 | 56:9–10 | reject | lacks the last Arabic narration («ثلة من الأولين حزقيل …») |
| 14167 | 59:1–4 | reject | verse translations run past 59:4 (59:9 «… رستگاران هستند») |

3 rows added to `tools/data/review_whitelist.tsv` (source `qummi`). No manual pairs for al-Qummi yet:
the 692 blocks without any JSON row have no Persian section the extractor could attach (see
`qummi_fa_log.txt`); a verbatim search over the Persian sections like `unaligned_round2/` is the
next step.
