# al-Burhan Persian parser diagnosis — 2026-12-14 (after b749f6d)

Question: why do ~1,280 Burhan narrations have a rejected Persian row and ~1,250 none at all,
mostly in surahs 4, 2, 18, 5, 12, 21, 25, 28, 33? Baseline (local rebuild, identical to main
fb5d30e: `extract_burhan_fa.py` output reproduced byte for byte with `cmp`, JSON and log):
10,912 marked Arabic narrations; 8,395 translated, 1,257 with a rejected row, 1,260 without a row.

Inputs: Ghaemiyeh HTML vols 2–9 (`library/download/5995458, …63, …68, …73, …78, …83, …88, …93`),
ThaqalaynTafsirData `ar.burhan` (raw GitHub, 2026-12-14). Example lines below are quoted verbatim
(cut with «…»).

## Causes found

### A. Arabic blocks with only *some* numbers (surahs 3, 4, 6) — fixed (additive)
ThaqalaynTafsirData drops the numbers from surah 4 on («- العياشي …»), but a few blocks keep a
handful. Example: surah 4, block 0 (4:1) has 25 narrations; 23 start with «- », two are numbered:
`2080/ [4]- الحسين بن سعيد …` (18th narration) and `2087/ [11]- وقال علي بن إبراهيم …`
(25th). `arabic_runs` numbered a block by position only when it had *no* numbers, and a missing
number breaks a run, so the 23 unnumbered narrations were never in any run and could never get a
row. Whole corpus: 185 such narrations (4: 140, 6: 16, 3: 7 + a few). The Persian has exactly
this structure: runs of 14 and 11 under the two verse headings (14 + 4 = 18, 14 + 11 = 25).
This is the main reason surah 4 had 202 narrations without a row.

### B. «n)» / «n(» numbering inside a «n.» run (2, 3, 4, 5, 9, 17, 18, 20, 25, 26, 29, …) — fixed (additive)
The translation sometimes writes a narration as `2) …` among `1. …`, `3. …` (vol 3, surah 4:2):
```
1. علی بن ابراهیم در معنی این آیه روایت کرده است که مال یتیم را ظالمانه نخورید …
2) شیبانی در نهج‌البیان در معنای آیه «وَلاَ تَتَبَدَّلُواْ الْخَبِیثَ بِالطَّیِّبِ» از ابن عباس …
3. طبرسی ابوعلی از امام باقر علیه السلام …
```
Only surah 88 on (and 21, 37–39 since 57362b0) accepted «n)», so `2)` was glued to narration 1,
the run read 1, 3, 4, 5 and failed the 1..k check. Surahs 18, 20, 25, 26 use «n)»/«n(» for most
narrations (surah 18: 147 such lines vs 192 «n.»; surah 20: 39 vs 97).

### C. A run starting «1(» (surah 18 mainly) — fixed (additive)
`1(  محمد بن عباس از حسین بن عامر …` — only `1)` started a run.

### D. Footnotes written «n) n- …» / «n) nـ …» (no «[n]») — fixed in the additive parse
`3) 3- تفسیر عیاشی، ج 1، ص 15ـ 17 ، ح 4.` (surah 2), `2) 2ـ اختصاص ص 274.` (surah 18).
`FOOT_LINE` knows only `n) [n] - …`, so these were appended to the narration text as a
«continuation». In the old rows they stay (see *Old rows* below); the additive parse drops them.

### E. Not fixed: genuine differences between book and data (12, 28, 33, 2, 5, 21, 25)
* **More Persian items than Arabic narrations**: surah 4: 806 Persian items vs 701 Arabic;
  12: 203 vs 157; 18: 220 vs 170; 28: 139 vs 118; 33: 224 vs 182. The translation lists
  narrations that the Arabic data merges or lacks (e.g. surah 12 first heading: Persian 41 items
  — including «شیخ ابراهیم بن ابراهیم اوسی …» —, Arabic run 27). Run lengths then never match, and
  content anchors are the only safe alignment (already used, `content_align`).
* **Different heading granularity**: surah 28 Arabic block numbered 1..12 by position = Persian
  runs of 3 + 5 + 4 under three verse headings; surah 12/33 Persian runs of 59 and 64 numbered
  continuously across verse headings while the Arabic restarts. Pairing these by position would
  need splitting at Persian verse headings and exact count equality; not done (see next steps).
* **Surah 21**: the «n)» parse (57362b0) already applies; the remaining 65 without a row lie in
  stretches where Persian and Arabic counts differ (e.g. Arabic runs 10, 12 vs Persian 10, 10, 2, 3).
