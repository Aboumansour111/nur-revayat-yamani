#!/usr/bin/env python3
"""Build quran.db (SQLite) for the tafsir-rivai Android app.

Python 3 standard library only.

Sources (see docs/DATA_SOURCES.md):
  * Quran text: Tanzil.net, Uthmani, unmodified (text is stored exactly as
    downloaded; only the trailing '#' license comment lines are skipped).
  * Surah metadata: Tanzil quran-data.xml.
  * Tafsir: narmafraz/ThaqalaynTafsirData  ar.burhan / ar.qummi  (1..114).json

Narration text is NOT edited or summarised: only HTML tags/entities are
removed and whitespace is collapsed. Numbering markers such as «268/ [1]-»
are moved from the text into their own column (`marker`) without loss.

Usage:
  python3 tools/build_db.py [OUTPUT] [--fts 5|4] [--cache DIR] [--offline]
default OUTPUT = app/src/main/assets/quran.db
"""
import argparse
import hashlib
import html
import json
import os
import re
import sqlite3
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_OUT = os.path.join(ROOT, "app", "src", "main", "assets", "quran.db")
DEFAULT_CACHE = os.path.join(ROOT, "tools", ".cache")
# «فضلها» sections of al-Burhan (missing in ThaqalaynTafsirData), extracted by
# tools/extract_burhan_virtues.py and committed as a small JSON file.
VIRTUES_JSON = os.path.join(ROOT, "tools", "data", "burhan_virtues.json")
# Persian translation of al-Burhan narrations (Nazemian, Ganjian, Khorsha),
# extracted and aligned by tools/extract_burhan_fa.py; committed JSON.
BURHAN_FA_JSON = os.path.join(ROOT, "tools", "data", "burhan_fa.json")
# Persian translation of Tafsir al-Qummi (Jaber Rezvani), split by verse
# headings by tools/extract_qummi_fa.py; committed JSON.
QUMMI_FA_JSON = os.path.join(ROOT, "tools", "data", "qummi_fa.json")
# Persian translation of al-Burhan «فضلها» (tools/extract_burhan_virtues_fa.py); committed JSON.
VIRTUES_FA_JSON = os.path.join(ROOT, "tools", "data", "burhan_virtues_fa.json")
# Explicit whitelist (decided by review, reasons in docs/review/owner_delegated_review.tsv):
# a fa.burhan / «فضلها» row that fails the content check is admitted only when its
# source, id, surah (seq) and the hashes of its Arabic and Persian texts are listed here.
WHITELIST_TSV = os.path.join(ROOT, "tools", "data", "review_whitelist.tsv")
# Explicit blacklist (owner, 2026-12-14; docs/review/wrong_rows_RELOCATE.md): a fa.burhan
# pairing is dropped only when source, id, surah and both text hashes match exactly.
BLACKLIST_TSV = os.path.join(ROOT, "tools", "data", "review_blacklist.tsv")
# Manual pairings (owner, 2026-12-14): verbatim Persian text for a narration whose
# translation was attached to a neighbour; admitted only if id, surah and both hashes match.
MANUAL_PAIRS_JSON = os.path.join(ROOT, "tools", "data", "manual_pairs.json")
# Machine (AI) translations for narrations the printed translations do not cover
# (owner's decision 2026-12-15 09:47): own translation_source rows, labelled in the app.
MACHINE_TR_JSON = os.path.join(ROOT, "tools", "data", "machine_translations.json")

TANZIL_TEXT_URL = ("https://tanzil.net/pub/download/index.php"
                   "?quranType=uthmani&outType=txt-2&agree=true")
TANZIL_CLEAN_URL = ("https://tanzil.net/pub/download/index.php"
                    "?quranType=simple-clean&outType=txt-2&agree=true")
TANZIL_META_URL = "https://tanzil.net/res/text/metadata/quran-data.xml"
# Persian Quran translation (Tanzil, tanzil.net/trans): Mohammad Mahdi Fooladvand.
# Tanzil terms: non-commercial use only; text kept verbatim; credit + link in the app.
QURAN_TRANSLATIONS = [
    # code, cache file, url, name_fa, translator_fa, via_fa, page url
    ("fa.fooladvand", "fa.fooladvand.txt",
     "https://tanzil.net/trans/?transID=fa.fooladvand&type=txt-2",
     "ترجمه‌ی فولادوند", "محمدمهدی فولادوند", "Tanzil.net (tanzil.net/trans)",
     "https://tanzil.net/trans/"),
]
TAFSIR_URL = ("https://raw.githubusercontent.com/narmafraz/"
              "ThaqalaynTafsirData/main/{edition}/{surah}.json")

SOURCES = [
    # code, name_ar, name_fa, author_fa, has_numbering
    ("ar.burhan", "البرهان في تفسير القرآن", "البرهان",
     "سید هاشم بحرانی", True),
    ("ar.qummi", "تفسير القمي", "تفسیر قمی",
     "علی بن ابراهیم قمی", False),
]

# Persian (common) surah names, index 1..114.
NAMES_FA = (
    "فاتحه بقره آل‌عمران نساء مائده انعام اعراف انفال توبه یونس هود یوسف رعد "
    "ابراهیم حجر نحل اسراء کهف مریم طه انبیاء حج مؤمنون نور فرقان شعراء نمل "
    "قصص عنکبوت روم لقمان سجده احزاب سبأ فاطر یس صافات ص زمر غافر فصلت شوری "
    "زخرف دخان جاثیه احقاف محمد فتح حجرات ق ذاریات طور نجم قمر الرحمن واقعه "
    "حدید مجادله حشر ممتحنه صف جمعه منافقون تغابن طلاق تحریم ملک قلم حاقه "
    "معارج نوح جن مزمل مدثر قیامت انسان مرسلات نبأ نازعات عبس تکویر انفطار "
    "مطففین انشقاق بروج طارق اعلی غاشیه فجر بلد شمس لیل ضحی شرح تین علق قدر "
    "بینه زلزله عادیات قارعه تکاثر عصر همزه فیل قریش ماعون کوثر کافرون نصر "
    "مسد اخلاص فلق ناس"
).split()
NAMES_FA = [n.replace("‌", "\u200c") for n in NAMES_FA]
assert len(NAMES_FA) == 114, len(NAMES_FA)

BISMILLAH = "بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ"

# ---------------------------------------------------------------- download

def fetch(url, path, offline=False, tries=3):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    if offline:
        raise SystemExit("missing in cache (offline): " + path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "tafsir-rivai-build/1"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if not data:
                raise IOError("empty response")
            tmp = path + ".part"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, path)
            return path
        except Exception as e:  # noqa
            last = e
            time.sleep(2 * (i + 1))
    raise SystemExit(f"download failed: {url}: {last}")


def download_all(cache, offline):
    fetch(TANZIL_TEXT_URL, os.path.join(cache, "quran-uthmani.txt"), offline)
    fetch(TANZIL_CLEAN_URL, os.path.join(cache, "quran-simple-clean.txt"), offline)
    fetch(TANZIL_META_URL, os.path.join(cache, "quran-data.xml"), offline)
    for _code, fname, url, *_ in QURAN_TRANSLATIONS:
        fetch(url, os.path.join(cache, fname), offline)
    jobs = [(TAFSIR_URL.format(edition=s[0], surah=n),
             os.path.join(cache, s[0], f"{n}.json")) for s in SOURCES for n in range(1, 115)]
    with ThreadPoolExecutor(16) as ex:
        list(ex.map(lambda j: fetch(j[0], j[1], offline), jobs))

