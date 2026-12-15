import pickle, collections
from prereview_signals import *
from prereview_burhan import classify, n, OK, BAD, UNK, AUTHOR

def following(i, k=3):
    return [j for j in range(i + 1, min(len(order), i + 1 + k)) if order[j][1] == order[i][1]]

def run():
    h, rows = read("burhan_long_ratio.tsv")
    out = []
    for r in rows:
        nid = int(r[4]); i = pos[nid]
        fa = r[7].replace(" ⏎ ", "\n")
        ar = order[i][2]
        f = feats(fa, i, nb_indices(i)); f["_fa"] = fa
        base = classify(f, nid)
        own_ok = base[0] == OK or (base[1] == "هیچ" and f["chain_shared_own"] >= 1)
        # tail of the Persian (last 40%, quotes removed) vs the following narrations
        w = strip_quotes(fa).split()
        tail = toks(" ".join(w[int(len(w) * 0.6):]))
        to = toks(ar)
        tail_own = len(tail & to)
        best = (0, None)
        for j in following(i):
            u = len((tail & toks(order[j][2])) - to)
            if u > best[0]:
                best = (u, order[j][0])
        aw = ar.split()
        ar_tail = toks(" ".join(aw[int(len(aw) * 0.6):]))
        end_match = len(tail & ar_tail)
        refs_only = len(re.findall(r"\[[^\]\d]{2,20}:\s*\d+\]", ar))
        strong_own = base[0] == OK or f["chain_shared_own"] >= 3
        ar_has_note = bool(re.search(r"قلت|أقول|اقول|قال المؤلف|قال مؤلف", ar))
        sig, why = [], []
        if best[0] >= 5 and best[0] > 2 * tail_own:
            lab = BAD; sig.append("همپوشانی با روایت بعد")
            why.append("انتهای ترجمه %s نام/واژه با روایت بعدی %s دارد و فقط %s با خودش — احتمالاً روایت مجاور هم در این ترجمه آمده" % (n(best[0]), n(best[1]), n(tail_own)))
        elif AUTHOR.search(fa) and not ar_has_note:
            lab = UNK; sig.append("توضیح بیرون از روایت")
            why.append("عبارت «مؤلف گوید» دارد ولی عربی این روایت «قلت/أقول» ندارد — احتمالاً توضیحی بیرون از روایت در ترجمه آمده")
        elif f["ar_trunc"] and own_ok:
            lab = OK; sig.append("عربیِ بریده")
            why.append("متن عربی در داده بریده است (با «:» تمام می‌شود یا کوتاه است) و بدنه‌ی حدیث را ندارد؛ ترجمه همان روایت را کامل آورده، پس طول زیاد طبیعی است")
        elif own_ok and f["trail_q"]:
            lab = UNK; sig.append("آیه‌ی چسبیده")
            why.append("ترجمه با نقل آیه‌ای تمام می‌شود که در عربی این روایت نیست (احتمالاً سرآیه‌ی بعدی)")
        elif strong_own and end_match >= 3 and best[0] <= 2:
            lab = OK; sig.append("پایان همسان")
            why.append("سند با روایت خودش جور است و پایان ترجمه با پایان متن عربی همین روایت %s نام/واژه‌ی مشترک دارد (با روایت‌های بعد ≤ ۲)" % n(end_match)
                       + ("؛ در داده‌ی عربی %s آیه فقط به صورت ارجاع «[سوره: n]» آمده و متنش نیست، که طول زیاد ترجمه را توضیح می‌دهد" % n(refs_only) if refs_only else ""))
        elif base[0] == OK and best[0] <= 2:
            lab = OK; sig.append("سند/واژه‌ی خودش")
            why.append("ترجمه با روایت خودش جور است و انتهایش با روایت‌های بعدی همپوشانی ندارد؛ طول زیاد احتمالاً از شرح‌های میان‌متنی مترجم یا آیه‌های نقل‌شده است")
        else:
            lab = UNK; sig.append("هیچ")
            why.append("نشانه‌ی قاطعی برای توضیح طول زیاد نیست")
        if f["trail_q"] and "آیه‌ی چسبیده" not in sig:
            why.append("توجه: ترجمه با نقل آیه‌ای تمام می‌شود که در عربی این روایت نیست (احتمالاً سرآیه‌ی بعدی چسبیده)")
        why.append("نسبت طول %s" % n(f["ratio"], 1))
        if base[1] != "هیچ":
            why.append("تطبیق با خودش: " + base[2].split("؛")[0])
        out.append((r, f, (lab, "+".join(sig), "؛ ".join(why))))
    return out
