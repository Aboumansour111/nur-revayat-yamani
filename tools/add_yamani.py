#!/usr/bin/env python3
"""افزودن تفسیرهای سید احمدالحسن (ع) به quran.db، پس از tools/build_db.py.

داده: tools/data/yamani_units.json (ساخته‌شده با tools/yamani/build_yamani.py از
کتابخانه‌ی هوشمند دعوت یمانی، books.ahmadalhassan.com). هر «واحد» یک پرسش و پاسخِ
کامل از «الجواب المنير» یا «المتشابهات» است که آیه یا آیاتی در متن پرسش آن آمده است.

به‌صورت یک tafsir_source با id=0 افزوده می‌شود تا در برگه‌ی آیه پیش از البرهان و قمی بیاید.
متن عربی و ترجمه‌ی فارسیِ رسمی بی‌تغییر ذخیره می‌شوند (فقط فاصله‌ها مرتب می‌شوند).

Usage: python3 tools/add_yamani.py app/src/main/assets/quran.db
"""
import json, os, re, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_db import normalize_search, normalize_fa_search  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tools", "data", "yamani_units.json")
SRC_ID = 0


def tidy(t):
    t = t.replace("\r", "")
    t = re.sub(r"[ \t\u00a0]+", " ", t)
    t = re.sub(r"\n\s*\n\s*\n+", "\n\n", t)
    return t.strip()


def main(path):
    units = json.load(open(DATA, encoding="utf-8"))
    db = sqlite3.connect(path)
    if db.execute("SELECT 1 FROM tafsir_source WHERE id=?", (SRC_ID,)).fetchone():
        raise SystemExit("yamani already added")
    ay = {i: (s, n) for i, s, n in db.execute("SELECT id, surah_id, number FROM ayah")}
    db.execute("INSERT INTO tafsir_source VALUES(?,?,?,?,?,0)",
               (SRC_ID, "fa.yamani", "تفسير السيد أحمد الحسن ع", "تفسیر سید احمدالحسن ع", "سید احمدالحسن ع"))
    tr_id = (db.execute("SELECT COALESCE(MAX(id),0) FROM translation_source").fetchone()[0]) + 1
    db.execute("INSERT INTO translation_source VALUES(?,?,?,?,?,?,?,?,0)",
               (tr_id, "fa.yamani", SRC_ID, "ترجمه‌ی فارسیِ «الجواب المنير» و «المتشابهات»",
                "ترجمه‌ی رسمی", "انتشارات انصار امام مهدی ع", "کتابخانه هوشمند دعوت یمانی (books.ahmadalhassan.com)",
                "https://books.ahmadalhassan.com/readbooks"))
    block_id = db.execute("SELECT COALESCE(MAX(id),0) FROM tafsir_block").fetchone()[0]
    nar_id = db.execute("SELECT COALESCE(MAX(id),0) FROM narration").fetchone()[0]
    bidx = 0
    for u in units:
        by_surah = {}
        for a in u["ayah_ids"]:
            s, n = ay[a]
            by_surah.setdefault(s, []).append((a, n))
        marker = f"«{u['book']}»، پرسش {u['n']}"
        for s, lst in sorted(by_surah.items()):
            block_id += 1; nar_id += 1
            nums = [n for _, n in lst]
            db.execute("INSERT INTO tafsir_block VALUES(?,?,?,?,?,?,1)", (block_id, SRC_ID, s, bidx, min(nums), max(nums)))
            bidx += 1
            for a, _ in lst:
                db.execute("INSERT INTO ayah_block VALUES(?,?)", (a, block_id))
            ar = tidy(u["text_ar"])
            db.execute("INSERT INTO narration VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                       (nar_id, block_id, 0, "narration", marker, None, u["n"], u["book"], 0, 0, ar))
            db.execute("INSERT INTO narration_fts(rowid,text) VALUES(?,?)", (nar_id, normalize_search(ar)))
            if u.get("text_fa"):
                fa = tidy(u["text_fa"])
                db.execute("INSERT INTO narration_translation VALUES(?,?,?)", (nar_id, tr_id, fa))
                db.execute("INSERT INTO narration_tr_fts(rowid,text) VALUES(?,?)", (nar_id, normalize_fa_search(fa)))
    db.executescript(f"""
    UPDATE tafsir_source SET narration_count=(SELECT COUNT(*) FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE b.source_id={SRC_ID}) WHERE id={SRC_ID};
    UPDATE translation_source SET narration_count=(SELECT COUNT(*) FROM narration_translation WHERE source_id={tr_id}) WHERE id={tr_id};
    UPDATE ayah SET narration_count=(SELECT COALESCE(SUM(b.narration_count),0) FROM ayah_block ab JOIN tafsir_block b ON b.id=ab.block_id WHERE ab.ayah_id=ayah.id);
    UPDATE surah SET narration_count=(SELECT COALESCE(SUM(narration_count),0) FROM tafsir_block WHERE surah_id=surah.id);
    """)
    db.commit()
    n = db.execute("SELECT narration_count FROM tafsir_source WHERE id=0").fetchone()[0]
    a = db.execute("SELECT COUNT(DISTINCT ab.ayah_id) FROM ayah_block ab JOIN tafsir_block b ON b.id=ab.block_id WHERE b.source_id=0").fetchone()[0]
    print(f"yamani: {len(units)} units, {n} rows, {a} ayahs")
    db.execute("VACUUM"); db.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "app", "src", "main", "assets", "quran.db"))