# ---------------------------------------------------------------- text utils

TAG_P = re.compile(r"<p\b[^>]*>(.*?)</p>", re.S | re.I)
TAG_BR = re.compile(r"<br\s*/?>", re.I)
TAG_ANY = re.compile(r"<[^>]+>")
WS = re.compile(r"[ \t\r\f\v\u00a0]+")


def clean_html_fragment(s):
    s = TAG_BR.sub("\n", s)
    s = TAG_ANY.sub("", s)
    s = html.unescape(s)
    lines = [WS.sub(" ", ln).strip() for ln in s.split("\n")]
    return "\n".join(ln for ln in lines if ln)


def block_paragraphs(block_html):
    ps = TAG_P.findall(block_html)
    if not ps:
        t = clean_html_fragment(block_html)
        return [t] if t else []
    out = []
    for p in ps:
        t = clean_html_fragment(p)
        if t:
            out.append(t)
    return out


_HARAKAT = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
_NORM = str.maketrans({
    "ٱ": "ا", "أ": "ا", "إ": "ا", "آ": "ا", "ٲ": "ا", "ٳ": "ا",
    "ى": "ي", "ی": "ي", "ئ": "ي", "ک": "ك", "ؤ": "و", "ة": "ه", "ۀ": "ه",
    "ء": "", "\u200c": " ",
})


def normalize_search(s):
    """Normalisation used for the FTS index (search only, never displayed).
    The app must apply the same function to the user's query."""
    s = _HARAKAT.sub("", s)
    s = s.translate(_NORM)
    return WS.sub(" ", s).strip()

# ---------------------------------------------------------------- narrations

# optional ayah prefix «[243] » or «[27- 29] », then a numbering marker.
_AYAH_PREFIX = r"(?:\[\s*\d+(?:\s*-\s*\d+)?\s*\]\s*)?"
MARK_START = re.compile(
    r"^" + _AYAH_PREFIX +
    r"(?:(?P<g1>\d+)\s*/\s*\[\s*(?P<l1>\d+)\s*\]"      # 268/ [1]
    r"|(?P<g2>\d+)\s*/\s*(?P<l2>\d*)\s*\]"            # 443/]   3/297]
    r"|\[\s*(?P<l3>\d+)\s*\]"                          # [1]
    r"|(?=-\s*\S))"                                     # «- محمد بن يعقوب:» (number missing)
    r"\s*-\s*")
# inside a paragraph only the canonical form is trusted
MARK_MID = re.compile(
    r"(?<=[\s\"”»}\].:])\s*" + _AYAH_PREFIX +
    r"(?P<g1>\d+)\s*/\s*\[\s*(?P<l1>\d+)\s*\]\s*-\s*")

_SRC_STRIP_PREFIX = re.compile(r"^(?:و\s*|ثم\s+)?(?:قال\s+)?")
_INHERIT = re.compile(r"^(?:و\s*)?(?:عنه|عنهم)(?:\s+(?:أيضا|قال))?$")


def _num(m):
    g = m.groupdict()
    gl = g.get("g1") or g.get("g2")
    lc = g.get("l1") or g.get("l2") or g.get("l3")
    return (int(gl) if gl else None, int(lc) if lc else None)


def split_numbered(paragraphs):
    """Return list of dicts {marker, num_global, num_local, text}."""
    items = []
    cur = None
    for p in paragraphs:
        pieces = []  # (marker_match or None, text)
        m = MARK_START.match(p)
        if m:
            start_m, rest = m, p[m.end():]
        else:
            start_m, rest = None, p
        # split further on canonical mid-paragraph markers
        pos = 0
        first_m = start_m
        for mm in MARK_MID.finditer(rest):
            pieces.append((first_m, rest[pos:mm.start()]))
            first_m, pos = mm, mm.end()
        pieces.append((first_m, rest[pos:]))
        for k, (mk, txt) in enumerate(pieces):
            txt = txt.strip()
            if mk is not None:
                g, l = _num(mk)
                cur = {"marker": mk.group(0).strip(), "num_global": g,
                       "num_local": l, "parts": [txt] if txt else []}
                items.append(cur)
            else:
                if cur is None:
                    cur = {"marker": None, "num_global": None,
                           "num_local": None, "parts": []}
                    items.append(cur)
                if txt:
                    if k == 0:
                        cur["parts"].append(txt)       # new paragraph
                    else:
                        cur["parts"][-1:] = [cur["parts"][-1] + " " + txt] if cur["parts"] else [txt]
    out = []
    for it in items:
        text = "\n".join(it["parts"]).strip()
        if not text and it["marker"] is None:
            continue
        out.append({"marker": it["marker"], "num_global": it["num_global"],
                    "num_local": it["num_local"], "text": text})
    return out


def extract_source(text):
    """Initial source name (e.g. «العياشي», «محمد بن يعقوب») or None."""
    head = text.split("\n", 1)[0]
    m = re.match(r"^([^،:\"{«\n]{2,60}?)\s*[،:,]", head)
    if not m:
        return None, False
    cand = m.group(1).strip().lstrip("-").strip()
    if _INHERIT.match(cand):
        return None, True
    cand2 = _SRC_STRIP_PREFIX.sub("", cand).strip() if not cand.startswith("(") else cand
    if not cand2 or cand2.startswith("عن ") or cand2 in ("قال", "عنه", "أيضا", "قوله تعالى"):
        return None, False
    if len(cand2.split()) > 8 or " عن " in cand2 or "السلام" in cand2 or "صلى الله" in cand2:
        return None, False
    return cand2, False


_IMAM = re.compile(r"\((?:عليه|عليها|عليهما|عليهم)\s+السلام\)|\(صلى الله عليه[^)]*\)")
_CHAIN_CONT = re.compile(r"[،,]?\s*(?:و\s*)?عن\s")
_SAYS = re.compile(r"[،,]?\s*(?:(?:و\s*هو\s+|أنه\s+|ف)?(?:قال|قالت|قالا|قالوا|يقول))?\s*:\s*")
_SEP = re.compile(r"[،,]?\s*")


def isnad_split(text):
    """Return char offset where matn starts (0 = not detected).
    Heuristic: the chain (isnad) ends at the last Imam/Prophet honorific
    of the «عن … عن …» chain, e.g. «… عن أبي عبد الله (عليه السلام)، قال:».
    A following «قال:» / «يقول:» is kept in the isnad. Not detected when
    there is no honorific or the cut would fall after 80% of the text."""
    pos = 0
    off = 0
    while True:
        im = _IMAM.search(text, pos)
        if not im or re.search(r"[\"«“{]", text[pos:im.start()]):
            break  # no honorific, or it is already inside quoted speech / verse
        off = im.end()
        if _CHAIN_CONT.match(text, off):   # chain continues: «… عن آبائه (عليهم السلام)، عن …»
            pos = off
            continue
        break
    if not off:
        return 0
    m = _SAYS.match(text, off)
    off = m.end() if m else _SEP.match(text, off).end()
    if off < 10 or off > 0.8 * len(text):
        return 0
    return off


