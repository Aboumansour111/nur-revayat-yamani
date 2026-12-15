#!/usr/bin/env python3
"""quran.db → داده‌ی JSON برای نسخه‌ی وب آفلاین (PWA) در web/data.
اجرا: python3 tools/web/export_web.py app/src/main/assets/quran.db web/data
"""
import json, os, sqlite3, sys

def label(translators, via):
    via = via or ""
    if "ماشینی" in via:
        return "ترجمه‌ی ماشینی (هوش مصنوعی) — ممکن است دقیق نباشد"
    names = [x.strip() for x in (translators or "").replace(",", "،").split("،") if x.strip()]
    names = "، ".join(n.split(" ")[-1] for n in names)
    site = "قائمیه" if "قائمیه" in via else via.split("(")[0].strip()
    s = "ترجمه"
    if names: s += ": " + names
    if site: s += " — " + site
    return s

def main(db, out):
    os.makedirs(out, exist_ok=True)
    d = sqlite3.connect(db)
    q = lambda sql, *a: d.execute(sql, a).fetchall()
    tl = {i: label(t, v) for i, t, v in q("SELECT id, translators_fa, via_fa FROM translation_source")}
    sources = [{"id": i, "name": n, "author": a} for i, n, a in q("SELECT id, name_fa, author_fa FROM tafsir_source ORDER BY id")]
    qt = q("SELECT name_fa, translator_fa, via_fa FROM quran_translation_source WHERE id=1")[0]
    surahs = [dict(zip(("id", "ar", "fa", "n", "rev", "bism", "nc", "vc"), r)) for r in
              q("SELECT id, name_ar, name_fa, ayah_count, revelation, bismillah_prefixed, narration_count, virtue_count FROM surah ORDER BY id")]
    json.dump({"v": 1, "sources": sources, "trLabels": tl, "quranTr": list(qt), "surahs": surahs},
              open(f"{out}/index.json", "w"), ensure_ascii=False, separators=(",", ":"))
    for s in surahs:
        sid = s["id"]
        ay = q("""SELECT a.id, a.number, a.text, a.page, a.page_end, t.text FROM ayah a
                  LEFT JOIN ayah_translation t ON t.ayah_id=a.id AND t.source_id=1
                  WHERE a.surah_id=? ORDER BY a.number""", sid)
        ayahs = [[n, t, tr or "", p, pe] for _, n, t, p, pe, tr in ay]
        ids = {i: n for i, n, *_ in ay}
        blocks = {}
        amap = {}
        for aid, bid in q("""SELECT ab.ayah_id, ab.block_id FROM ayah_block ab JOIN ayah a ON a.id=ab.ayah_id
                              WHERE a.surah_id=?""", sid):
            amap.setdefault(ids[aid], []).append(bid)
        bids = sorted({b for v in amap.values() for b in v})
        for bid in bids:
            src, af, at, bi = q("SELECT source_id, ayah_from, ayah_to, block_index FROM tafsir_block WHERE id=?", bid)[0]
            ns = []
            for kind, marker, sname, il, text, tr, tsid in q("""SELECT n.kind, n.marker, n.source_name, n.isnad_len, n.text, t.text, t.source_id
                    FROM narration n LEFT JOIN narration_translation t ON t.narration_id=n.id WHERE n.block_id=? ORDER BY n.seq""", bid):
                cut = max(0, min(il or 0, len(text)))
                ns.append([1 if kind == "heading" else 0, marker or "", sname or "", text[:cut].strip(), text[cut:].strip(), tr or "", tsid or 0])
            blocks[bid] = {"s": src, "f": af, "t": at, "i": bi, "n": ns}
        for v in amap.values():
            v.sort(key=lambda b: (blocks[b]["s"], blocks[b]["i"]))
        virt = [[h, m or "", sn or "", t[:max(0, min(il or 0, len(t)))].strip(), t[max(0, min(il or 0, len(t))):].strip(), ref or "", tr or "", ts or 0]
                for h, m, sn, il, t, ref, tr, ts in q("""SELECT v.heading, v.marker, v.source_name, v.isnad_len, v.text, v.ref, t.text, t.source_id
                    FROM surah_virtue v LEFT JOIN surah_virtue_translation t ON t.virtue_id=v.id WHERE v.surah_id=? ORDER BY v.source_id, v.seq""", sid)]
        json.dump({"a": ayahs, "b": {str(k): v for k, v in blocks.items()}, "m": {str(k): v for k, v in amap.items()}, "v": virt},
                  open(f"{out}/s{sid}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print("ok", len(surahs))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
