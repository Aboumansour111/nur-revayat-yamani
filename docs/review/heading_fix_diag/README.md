# Parser heading fix — diagnosis only (NOT applied), 2026-12-14

Owner delegated the choice (2026-12-14 23:43 «فرق نمیکنه، خودت تصمیم بگیر»). Because this fix changes
existing rows, it was only measured; nothing in `tools/`, `tools/data/` or the DB changed.

Fix tested (`exp_extract_heading.py` = `extract_burhan_fa.py` + `_abridged_heading`): a line holding
«...» (or «…») and ≥3 Arabic diacritics, whose next non-footnote line is a verse heading, also counts as a
verse heading and ends the narration. Today such an abridged heading («وَإِذَا لَقُواْ ... یَعْمَهُونَ») is
glued to the end of the previous narration's Persian. In the experiment the SWALLOW_CUTS check was made
non-fatal (row 20/25/7062 is already cut by the new rule).

## burhan_fa.json (experiment vs committed)
9,650 → 9,671 rows; 680 rows changed (676 are the same text minus the glued heading), 5 removed
(surahs 4 ×2, 16, 40, 49), 26 added; order of common rows not kept. Lists: `json_diff.json`.

## DB fa.burhan (experiment vs main 8,667)
Blacklist rows 7113 and 10332 and manual pairs 7113 and 6686 no longer match their hashes and had to be
dropped for the experimental build only.
* matched 8,667 → 8,811 (net +144); 158 added, 14 removed, 406 changed (402 tail cut, 4 other: 6940, 7113, 7689, 11394);
* 10332 comes back (old wrong pairing, blacklisted today) — the blacklist would need new hashes;
* removed 14 (979, 1034, 2461, 2517, 2543, 6605, 7131, 7272, 7533, 7544, 9838, 9865, 10072, 10074) are not whitelist
  or manual rows: they now fail the content check or align differently. Lists: `db_diff.json`.

## What applying it would need
1. owner's explicit permission (changes ~400 existing rows, removes 14);
2. re-hash blacklist 7113/10332 and manual pairs 7113/6686 (or re-read them);
3. strict check + hand reading of the 158 added and 14 removed, plus a sample of the 402 tail cuts;
4. the usual cmp / build_db / DB diff / test_build_db.
