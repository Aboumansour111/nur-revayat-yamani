import pickle, collections
from prereview_signals import *
from prereview_burhan import classify

def run():
    h, rows = read("virtues_rejected.tsv")
    items = {}
    for vid, sid, seq, text, il in db.execute("SELECT id, surah_id, seq, text, isnad_len FROM surah_virtue ORDER BY surah_id, seq"):
        items.setdefault(sid, []).append((vid, seq, text, il))
    out = []
    for r in rows:
        s, seq = int(r[0]), int(r[1])
        it = items[s]
        own = [x for x in it if x[1] == seq][0]
        assert own[2].replace("\t", " ").split()[:5] == r[5].replace(" ⏎ ", " ").split()[:5], (s, seq)
        fa = r[6].replace(" ⏎ ", "\n")
        f = feats2(fa, (own[1], own[2], own[3], 0), [(x[1], x[2], x[3], 0) for x in it if x[1] != seq])
        f["_fa"] = fa
        out.append((r, f, classify(f, None)))
    return out

