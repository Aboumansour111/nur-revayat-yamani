#!/usr/bin/env python3
"""Check a quran.db built by tools/build_db.py (stdlib only).

Usage: python3 tools/test_build_db.py [DB] [--cache DIR]
Exit code 0 = all checks passed. Prints stats (sizes, counts).
"""
import argparse
import gzip
import json
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_db  # noqa: E402

failures = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        failures.append(msg)


def one(db, sql, *args):
    return db.execute(sql, args).fetchone()[0]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("db", nargs="?", default=build_db.DEFAULT_OUT)
    ap.add_argument("--cache", default=build_db.DEFAULT_CACHE)
    a = ap.parse_args(argv)
    db = sqlite3.connect(a.db)

    print("structure:")
    # contentless FTS4 tables cannot be validated by integrity_check (SQLite limitation)
    ic = [r[0] for r in db.execute("PRAGMA integrity_check")
          if not r[0].startswith("unable to validate the inverted index for FTS4")]
    check(ic in (["ok"], []), "integrity_check")
    check(one(db, "SELECT COUNT(*) FROM surah") == 114, "exactly 114 surahs")
    check(one(db, "SELECT COUNT(*) FROM ayah") == 6236, "exactly 6236 ayahs")
    check(one(db, "SELECT SUM(ayah_count) FROM surah") == 6236, "sum(surah.ayah_count) = 6236")
    check(one(db, """SELECT COUNT(*) FROM surah s WHERE ayah_count !=
                     (SELECT COUNT(*) FROM ayah a WHERE a.surah_id=s.id)""") == 0,
          "ayah rows per surah match metadata")
    check(one(db, """SELECT COUNT(*) FROM surah s JOIN ayah a ON a.id=s.first_ayah_id
                     WHERE a.surah_id!=s.id OR a.number!=1""") == 0, "surah.first_ayah_id correct")
    check(one(db, "SELECT COUNT(*) FROM surah WHERE revelation NOT IN ('meccan','medinan')") == 0,
          "revelation is meccan/medinan")
    check(one(db, "SELECT COUNT(*) FROM surah WHERE bismillah_prefixed=1") == 112,
          "112 surahs with basmala in ayah 1 text (not 1, 9)")

    print("mushaf pages (Madani, 604):")
    check(one(db, "SELECT MIN(page)||'-'||MAX(page)||'-'||COUNT(DISTINCT page) FROM ayah") == "1-604-604", "pages 1..604, all used")
    check(one(db, "SELECT COUNT(*) FROM ayah WHERE page_end=1") == 604, "exactly one page_end per page")
    check(one(db, "SELECT COUNT(*) FROM ayah a WHERE page_end=1 AND page != (SELECT MAX(page) FROM ayah b WHERE b.id<=a.id)") == 0, "page_end on the page's last ayah")
    check(one(db, "SELECT COUNT(*) FROM ayah WHERE surah_id=1 AND page=1") == 7 and
          one(db, "SELECT page_end FROM ayah WHERE surah_id=1 AND number=7") == 1, "al-Fatiha = page 1, ends at ayah 7")
    check(one(db, "SELECT page FROM ayah WHERE surah_id=2 AND number=1") == 2 and
          one(db, "SELECT page FROM ayah WHERE surah_id=2 AND number=6") == 3, "al-Baqara 1 → page 2, 6 → page 3")
    check(one(db, "SELECT page FROM ayah WHERE id=6236") == 604, "an-Nas on page 604")
    check(one(db, "SELECT COUNT(*) FROM ayah a JOIN ayah b ON b.id=a.id+1 WHERE b.page<a.page OR b.page>a.page+1") == 0, "pages never go back or skip")

    print("ayah_block / tafsir_block:")
    check(one(db, """SELECT COUNT(*) FROM ayah_block ab LEFT JOIN ayah a ON a.id=ab.ayah_id
                     WHERE a.id IS NULL""") == 0, "every ayah_block.ayah_id is a valid ayah")
    check(one(db, """SELECT COUNT(*) FROM ayah_block ab LEFT JOIN tafsir_block b ON b.id=ab.block_id
                     WHERE b.id IS NULL""") == 0, "every ayah_block.block_id is a valid block")
    check(one(db, """SELECT COUNT(*) FROM tafsir_block b WHERE NOT EXISTS
                     (SELECT 1 FROM ayah_block ab WHERE ab.block_id=b.id)""") == 0,
          "every tafsir_block is referenced by >=1 ayah")
    check(one(db, """SELECT COUNT(*) FROM ayah_block ab JOIN ayah a ON a.id=ab.ayah_id
                     JOIN tafsir_block b ON b.id=ab.block_id
                     WHERE a.surah_id!=b.surah_id OR a.number<b.ayah_from OR a.number>b.ayah_to""") == 0,
          "ayah_block rows lie inside block surah and ayah_from..ayah_to")
    check(one(db, """SELECT COUNT(*) FROM tafsir_block b WHERE NOT EXISTS
                     (SELECT 1 FROM narration n WHERE n.block_id=b.id)""") == 0,
          "every block has >=1 narration row")
    check(one(db, """SELECT COUNT(*) FROM narration n LEFT JOIN tafsir_block b ON b.id=n.block_id
                     WHERE b.id IS NULL""") == 0, "every narration points to a valid block")
    check(one(db, "SELECT COUNT(*) FROM narration WHERE TRIM(text)='' OR text LIKE '%<p%' OR text LIKE '%</%'") == 0,
          "no empty narration / no leftover HTML")
    check(one(db, "SELECT COUNT(*) FROM narration WHERE isnad_len<0 OR isnad_len>LENGTH(text)") == 0,
          "isnad_len within text")

    print("against source JSON (cache):")
    blocks = {(r[0], r[1], r[2]): r[3] for r in db.execute(
        "SELECT s.code,b.surah_id,b.block_index,b.id FROM tafsir_block b JOIN tafsir_source s ON s.id=b.source_id")}
    links = set(db.execute("SELECT ayah_id, block_id FROM ayah_block"))
    aid = {(r[0], r[1]): r[2] for r in db.execute("SELECT surah_id, number, id FROM ayah")}
    missing_blocks = missing_links = empty = 0
    for code, *_ in build_db.SOURCES:
        for n in range(1, 115):
            with open(os.path.join(a.cache, code, f"{n}.json"), encoding="utf-8") as f:
                d = json.load(f)
            for bi, h in enumerate(d["blocks"]):
                if not build_db.block_paragraphs(h):
                    empty += 1
                elif (code, n, bi) not in blocks:
                    missing_blocks += 1
            for r in d["ayahs"]:
                bid = blocks.get((code, n, r["block"]))
                if bid is not None and (aid[(n, r["ayah"])], bid) not in links:
                    missing_links += 1
    check(missing_blocks == 0, f"every non-empty JSON block is in DB (empty skipped: {empty})")
    check(missing_links == 0, "every JSON ayah->block reference is in ayah_block")

    print("search (FTS):")
    q = build_db.normalize_search("الحمد لله رب العالمين")
    check(2 in [r[0] for r in db.execute(
        "SELECT rowid FROM ayah_fts WHERE ayah_fts MATCH ?", (f'"{q}"',))], "ayah_fts finds 1:2")
    check(one(db, "SELECT COUNT(*) FROM narration_fts WHERE narration_fts MATCH ?",
              build_db.normalize_search("العياشي")) > 100, "narration_fts finds «العياشي»")

    print("per source:")
    for sid, code, cnt in db.execute("SELECT id, code, narration_count FROM tafsir_source ORDER BY id").fetchall():
        nb = one(db, "SELECT COUNT(*) FROM tafsir_block WHERE source_id=?", sid)
        rows = one(db, "SELECT COUNT(*) FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE source_id=?", sid)
        head = one(db, "SELECT COUNT(*) FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE source_id=? AND kind='heading'", sid)
        numd = one(db, "SELECT COUNT(*) FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE source_id=? AND marker IS NOT NULL", sid)
        srcn = one(db, "SELECT COUNT(*) FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE source_id=? AND source_name IS NOT NULL", sid)
        isn = one(db, "SELECT COUNT(*) FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE source_id=? AND isnad_len>0", sid)
        zero = one(db, "SELECT COUNT(*) FROM tafsir_block WHERE source_id=? AND narration_count=0", sid)
        ayc = one(db, "SELECT COUNT(DISTINCT ab.ayah_id) FROM ayah_block ab JOIN tafsir_block b ON b.id=ab.block_id WHERE source_id=?", sid)
        print(f"  {code}: blocks={nb} narrations={cnt} headings={head} numbered={numd} "
              f"with_source={srcn} isnad_detected={isn} heading_only_blocks={zero} ayahs_covered={ayc}")
        check(cnt > 0 and cnt == rows - head, f"{code}: narration_count consistent")
    check(one(db, "SELECT SUM(narration_count) FROM surah") ==
          one(db, "SELECT SUM(narration_count) FROM tafsir_source"), "surah.narration_count sums match")

    print("surah virtues («فضلها», al-Burhan):")
    with open(build_db.VIRTUES_JSON, encoding="utf-8") as f:
        vj = json.load(f)["surahs"]
    n_json = sum(len(v["items"]) for v in vj.values())
    check(one(db, "SELECT COUNT(*) FROM surah_virtue") == n_json, f"surah_virtue rows = JSON items ({n_json})")
    check(one(db, "SELECT COUNT(*) FROM surah WHERE virtue_count != (SELECT COUNT(*) FROM surah_virtue v WHERE v.surah_id=surah.id)") == 0,
          "surah.virtue_count consistent")
    check(one(db, "SELECT COUNT(*) FROM surah WHERE virtue_count>0") == len(vj), f"{len(vj)} surahs have virtues")
    bad_seq = 0
    for (sid,) in db.execute("SELECT id FROM surah WHERE virtue_count>0").fetchall():
        rows = db.execute("SELECT seq,num_local,num_global FROM surah_virtue WHERE surah_id=? ORDER BY seq", (sid,)).fetchall()
        if [r[0] for r in rows] != list(range(len(rows))) or [r[1] for r in rows] != list(range(1, len(rows) + 1)) \
                or [r[2] for r in rows] != list(range(rows[0][2], rows[0][2] + len(rows))):
            bad_seq += 1
    check(bad_seq == 0, "virtue numbering contiguous per surah (local 1..k, global consecutive)")
    check(one(db, """SELECT COUNT(*) FROM surah_virtue v JOIN narration n ON n.num_global=v.num_global
                     JOIN tafsir_block b ON b.id=n.block_id WHERE b.source_id=1""") == 0,
          "no virtue number duplicates a verse-commentary narration number")
    check(one(db, """SELECT COUNT(*) FROM surah_virtue v WHERE EXISTS (SELECT 1 FROM surah_virtue w
                     WHERE w.surah_id < v.surah_id AND w.num_global >= v.num_global)""") == 0,
          "virtue numbers increase with surah order")
    check([r[0] for r in db.execute("SELECT num_global FROM surah_virtue WHERE surah_id=36 ORDER BY seq")]
          == list(range(8883, 8889)), "Yasin virtues = 8883..8888")
    check(one(db, "SELECT num_global FROM surah_virtue WHERE surah_id=1 AND seq=0") == 222, "al-Fatiha virtues start at 222")
    check(one(db, """SELECT COUNT(*) FROM surah_virtue WHERE TRIM(text)='' OR text LIKE '%<%'
                     OR text LIKE '%البرهان في تفسير القرآن%' OR instr(text,'_____')>0 OR text GLOB '*«[0-9]»*'""") == 0,
          "virtue text: no empty / HTML / page header / footnote leftovers")
    check(one(db, "SELECT COUNT(*) FROM surah_virtue WHERE isnad_len<0 OR isnad_len>LENGTH(text)") == 0,
          "virtue isnad_len within text")
    check(one(db, "SELECT COUNT(*) FROM surah_virtue WHERE text LIKE '%من قرأ%'") > 200,
          "most virtue rows are «من قرأ…» narrations")

    print("Persian translations (fa.burhan):")
    tj = json.load(open(build_db.BURHAN_FA_JSON, encoding="utf-8"))
    nt = one(db, "SELECT COUNT(*) FROM narration_translation WHERE source_id=1")
    check(one(db, "SELECT code FROM translation_source WHERE id=1") == "fa.burhan", "translation source 1 = fa.burhan")
    check(one(db, "SELECT url FROM translation_source WHERE id=1").startswith("https://www.ghaemiyeh.com/"),
          "translation source credits ghaemiyeh.com")
    # build_db keeps a row only when it passes the content check (names/quotes shared with its
    # Arabic narration at least as much as with its neighbours); the rest is left out, never guessed.
    # Owner-verified manual pairs may also attach printed-book slices for narrations that have no
    # burhan_fa.json row at all, so the attached count can exceed the JSON row count by at most
    # the number of burhan manual pairs.
    n_manual_burhan = sum(1 for r in build_db.load_manual_pairs() if r["source"] == "burhan")
    check(0.7 * len(tj["rows"]) <= nt <= len(tj["rows"]) + n_manual_burhan,
          f"most JSON rows attached after content check ({nt}/{len(tj['rows'])} + {n_manual_burhan} manual)")
    # known misaligned positional rows (found by hand) must be rejected; known-good ones kept
    for bad in (2362, 10099):
        check(one(db, f"SELECT COUNT(*) FROM narration_translation WHERE narration_id={bad}") == 0, f"misaligned row {bad} rejected")
    for good in (7949, 9838):
        check(one(db, f"SELECT COUNT(*) FROM narration_translation WHERE narration_id={good}") == 1, f"verified row {good} kept")
    check(one(db, "SELECT narration_count FROM translation_source WHERE id=1") == nt, "translation_source.narration_count")
    check(one(db, """SELECT COUNT(*) FROM narration_translation t LEFT JOIN narration n ON n.id=t.narration_id
                     LEFT JOIN tafsir_block b ON b.id=n.block_id
                     WHERE t.source_id=1 AND (n.id IS NULL OR n.kind!='narration' OR b.source_id!=1)""") == 0,
          "translations attach only to al-Burhan narration rows")
    check(one(db, "SELECT COUNT(*) FROM narration_translation WHERE TRIM(text)='' OR text LIKE '%<%'") == 0,
          "translation text: no empty / HTML")
    f1 = db.execute("""SELECT n.num_global, t.text FROM narration_translation t JOIN narration n ON n.id=t.narration_id
                       JOIN tafsir_block b ON b.id=n.block_id WHERE b.surah_id=1 ORDER BY n.id""").fetchall()
    n1 = one(db, """SELECT COUNT(*) FROM narration n JOIN tafsir_block b ON b.id=n.block_id
                    WHERE b.surah_id=1 AND b.source_id=1 AND n.kind='narration'""")
    check(n1 == 51 and len(f1) >= 40, f"al-Fatiha: ≥40/51 narrations translated after content check ({len(f1)}/{n1})")
    check(bool(f1) and f1[0][0] == 256 and f1[0][1].startswith("علی بن ابراهیم بن هاشم"),
          "al-Fatiha first translation = 256 «علی بن ابراهیم بن هاشم…»")
    # vol 9 (surahs 88-114): «n)» narration numbers + the book's closing chapters
    late = one(db, """SELECT COUNT(*) FROM narration_translation t JOIN narration n ON n.id=t.narration_id
                      JOIN tafsir_block b ON b.id=n.block_id WHERE b.surah_id BETWEEN 88 AND 114""")
    check(late >= 200, f"surahs 88-114: ≥200 translated narrations ({late})")
    j114 = sum(1 for r in tj["rows"] if r["surah"] == 114)
    check(j114 <= 14, f"surah 114 does not swallow the closing chapters «فصل‌های پایانی کتاب» ({j114} JSON rows)")
    jt = {r["text"].strip() for r in tj["rows"]}
    # owner-approved manual pairings (tools/data/manual_pairs*.json) are verbatim too
    jt |= {m["text"] for m in build_db.load_manual_pairs() if m["source"] == "burhan"}
    bad = sum(1 for (t,) in db.execute("SELECT text FROM narration_translation WHERE source_id=1") if t not in jt)
    check(bad == 0, "translation text stored verbatim from burhan_fa.json")

    print("Persian translation of «فضلها» (fa.burhan):")
    vfj = json.load(open(build_db.VIRTUES_FA_JSON, encoding="utf-8"))["rows"]
    # owner's rule 2026-12-15: hand-verified printed virtue rows may also arrive as
    # manual_pairs with source «virtue» (id = surah_virtue.id, same hash checks)
    vman = [m for m in build_db.load_manual_pairs() if m["source"] == "virtue"]
    # machine virtue translations (fa.mt.virtue, source 5) fill only virtues the book could not
    mtvj = []
    if os.path.exists(build_db.MT_VIRTUES_JSON):
        mtvj = json.load(open(build_db.MT_VIRTUES_JSON, encoding="utf-8"))["rows"]
    nv = one(db, "SELECT COUNT(*) FROM surah_virtue_translation")
    check(150 <= nv <= len(vfj) + len(vman) + len(mtvj), f"virtue translations kept after content check ({nv}/{len(vfj)} + {len(vman)} manual + {len(mtvj)} machine)")
    check(one(db, "SELECT COUNT(*) FROM surah_virtue_translation WHERE source_id NOT IN (1,5) OR TRIM(text)='' OR text LIKE '%<%'") == 0,
          "virtue translations: fa.burhan / fa.mt.virtue, no empty / HTML")
    check(one(db, "SELECT code FROM translation_source WHERE id=5") == "fa.mt.virtue", "translation source 5 = fa.mt.virtue")
    check("ماشینی" in one(db, "SELECT via_fa FROM translation_source WHERE id=5"), "fa.mt.virtue labelled machine (app shows the MT label)")
    nmv = one(db, "SELECT COUNT(*) FROM surah_virtue_translation WHERE source_id=5")
    check(nmv == len(mtvj) == one(db, "SELECT narration_count FROM translation_source WHERE id=5"),
          f"fa.mt.virtue: every JSON row stored ({nmv})")
    for r in mtvj:
        row = db.execute("""SELECT v.surah_id, v.text, t.text FROM surah_virtue_translation t
                            JOIN surah_virtue v ON v.id=t.virtue_id
                            WHERE t.source_id=5 AND v.id=?""", (r["narration_id"],)).fetchone()
        check(row is not None and row[2] == r["text"]
              and (row[0], build_db._sha16(row[1])) == (r["surah"], r["arabic_sha256_16"]),
              f"fa.mt.virtue row {r['narration_id']} stored with matching hashes")
    for m in vman:
        row = db.execute("""SELECT v.surah_id, v.text, t.text FROM surah_virtue_translation t
                            JOIN surah_virtue v ON v.id=t.virtue_id
                            WHERE t.source_id=1 AND v.id=?""", (m["narration_id"],)).fetchone()
        check(row is not None and row[2] == m["text"]
              and (row[0], build_db._sha16(row[1]), build_db._sha16(row[2]))
              == (m["surah"], m["arabic_sha256_16"], m["persian_sha256_16"]),
              f"virtue manual pair {m['narration_id']} stored verbatim with matching hashes")
    vt = {r["text"].strip() for r in vfj} | {m["text"] for m in vman}
    check(sum(1 for (t,) in db.execute("SELECT text FROM surah_virtue_translation WHERE source_id=1") if t not in vt) == 0,
          "virtue translation stored verbatim from burhan_virtues_fa.json")
    # the virtue manual-pair path itself: a matching pair is stored, a hash mismatch stops the build
    import sqlite3 as _sq
    _t = _sq.connect(":memory:")
    _t.executescript("CREATE TABLE surah_virtue(id INTEGER PRIMARY KEY, surah_id INT, seq INT, text TEXT);"
                     "CREATE TABLE surah_virtue_translation(virtue_id INT, source_id INT, text TEXT);"
                     "INSERT INTO surah_virtue VALUES(7, 36, 0, 'من قرأ يس كتب الله له');")
    _good = {"source": "virtue", "narration_id": 7, "surah": 36,
             "arabic_sha256_16": build_db._sha16("من قرأ يس كتب الله له"),
             "persian_sha256_16": build_db._sha16("هر که یس بخواند"), "text": "هر که یس بخواند"}
    _st = build_db.load_virtue_translations(_t, None, manual_pairs=[_good])
    check(_st["manual"] == 1 and _t.execute("SELECT text FROM surah_virtue_translation WHERE virtue_id=7").fetchone()[0] == "هر که یس بخواند",
          "virtue manual pair: matching pair stored")
    _bad = dict(_good, narration_id=7, persian_sha256_16="0" * 16)
    _t.execute("DELETE FROM surah_virtue_translation")
    try:
        build_db.load_virtue_translations(_t, None, manual_pairs=[_bad])
        _stopped = False
    except SystemExit:
        _stopped = True
    check(_stopped, "virtue manual pair: hash mismatch stops the build")
    # the fa.mt.virtue path: a matching row is stored under source 5; a virtue that
    # already has a printed translation is refused (machine never replaces printed)
    _t2 = _sq.connect(":memory:")
    _t2.executescript("CREATE TABLE surah_virtue(id INTEGER PRIMARY KEY, surah_id INT, seq INT, text TEXT);"
                      "CREATE TABLE surah_virtue_translation(virtue_id INT, source_id INT, text TEXT);"
                      "CREATE TABLE translation_source(id INT, code TEXT, tafsir_source_id INT, title_fa TEXT,"
                      " translators_fa TEXT, publisher_fa TEXT, via_fa TEXT, url TEXT, narration_count INT);"
                      "INSERT INTO surah_virtue VALUES(7, 36, 0, 'من قرأ يس كتب الله له');")
    import tempfile as _tf
    _row = {"source": "virtue", "narration_id": 7, "surah": 36,
            "arabic_sha256_16": build_db._sha16("من قرأ يس كتب الله له"), "text": "هر که یس بخواند، خدا برایش می‌نویسد"}
    with _tf.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as _f:
        json.dump({"rows": [_row]}, _f, ensure_ascii=False)
        _p = _f.name
    _st2 = build_db.load_machine_virtue_translations(_t2, _p)
    check(_st2["fa.mt.virtue"] == 1 and _t2.execute("SELECT source_id FROM surah_virtue_translation WHERE virtue_id=7").fetchone()[0] == 5,
          "fa.mt.virtue: matching row stored under source 5")
    try:
        build_db.load_machine_virtue_translations(_t2, _p)
        _stopped2 = False
    except SystemExit:
        _stopped2 = True
    check(_stopped2, "fa.mt.virtue: already-translated virtue stops the build")

    print("Persian translation (fa.qummi):")
    qj = json.load(open(build_db.QUMMI_FA_JSON, encoding="utf-8"))
    nq = one(db, "SELECT COUNT(*) FROM narration_translation WHERE source_id=2")
    # owner's permission 2026-12-14 22:18: explicit whitelist / manual pairs also for fa.qummi
    qman = [m for m in build_db.load_manual_pairs() if m["source"] == "qummi"]
    qwl = build_db.load_whitelist()["qummi"]
    for nid, (su, _, ash, psh) in sorted(qwl.items()):
        row = db.execute("""SELECT b.surah_id, n.text, t.text FROM narration_translation t JOIN narration n
                            ON n.id=t.narration_id JOIN tafsir_block b ON b.id=n.block_id
                            WHERE t.source_id=2 AND n.id=?""", (nid,)).fetchone()
        check(row is not None and (row[0], build_db._sha16(row[1]), build_db._sha16(row[2])) == (su, ash, psh),
              f"fa.qummi whitelist row {nid} present with matching hashes")
    for m in qman:
        t = db.execute("SELECT text FROM narration_translation WHERE source_id=2 AND narration_id=?",
                       (m["narration_id"],)).fetchone()
        check(t is not None and t[0] == m["text"], f"fa.qummi manual pair {m['narration_id']} stored verbatim")
    qb = one(db, "SELECT COUNT(*) FROM tafsir_block WHERE source_id=2")
    check(one(db, "SELECT code FROM translation_source WHERE id=2") == "fa.qummi", "translation source 2 = fa.qummi")
    check(one(db, "SELECT url FROM translation_source WHERE id=2").startswith("https://ghaemiyeh.com/"), "fa.qummi credits ghaemiyeh.com")
    check(0.8 * len(qj["rows"]) <= nq <= len(qj["rows"]) + len(qman),
          f"most qummi JSON rows kept after content check ({nq}/{len(qj['rows'])} + {len(qman)} manual)")
    check(nq >= 0.6 * qb, f"≥60 % of al-Qummi blocks translated ({nq}/{qb})")
    check(one(db, "SELECT narration_count FROM translation_source WHERE id=2") == nq, "fa.qummi narration_count")
    check(one(db, """SELECT COUNT(*) FROM narration_translation t JOIN narration n ON n.id=t.narration_id
                     JOIN tafsir_block b ON b.id=n.block_id WHERE t.source_id=2 AND b.source_id!=2""") == 0,
          "fa.qummi attaches only to al-Qummi blocks")
    qt = {r["text"].strip() for r in qj["rows"]} | {m["text"] for m in qman}
    check(sum(1 for (t,) in db.execute("SELECT text FROM narration_translation WHERE source_id=2") if t not in qt) == 0,
          "fa.qummi text stored verbatim from qummi_fa.json")
    q21 = one(db, """SELECT t.text FROM narration_translation t JOIN narration n ON n.id=t.narration_id
                     JOIN tafsir_block b ON b.id=n.block_id WHERE t.source_id=2 AND b.surah_id=2 AND b.block_index=0""")
    check(q21 is not None and "ابو بصیر از امام صادق" in q21, "al-Baqara 1-2 (block 0): «ابو بصیر از امام صادق…»")
    check(one(db, "SELECT COUNT(*) FROM narration_translation WHERE source_id=2 AND (text LIKE '%ghaemiyeh%' OR text GLOB '*([0-9])*')") == 0,
          "fa.qummi: no site line / footnote marks")

    print("Machine translations (fa.mt.*, owner's decision 2026-12-15):")
    import glob
    mj = []
    for pth in [build_db.MACHINE_TR_JSON] + sorted(p for p in glob.glob(os.path.join(os.path.dirname(build_db.MACHINE_TR_JSON), "machine_translations_*.json")) if os.path.basename(p) != "machine_translations_virtues.json"):
        if os.path.exists(pth):
            mj += json.load(open(pth, encoding="utf-8"))["rows"]
    for tr_id, code, tsrc, src in ((3, "fa.mt.burhan", 1, "burhan"), (4, "fa.mt.qummi", 2, "qummi")):
        check(one(db, f"SELECT code FROM translation_source WHERE id={tr_id}") == code, f"translation source {tr_id} = {code}")
        check("ماشینی" in one(db, f"SELECT via_fa FROM translation_source WHERE id={tr_id}"), f"{code} labelled machine")
        n = one(db, f"SELECT COUNT(*) FROM narration_translation WHERE source_id={tr_id}")
        check(n == sum(1 for r in mj if r["source"] == src) == one(db, f"SELECT narration_count FROM translation_source WHERE id={tr_id}"),
              f"{code}: every JSON row stored ({n})")
        check(one(db, f"""SELECT COUNT(*) FROM narration_translation t JOIN narration n ON n.id=t.narration_id
                         JOIN tafsir_block b ON b.id=n.block_id WHERE t.source_id={tr_id} AND b.source_id!={tsrc}""") == 0,
              f"{code} attaches only to its own tafsir")
    mt = {r["narration_id"]: r["text"] for r in mj}
    check(all(one(db, f"SELECT text FROM narration_translation WHERE narration_id={k}") == v for k, v in mt.items()),
          "machine translations stored as in machine_translations.json")

    print("Quran translation (fa.fooladvand, Tanzil):")
    check(one(db, "SELECT COUNT(*) FROM quran_translation_source") == len(build_db.QURAN_TRANSLATIONS),
          "quran_translation_source rows = QURAN_TRANSLATIONS")
    check(one(db, "SELECT code FROM quran_translation_source WHERE id=1") == "fa.fooladvand", "source 1 = fa.fooladvand")
    check(one(db, "SELECT url FROM quran_translation_source WHERE id=1") == "https://tanzil.net/trans/",
          "credit links tanzil.net/trans")
    check(one(db, "SELECT COUNT(*) FROM ayah_translation WHERE source_id=1") == 6236, "6236 translated ayahs")
    check(one(db, "SELECT COUNT(DISTINCT ayah_id) FROM ayah_translation WHERE source_id=1") == 6236, "one row per ayah")
    check(one(db, "SELECT ayah_count FROM quran_translation_source WHERE id=1") == 6236, "ayah_count = 6236")
    check(one(db, "SELECT COUNT(*) FROM ayah_translation WHERE TRIM(text)='' OR text LIKE '%<%' OR text LIKE '%|%'") == 0,
          "translation text: no empty / HTML / separator")
    tr = lambda s_, a_: one(db, """SELECT t.text FROM ayah_translation t JOIN ayah a ON a.id=t.ayah_id
                                    WHERE a.surah_id=? AND a.number=? AND t.source_id=1""", s_, a_)
    check(tr(1, 1) == "به نام خداوند رحمتگر مهربان", "1:1 = «به نام خداوند رحمتگر مهربان»")
    check(tr(2, 255).startswith("خداست که معبودی جز او نیست"), "2:255 starts «خداست که معبودی جز او نیست»")
    check(tr(112, 1) == "بگو: «اوست خدای یگانه،", "112:1 = «بگو: «اوست خدای یگانه،»")
    # verbatim: every row equals its line in the Tanzil file (byte for byte)
    src = {(s_, a_): t for s_, a_, t in build_db.read_tanzil_txt(a.cache, "fa.fooladvand.txt")}
    ids = {r[0]: (r[1], r[2]) for r in db.execute("SELECT id, surah_id, number FROM ayah")}
    diff = sum(1 for aid, t in db.execute("SELECT ayah_id, text FROM ayah_translation WHERE source_id=1")
               if src.get(ids[aid]) != t)
    check(diff == 0 and len(src) == 6236, "translation stored verbatim from Tanzil fa.fooladvand.txt")

    print("translation search (ayah_tr_fts, narration_tr_fts):")
    q = lambda t, w: one(db, f"SELECT COUNT(*) FROM {t} WHERE {t} MATCH ?", build_db.normalize_fa_search(w))
    check(q("ayah_tr_fts", "رحمتگر") > 0, "ayah_tr_fts finds «رحمتگر»")
    hit = db.execute("SELECT a.surah_id, a.number FROM ayah_tr_fts f JOIN ayah a ON a.id=f.rowid WHERE ayah_tr_fts MATCH ?",
                     (build_db.normalize_fa_search("خدای یگانه"),)).fetchall()
    check((112, 1) in hit, "«خدای یگانه» finds 112:1")
    check(q("ayah_tr_fts", "می‌کند") > 0 and q("ayah_tr_fts", "می کند") == q("ayah_tr_fts", "می‌کند"), "ZWNJ = space («می‌کند» = «می کند»)")
    check(q("ayah_tr_fts", "اوست") > 0, "punctuation stripped («اوست» found inside «اوست)")
    check(q("narration_tr_fts", "ابو بصیر") > 0, "narration_tr_fts finds «ابو بصیر»")
    check(one(db, "SELECT COUNT(*) FROM narration_tr_fts WHERE narration_tr_fts MATCH 'امام'") > 1000, "narration_tr_fts covers many rows")

    db.close()
    size = os.path.getsize(a.db)
    with open(a.db, "rb") as f:
        gz = len(gzip.compress(f.read(), 9))
    print(f"stats: db_size={size} bytes ({size/1048576:.1f} MiB), gzip -9={gz} bytes ({gz/1048576:.1f} MiB)")
    if failures:
        print(f"FAILED: {len(failures)} check(s)")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
