"""Review lists for the owner (manual check), written as new TSV files under docs/review/.

    python3 tools/make_review_lists.py app/src/main/assets/quran.db docs/review

Reads a quran.db built by build_db.py plus tools/data/burhan_fa.json and
burhan_virtues_fa.json. Changes nothing in the database or the data: it only lists
  burhan_rejected.tsv     – al-Burhan translation rows left out by the content check
  virtues_rejected.tsv    – «فضلها» translation rows left out by the content check
  burhan_long_ratio.tsv   – accepted al-Burhan rows whose Persian is > 4x the Arabic
Texts are verbatim; only tabs/newlines are shown as « ⏎ » so each row stays on one line.
The row → narration mapping repeats build_db.load_translations (no guessing)."""
import json, os, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_db as B

HERE = os.path.dirname(os.path.abspath(__file__))


def one(s):
    return " ⏎ ".join(x.strip() for x in str(s).replace("\t", " ").splitlines() if x.strip())


def write(path, head, rows):
    with open(path, "w", encoding="utf-8") as f:
        f.write("\t".join(head) + "\n")
        for r in rows:
            f.write("\t".join(one(x) for x in r) + "\n")
    print(path, len(rows))


def burhan(db, out):
    data = json.load(open(os.path.join(HERE, "data/burhan_fa.json"), encoding="utf-8"))
    tsid = db.execute("SELECT id FROM tafsir_source WHERE code='ar.burhan'").fetchone()[0]
    by_block = {}
    for nid, s, bi, g, l in db.execute(
            """SELECT n.id, b.surah_id, b.block_index, n.num_global, n.num_local FROM narration n
               JOIN tafsir_block b ON b.id=n.block_id WHERE b.source_id=? AND n.kind='narration'
               AND n.marker IS NOT NULL ORDER BY n.id""", (tsid,)):
        by_block.setdefault((s, bi), []).append((nid, g, l))
    order = db.execute("""SELECT n.id, b.surah_id, n.text FROM narration n JOIN tafsir_block b
        ON b.id=n.block_id WHERE b.source_id=? AND n.kind='narration' ORDER BY n.id""", (tsid,)).fetchall()
    pos = {r[0]: i for i, r in enumerate(order)}
    accepted = dict(db.execute("SELECT narration_id, text FROM narration_translation t JOIN translation_source s "
                               "ON s.id=t.source_id WHERE s.code='fa.burhan'").fetchall())
    rej, longr = [], []
    for r in data["rows"]:
        cands = by_block.get((r["surah"], r["block_index"]), [])
        hit = [c for c in cands if r["num_global"] is not None and c[1] == r["num_global"]]
        nid = hit[0][0] if len(hit) == 1 else None
        if nid is None and r["num_global"] is None:
            if cands and all(c[1] is None and c[2] is None for c in cands):
                k = r["num_local"]
                nid = cands[k - 1][0] if 1 <= k <= len(cands) else None
            else:
                loc = [c for c in cands if c[2] == r["num_local"] and c[1] is None]
                nid = loc[0][0] if len(loc) == 1 else None
        text = r["text"].strip()
        if nid is None or not text:
            continue
        i = pos[nid]
        ar = order[i][2]
        if accepted.get(nid) == text:
            ratio = len(text) / max(1, len(ar))
            if ratio > 4:
                longr.append((r["surah"], r["block_index"], r["num_global"], r["num_local"], nid, "%.1f" % ratio, ar, text))
            continue
        ft = B._content_tokens(text)
        me = B._overlap(ft, B._content_tokens(ar))
        near = [(B._overlap(ft, B._content_tokens(order[j][2])), order[j][0]) for j in range(max(0, i - 3), min(len(order), i + 4))
                if j != i and order[j][1] == order[i][1]]
        best = max(near, default=(0.0, ""))
        rej.append((r["surah"], r["block_index"], r["num_global"], r["num_local"], nid, "%.2f" % me,
                    "%.2f" % best[0], best[1], ar, text))
    write(os.path.join(out, "burhan_rejected.tsv"),
          ["surah", "block_index", "num_global", "num_local", "narration_id", "overlap_own", "overlap_best_neighbour",
           "best_neighbour_id", "arabic", "persian"], rej)
    write(os.path.join(out, "burhan_long_ratio.tsv"),
          ["surah", "block_index", "num_global", "num_local", "narration_id", "fa_ar_ratio", "arabic", "persian"], longr)
    return len(rej), len(longr), len(accepted)


def virtues(db, out):
    rows = json.load(open(os.path.join(HERE, "data/burhan_virtues_fa.json"), encoding="utf-8"))["rows"]
    items = {}
    for vid, sid, seq, text in db.execute("SELECT id, surah_id, seq, text FROM surah_virtue ORDER BY surah_id, seq"):
        items.setdefault(sid, []).append((vid, seq, text))
    acc = {v for (v,) in db.execute("SELECT virtue_id FROM surah_virtue_translation")}
    rej = []
    for r in rows:
        it = items.get(r["surah"], [])
        hit = [x for x in it if x[1] == r["seq"]]
        if len(hit) != 1 or hit[0][0] in acc:
            continue
        ft = B._content_tokens(r["text"])
        me = B._overlap(ft, B._content_tokens(hit[0][2]))
        best = max([(B._overlap(ft, B._content_tokens(x[2])), x[1]) for x in it if x[1] != r["seq"]], default=(0.0, ""))
        rej.append((r["surah"], r["seq"], "%.2f" % me, "%.2f" % best[0], best[1], hit[0][2], r["text"]))
    write(os.path.join(out, "virtues_rejected.tsv"),
          ["surah", "seq", "overlap_own", "overlap_best_other", "best_other_seq", "arabic", "persian"], rej)
    return len(rej)


if __name__ == "__main__":
    dbp, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    db = sqlite3.connect(dbp)
    print(burhan(db, out), virtues(db, out))