* Over-splitting: in the surah-4 runs read by hand (Persian runs 2–5, 33 items) every item is a
  real numbered narration starting with a chain or source; the surplus there comes from Arabic
  narrations glued to a verse-heading paragraph (e.g. 4:3 «علي بن إبراهيم …» inside the
  «قوله تعالى» heading item, so the block shows 7 narrations ending with `2100/ [8]-`) and from
  narrations the Arabic data lacks. A full count of over-split items was not made.

## Fix (extract_burhan_fa.py, «V2» additive parse)
`persian_runs(…, v2=True)`: «n)»/«n(» continue a run in every surah (only with the next number),
«1(» starts a run, «n) n- …» footnotes are dropped. `arabic_runs(…, v2=True)` + `infer_mixed()`:
in a block with some numbers each `g/ [l]-` fixes the numbers around it (l−1 … 1 backwards,
l+1 … forwards to the next restart; narrations before the first restart are 1..k); accepted only
if *global − position* is the same for every numbered narration (nothing lost or split in the
Arabic data) and no two numbers contradict; such runs are «positional» (they need a matching
known name, as before). Rows for inferred narrations carry `pos` (place among the block's marked
narrations); `build_db` maps `pos` only to an unnumbered narration («- …»).

`merge_v2_rows`: the old output stays byte for byte and in order; a V2 row is appended after the
old rows of its surah only for a narration that no old row and no `manual_pairs.json` entry
covers, and with a Persian text no old row / manual pair uses (85 V2 rows were skipped for
manual pairs). The V2 alignment runs the existing `align()` (difflib on run lengths + names
checks + content alignment) unchanged. build_db's content check is not touched.

## Result
* JSON rows 9,311 → 9,646 (+335; 88 with `pos`). `cmp`-style check: all 9,311 old rows
  byte-identical and in the same order; no old row after a new one inside a surah
  (`v2_added_rows.tsv`: every added row, its narration id, ayah range and whether it entered the DB).
* DB (`build_db.py --offline`): narration_translation +246, 0 changed, 0 removed; every other table
  identical except `translation_source.narration_count`. 89 new rows rejected by the unchanged
  content check. al-Burhan 8,395 → **8,641** of 10,924.
  Per surah (before → after): 4: 416→509, 18: 91→127, 20: 79→108, 26: 65→82, 25: 69→82,
  3: 366→375, 6: 280→289, 29: 59→66, 2: 983→987, 57: 58→62, others +1…+3.
* Hand-read (Arabic vs Persian, start and end), all correct: 1905 (4:1), 1923 (4:2), 2090 (4:22–31),
  2456 (4:94–99), 2470 (4:101), 2484 (4:102–103), 1619 (3:96–97), 6590 (18:32–43),
  6631 (18:56–82), 6858 (20:10–18), 7839 (26:4), 10811 (62:9–11).

## Old rows that need correcting (reported, NOT changed)
`old_rows_swallowing.tsv`: 18 old rows whose text is their own narration followed by text the V2
parse shows to be the next narration (B) or a footnote (D); 11 are in the DB: 2501 (+«8) در روایت
عمربن صالح …»), 2848, 4485 (+footnote «2) 2- تفسیر عیاشی، ج 2، ص 96، ح 65.»), 6483, 6613,
6616 (+footnote), 6652, 6687, 6940, 7936, 8289. Cutting them at the «n)» is a change of existing
rows and was left for the owner's decision (same shape as the 12 «paren cuts» of 57362b0).

## Next steps (not done)
1. Split Persian runs at verse headings when the numbering continues across them (12, 33) and
   accept only exact count equality with the Arabic runs (+ names checks + content check).
2. Arabic positional blocks spanning several Persian headings (28): allow one Arabic run to match a
   concatenation of consecutive Persian runs with equal total.
3. Decide the 11 swallowing rows above.
