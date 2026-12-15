"""Pre-review signals for the docs/review lists (read-only: reads quran.db and the TSVs, writes nothing)."""
import csv, json, re, sqlite3, sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_db as B

# quran.db built by tools/build_db.py (e.g. the build-db workflow artifact «quran-db»)
DB = os.environ.get("QURAN_DB", os.path.join(ROOT, "app/src/main/assets/quran.db"))
REV = os.path.join(ROOT, "docs/review")
csv.field_size_limit(10**9)
db = sqlite3.connect(DB)
tsid = db.execute("SELECT id FROM tafsir_source WHERE code='ar.burhan'").fetchone()[0]
order = db.execute("""SELECT n.id, b.surah_id, n.text, n.isnad_len, n.source_inherited FROM narration n JOIN tafsir_block b
    ON b.id=n.block_id WHERE b.source_id=? AND n.kind='narration' ORDER BY n.id""", (tsid,)).fetchall()
pos = {r[0]: i for i, r in enumerate(order)}
accepted = dict(db.execute("SELECT narration_id, text FROM narration_translation WHERE source_id=1").fetchall())

FA_DIG = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
HAR = re.compile("[\u064b-\u0652]")
# end of chain in Persian: first «فرمود», «گفت», «روایت», «نقل», «:» or ««»
FA_CHAIN_END = re.compile(r"فرمود|گفت|روایت|نقل|پرسید|شنیدم|«|\"")
AR_CHAIN_END = re.compile(r"[\"“«{]|يقول|سألت|قلت")
TRANSLATOR = re.compile(r"مترجم|مؤلف|مولف|نویسنده|(?:^|\s)توضیح|پاورقی|یادآوری|می‌گویم|می گویم|شرح:|معنای این|مقصود از")


PUNCT = re.compile(r"[^\w\u0600-\u06ff\s]|[\d_\u060c\u061b\u061f\u066a-\u066d\u06d4\u0660-\u0669\u06f0-\u06f9]")
EXTRA_STOP = {"ابو", "ابا", "اباه", "ابيه", "عليهم", "عليهما", "سلام", "امام", "حضرت", "روايت", "كرده", "است", "فرمود",
              "گفت", "شنيدم", "پيامبر", "خدا", "خداوند", "اين", "آن", "براي", "كه", "را", "باد", "ايشان"}


def toks(s):
    """Content tokens as build_db._content_tokens, but punctuation stripped first
    (build_db keeps «بصير،» and «بصير» apart) and a few more formula words dropped."""
    t = B._content_tokens(PUNCT.sub(" ", s))
    return {w for w in t if w not in EXTRA_STOP}


def chain_fa(fa):
    w = fa.split()
    head = " ".join(w[:60])
    m = FA_CHAIN_END.search(head, 12)
    return head[:m.start()] if m else " ".join(w[:25])


def chain_ar(ar, isnad_len):
    if isnad_len:
        return ar[:isnad_len]
    w = ar.split()
    head = " ".join(w[:60])
    m = AR_CHAIN_END.search(head, 12)
    return head[:m.start()] if m else head


def numbers(s):
    return set(x for x in re.findall(r"\d+", s.translate(FA_DIG)) if len(x) <= 4)


def quoted_ar(fa):
    """Arabic words with harakat inside a Persian text (quotes of Quran/hadith)."""
    return {B.normalize_search(w) for w in fa.split() if len(HAR.findall(w)) >= 2}


QUOTE = re.compile(r"«[^«»]*»")


def strip_quotes(fa):
    """Persian text without quoted Arabic (Quran/hadith quotes with harakat)."""
    fa = QUOTE.sub(lambda m: " " if len(HAR.findall(m.group(0))) >= 3 else m.group(0), fa)
    return " ".join(w for w in fa.split() if len(HAR.findall(w)) < 2)


def trailing_quote(fa, ar):
    """Last «…» quote with harakat at the very end of the Persian text, if its words are
    (mostly) absent from the Arabic narration — typically the next verse heading."""
    t = fa.rstrip(" .\n")
    m = list(QUOTE.finditer(t))
    if not m or len(t) - m[-1].end() > 3 or len(HAR.findall(m[-1].group(0))) < 3:
        return False
    qw = [w for w in B.normalize_search(m[-1].group(0).strip("«»")).replace(".", " ").split() if len(w) >= 3]
    aw = set(B.normalize_search(ar).split())
    return bool(qw) and sum(w in aw for w in qw) / len(qw) < 0.3


def feats(fa, i, nb_idx):
    own = (order[i][0], order[i][2], order[i][3], order[i][4])
    return feats2(fa, own, [(order[j][0], order[j][2], order[j][3], order[j][4]) for j in nb_idx])


def feats2(fa, own, nbl):
    ar, il = own[1], own[2]
    ft, fc = toks(strip_quotes(fa)), toks(chain_fa(fa))
    to = toks(ar)
    co = toks(chain_ar(ar, il))
    nbs = []
    union_nb = set()
    for nb in nbl:
        t = toks(nb[1])
        union_nb |= t
        nbs.append((nb[0], t, toks(chain_ar(nb[1], nb[2]))))
    f = {}
    f["ratio"] = len(fa) / max(1, len(ar))
    f["own"] = B._overlap(ft, to)
    f["chain_own"] = B._overlap(fc, co) if fc and co else None
    f["chain_shared_own"] = len(fc & co)
    f["uniq_own"] = len((ft & to) - union_nb)
    best = (0.0, None, 0, 0.0, 0)
    for j, t, c in nbs:
        ov = B._overlap(ft, t)
        if ov > best[0]:
            best = (ov, j, len((ft & t) - to), B._overlap(fc, c) if fc and c else 0.0, len(fc & c))
    f["nb"], f["nb_id"], f["uniq_nb"], f["chain_nb"], f["chain_shared_nb"] = best
    # best neighbour by chain (independent of body)
    bc = (0.0, None, 0)
    for j, t, c in nbs:
        if fc and c:
            v = B._overlap(fc, c)
            if v > bc[0]:
                bc = (v, j, len(fc & c))
    f["chainbest_nb"], f["chainbest_id"], f["chainbest_shared"] = bc
    others_union = lambda j0: set().union(*[t for j, t, c in nbs if j != j0], to) if nbs else to
    bu = (0, None)
    for j, t, c in nbs:
        u = len((ft & t) - to)
        if u > bu[0]:
            bu = (u, j)
    f["uniqmax_nb"], f["uniqmax_id"] = bu
    f["nums_fa"] = numbers(fa)
    f["nums_shared_own"] = len(numbers(fa) & numbers(ar))
    q = quoted_ar(fa)
    f["q_own"] = len(q & set(B.normalize_search(ar).split()))
    f["ar_trunc"] = ar.rstrip(" \n\"“”«»").endswith(":") or len(ar) < 120
    f["translator"] = bool(TRANSLATOR.search(fa))
    f["trail_q"] = trailing_quote(fa, ar)
    f["inherited"] = bool(own[3]) or not il
    f["src_inh"] = bool(own[3]) or bool(re.match(r"\s*و?\s*(?:عنه|عنهم)", ar))
    f["fc_len"], f["co_len"] = len(fc), len(co)
    return f


def nb_indices(i, w=3):
    return [j for j in range(max(0, i - w), min(len(order), i + w + 1)) if j != i and order[j][1] == order[i][1]]


def read(name):
    with open(os.path.join(REV, name), encoding="utf-8", newline="") as fh:
        r = csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)
        head = next(r)
        return head, [row for row in r]
