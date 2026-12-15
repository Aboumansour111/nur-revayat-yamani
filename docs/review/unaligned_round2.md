# Unaligned Persian items, round 2 — 2026-12-14 (owner: «همه رو انجام بده»)

Read-only search (`docs/review/unaligned_round2/glob.py`): Persian items of the 8 Qaemiyeh volumes
(`extract_burhan_fa.persian_runs` + `clean_fa`, verbatim, > 40 chars) that are in no burhan_fa.json row,
against every untranslated al-Burhan narration of the same surah, with the unchanged strict
`review.py` `check()` (and ≥ 3 shared content words). Kept only when (a) the Persian passes for
exactly one narration and the narration for exactly one Persian, (b) the pairs of a surah are in the
same order on both sides (longest increasing run): 368 pairs.
Manual read of start and end for all 368: 29 rejected (end not matching, extra sentence, Arabic
cut at a question or at a verse reference): 344, 1099, 1104, 1106, 1713, 1911, 3070, 3683, 4227,
4442, 4443, 5181, 5271, 5381, 6129, 6138, 6586, 6634, 6995, 7090, 7293, 7551, 7741, 8647 (was
blacklisted before; left alone), 9720, 9795, 10159, 10409, 11519.
339 added verbatim to tools/data/manual_pairs.json (id, surah and both hashes pinned).
extract_burhan_fa and build_db unchanged. DB: +339, 0 changed/removed. fa.burhan 8,041 → 8,380.
Decisions: `unaligned_round2_decisions.tsv`.

## Pass 2 (pool = every Persian item, from JSON or not, whose text is not yet in the DB)
27 pairs after the same uniqueness/order rules; read by hand: 15 added
(1112, 1930, 6102, 6312, 6313, 6596, 6987, 8259, 8260, 8764, 8770, 9177, 9779, 9780, 11412);
12 rejected (different chain start, Imam named differently, extra «مثل همین روایت» line, Arabic cut).
