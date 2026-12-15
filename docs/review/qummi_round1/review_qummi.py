"""Strict review of fa.qummi rows rejected by build_db's content check (read-only on DB/data).

    QURAN_DB=quran.db python3 docs/review/qummi_round1/review_qummi.py OUT.tsv

Uses the unchanged check() of docs/review/owner_delegated/review.py: the Arabic is the whole
al-Qummi block (one narration row), the neighbours are the 3 blocks before and after in the
same surah, the ayahs are the block's ayah range. Writes one line per rejected row."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "owner_delegated"))
import review as R  # noqa: E402  (opens QURAN_DB)
db = R.db
q = json.load(open(os.path.join(R.ROOT, "tools", "data", "qummi_fa.json"), encoding="utf-8"))["rows"]
tsid = db.execute("SELECT id FROM tafsir_source WHERE code='ar.qummi'").fetchone()[0]
blocks = db.execute("""SELECT n.id, b.surah_id, b.block_index, b.ayah_from, b.ayah_to, n.text, n.isnad_len
    FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE b.source_id=? AND n.kind='narration'
    ORDER BY n.id""", (tsid,)).fetchall()
by = {(b[1], b[2]): i for i, b in enumerate(blocks)}
done = {r[0] for r in db.execute("SELECT narration_id FROM narration_translation WHERE source_id=2")}
out = ["json_row\tsurah\tblock_index\tnarration_id\tayah_from\tayah_to\tstrict_ok\treasons"]
for k, r in enumerate(q):
    i = by.get((r["surah"], r["block_index"]))
    if i is None:
        continue
    nid, su, bi, fr, to, ar, il = blocks[i]
    if nid in done:
        continue
    nbs = [(blocks[j][0], blocks[j][5], blocks[j][6]) for j in range(max(0, i - 3), min(len(blocks), i + 4))
           if j != i and blocks[j][1] == su]
    ok, rs, f = R.check(r["text"].strip(), ar, il, nbs, [(su, a) for a in range(fr, to + 1)])
    out.append(f"{k}\t{su}\t{bi}\t{nid}\t{fr}\t{to}\t{'yes' if ok else 'no'}\t{' | '.join(rs)}")
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(out) - 1, "rejected rows;", sum(1 for x in out[1:] if "\tyes\t" in x), "pass the strict check")
