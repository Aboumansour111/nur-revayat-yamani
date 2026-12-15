#!/usr/bin/env python3
"""Append machine translations to tools/data/machine_translations.json.

    python3 tools/mt/add.py <quran.db> <source> <translations.json>
translations.json = {"<narration id>": "<Persian text>", ...}. In the Persian text «{1}», «{2}» … stand for
the 1st, 2nd … Quran quote «{ … }» of the Arabic narration and are replaced by that quote exactly as the
Arabic has it (so Quran text is never retyped). The Arabic hash and surah are read
from the DB so build_db.py can verify them. Rows already present or already translated are refused.
"""
import json, os, re, sqlite3, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools")); import build_db
dbp, src, inp = sys.argv[1:4]
out = sys.argv[4] if len(sys.argv) > 4 else None   # e.g. tools/data/machine_translations_burhan.json
db = sqlite3.connect(dbp)
import glob
path = out or build_db.MACHINE_TR_JSON
data = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"note": "machine translations, see tools/mt/README.md", "rows": []}
have = {r["narration_id"] for r in data["rows"]}
for pth in [build_db.MACHINE_TR_JSON] + glob.glob(os.path.join(os.path.dirname(build_db.MACHINE_TR_JSON), "machine_translations_*.json")):
    if os.path.exists(pth):
        have |= {r["narration_id"] for r in json.load(open(pth, encoding="utf-8"))["rows"]} | {r[0] for r in db.execute("SELECT narration_id FROM narration_translation")}
n = 0
for k, text in json.load(open(inp, encoding="utf-8")).items():
    nid = int(k); text = text.strip()
    a = db.execute("""SELECT b.surah_id, n.text FROM narration n JOIN tafsir_block b ON b.id=n.block_id
        JOIN tafsir_source s ON s.id=b.source_id WHERE n.id=? AND s.code=?""", (nid, "ar." + src)).fetchone()
    if a is None or nid in have or not text or nid == 8459:
        sys.exit(f"refused: {nid}")
    quotes = [q.strip() for q in re.findall(r"\{([^{}]*)\}", a[1])]
    def sub(m):
        i = int(m.group(1))
        if not 1 <= i <= len(quotes):
            sys.exit(f"refused: {nid} has no quote {i}")
        return quotes[i - 1]
    text = re.sub(r"\{(\d+)\}", sub, text)
    if "{" in text or "}" in text:
        sys.exit(f"refused: {nid} stray brace")
    data["rows"].append(dict(source=src, narration_id=nid, surah=a[0], arabic_sha256_16=build_db._sha16(a[1]), text=text))
    have.add(nid); n += 1
json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"+{n} rows, total {len(data['rows'])}")
