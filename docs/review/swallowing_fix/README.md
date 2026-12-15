# Swallowing rows cut — 2026-12-14

**Owner's permission (2026-12-14 23:01 Tehran):** trim the 18 existing rows of
`docs/review/burhan_parser_diag/old_rows_swallowing.tsv` (11 in the DB: 2501, 2848, 4485, 6483,
6613, 6616, 6652, 6687, 6940, 7936, 8289) that swallow the next narration's translation or a
footnote; cut only the swallowed tail; text stays verbatim; a swallowed narration may become its
own row only with strict evidence.

## Change (`tools/extract_burhan_fa.py`)
`SWALLOW_CUTS`: an explicit list of the 18 rows, keyed by (surah, block_index, num_global,
num_local, SHA-256 prefix of the old text). `apply_swallow_cuts` replaces such a row's text by the
V2 row of the **same narration** only if the V2 text is a strict prefix of the old text; otherwise,
or if any listed row is not found, the extraction stops. So the kept text is the old text's own
beginning, byte for byte; only the tail after it goes. No other row, no alignment, no build_db
check changed.

## Verification
* JSON: 9,646 rows before and after; 9,628 rows byte-identical and in the same order; the 18
  listed rows keep every key except `text`, and each new text is a prefix of the old one
  (`rows.tsv`: chars before/after, the last 200 kept characters, the whole cut tail). Log: +18
  «swallow cut» lines only.
* DB (`build_db --offline`, base = main after the open-items commit): narration_translation:
  0 removed; **11 changed** (exactly the 11 listed DB rows, each new text a prefix of the old);
  **+5** rows that the unchanged content check rejected before and accepts once the foreign tail is
  gone: 4767, 6643, 6720, 6944, 7837. All other tables identical except narration_count
  (fa.burhan 8,648 → 8,653). test_build_db: ALL CHECKS PASSED; test_extract_burhan_fa ok.
* Hand reading, Arabic vs kept Persian, end of text: all 11 changed rows end where their Arabic
  ends (2501 «ابوعبیده بن جراح»; 2848 «…و پاهایشان از خلاف بریده شد ذکر می‌کند»; 4485, 6616 only lose
  the footnote line; 6483 «هرگاه آن آتش خاموش شود»; 6613, 6940 end with the book's own closing
  sentence before «n)»; 6652, 6687, 7936, 8289 end on the last words of the hadith). The 5 new rows,
  start and end: 4767 (Ibn Babawayh, the Jew «راست گفتی ای محمّد», plus the translator's sentence
  «همین حدیث را شیخ مفید در اختصاص، ذکر کرده است» that was already inside the old row), 6643 (Hisham
  b. Salim), 6720 (Ibn Qulawayh, heaven wept 40 days), 6944 (Abu Basir, 20:124–127), 7837 (Abd al-Samad
  b. Bashir; the Arabic data ends «و هو قول الله عز و جل:» and the Persian ends with that verse,
  54:2) — all correct.

## Tails
Two tails are footnotes (4485, 6616). The other tails start a following narration; most of those
narrations already have their own row (2849, 4768, 6484, 6644, 6688, 6721, 6941, 6945, 6975, 7838,
8290). Tails whose narration has no row yet are judged separately (strict check), see
`tails.tsv`: 1531, 1532 (whitelist, their V2 JSON rows) and 7937 (manual pair) added after strict check and hand reading; 1533 rejected by hand; 2502, 6614 fail the strict check.