_HEAD_TAIL = re.compile(r"\]\s*-\s*(?=\S)")


def split_inline_heading(items):
    """«قوله تعالى: { … } [النساء: 104] - علي بن إبراهيم: …» → heading + narration."""
    out = []
    for it in items:
        if it["marker"] is None and is_heading(it["text"]):
            for m in _HEAD_TAIL.finditer(it["text"]):
                rest = it["text"][m.end():]
                src, inh = extract_source(rest)
                if src or inh:
                    out.append(dict(it, text=it["text"][:m.start() + 1].strip()))
                    out.append({"marker": "-", "num_global": None, "num_local": None, "text": rest})
                    break
            else:
                out.append(it)
        else:
            out.append(it)
    return out


def is_heading(text):
    """Block heading in al-Burhan: the verse being explained («قوله تعالى: {…}»)."""
    return text.startswith("قوله تعالى") or text.startswith("{") or text.startswith("قوله عز و جل")

# ---------------------------------------------------------------- build

SCHEMA = """
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT) WITHOUT ROWID;
CREATE TABLE surah(
  id INTEGER PRIMARY KEY,           -- 1..114
  name_ar TEXT NOT NULL,
  name_fa TEXT NOT NULL,
  name_translit TEXT NOT NULL,
  ayah_count INTEGER NOT NULL,
  revelation TEXT NOT NULL,         -- 'meccan' | 'medinan'
  revelation_order INTEGER NOT NULL,
  first_ayah_id INTEGER NOT NULL,
  bismillah_prefixed INTEGER NOT NULL, -- 1: Tanzil text of ayah 1 starts with the basmala
  narration_count INTEGER NOT NULL DEFAULT 0,
  virtue_count INTEGER NOT NULL DEFAULT 0   -- rows in surah_virtue
);
CREATE TABLE ayah(
  id INTEGER PRIMARY KEY,           -- 1..6236 (mushaf order)
  surah_id INTEGER NOT NULL REFERENCES surah(id),
  number INTEGER NOT NULL,
  text TEXT NOT NULL,               -- Tanzil Uthmani, unmodified
  narration_count INTEGER NOT NULL DEFAULT 0,
  page INTEGER NOT NULL,            -- Madani mushaf page 1..604 (Tanzil quran-data.xml <pages>; Uthman Taha script)
  page_end INTEGER NOT NULL DEFAULT 0, -- 1: last ayah on its page
  UNIQUE(surah_id, number)
);
CREATE TABLE tafsir_source(
  id INTEGER PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,        -- 'ar.burhan'
  name_ar TEXT NOT NULL,
  name_fa TEXT NOT NULL,
  author_fa TEXT NOT NULL,
  narration_count INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE tafsir_block(
  id INTEGER PRIMARY KEY,
  source_id INTEGER NOT NULL REFERENCES tafsir_source(id),
  surah_id INTEGER NOT NULL REFERENCES surah(id),
  block_index INTEGER NOT NULL,     -- index in the source JSON
  ayah_from INTEGER NOT NULL,       -- «این روایات درباره آیات x تا y است»
  ayah_to INTEGER NOT NULL,
  narration_count INTEGER NOT NULL, -- kind='narration' rows only
  UNIQUE(source_id, surah_id, block_index)
);
CREATE TABLE ayah_block(
  ayah_id INTEGER NOT NULL REFERENCES ayah(id),
  block_id INTEGER NOT NULL REFERENCES tafsir_block(id),
  PRIMARY KEY(ayah_id, block_id)
) WITHOUT ROWID;
CREATE INDEX ayah_block_block ON ayah_block(block_id);
CREATE TABLE narration(
  id INTEGER PRIMARY KEY,
  block_id INTEGER NOT NULL REFERENCES tafsir_block(id),
  seq INTEGER NOT NULL,             -- order inside block, from 0
  kind TEXT NOT NULL,               -- 'narration' | 'heading' (verse heading «قوله تعالى…»)
  marker TEXT,                      -- original numbering, e.g. '268/ [1]-'
  num_global INTEGER,
  num_local INTEGER,
  source_name TEXT,                 -- initial source, e.g. 'العياشي'
  source_inherited INTEGER NOT NULL DEFAULT 0, -- starts with «و عنه»: same source as previous
  isnad_len INTEGER NOT NULL DEFAULT 0, -- isnad = substr(text,1,isnad_len); 0 = not detected
  text TEXT NOT NULL                -- cleaned narration text (paragraphs joined by \\n)
);
CREATE INDEX narration_block ON narration(block_id, seq);
-- «فضلها»: narrations on the virtue/reward of reciting a surah (al-Burhan,
-- section before the verse commentary). Text unedited, like narration.text.
CREATE TABLE surah_virtue(
  id INTEGER PRIMARY KEY,
  surah_id INTEGER NOT NULL REFERENCES surah(id),
  source_id INTEGER NOT NULL REFERENCES tafsir_source(id),
  seq INTEGER NOT NULL,             -- order inside the section, from 0
  heading TEXT NOT NULL,            -- section title in the book, e.g. 'فضلها'
  marker TEXT,                      -- '8883/ 1-'
  num_global INTEGER,
  num_local INTEGER,
  source_name TEXT,
  isnad_len INTEGER NOT NULL DEFAULT 0,
  ref TEXT,                         -- editor's source reference, e.g. 'ثواب الأعمال: 111.'
  text TEXT NOT NULL
);
CREATE INDEX surah_virtue_surah ON surah_virtue(surah_id, source_id, seq);
-- Persian translations of narrations. Printed works are copied verbatim; the
-- «fa.mt.*» rows (ids 3, 4) are machine (AI) translations filling the gaps,
-- labelled as such in the app. One row per translated work.
CREATE TABLE translation_source(
  id INTEGER PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,        -- 'fa.burhan'
  tafsir_source_id INTEGER NOT NULL REFERENCES tafsir_source(id),
  title_fa TEXT NOT NULL,
  translators_fa TEXT NOT NULL,
  publisher_fa TEXT NOT NULL,
  via_fa TEXT NOT NULL,             -- where the text was taken from
  url TEXT NOT NULL,
  narration_count INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE surah_virtue_translation(
  virtue_id INTEGER PRIMARY KEY REFERENCES surah_virtue(id),
  source_id INTEGER NOT NULL REFERENCES translation_source(id),
  text TEXT NOT NULL
);
CREATE TABLE narration_translation(
  narration_id INTEGER PRIMARY KEY REFERENCES narration(id),
  source_id INTEGER NOT NULL REFERENCES translation_source(id),
  text TEXT NOT NULL
);
-- Persian translation of the Quran (Tanzil, tanzil.net/trans), copied verbatim:
-- one row per ayah, text exactly as in Tanzil's «sura|aya|text» file.
CREATE TABLE quran_translation_source(
  id INTEGER PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,        -- 'fa.fooladvand'
  name_fa TEXT NOT NULL,
  translator_fa TEXT NOT NULL,
  via_fa TEXT NOT NULL,
  url TEXT NOT NULL,
  last_update TEXT NOT NULL DEFAULT '', -- «Last Update» line of the Tanzil file
  ayah_count INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE ayah_translation(
  ayah_id INTEGER NOT NULL REFERENCES ayah(id),
  source_id INTEGER NOT NULL REFERENCES quran_translation_source(id),
  text TEXT NOT NULL,
  PRIMARY KEY(ayah_id, source_id)
) WITHOUT ROWID;
"""


