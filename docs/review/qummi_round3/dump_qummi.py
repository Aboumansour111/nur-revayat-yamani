"""Round 3: dump every passing span (full text) for al-Qummi blocks without a row (read-only).
Same search as qummi_round2/search_qummi.py; paragraphs used by qummi manual_pairs also count as used.


    QURAN_DB=quran.db python3 docs/review/qummi_round2/search_qummi.py HTML_DIR CACHE OUT.tsv

Candidates: spans of 1..MAX_SPAN consecutive paragraphs (joined exactly as
extract_qummi_fa.section_text joins them) of the translation sections of the same surah,
none of whose paragraphs is in an existing qummi_fa.json row. Each candidate is tested
against every al-Qummi block of that surah without a translation, with the unchanged
strict check() of docs/review/owner_delegated/review.py (Arabic = the whole block,
neighbours = 3 blocks before and after, ayahs = the block's range).
A pair is a proposal only when the span passes for this block and no other block,
and no other span passes for this block (nested spans included)."""
import os, sys, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..")
sys.path.insert(0, os.path.join(HERE, "..", "owner_delegated"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import review as R  # noqa: E402  (opens QURAN_DB)
import extract_qummi_fa as Q  # noqa: E402
import extract_burhan_fa as B  # noqa: E402
import build_db  # noqa: E402

MAX_SPAN = 6
HTML = ["Q6008699.html", "Q6008744.html", "Q6008794.html", "Q6008839.html", "Q6008889.html"]
html_dir, cache, out_path = sys.argv[1:4]
db = R.db
rows = json.load(open(os.path.join(ROOT, "tools", "data", "qummi_fa.json"), encoding="utf-8"))["rows"]
used = set()
for r in rows:
    used |= set(r["text"].split("\n"))
for r in json.load(open(os.path.join(ROOT, "tools", "data", "manual_pairs.json"), encoding="utf-8"))["rows"]:
    if r["source"] == "qummi":
        used |= set(r["text"].split("\n"))
tz = Q.tanzil_words(os.path.join(cache, "quran-simple-clean.txt"))
cands = collections.defaultdict(list)  # surah -> [(sec_verses, text)]
for h in HTML:
    secs = Q.sections(B.html_to_lines(os.path.join(html_dir, h)), build_db.NAMES_FA, tz, [])
    for s, ss in secs.items():
        for sec in ss:
            paras = [t for t, _ in Q._joined(sec["lines"])]
            for i in range(len(paras)):
                for k in range(1, MAX_SPAN + 1):
                    span = paras[i:i + k]
                    if len(span) < k or any(p in used for p in span):
                        break
                    cands[s].append(((sec["verses"][0], sec["verses"][-1]), "\n".join(span)))
tsid = db.execute("SELECT id FROM tafsir_source WHERE code='ar.qummi'").fetchone()[0]
blocks = db.execute("""SELECT n.id, b.surah_id, b.block_index, b.ayah_from, b.ayah_to, n.text, n.isnad_len
    FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE b.source_id=? AND n.kind='narration'
    ORDER BY n.id""", (tsid,)).fetchall()
done = {r[0] for r in db.execute("SELECT narration_id FROM narration_translation WHERE source_id=2")}
passes = []
for i, (nid, su, bi, fr, to, ar, il) in enumerate(blocks):
    if nid in done:
        continue
    nbs = [(blocks[j][0], blocks[j][5], blocks[j][6]) for j in range(max(0, i - 3), min(len(blocks), i + 4))
           if j != i and blocks[j][1] == su]
    at = R.toks(ar)
    for ci, (vv, t) in enumerate(cands.get(su, [])):
        if len(R.toks(t) & at) < 3:
            continue
        ok, rs, f = R.check(t, ar, il, nbs, [(su, a) for a in range(fr, to + 1)])
        if ok:
            passes.append((nid, su, bi, fr, to, ci, vv, t, ar))
by_block = collections.Counter(p[0] for p in passes)
by_cand = collections.Counter((p[1], p[5]) for p in passes)
out = ["narration_id\tsurah\tblock_index\tayah_from\tayah_to\tsection_verses\tunique\tpersian_chars\tpersian_start\tpersian_end"]
for nid, su, bi, fr, to, ci, vv, t, _ in passes:
    u = "yes" if by_block[nid] == 1 and by_cand[(su, ci)] == 1 else "no"
    one = t.replace("\n", " ⏎ ")
    out.append(f"{nid}\t{su}\t{bi}\t{fr}\t{to}\t{vv[0]}-{vv[1]}\t{u}\t{len(t)}\t{one[:90]}\t{one[-90:]}")
open(out_path, "w", encoding="utf-8").write("\n".join(out) + "\n")
json.dump([{"narration_id": p[0], "surah": p[1], "ayah_from": p[3], "ayah_to": p[4], "cand": p[5],
            "section_verses": list(p[6]), "unique": by_block[p[0]] == 1 and by_cand[(p[1], p[5])] == 1,
            "arabic": p[8], "text": p[7]} for p in passes],
          open(os.path.splitext(out_path)[0] + "_all.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(sum(len(v) for v in cands.values()), "candidate spans;", len({p[0] for p in passes}), "blocks with a pass;",
      sum(1 for x in out[1:] if "\tyes\t" in x), "unique")
