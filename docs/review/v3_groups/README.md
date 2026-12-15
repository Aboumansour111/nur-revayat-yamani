# al-Burhan: run groups with equal totals («V3», additive) — 2026-12-14 (after 5172afc)

Task: next steps 1–2 of `docs/review/burhan_parser_diag/README.md` (surahs 12, 33: split Persian
runs at verse headings; surah 28: one Arabic run = several Persian runs).

Baseline: `extract_burhan_fa.py` output reproduced byte for byte (`cmp` JSON and log) from fresh
Ghaemiyeh HTML vols 2–9 and the ThaqalaynTafsirData cache; local `build_db.py --offline` =
translations.matched 8,656 (= CI / handoff).

## Finding: surahs 12 and 33 have no verse heading inside the long runs
The Persian run of 59 (surah 12, vol 5 lines 2369–2563, «به روایت علی بن ابراهیم بازمی‌گردیم …»
to «عمر بن ابراهیم اوسی …») and the run of 64 in surah 33 are numbered 1…59 / 1…64 **without any
verse heading line between the items**: the translation omits the headings there (the next heading
«ذَلِکَ مِنْ أَنبَاء الْغَیْبِ …» comes after item 59). A split at headings was implemented and
tried: the run lengths stayed exactly the same (no heading to split at), so it was dropped and not
committed. The diagnosis's next step 1 does not apply to these runs; they can only be aligned by
content (already done by `content_align`) or by hand.

## What was done: groups of runs with equal totals (all surahs)
`group_align()`: between two runs that `align()` accepts, where the running totals of the Arabic
and Persian runs meet again, the narrations in between are paired one to one — only when one side
of the group is a single run (1 ↔ N), the group has ≥ 2 narrations, **every** pair passes
`_pair_ok` (names + length ratio) and `names_agree`, and ≥ 1 pair starts with the same known name.
A Persian item that ends with a glued next verse heading (`_trailing_heading`: last «…» quote with
«...») is left out (79 such pairs, logged «v3 pair … skipped»). Rows go through the existing
`merge_v2_rows` (only narrations without any row / manual pair, only unused Persian texts).

22 groups qualify (log «v3 group», e.g. 28: Arabic 12 = Persian 3 + 5 + 4; 58: Arabic 9 + 2 =
Persian 11). Almost all their narrations already had rows from `content_align`; **4 new rows**.

## Result
* JSON 9,646 → 9,650: all 9,646 old rows byte-identical and in order; the 4 new rows come after the
  old rows of their surah (6, 32, 64, 79).
* DB: narration_translation +4 (3229, 8472, 10856, 11440), 0 changed, 0 removed; content check
  untouched. al-Burhan 8,656 → **8,660**. `test_build_db.py`: ALL CHECKS PASSED.
* Hand-read (Arabic vs Persian, start and end): `added_rows.tsv`. 3229 (6:19), 10856 (64:11),
  11440 (79:23–25) match fully. 8472 (32:…): the Arabic «ورواه ابن بابويه …» stops at «سمعته يقول:»
  (body missing in the data); the Persian has the same chain, the body and the book's closing note
  «ابن بابویه، این حدیث را در کتاب بشارات الشیعة نقل کرده است.» — same narration, verbatim.
