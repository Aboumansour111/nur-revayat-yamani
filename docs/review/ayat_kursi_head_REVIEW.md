# «فضیلت آیة الکرسی» heading in V2 — review (2026-12-14)

V2 line 5307 «فضیلت آیة الکرسی» is a short virtue heading of a verse inside the commentary
of surah 2 (after 2:255–257). FADL_HEAD took it for the start of a surah's virtue section,
set surah = None and dropped every following narration of V2 (the rest of surah 2,
2:256 to the end; Persian items of surah 2: 1,126 → 1,288).

Fix: inside a surah, a FADL_HEAD line without «سوره» only ends the current narration. Across
V2–V9 the only such body line is V2:5307 (V2:205 is the table of contents, before the body).

Result (JSON): 9,146 → 9,311 rows (+165, surah 2 only), 0 removed, all earlier rows byte
for byte and in order except one: 1550 (narration id 1336). Old text was an Ali b. Ibrahim
item on «لا إکراه فی الدین» paired with an Ibn Shahrashub narration (wrong; rejected by the
content check, not in the DB). New text is the matching Ibn Shahrashub / al-Wahidi /
Ikrima / Ibn Abbas narration (the last revealed verse) → correction, now in the DB.

DB (local, --offline): al-Burhan matched 7,602 → 7,724 (+122, surah 2: 778 → 900),
0 changed, 0 removed (`ayat_kursi_head_db_diff.tsv`). Whitelist 304, blacklist 5, manual 12
unchanged. Manual check: id 1336 and a random sample of 10 added rows (seed 20261215: ids
1208, 1240, 1253, 1257, 1283, 1286, 1291, 1292, 1318, 1368) — all correct; 1257 and 1286
end with an attached next verse heading (accepted class).