FTS_TABLES = ("ayah_fts", "narration_fts",
              # Persian translations, separate tables (rowid = ayah.id / narration.id)
              "ayah_tr_fts", "narration_tr_fts")


def fts_sql(version):
    if version == 5:
        return "\n".join(f"CREATE VIRTUAL TABLE {t} USING fts5(text, content='', "
                         "tokenize='unicode61 remove_diacritics 0');" for t in FTS_TABLES)
    return "\n".join(f"CREATE VIRTUAL TABLE {t} USING fts4(content='', text);" for t in FTS_TABLES)


_NON_WORD = re.compile(r"[^\w\s]")


def normalize_fa_search(s):
    """Index text for Persian translations: normalize_search (which, like the app's query
    normalisation, turns ZWNJ into a space: «می‌کند» = «می کند») with punctuation such as
    «» ، ؛ ؟ turned into spaces (FTS4's simple tokenizer would keep them inside words)."""
    s = normalize_search(s)
    return WS.sub(" ", _NON_WORD.sub(" ", s)).strip()


def load_quran(cache):
    root = ET.parse(os.path.join(cache, "quran-data.xml")).getroot()
    suras = []
    for s in root.find("suras").findall("sura"):
        suras.append({k: s.get(k) for k in ("index", "ayas", "start", "name", "tname", "type", "order")})
    return suras, read_tanzil_txt(cache, "quran-uthmani.txt"), read_tanzil_txt(cache, "quran-simple-clean.txt")


def load_pages(cache):
    """Page starts of the 604-page Madani mushaf: [(page, sura, aya)]."""
    root = ET.parse(os.path.join(cache, "quran-data.xml")).getroot()
    return [(int(p.get("index")), int(p.get("sura")), int(p.get("aya")))
            for p in root.find("pages").findall("page")]


