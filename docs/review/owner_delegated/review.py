"""Strict delegated review of docs/review prereview rows (read-only on DB/TSVs).

    QURAN_DB=quran.db python3 review.py   (writes res.pkl next to this file; then finalize.py)
"""
import os, sys, re, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "prereview"))
from prereview_signals import *
OK, UNK = "احتمالاً درست", "نامعلوم"
FOOT = re.compile(r"[\u0600-\u06FF]{2,}\s*/\s*[\d۰-۹]+")
AUTHOR = re.compile(r"مؤلف\s*(?:گوید|می‌گوید|می گوید)|مولف\s*گوید|مترجم|پاورقی")
def qsegs(fa):
    return [m.group(0) for m in QUOTE.finditer(fa) if len(HAR.findall(m.group(0))) >= 3]
def nwords(s):
    return B.normalize_search(PUNCT.sub(" ", s)).split()
def qwords(s):
    return [w for w in nwords(s.strip("«»")) if len(w) >= 3]
SURAH = {B.normalize_search(n): i for i, n in db.execute("SELECT id, name_ar FROM surah")}
AYAH = {(s, n): set(nwords(t)) for s, n, t in db.execute("SELECT surah_id, number, text FROM ayah")}
REF = re.compile(r"\[([^\]:]{2,25}):\s*(\d+)(?:\s*-\s*(\d+))?\]")
INV = collections.defaultdict(set)
for k, ws in AYAH.items():
    for w in ws: INV[w].add(k)
def is_quran(w):
    """quote words: >=60% found in one ayah (or two consecutive ayahs)"""
    w = [x.rstrip("*") for x in w if x.rstrip("*")]
    cand = collections.Counter()
    for x in set(w):
        for k in INV.get(x, ()):
            cand[k] += 1
    for k, _ in cand.most_common(8):
        ws = AYAH[k] | AYAH.get((k[0], k[1] + 1), set())
        if sum(x in ws for x in w) / len(w) >= 0.6: return True
    return False
def ref_words(ar, extra):
    w = set()
    for m in REF.finditer(ar):
        s = SURAH.get(B.normalize_search(m.group(1).strip()))
        if s:
            a, b = int(m.group(2)), int(m.group(3) or m.group(2))
            for k in range(a, min(b, a + 20) + 1): w |= AYAH.get((s, k), set())
    for k in extra: w |= AYAH.get(k, set())
    return w
def body_fa(fa):
    c = chain_fa(fa); return fa[len(c):] if fa.startswith(c) else fa
def check(fa, ar, il, nbs, ayahs):
    """nbs: list of (id, ar, il); nxt: ids of following narrations. Returns (ok, reasons, feats)"""
    r = []
    ratio = len(fa) / max(1, len(ar))
    cut = ar.rstrip(" \n\"“”«»").endswith(":")
    if cut: r.append("متن عربی بدنه ندارد (با «:» تمام می‌شود)؛ تطابق بدنه قابل سنجش نیست")
    if trailing_quote(fa, ar): r.append("آیه/متن چسبیده‌ی پایانی که در این روایت نیست")
    tq = list(QUOTE.finditer(fa.rstrip(" .\n")))
    if tq and len(fa.rstrip(" .\n")) - tq[-1].end() <= 3 and len(HAR.findall(tq[-1].group(0))) >= 3 and ("..." in tq[-1].group(0) or "…" in tq[-1].group(0)):
        r.append("ترجمه با آیه‌ی بریده («...») تمام می‌شود؛ احتمالاً سرآیه‌ی بعدی چسبیده")
    at = ar.rstrip(" \n\".،")
    if at.endswith("}") and not cut:
        lastq = list(QUOTE.finditer(fa))
        if lastq and len(fa[lastq[-1].end():].split()) > 8:
            r.append("عربی با آیه تمام می‌شود ولی ترجمه بعد از آن ادامه دارد (متن بیشتر از عربی)")
    if ratio < 0.5: r.append("ترجمه کوتاه‌تر از نصف عربی (%.2f)" % ratio)
    if ratio > 3.0: r.append("ترجمه بیش از ۳ برابر عربی (%.2f)" % ratio)
    if FOOT.search(fa): r.append("ارجاع/پاورقی (سوره / شماره) در متن ترجمه")
    if AUTHOR.search(fa) and not re.search(r"قلت|أقول|اقول", ar): r.append("توضیح مؤلف/مترجم بیرون از روایت")
    fc, co = toks(chain_fa(fa)), toks(chain_ar(ar, il))
    so = len(fc & co)
    snb = max([len(fc & toks(chain_ar(a, l))) for _, a, l in nbs] or [0])
    need = 1 if len(co) <= 2 else 2
    if so < need: r.append("نام‌های سند با سند عربی جور نیست (%d مشترک)" % so)
    elif so <= snb: r.append("سند با همسایه به همان اندازه جور است (%d در برابر %d)" % (so, snb))
    to = toks(ar)
    bt = toks(body_fa(fa))
    nbt = [(i, toks(a)) for i, a, _ in nbs]
    uo = len((bt & to) - set().union(set(), *[t for _, t in nbt]))
    un = max([len((bt & t) - to) for _, t in nbt] or [0])
    if not cut:
        sh = len(bt & to)
        if sh < 3: r.append("واژه‌ی مشترک بدنه با عربی کم (%d)" % sh)
        if un >= 2 and un >= uo: r.append("واژه‌هایی از روایت همسایه در ترجمه (%d در برابر %d ویژه‌ی خودش)" % (un, uo))
    to = toks(ar)
    # quotes must come from this narration
    aw = set(nwords(ar)) | ref_words(ar, ayahs)
    badq = 0
    for m in QUOTE.finditer(fa):
        q = m.group(0)
        if len(HAR.findall(q)) < 3: continue
        w = qwords(q)
        if len(w) >= 2 and sum(x in aw for x in w) / len(w) < 0.5:
            # verse missing from the Arabic data: tolerated only mid-text (own content after it) and only a real Quran verse
            rest = toks(strip_quotes(fa[m.end():]))
            if m.end() > len(fa) * 0.85 or len(rest & to) < 3 or not is_quran(w): badq += 1
    if badq: r.append("%d نقل‌قول عربی (آیه) که در عربی این روایت نیست" % badq)
    # numbers
    nf = {x for x in numbers(strip_quotes(fa)) if len(x) >= 2}
    na = numbers(ar)
    extra = nf - na
    if extra: r.append("عدد در ترجمه که در عربی نیست: " + "،".join(sorted(extra)[:4]))
    # tail / head vs neighbours
    w = strip_quotes(body_fa(fa)).split()
    for part, name in ((w[int(len(w) * 0.66):], "پایان"), (w[:int(len(w) * 0.34)], "آغاز")):
        pt = toks(" ".join(part)); po = len(pt & to)
        for i, t in nbt:
            u = len((pt & t) - to)
            if u >= 3 and u > po:
                r.append("%s ترجمه با روایت همسایه %s جور است (%d در برابر %d)" % (name, i, u, po)); break
    return (not r), r, dict(ratio=ratio, so=so, snb=snb, uo=uo, un=un)

