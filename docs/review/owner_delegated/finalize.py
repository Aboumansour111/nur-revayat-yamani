"""Write docs/review/owner_delegated_review.tsv and tools/data/review_whitelist.tsv from review.py's res.pkl
(automatic strict checks + the manual decisions in MANUAL, made after reading Arabic and Persian side by side)."""
import pickle, json, hashlib, csv, collections, os, sys
from review import *
b, v = pickle.load(open(os.path.join(HERE, "res.pkl"), "rb"))
MANUAL = {  # decisions after reading Arabic/Persian side by side (tails), overriding the automatic pass
 "1733": "پایان ترجمه جمله‌ای دارد که در عربی این روایت نیست («اسم آن مرد حسن بن حسن بود»)",
 "5246": "پایان روایت («إنما عنى أنكم سرقتم يوسف من أبيه») در ترجمه نیامده",
 "9669": "پایان ترجمه جمله‌ای دارد که در عربی این روایت نیست («نافع گفت: ای ابو جعفر! راست گفتی»)",
 "9992": "بخش پایانی عربی («و في حديث آخر…») در ترجمه نیامده",
 "6:5": "نام منبع جور نیست: عربی «صاحب المصباح»، ترجمه «صاحب مفتاح»",
}
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
bj = json.load(open(ROOT + "/tools/data/burhan_fa.json"))["rows"]
vj = json.load(open(ROOT + "/tools/data/burhan_virtues_fa.json"))["rows"]
bt = {r["text"].strip() for r in bj}
vt = {(r["surah"], r["seq"]): r["text"].strip() for r in vj}
sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]
fn = lambda x: ("%.2f" % x)
rows, wl = [], []
cnt = collections.Counter()
vid = {(s, q): (i, t) for i, s, q, t in db.execute("SELECT id, surah_id, seq, text FROM surah_virtue")}
for x in b + v:
    f = x["f"]
    if x["ok"] and x["id"] in MANUAL:
        dec, why = "رد", "مرور دستی: " + MANUAL[x["id"]]
    elif x["ok"]:
        dec = "پذیرش"
        why = "سند (%d نام مشترک با سند خودش، %d با بهترین همسایه) و بدنه (نقل‌قول‌ها، نام‌ها، عددها) با همین روایت جور است؛ نسبت طول %s؛ آغاز و پایان کنار هم مرور شد" % (f["so"], f["snb"], fn(f["ratio"]))
    else:
        dec = "رد"; why = "؛ ".join(x["rs"])
    if x["sug"] not in (OK, UNK): why = "پیش‌بازبینی «احتمالاً نادرست»؛ " + why
    cnt[(x["source"], x["sug"], dec)] += 1
    rows.append((x["id"], x["source"], dec, why.replace("\t", " ")))
    if dec == "پذیرش":
        if x["source"] == "burhan":
            nid = int(x["id"]); i = pos[nid]
            assert x["fa"].strip() in bt, x["id"]
            surah = x["surah"]
            wl.append(("burhan", str(nid), str(surah), "", sha(order[i][2]), sha(x["fa"].strip())))
        else:
            s, q = map(int, x["id"].split(":"))
            assert vt[(s, q)] == x["fa"].strip(), x["id"]
            wl.append(("fadail", str(vid[(s, q)][0]), str(s), str(q), sha(vid[(s, q)][1]), sha(x["fa"].strip())))
for k, c in sorted(cnt.items()): print(k, c)
assert not any(w[1] in ("2362", "10099") for w in wl if w[0] == "burhan")
with open(ROOT + "/docs/review/owner_delegated_review.tsv", "w", encoding="utf-8") as fh:
    fh.write("id\tsource\tdecision\treason\n")
    for r in rows: fh.write("\t".join(r) + "\n")
with open(ROOT + "/tools/data/review_whitelist.tsv", "w", encoding="utf-8") as fh:
    fh.write("# Explicit whitelist of Persian translations admitted although they fail build_db's content check.\n"
             "# Decided 2026-12-14 by delegated review (owner: «نمیخواد، خودت همه رو تست کن»); reasons: docs/review/owner_delegated_review.tsv\n"
             "# A row is admitted only if source, id, surah (and seq), the SHA-256 prefix of the Arabic text and of the Persian text all match.\n"
             "# source=burhan: id = narration.id; source=fadail: id = surah_virtue.id, seq = surah_virtue.seq\n")
    fh.write("source\tid\tsurah\tseq\tarabic_sha256_16\tpersian_sha256_16\n")
    for w in wl: fh.write("\t".join(w) + "\n")
print(len(rows), len(wl), collections.Counter(w[0] for w in wl))