def read_tanzil_txt(cache, name):
    ayahs = []
    with open(os.path.join(cache, name), encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n").rstrip("\r")
            if not line or line.startswith("#"):
                continue
            s, a, t = line.split("|", 2)
            ayahs.append((int(s), int(a), t))
    return ayahs


def load_virtue_translations(db, path, tr_id=1, whitelist=None, manual_pairs=None):
    """Persian «فضلها» rows (surah, seq) → surah_virtue of al-Burhan, verbatim, with the
    same content check as load_translations, compared within the surah's virtues.
    A row failing the check is admitted only if it is in [whitelist]["fadail"] (exact match).
    [manual_pairs] with source «virtue» (owner's rule 2026-12-15): verbatim printed rows
    verified by hand, added after the JSON rows only when the virtue has no translation
    yet and id, surah and both hashes match; any mismatch stops the build."""
    st = {"rows": 0, "matched": 0, "rejected_content": 0, "unmatched": 0, "whitelisted": 0, "manual": 0}
    wl = whitelist or {}
    rows = []
    if path and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            rows = json.load(f)["rows"]
    by_surah = {}
    vtext = {}
    for vid, sid, seq, text in db.execute("SELECT id, surah_id, seq, text FROM surah_virtue ORDER BY surah_id, seq"):
        by_surah.setdefault(sid, []).append((vid, seq, _content_tokens(text)))
        vtext[vid] = text
    for r in rows:
        st["rows"] += 1
        items = by_surah.get(r["surah"], [])
        hit = [i for i, it in enumerate(items) if it[1] == r["seq"]]
        if len(hit) != 1:
            st["unmatched"] += 1
            continue
        k = hit[0]
        ft = _content_tokens(r["text"])
        me = _overlap(ft, items[k][2])
        others = [_overlap(ft, it[2]) for j, it in enumerate(items) if j != k]
        if not (me > 0 and me >= max(others, default=0.0)):
            vid = items[k][0]
            if not _whitelisted(wl, "fadail", vid, r["surah"], r["seq"], vtext[vid], r["text"].strip()):
                st["rejected_content"] += 1
                continue
            st["whitelisted"] += 1
        db.execute("INSERT INTO surah_virtue_translation VALUES(?,?,?)", (items[k][0], tr_id, r["text"].strip()))
        st["matched"] += 1
    have = {r[0] for r in db.execute("SELECT virtue_id FROM surah_virtue_translation")}
    vsurah = {vid: sid for vid, sid, seq, text in
              db.execute("SELECT id, surah_id, seq, text FROM surah_virtue")}
    for m in manual_pairs or []:
        vid, text = m["narration_id"], m["text"]
        if (m["source"] != "virtue" or vid not in vtext or vid in have
                or vsurah[vid] != m["surah"] or _sha16(vtext[vid]) != m["arabic_sha256_16"]
                or _sha16(text) != m["persian_sha256_16"] or not text.strip() or text != text.strip()):
            raise SystemExit(f"manual_pairs: virtue row {vid} does not match")
        db.execute("INSERT INTO surah_virtue_translation VALUES(?,?,?)", (vid, tr_id, text))
        have.add(vid)
        st["manual"] += 1
    return st


def load_quran_translations(db, cache, ayah_id):
    """Tanzil translations, verbatim. Every one of the 6236 ayahs must have exactly one
    non-empty line; anything else stops the build (never patched or guessed)."""
    out = {}
    for sid, (code, fname, _url, name_fa, translator_fa, via_fa, page) in enumerate(QURAN_TRANSLATIONS, 1):
        path = os.path.join(cache, fname)
        rows = read_tanzil_txt(cache, fname)
        last_update = ""
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("#") and "Last Update:" in line:
                    last_update = line.split("Last Update:", 1)[1].strip()
        seen = set()
        for s, a, t in rows:
            if (s, a) not in ayah_id or (s, a) in seen or not t.strip():
                raise SystemExit(f"{code}: bad line {s}|{a}")
            seen.add((s, a))
        if len(seen) != 6236:
            raise SystemExit(f"{code}: {len(seen)} ayahs, expected 6236")
        db.execute("INSERT INTO quran_translation_source VALUES(?,?,?,?,?,?,?,?)",
                   (sid, code, name_fa, translator_fa, via_fa, page, last_update, len(rows)))
        db.executemany("INSERT INTO ayah_translation VALUES(?,?,?)",
                       [(ayah_id[(s, a)], sid, t) for s, a, t in rows])
        out[code] = {"ayahs": len(rows), "last_update": last_update}
    return out


def load_virtues(db, path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    burhan = 1  # tafsir_source.id of ar.burhan
    vid = 0
    st = {"surahs": 0, "rows": 0, "with_source": 0, "isnad_detected": 0}
    for key in sorted(data["surahs"], key=int):
        sec = data["surahs"][key]
        n = int(key)
        if not 1 <= n <= 114:
            raise SystemExit(f"virtues: bad surah {key}")
        st["surahs"] += 1
        prev_src = None
        for seq, it in enumerate(sec["items"]):
            text = it["text"].strip()
            if not text:
                raise SystemExit(f"virtues: empty text {key}/{seq}")
            src, inh = extract_source(text)
            if inh:
                src = prev_src
            elif src:
                prev_src = src
            il = isnad_split(text)
            vid += 1
            db.execute("INSERT INTO surah_virtue VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (
                vid, n, burhan, seq, sec.get("heading") or "فضلها", it.get("marker"),
                it.get("num_global"), it.get("num_local"), src, il, it.get("ref"), text))
            st["rows"] += 1
            st["with_source"] += 1 if src else 0
            st["isnad_detected"] += 1 if il else 0
    return st


def _sha16(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def load_whitelist(path=WHITELIST_TSV):
    """{source: {id: (surah, seq, arabic_sha16, persian_sha16)}} from the explicit whitelist."""
    wl = {"burhan": {}, "fadail": {}, "qummi": {}}
    if not path or not os.path.exists(path):
        return wl
    with open(path, encoding="utf-8") as f:
        lines = [ln.rstrip("\n") for ln in f if ln.strip() and not ln.startswith("#")]
    head = lines[0].split("\t")
    if head != ["source", "id", "surah", "seq", "arabic_sha256_16", "persian_sha256_16"]:
        raise SystemExit("whitelist: bad header")
    for ln in lines[1:]:
        src, i, surah, seq, ash, psh = ln.split("\t")
        if src not in wl or int(i) in wl[src]:
            raise SystemExit("whitelist: bad or duplicate row " + ln)
        wl[src][int(i)] = (int(surah), int(seq) if seq else None, ash, psh)
    return wl


def load_blacklist(path=BLACKLIST_TSV):
    """{id: (surah, arabic_sha16, persian_sha16)} of fa.burhan pairings to drop."""
    bl = {}
    if not path or not os.path.exists(path):
        return bl
    with open(path, encoding="utf-8") as f:
        lines = [ln.rstrip("\n") for ln in f if ln.strip() and not ln.startswith("#")]
    if lines[0].split("\t") != ["source", "id", "surah", "arabic_sha256_16", "persian_sha256_16", "reason"]:
        raise SystemExit("blacklist: bad header")
    for ln in lines[1:]:
        src, i, surah, ash, psh, _ = ln.split("\t")
        if src != "burhan" or int(i) in bl:
            raise SystemExit("blacklist: bad or duplicate row " + ln)
        bl[int(i)] = (int(surah), ash, psh)
    return bl


MT_SOURCES = (("burhan", 3, "fa.mt.burhan", "ar.burhan", "ترجمهٔ ماشینی تفسیر البرهان"),
              ("qummi", 4, "fa.mt.qummi", "ar.qummi", "ترجمهٔ ماشینی تفسیر قمی"))


def load_machine_translations(db, path=MACHINE_TR_JSON):
    """Machine (AI) translations, only for narrations without a printed translation.
    Each row: source, narration_id, surah, arabic_sha256_16, text. Any mismatch stops the build."""
    rows = []
    # machine_translations.json plus any machine_translations_*.json (one file per worker, no merge conflicts);
    # machine_translations_virtues.json is excluded: its ids are surah_virtue ids, loaded separately below
    import glob
    paths = [path] + sorted(p for p in glob.glob(os.path.join(os.path.dirname(path), "machine_translations_*.json"))
                            if os.path.basename(p) != "machine_translations_virtues.json") if path else []
    for pth in paths:
        if os.path.exists(pth):
            with open(pth, encoding="utf-8") as f:
                rows += json.load(f)["rows"]
    if len({r["narration_id"] for r in rows}) != len(rows):
        raise SystemExit("machine_translations: duplicate narration_id")
    have = {r[0] for r in db.execute("SELECT narration_id FROM narration_translation")}
    st = {}
    for src, tr_id, code, tafsir_code, title in MT_SOURCES:
        tsid = db.execute("SELECT id FROM tafsir_source WHERE code=?", (tafsir_code,)).fetchone()[0]
        db.execute("INSERT INTO translation_source VALUES(?,?,?,?,?,?,?,?,0)", (
            tr_id, code, tsid, title, "", "", "ترجمهٔ ماشینی (هوش مصنوعی)", ""))
        n = 0
        for r in rows:
            if r["source"] != src:
                continue
            nid, text = r["narration_id"], r["text"]
            a = db.execute("""SELECT b.surah_id, n.text FROM narration n JOIN tafsir_block b ON b.id=n.block_id
                              WHERE n.id=? AND b.source_id=? AND n.kind='narration'""", (nid, tsid)).fetchone()
            if (a is None or nid in have or a[0] != r["surah"] or _sha16(a[1]) != r["arabic_sha256_16"]
                    or not text.strip() or text != text.strip() or "<" in text):
                raise SystemExit(f"machine_translations: row {nid} does not match")
            db.execute("INSERT INTO narration_translation VALUES(?,?,?)", (nid, tr_id, text))
            have.add(nid)
            n += 1
        db.execute("UPDATE translation_source SET narration_count=? WHERE id=?", (n, tr_id))
        st[code] = n
    return st


MT_VIRTUES_JSON = os.path.join(ROOT, "tools", "data", "machine_translations_virtues.json")


def load_machine_virtue_translations(db, path=MT_VIRTUES_JSON):
    """Machine (AI) translations of surah virtues without a printed translation
    (owner's rule 2026-12-15), stored as translation_source 5 «fa.mt.virtue» so the
    app shows the same «ترجمه‌ی ماشینی (هوش مصنوعی)» label under each such virtue
    (QuranDb.translationLabel keys on via_fa containing «ماشینی»).
    Each row: source «virtue», narration_id = surah_virtue.id, surah, arabic_sha256_16,
    text. Any mismatch, or a virtue that already has a printed translation, stops the build."""
    db.execute("INSERT INTO translation_source VALUES(?,?,?,?,?,?,?,?,0)", (
        5, "fa.mt.virtue", 1, "ترجمهٔ ماشینی فضایل سوره‌ها", "", "", "ترجمهٔ ماشینی (هوش مصنوعی)", ""))
    rows = []
    if path and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            rows = json.load(f)["rows"]
    if len({r["narration_id"] for r in rows}) != len(rows):
        raise SystemExit("machine_translations_virtues: duplicate narration_id")
    have = {r[0] for r in db.execute("SELECT virtue_id FROM surah_virtue_translation")}
    n = 0
    for r in rows:
        vid, text = r["narration_id"], r["text"]
        a = db.execute("SELECT surah_id, text FROM surah_virtue WHERE id=?", (vid,)).fetchone()
        if (r["source"] != "virtue" or a is None or vid in have or a[0] != r["surah"]
                or _sha16(a[1]) != r["arabic_sha256_16"]
                or not text.strip() or text != text.strip() or "<" in text or "{" in text or "}" in text):
            raise SystemExit(f"machine_translations_virtues: row {vid} does not match")
        db.execute("INSERT INTO surah_virtue_translation VALUES(?,?,?)", (vid, 5, text))
        have.add(vid)
        n += 1
    db.execute("UPDATE translation_source SET narration_count=? WHERE id=5", (n,))
    return {"fa.mt.virtue": n}


MANUAL_PAIRS_REVIEW_JSON = os.path.join(ROOT, "tools", "data", "manual_pairs_burhan_review.json")


def load_manual_pairs(path=MANUAL_PAIRS_JSON):
    if not path or not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        rows = json.load(f)["rows"]
    # The 2026-12-15 review round's Burhan pairings live in a second file (the
    # combined file exceeded the push size limit); same format and checks.
    if path == MANUAL_PAIRS_JSON and os.path.exists(MANUAL_PAIRS_REVIEW_JSON):
        with open(MANUAL_PAIRS_REVIEW_JSON, encoding="utf-8") as f:
            rows = rows + json.load(f)["rows"]
    if len({(r["source"], r["narration_id"]) for r in rows}) != len(rows):
        raise SystemExit("manual_pairs: duplicate (source, narration_id)")
    unknown = sorted({r["source"] for r in rows} - {"burhan", "qummi", "virtue"})
    if unknown:
        raise SystemExit(f"manual_pairs: unknown source {unknown}")
    return rows


def _whitelisted(wl, src, i, surah, seq, arabic, persian):
    e = wl.get(src, {}).get(i)
    return bool(e) and e == (surah, seq, _sha16(arabic), _sha16(persian))


_VERIFY_STOP = None


def _content_tokens(s):
    """Shared-content tokens of a narration (names, Quran quotes, Arabic terms):
    normalised words of 3+ letters minus very common formula words."""
    global _VERIFY_STOP
    if _VERIFY_STOP is None:
        _VERIFY_STOP = set(normalize_search(
            "علي عليه السلام الله قال عن ابي ابن بن في من الي انه ان هذا ذلك كان التي الذي هو هي ما لا "
            "قد ثم او اذا عز جل صلي اله و آله رسول امام جعفر محمد عبد").split())
    out = set()
    for w in normalize_search(s).split():
        w = re.sub(r"^(?:وال|بال|ال)(?=...)", "", w)  # Arabic article: «الحسن» = «حسن»
        if len(w) >= 3 and w not in _VERIFY_STOP:
            out.add(w)
    return out


def _overlap(a, b):
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0


def load_translations(db, path, code="fa.burhan", tafsir_code="ar.burhan", tr_id=1, whole_block=False,
                      whitelist=None, blacklist=None, manual_pairs=None):
    """Attach Persian translations to narration rows.

    A JSON row (surah, block_index, num_global, num_local) is matched to the
    narration of that al-Burhan block with the same global number; when the
    global number is missing, a narration with the same local number is used;
    in a block with no numbers at all (surah 4 on), the num_local-th
    narration of the block (the extractor numbers such blocks by position);
    a row with «pos» (block with only some numbers, extract_burhan_fa V2) goes to the
    pos-th narration of the block, which must be an unnumbered one.
    Unmatched rows are counted and listed, never guessed.

    Content check (added after a misaligned positional run was found): the
    Persian text must share more names/quoted words with its Arabic narration
    at least as many as with any of the 3 narrations before or after it in the same surah, and
    share at least one; otherwise the row is left out (stats: rejected_content).

    [whole_block] (Tafsir al-Qummi): every block is one narration row without
    a marker; a JSON row (surah, block_index) goes to that row. Same content check.

    [whitelist] (fa.burhan only): a row failing the content check is admitted only if
    its narration id, surah and the hashes of the Arabic and Persian texts are in
    whitelist["burhan"] (tools/data/review_whitelist.tsv); the check is not loosened.

    [blacklist] (fa.burhan only): a pairing whose id, surah and both hashes are listed is
    dropped; every entry must be hit, otherwise the build stops.
    [manual_pairs] (fa.burhan only): verbatim rows added after the JSON rows, only when
    the narration has no translation yet and id, surah and both hashes match; any
    mismatch stops the build.
    fa.qummi (owner's permission 2026-12-14 22:18): whitelist rows with source «qummi» and
    manual pairs with source «qummi» work exactly the same way (id = the block's narration
    row); the content check itself is unchanged."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    src = data["source"]
    tsid = db.execute("SELECT id FROM tafsir_source WHERE code=?", (tafsir_code,)).fetchone()[0]
    db.execute("INSERT INTO translation_source VALUES(?,?,?,?,?,?,?,?,0)", (
        tr_id, code, tsid, src["title_fa"], src["translators_fa"], src["publisher_fa"], src["via"], src["url"]))
    by_block = {}
    for nid, surah, bi, g, l in db.execute(
            """SELECT n.id, b.surah_id, b.block_index, n.num_global, n.num_local
               FROM narration n JOIN tafsir_block b ON b.id=n.block_id
               WHERE b.source_id=? AND n.kind='narration' AND (n.marker IS NOT NULL OR ?)
               ORDER BY n.id""", (tsid, 1 if whole_block else 0)):
        by_block.setdefault((surah, bi), []).append((nid, g, l))
    order = db.execute(
        """SELECT n.id, b.surah_id, n.text FROM narration n JOIN tafsir_block b ON b.id=n.block_id
           WHERE b.source_id=? AND n.kind='narration' ORDER BY n.id""", (tsid,)).fetchall()
    pos = {r[0]: i for i, r in enumerate(order)}
    tok_cache = {}

    def toks_at(i):
        if i not in tok_cache:
            tok_cache[i] = _content_tokens(order[i][2])
        return tok_cache[i]

    def content_ok(nid, text):
        i = pos[nid]
        ft = _content_tokens(text)
        me = _overlap(ft, toks_at(i))
        others = [_overlap(ft, toks_at(j)) for j in range(max(0, i - 3), min(len(order), i + 4))
                  if j != i and order[j][1] == order[i][1]]
        return me > 0 and me >= max(others, default=0.0)

    st = {"rows": 0, "matched": 0, "unmatched": 0, "duplicates": 0, "rejected_content": 0, "whitelisted": 0,
          "blacklisted": 0, "manual": 0, "per_surah": {}}
    wl = whitelist or {}
    bl = blacklist or {}
    bl_hit = set()
    wl_src = "qummi" if code == "fa.qummi" else "burhan"
    unmatched = []
    used = set()
    for r in data["rows"]:
        st["rows"] += 1
        cands = by_block.get((r["surah"], r["block_index"]), [])
        hit = [c for c in cands if r["num_global"] is not None and c[1] == r["num_global"]]
        nid = hit[0][0] if len(hit) == 1 else None
        if whole_block:
            nid = cands[0][0] if len(cands) == 1 else None
        elif r.get("pos") and r["num_global"] is None:
            # extract_burhan_fa V2 row for a block with only some numbers: «pos» = place among
            # the block's narrations with a marker; only an unnumbered narration («- …») qualifies
            k = r["pos"]
            nid = cands[k - 1][0] if 1 <= k <= len(cands) and cands[k - 1][1:] == (None, None) else None
        elif nid is None and r["num_global"] is None:
            if cands and all(c[1] is None and c[2] is None for c in cands):
                # block without any numbers (al-Burhan from surah 4 on in
                # ThaqalaynTafsirData): num_local = position in the block
                k = r["num_local"]
                nid = cands[k - 1][0] if 1 <= k <= len(cands) else None
            else:
                loc = [c for c in cands if c[2] == r["num_local"] and c[1] is None]
                nid = loc[0][0] if len(loc) == 1 else None
        text = r["text"].strip()
        if nid is None or not text:
            st["unmatched"] += 1
            unmatched.append(f'{r["surah"]}/{r["block_index"]}/{r["num_global"]}/{r["num_local"]}')
            continue
        if nid in used:
            st["duplicates"] += 1
            unmatched.append(f'dup {r["surah"]}/{r["block_index"]}/{r["num_global"]}')
            continue
        if nid in bl and bl[nid] == (order[pos[nid]][1], _sha16(order[pos[nid]][2]), _sha16(text)):
            bl_hit.add(nid)
            st["blacklisted"] += 1
            continue
        if not content_ok(nid, text):
            i = pos[nid]
            if not _whitelisted(wl, wl_src, nid, order[i][1], None, order[i][2], text):
                st["rejected_content"] += 1
                continue
            st["whitelisted"] += 1
        used.add(nid)
        db.execute("INSERT INTO narration_translation VALUES(?,?,?)", (nid, tr_id, text))
        st["matched"] += 1
        k = str(r["surah"])
        st["per_surah"][k] = st["per_surah"].get(k, 0) + 1
    if set(bl) - bl_hit:
        raise SystemExit(f"blacklist: entries not found {sorted(set(bl) - bl_hit)}")
    for m in manual_pairs or []:
        nid, text = m["narration_id"], m["text"]
        if (m["source"] != wl_src or nid not in pos or nid in used
                or order[pos[nid]][1] != m["surah"] or _sha16(order[pos[nid]][2]) != m["arabic_sha256_16"]
                or _sha16(text) != m["persian_sha256_16"] or not text.strip() or text != text.strip()):
            raise SystemExit(f"manual_pairs: row {nid} does not match")
        used.add(nid)
        db.execute("INSERT INTO narration_translation VALUES(?,?,?)", (nid, tr_id, text))
        st["matched"] += 1
        st["manual"] += 1
        k = str(m["surah"])
        st["per_surah"][k] = st["per_surah"].get(k, 0) + 1
    db.execute("UPDATE translation_source SET narration_count=? WHERE id=?", (st["matched"], tr_id))
    st["unmatched_keys"] = unmatched[:50]
    return st


def build(out, cache, fts, virtues_json=VIRTUES_JSON, translations_json=BURHAN_FA_JSON, qummi_json=QUMMI_FA_JSON):
    suras, ayahs, clean = load_quran(cache)
    if len(clean) != 6236 or any(c[:2] != u[:2] for c, u in zip(clean, ayahs)):
        raise SystemExit("Tanzil simple-clean text does not align with Uthmani text")
    if len(suras) != 114 or len(ayahs) != 6236:
        raise SystemExit(f"unexpected Tanzil data: {len(suras)} suras, {len(ayahs)} ayahs")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    tmp = out + ".tmp"
    if os.path.exists(tmp):
        os.remove(tmp)
    db = sqlite3.connect(tmp)
    db.executescript("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA page_size=4096;")
    db.executescript(SCHEMA)
    db.executescript(fts_sql(fts))

    pages = load_pages(cache)
    if len(pages) != 604 or pages[0] != (1, 1, 1):
        raise SystemExit(f"unexpected Tanzil page data: {len(pages)} pages")
    starts = {(s, a): p for p, s, a in pages}
    page_of = []
    cur = 0
    for s, a, _ in ayahs:
        cur = starts.get((s, a), cur)
        page_of.append(cur)
    ayah_id = {}
    first_text = {}
    for i, (s, a, t) in enumerate(ayahs, 1):
        ayah_id[(s, a)] = i
        if a == 1:
            first_text[s] = t
        pg = page_of[i - 1]
        end = 1 if i == len(ayahs) or page_of[i] != pg else 0
        db.execute("INSERT INTO ayah(id,surah_id,number,text,page,page_end) VALUES(?,?,?,?,?,?)", (i, s, a, t, pg, end))
        # search index uses Tanzil «simple-clean» (no diacritics, plain spelling);
        # the displayed text stays the unmodified Uthmani text.
        db.execute("INSERT INTO ayah_fts(rowid,text) VALUES(?,?)", (i, normalize_search(clean[i - 1][2])))
    for s in suras:
        idx = int(s["index"])
        db.execute("INSERT INTO surah VALUES(?,?,?,?,?,?,?,?,?,0,0)", (
            idx, s["name"], NAMES_FA[idx - 1], s["tname"], int(s["ayas"]),
            s["type"].lower(), int(s["order"]), int(s["start"]) + 1,
            1 if (idx not in (1, 9) and normalize_search(first_text[idx]).startswith(normalize_search(BISMILLAH))) else 0))

    stats = {"anomalies": []}
    block_id = 0
    nar_id = 0
    for sid, (code, name_ar, name_fa, author_fa, numbered) in enumerate(SOURCES, 1):
        db.execute("INSERT INTO tafsir_source VALUES(?,?,?,?,?,0)", (sid, code, name_ar, name_fa, author_fa))
        st = {"blocks_in_json": 0, "blocks": 0, "empty_blocks": 0, "rows": 0, "narrations": 0, "headings": 0,
              "numbered": 0, "unnumbered": 0, "with_source": 0, "inherited_source": 0,
              "isnad_detected": 0, "bad_refs": 0}
        for n in range(1, 115):
            with open(os.path.join(cache, code, f"{n}.json"), encoding="utf-8") as f:
                d = json.load(f)
            if d.get("surah") != n or d.get("edition") != code:
                stats["anomalies"].append(f"{code}/{n}: header mismatch")
            refs = {}
            for r in d["ayahs"]:
                b, a = r["block"], r["ayah"]
                if not (0 <= b < len(d["blocks"])) or (n, a) not in ayah_id:
                    st["bad_refs"] += 1
                    stats["anomalies"].append(f"{code}/{n}: bad ref ayah={a} block={b}")
                    continue
                refs.setdefault(b, set()).add(a)
            st["blocks_in_json"] += len(d["blocks"])
            for bi, bhtml in enumerate(d["blocks"]):
                paras = block_paragraphs(bhtml)
                if not paras:
                    st["empty_blocks"] += 1
                    continue
                if bi not in refs:
                    stats["anomalies"].append(f"{code}/{n}: block {bi} not referenced by any ayah")
                    continue
                if numbered:
                    items = split_inline_heading(split_numbered(paras))
                else:
                    items = [{"marker": None, "num_global": None, "num_local": None,
                              "text": "\n".join(paras)}]
                block_id += 1
                ays = sorted(refs[bi])
                db.execute("INSERT INTO tafsir_block VALUES(?,?,?,?,?,?,?)",
                           (block_id, sid, n, bi, ays[0], ays[-1], len(items)))
                db.executemany("INSERT INTO ayah_block VALUES(?,?)",
                               [(ayah_id[(n, a)], block_id) for a in ays])
                prev_src = None
                for seq, it in enumerate(items):
                    nar_id += 1
                    kind = "heading" if (numbered and it["marker"] is None and is_heading(it["text"])) else "narration"
                    src, inh = (extract_source(it["text"]) if numbered and kind == "narration" else (None, False))
                    if inh:
                        src = prev_src
                    if src and not inh:
                        prev_src = src
                    il = isnad_split(it["text"]) if kind == "narration" else 0
                    db.execute("INSERT INTO narration VALUES(?,?,?,?,?,?,?,?,?,?,?)", (
                        nar_id, block_id, seq, kind, it["marker"], it["num_global"], it["num_local"],
                        src, 1 if inh else 0, il, it["text"]))
                    db.execute("INSERT INTO narration_fts(rowid,text) VALUES(?,?)",
                               (nar_id, normalize_search(it["text"])))
                    st["rows"] += 1
                    st["narrations"] += 1 if kind == "narration" else 0
                    st["headings"] += 1 if kind == "heading" else 0
                    st["numbered" if it["marker"] else "unnumbered"] += 1
                    st["with_source"] += 1 if src else 0
                    st["inherited_source"] += 1 if inh else 0
                    st["isnad_detected"] += 1 if il else 0
                st["blocks"] += 1
        stats[code] = st

    # «فضلها» (virtues of the surah), al-Burhan only: Tafsir al-Qummi has no
    # such section (checked: no «من قرأ هذه السورة/سورة» anywhere in ar.qummi).
    stats["virtues"] = load_virtues(db, virtues_json)
    wl = load_whitelist()
    stats["whitelist_rows"] = {k: len(v) for k, v in wl.items()}
    manual = load_manual_pairs()
    stats["translations"] = load_translations(db, translations_json, whitelist=wl, blacklist=load_blacklist(),
                                              manual_pairs=[m for m in manual if m["source"] == "burhan"])
    stats["virtue_translations"] = load_virtue_translations(db, VIRTUES_FA_JSON, whitelist=wl,
                                                            manual_pairs=[m for m in manual if m["source"] == "virtue"])
    if qummi_json and os.path.exists(qummi_json):
        stats["translations_qummi"] = load_translations(db, qummi_json, "fa.qummi", "ar.qummi",
                                                        tr_id=2, whole_block=True, whitelist=wl,
                                                        manual_pairs=[m for m in manual if m["source"] == "qummi"])
    stats["machine_translations"] = load_machine_translations(db)
    stats["machine_virtue_translations"] = load_machine_virtue_translations(db)
    stats["quran_translations"] = load_quran_translations(db, cache, ayah_id)

    # search index of the Persian translations (search only; texts stay verbatim)
    db.executemany("INSERT INTO ayah_tr_fts(rowid,text) VALUES(?,?)",
                   [(aid, normalize_fa_search(t)) for aid, t in
                    db.execute("SELECT ayah_id, text FROM ayah_translation WHERE source_id=1").fetchall()])
    db.executemany("INSERT INTO narration_tr_fts(rowid,text) VALUES(?,?)",
                   [(nid, normalize_fa_search(t)) for nid, t in
                    db.execute("SELECT narration_id, text FROM narration_translation").fetchall()])

    # denormalised counters for UI (surah list bar, ayah marker)
    db.executescript("""
    UPDATE tafsir_block SET narration_count = (
      SELECT COUNT(*) FROM narration n WHERE n.block_id=tafsir_block.id AND n.kind='narration');
    UPDATE tafsir_source SET narration_count = (
      SELECT COUNT(*) FROM narration n JOIN tafsir_block b ON b.id=n.block_id
      WHERE b.source_id=tafsir_source.id AND n.kind='narration');
    UPDATE ayah SET narration_count = (
      SELECT COALESCE(SUM(b.narration_count),0) FROM ayah_block ab
      JOIN tafsir_block b ON b.id=ab.block_id WHERE ab.ayah_id=ayah.id);
    UPDATE surah SET narration_count = (
      SELECT COALESCE(SUM(narration_count),0) FROM tafsir_block WHERE surah_id=surah.id);
    UPDATE surah SET virtue_count = (
      SELECT COUNT(*) FROM surah_virtue v WHERE v.surah_id=surah.id);
    """)
    meta = {
        "schema_version": "6",
        "built_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "fts_version": str(fts),
        "search_normalization": "remove harakat U+0610-061A,064B-065F,0670,06D6-06ED,0640; "
                                "ٱأإآ->ا ىیئ->ي ک->ك ؤ->و ةۀ->ه ء->''",
        "quran_source": "Tanzil Quran Text (Uthmani), tanzil.net, CC BY 3.0 - unmodified; "
                        "pages = Madani 604-page mushaf from Tanzil quran-data.xml; "
                        "ayah_fts indexed from Tanzil simple-clean",
        "tafsir_source": "github.com/narmafraz/ThaqalaynTafsirData (from altafsir.com, Aal al-Bayt Institute)",
        "virtues_source": "al-Burhan «فضلها» sections, tools/data/burhan_virtues.json "
                          "(from gadir.free.fr/tefsir/al-burhan, same Bi'tha edition)",
        "translation_source": "fa.burhan: ترجمه تفسیر روایی البرهان (ناظمیان، گنجیان، خورشا), "
                              "via ghaemiyeh.com, tools/data/burhan_fa.json - verbatim; "
                              "fa.qummi: ترجمه تفسیر قمی (جابر رضوانی), via ghaemiyeh.com, "
                              "tools/data/qummi_fa.json - verbatim, split by verse headings; "
                              "fa.mt.burhan / fa.mt.qummi: machine (AI) translations of uncovered narrations, "
                              "tools/data/machine_translations.json, labelled in the app; "
                              "fa.mt.virtue: machine (AI) translations of surah virtues without a printed "
                              "translation, tools/data/machine_translations_virtues.json, labelled in the app",
        "quran_translation_source": "fa.fooladvand: Mohammad Mahdi Fooladvand, Tanzil.net "
                                    "(tanzil.net/trans; non-commercial use) - verbatim",
        "empty_blocks_skipped": json.dumps({c: stats[c]["empty_blocks"] for c, *_ in SOURCES}),
    }
    db.executemany("INSERT INTO meta VALUES(?,?)", meta.items())
    db.commit()
    db.execute("INSERT INTO narration_fts(narration_fts) VALUES('optimize')")
    db.execute("INSERT INTO ayah_fts(ayah_fts) VALUES('optimize')")
    db.execute("INSERT INTO ayah_tr_fts(ayah_tr_fts) VALUES('optimize')")
    db.execute("INSERT INTO narration_tr_fts(narration_tr_fts) VALUES('optimize')")
    db.commit()
    db.execute("VACUUM")
    db.close()
    os.replace(tmp, out)
    return stats


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("output", nargs="?", default=DEFAULT_OUT)
    ap.add_argument("--cache", default=DEFAULT_CACHE)
    ap.add_argument("--fts", type=int, choices=(4, 5), default=5)
    ap.add_argument("--offline", action="store_true", help="use cache only")
    ap.add_argument("--stats-json", help="write build stats to this file")
    ap.add_argument("--virtues", default=VIRTUES_JSON, help="burhan_virtues.json")
    ap.add_argument("--translations", default=BURHAN_FA_JSON, help="burhan_fa.json")
    ap.add_argument("--qummi-translations", default=QUMMI_FA_JSON, help="qummi_fa.json")
    a = ap.parse_args(argv)
    download_all(a.cache, a.offline)
    stats = build(a.output, a.cache, a.fts, a.virtues, a.translations, a.qummi_translations)
    an = stats.pop("anomalies")
    print(json.dumps(stats, ensure_ascii=False, indent=1))
    print(f"anomalies: {len(an)}")
    for x in an[:20]:
        print("  ", x)
    if a.stats_json:
        with open(a.stats_json, "w", encoding="utf-8") as f:
            json.dump(dict(stats, anomalies=an), f, ensure_ascii=False, indent=1)
    print("wrote", a.output, os.path.getsize(a.output), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
