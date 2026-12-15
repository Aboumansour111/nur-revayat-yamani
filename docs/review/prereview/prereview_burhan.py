import pickle, collections, random, sys
from prereview_signals import *

OK, BAD, UNK = "احتمالاً درست", "احتمالاً نادرست", "نامعلوم"
fa_num = str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")


def n(x, d=2):
    return (("%." + str(d) + "f") % x).translate(fa_num) if isinstance(x, float) else str(x).translate(fa_num)


AUTHOR = re.compile(r"مؤلف\s*(?:گوید|می‌گوید|می گوید)|مولف\s*گوید")


def classify(f, nid):
    """Return (label, signal, reason) for a rejected al-Burhan row."""
    co, cb = f["chain_own"] or 0.0, f["chainbest_nb"]
    pos_sig, neg_sig = [], []
    # 1. chain (isnad names)
    so, sb = f["chain_shared_own"], f["chainbest_shared"]
    if so >= 3 and so >= sb + 2 and co >= 0.3:
        pos_sig.append(("سند", "سند: %s نام راوی مشترک با سند روایت خودش، در برابر %s با سند بهترین همسایه"
                        % (n(so), n(sb))))
    if sb >= (4 if f["src_inh"] else 3) and sb >= so + 2 and cb >= 0.3:
        neg_sig.append(("سند", "سند با روایت همسایه %s جور است (%s نام راوی مشترک، با سند خودش %s) — احتمالاً ترجمه‌ی روایت مجاور"
                        % (n(f["chainbest_id"]), n(sb), n(so))))
    weak_chain = (not pos_sig and f["chain_shared_own"] >= 1 and f["chainbest_shared"] == 0
                  and 0.6 <= f["ratio"] <= 3 and f["uniq_own"] >= f["uniqmax_nb"] and f["uniq_own"] >= 1)
    if weak_chain:
        pos_sig.append(("سند (ضعیف)", "نام راوی/راویان سند (%s نام) فقط با روایت خودش مشترک است و با سند هیچ همسایه‌ای نه؛ نسبت طول عادی (%s) — نشانه‌ی ضعیف‌تر"
                        % (n(f["chain_shared_own"]), n(f["ratio"]))))
    # 2. words found only in one narration (own vs neighbours)
    uo, un = f["uniq_own"], f["uniqmax_nb"]
    if uo >= 5 and un <= max(1, uo // 4):
        pos_sig.append(("واژه‌ی ویژه", "%s نام/واژه‌ی مشترک که فقط در روایت خودش هست (در برابر %s در همسایه)" % (n(uo), n(un))))
    chain_own_ok = f["chain_shared_own"] >= 2 and co >= 0.5
    if un >= 5 and uo <= max(1, un // 4) and not f["ar_trunc"] and not chain_own_ok:
        neg_sig.append(("واژه‌ی ویژه", "%s نام/واژه‌ی مشترک که فقط در روایت همسایه %s هست (با خودش %s)" % (n(un), n(f["uniqmax_id"]), n(uo))))
    r = f["ratio"]
    notes = []
    if r < 0.3:
        neg_sig.append(("نسبت طول", "ترجمه کمتر از ۰٫۳ طول عربی است (%s) — احتمالاً فقط سند یا بخشی از روایت" % n(r)))
    if f["ar_trunc"]:
        notes.append("متن عربی در داده کوتاه/بریده است (با «:» تمام می‌شود یا < ۱۲۰ نویسه)")
    if r > 4 and not f["ar_trunc"]:
        notes.append("ترجمه %s برابر عربی است؛ شاید روایت بعدی یا توضیح دیگری را هم دارد" % n(r, 1))
    if f["trail_q"]:
        notes.append("ترجمه با نقل آیه‌ای تمام می‌شود که در عربی این روایت نیست (احتمالاً سرآیه‌ی بعدی چسبیده)")
    if AUTHOR.search(f["_fa"]):
        notes.append("عبارت «مؤلف گوید» دارد (توضیح بیرون از روایت)")
    if f["nums_shared_own"]:
        notes.append("%s عدد مشترک با عربی" % n(f["nums_shared_own"]))
    if pos_sig and not neg_sig:
        lab = OK
        if r > 4 and not f["ar_trunc"]:
            lab = UNK
    elif neg_sig and not pos_sig:
        lab = BAD
    else:
        lab = UNK
    sigs = pos_sig + neg_sig
    if not sigs:
        why = "نشانه‌ی قاطعی نیست (همپوشانی خودش %s، بهترین همسایه %s؛ سند مشترک %s نام)" % (n(f["own"]), n(f["nb"]), n(f["chain_shared_own"]))
        sig = "هیچ"
    else:
        why = "؛ ".join(s[1] for s in sigs)
        if pos_sig and neg_sig:
            why = "نشانه‌های متضاد: " + why
        sig = "+".join(dict.fromkeys(s[0] for s in sigs))
    if notes:
        why += "؛ " + "؛ ".join(notes)
    return lab, sig, why


def run():
    h, rows = read("burhan_rejected.tsv")
    out = []
    for r in rows:
        nid = int(r[4]); i = pos[nid]
        fa = r[9].replace(" ⏎ ", "\n")
        f = feats(fa, i, nb_indices(i)); f["_fa"] = fa
        out.append((r, f, classify(f, nid)))
    return out