def burhan():
    _, pre = read("prereview_burhan_rejected.tsv")
    _, src = read("burhan_rejected.tsv")
    out = []
    for p, s in zip(pre, src):
        nid = int(s[4]); assert int(p[5]) == nid
        i = pos[nid]; fa = s[9].replace(" ⏎ ", "\n")
        ar = order[i][2]
        nbs = [(order[j][0], order[j][2], order[j][3]) for j in nb_indices(i)]
        sid, fr, to_ = db.execute("SELECT b.surah_id, b.ayah_from, b.ayah_to FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE n.id=?", (nid,)).fetchone()
        ok, rs, f = check(fa, ar, order[i][3], nbs, [(sid, k) for k in range(fr, to_ + 1)])
        out.append(dict(id=str(nid), source="burhan", sug=p[9], ok=ok, rs=rs, f=f, fa=fa, ar=ar, surah=int(s[0])))
    return out

def fadail():
    _, pre = read("prereview_fadail_rejected.tsv")
    _, src = read("virtues_rejected.tsv")
    items = {}
    for vid, sid, seq, text, il in db.execute("SELECT id, surah_id, seq, text, isnad_len FROM surah_virtue ORDER BY surah_id, seq"):
        items.setdefault(sid, []).append((vid, seq, text, il))
    out = []
    for p, s in zip(pre, src):
        su, seq = int(s[0]), int(s[1]); it = items[su]
        own = [x for x in it if x[1] == seq][0]
        fa = s[6].replace(" ⏎ ", "\n")
        nbs = [("seq%d" % x[1], x[2], x[3]) for x in it if x[1] != seq]
        cnt = db.execute("SELECT ayah_count FROM surah WHERE id=?", (su,)).fetchone()[0]
        ok, rs, f = check(fa, own[2], own[3], nbs, [(su, k) for k in range(1, cnt + 1)])
        out.append(dict(id="%d:%d" % (su, seq), source="fadail", sug=p[6], ok=ok, rs=rs, f=f, fa=fa, ar=own[2], surah=su))
    return out

if __name__ == "__main__":
    import pickle
    b, v = burhan(), fadail()
    pickle.dump((b, v), open(os.path.join(HERE, "res.pkl"), "wb"))
    for name, d in (("burhan", b), ("fadail", v)):
        print(name, collections.Counter((x["sug"], x["ok"]) for x in d))
        c = collections.Counter()
        for x in d:
            if x["sug"] == OK:
                for q in x["rs"]: c[re.sub(r"[\d.]+|\(.*\)|:.*", "#", q)] += 1
        print(c.most_common(20))
